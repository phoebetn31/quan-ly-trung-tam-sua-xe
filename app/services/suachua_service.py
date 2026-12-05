import json
from datetime import datetime, timezone, timedelta
from sqlalchemy.exc import SQLAlchemyError
from app.extensions import db
from app.dao import suachua_dao as dao
from app.models.repair import PhieuSuaChua,ChiTietSuaChua, ChiTietLinhKien

# ===Lấy danh sách===
def getAll():
    return dao.getAll()
def getById(maPhieuSC):
    return dao.getById(maPhieuSC)
def getPhieuTiepNhan(maPhieuTN):
    return dao.getPhieuTiepNhanById(maPhieuTN)
def getPhieuChoSua():
    return dao.getPhieuChoSua()
def getDanhSachKyThuat():
    return dao.getDanhSachKyThuat()
def getDanhSachLinhKien():
    return dao.getDanhSachLinhKien()

# === Danh sach xe cho sua va phieu cua ky thuat vien ===
def getDanhSach(maNV, laQuanLy=False):

    danhSach = dao.getAllPhieuTiepNhan()

    return [
        p for p in danhSach
        if p.trangThaiPhieu == "CHO_SUA"
        or (
            p.phieuSuaChua
            and p.phieuSuaChua.maNV == maNV
        )
    ]

# ===Thống kê sửa chữa===
def getDashBoard(danhsach):
    return {
        "tongPhieu": len(danhsach),

        "soXeChoSua": sum(
            1 for p in danhsach
            if p.trangThaiPhieu == "CHO_SUA"
        ),

        "soXeDangSua": sum(
            1 for p in danhsach
            if p.trangThaiPhieu == "DANG_SUA"
        ),

        "soXeDaSua": sum(
            1 for p in danhsach
            if p.trangThaiPhieu in (
                "DA_SUA",
                "DA_THANH_TOAN"
            )
        )
    }

# ===Kiểm tra số nguyên===
def kiemTraSoNguyen(value, tenTruong,
                   minValue=0,
                   maxValue=999999999999999):

    try:
        value = int(str(value).strip())

    except (ValueError, TypeError):
        raise ValueError(
            f"{tenTruong} phải là số nguyên."
        )

    if not minValue <= value <= maxValue:
        raise ValueError(
            f"{tenTruong} không hợp lệ."
        )

    return value


# === Lap phieu sua chua ===
def lapPhieu(data, maNV, laQuanLy=False):
    try:
        maPhieuTN = kiemTraSoNguyen(
            data.get("maPhieuTN"),
            "Mã phiếu tiếp nhận",
            1,
            2147483647
        )

        ketQuaKiemTra = data.get(
            "ketQuaKiemTra", ""
        ).strip()

        if not ketQuaKiemTra:
            raise ValueError(
                "Vui lòng nhập kết quả kiểm tra xe."
            )

        # === Xac dinh nhan vien ky thuat ===
        maKyThuat = maNV

        kyThuat = dao.getKyThuatById(maKyThuat)

        if not kyThuat:
            raise ValueError(
                "Kỹ thuật viên không hợp lệ "
                "hoặc tài khoản đã bị khóa."
            )

        # === Kiem tra phieu tiep nhan ===
        phieuTN = dao.getPhieuTiepNhanById(
            maPhieuTN,
            forUpdate=True
        )

        if not phieuTN:
            raise ValueError(
                "Không tìm thấy phiếu tiếp nhận."
            )

        if phieuTN.trangThaiPhieu != "CHO_SUA":
            raise ValueError(
                "Xe không còn ở trạng thái chờ sửa."
            )

        if dao.getByPhieuTiepNhan(maPhieuTN):
            raise ValueError(
                "Xe đã được lập phiếu sửa chữa."
            )

        # === Doc du lieu JSON ===
        danhSachHangMuc = json.loads(
            data.get("chiTietSuaChuaJson", "[]")
        )

        danhSachLinhKien = json.loads(
            data.get("chiTietLinhKienJson", "[]")
        )

        if not isinstance(danhSachHangMuc, list):
            raise ValueError(
                "Danh sách hạng mục không hợp lệ."
            )

        if not isinstance(danhSachLinhKien, list):
            raise ValueError(
                "Danh sách linh kiện không hợp lệ."
            )

        if not danhSachHangMuc:
            raise ValueError(
                "Vui lòng nhập ít nhất một hạng mục sửa chữa."
            )

        # === Kiem tra toan bo hang muc ===
        tongTienCong = 0
        hangMucHopLe = []

        for item in danhSachHangMuc:

            if not isinstance(item, dict):
                raise ValueError(
                    "Hạng mục không hợp lệ."
                )

            tenHangMuc = str(
                item.get("tenHangMuc") or ""
            ).strip()

            moTaCongViec = str(
                item.get("moTaCongViec") or ""
            ).strip()

            if not tenHangMuc or len(tenHangMuc) > 150:
                raise ValueError(
                    "Tên hạng mục không hợp lệ."
                )

            tienCong = kiemTraSoNguyen(
                item.get("tienCong"),
                "Tiền công"
            )

            tongTienCong += tienCong

            hangMucHopLe.append({
                "tenHangMuc": tenHangMuc,
                "moTaCongViec": moTaCongViec,
                "tienCong": tienCong
            })

        # === Kiem tra toan bo linh kien ===
        linhKienHopLe = []
        maLinhKienDaChon = set()
        tongTienLinhKien = 0

        for item in danhSachLinhKien:

            if not isinstance(item, dict):
                raise ValueError(
                    "Linh kiện không hợp lệ."
                )

            maLK = kiemTraSoNguyen(
                item.get("maLK"),
                "Mã linh kiện",
                1,
                2147483647
            )

            soLuong = kiemTraSoNguyen(
                item.get("soLuongLinhKien"),
                "Số lượng linh kiện",
                1,
                2147483647
            )

            if maLK in maLinhKienDaChon:
                raise ValueError(
                    "Linh kiện không được chọn trùng."
                )

            linhKien = dao.getLinhKienById(maLK)

            if not linhKien:
                raise ValueError(
                    "Linh kiện không tồn tại "
                    "hoặc đã ngừng sử dụng."
                )

            donGia = linhKien.donGia

            if donGia is None or donGia < 0:
                raise ValueError(
                    "Đơn giá linh kiện không hợp lệ."
                )

            maLinhKienDaChon.add(maLK)

            tongTienLinhKien += soLuong * donGia

            linhKienHopLe.append({
                "maLK": maLK,
                "soLuongLinhKien": soLuong,
                "donGiaLinhKien": donGia
            })

        # === Kiem tra tong chi phi ===
        if tongTienCong + tongTienLinhKien > 999999999999999:
            raise ValueError(
                "Tổng chi phí vượt giới hạn lưu trữ."
            )

        # === Tao phieu sua chua ===
        ngaySuaChua = datetime.now(
            timezone(timedelta(hours=7))
        ).replace(tzinfo=None)

        phieuSC = PhieuSuaChua(
            maPhieuTN=maPhieuTN,
            maNV=maKyThuat,
            ngaySuaChua=ngaySuaChua,
            ketQuaKiemTra=ketQuaKiemTra,
            tienCongSC=tongTienCong,
            trangThaiPhieu="CHUA_HOAN_THANH"
        )

        dao.addPhieu(phieuSC)

        # === Luu tat ca hang muc sua chua ===
        for item in hangMucHopLe:

            chiTiet = ChiTietSuaChua(
                maPhieuSC=phieuSC.maPhieuSC,
                tenHangMuc=item["tenHangMuc"],
                moTaCongViec=item["moTaCongViec"],
                tienCong=item["tienCong"]
            )

            dao.addChiTietSuaChua(chiTiet)

        # === Luu tat ca linh kien ===
        for item in linhKienHopLe:

            chiTiet = ChiTietLinhKien(
                maPhieuSC=phieuSC.maPhieuSC,
                maLK=item["maLK"],
                soLuongLinhKien=item["soLuongLinhKien"],
                donGiaLinhKien=item["donGiaLinhKien"]
            )

            dao.addChiTietLinhKien(chiTiet)

        # === Cap nhat trang thai phieu tiep nhan ===
        phieuTN.trangThaiPhieu = "DANG_SUA"

        maPhieuSC = phieuSC.maPhieuSC

        # === Chi commit khi da luu day du du lieu ===
        db.session.commit()

        return True, maPhieuSC

    except json.JSONDecodeError:
        db.session.rollback()
        return False, "Dữ liệu chi tiết sửa chữa không hợp lệ."

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể lưu phiếu sửa chữa."



# === Hoan thanh sua chua ===
def hoanThanh(maPhieuSC, maNV, laQuanLy=False):
    try:
        phieu = dao.getById(
            maPhieuSC,
            forUpdate=True
        )

        if not phieu:
            raise ValueError(
                "Không tìm thấy phiếu sửa chữa."
            )

        # Kiem tra nguoi phu trach phieu
        if phieu.maNV != maNV:
            raise ValueError(
                "Bạn không có quyền cập nhật phiếu này."
            )

        # Kiem tra trang thai phieu
        if phieu.trangThaiPhieu != "CHUA_HOAN_THANH":
            raise ValueError(
                "Phiếu sửa chữa đã hoàn thành."
            )

        # Kiem tra ket qua kiem tra xe
        if not (phieu.ketQuaKiemTra or "").strip():
            raise ValueError(
                "Phiếu chưa có kết quả kiểm tra xe."
            )

        # Phai co it nhat mot hang muc sua chua
        if not phieu.chiTietSuaChuaList:
            raise ValueError(
                "Phiếu chưa có hạng mục sửa chữa."
            )

        # Kiem tra tong tien cong
        tongTienCong = sum(
            ct.tienCong
            for ct in phieu.chiTietSuaChuaList
        )

        if tongTienCong != phieu.tienCongSC:
            raise ValueError(
                "Tổng tiền công không khớp với chi tiết sửa chữa."
            )

        # Kiem tra trang thai phieu tiep nhan
        phieuTN = dao.getPhieuTiepNhanById(
            phieu.maPhieuTN,
            forUpdate=True
        )

        if not phieuTN or phieuTN.trangThaiPhieu != "DANG_SUA":
            raise ValueError(
                "Trạng thái phương tiện không hợp lệ."
            )

        # Cap nhat dong thoi hai trang thai
        phieu.trangThaiPhieu = "DA_HOAN_THANH"
        phieuTN.trangThaiPhieu = "DA_SUA"

        db.session.commit()

        return True, "Đã hoàn thành sửa chữa."

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể cập nhật trạng thái."



# ===Tính chi phí sữa chửa===
def tinhChiPhi(phieu):
    tienCong = phieu.tienCongSC
    tienLinhKien = sum(
        (
                ct.soLuongLinhKien
                * ct.donGiaLinhKien
        )
        for ct in phieu.chiTietLinhKienList
    )

    return {
        "tienCong": tienCong,
        "tienLinhKien": tienLinhKien,
        "tongTien": tienCong + tienLinhKien
    }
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

# ===Danh sách theo vai trò===
def getDanhSach(maNV, laQuanLy=False):
    danhsach = dao.getAllPhieuTiepNhan()

    if laQuanLy:
        return danhsach

    return [p for p in danhsach
            if p.trangThaiPhieu == "CHO_SUA"
            or(p.phieuSuaChua and p.phieuSuaChua.maNV == maNV)]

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

# ===Lập phiếu sửa chữa===
def lapPhieu(data,maNV, laQuanLy=False):
    try:
        maPhieuTN = kiemTraSoNguyen(
            data.get("maPhieuTN"), "Mã phiếu tiếp nhận", 1, 2147483647
        )
        ketQuaKiemTra = data.get("ketQuaKiemTra", "").strip()

        if not ketQuaKiemTra:
            raise ValueError("Vui lòng nhập kết quả kiểm tra xe")

        # ===Xác định kỹ thuật viên===
        if laQuanLy:
            maKyThuat = kiemTraSoNguyen(
                data.get("maNV"), "Mã kỹ thuật viên",1,2147483647
            )
        else:
            maKyThuat = maNV

        kyThuat = dao.getKyThuatById(maKyThuat)

        if not kyThuat:
            raise ValueError("Kỹ thuật viên không hợp lệ! "
                                "hoặc tài khoản đã bị khóa.")

        # ===Kiểm tra phiếu tiếp nhận===
        phieuTN = dao.getPhieuTiepNhanById(maPhieuTN, forUpdate=True)
        if not phieuTN:
            raise ValueError("Không thể tìm thấy phiếu tiếp nhận!")
        if phieuTN.trangThaiPhieu != "CHO_SUA":
            raise ValueError("Xe không còn ở trạng thái chờ sửa.")
        if dao.getByPhieuTiepNhan(maPhieuTN):
            raise ValueError("Xe đã được lập phiếu sửa chữa.")

        # ===Đọc danh sách hạng mục và linh kiện===
        danhSachHangMuc = json.loads(
            data.get("chiTietSuaChuaJson", "[]")
        )

        danhSachLinhKien = json.loads(
            data.get("chiTietLinhKienJson", "[]")
        )

        if not isinstance(danhSachHangMuc, list):
            raise ValueError("Danh sách hạng mục không hợp lệ.")

        if not isinstance(danhSachLinhKien, list):
            raise ValueError("Danh sách linh kiện không hợp lệ.")

        if not danhSachHangMuc:
            raise ValueError("Vui lòng nhập ít nhất một hạng mục sửa chữa.")

        # ===Kiểm tra hạng mục và tính tiền công===
        tongTienCong = 0
        hangMucHopLe = []
        for item in danhSachHangMuc:
            if not isinstance(item, dict):
                raise ValueError("Hạng mục không hợp lệ.")
            tenHangMuc = str(item.get("tenHangMuc","")).strip()
            moTaCongViec = str(item.get("moTaCongViec","")).strip()
            if not tenHangMuc or len(tenHangMuc) > 150:
                raise ValueError("Tên hạng mục không hợp lệ.")
            tienCong = kiemTraSoNguyen(item.get("tienCong"),"Tiền công")
            tongTienCong += tienCong

            hangMucHopLe.append({
                "tenHangMuc": tenHangMuc,
                "moTaCongViec": moTaCongViec,
                "tienCong": tienCong
            })

            if tongTienCong > 20000000:
                raise ValueError("Tổng tiền công vượt giới hạn.")

            # ===Kiểm tra linh kiện===
            linhKienHopLe = []
            maLinhKienDaChon = set()
            tongTienLinhKien = 0

            for item in danhSachLinhKien:
                if not isinstance(item, dict):
                    raise ValueError("Linh kiện không hợp lệ.")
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

                maLinhKienDaChon.add(maLK)
                tongTienLinhKien += (
                        soLuong * int(linhKien.donGia)
                )

                linhKienHopLe.append({
                    "maLK": maLK,
                    "soLuongLinhKien": soLuong,
                    "donGiaLinhKien": linhKien.donGia
                })

            if tongTienCong + tongTienLinhKien > 999999999999999:
                raise ValueError("Tổng chi phí vượt giới hạn.")

            # ===Tạo phiếu sữa chữa===
            ngaySuaChua = datetime.now(timezone(timedelta(hours=7))).replace(tzinfo=None)

            phieuSC = PhieuSuaChua(
                maPhieuTN=maPhieuTN,
                maNV=maKyThuat,
                ngaySuaChua=ngaySuaChua,
                ketQuaKiemTra=ketQuaKiemTra,
                tienCongSC=tongTienCong,
                trangThaiPhieu="CHUA_HOAN_THANH"
            )

            dao.addPhieu(phieuSC)

            # ===Lưu chi tiết sữa chửa===
            for item in hangMucHopLe:
                chiTiet = ChiTietSuaChua(
                    maPhieuSC=phieuSC.maPhieuSC,
                    tenHangMuc=item["tenHangMuc"],
                    moTaCongViec=item["moTaCongViec"],
                    tienCong=item["tienCong"]
                )

                dao.addChiTietSuaChua(chiTiet)

            # ===Lưu chi tiết linh kiện===
            for item in linhKienHopLe:
                chiTiet = ChiTietLinhKien(
                    maPhieuSC=phieuSC.maPhieuSC,
                    maLK=item["maLK"],
                    soLuongLinhKien=item["soLuongLinhKien"],
                    donGiaLinhKien=item["donGiaLinhKien"]
                )

                dao.addChiTietLinhKien(chiTiet)

            # Cập nhật trạng thái phiếu tiếp nhận
            phieuTN.trangThaiPhieu = "DANG_SUA"
            maPhieuSC = phieuSC.maPhieuSC
            db.session.commit()
            return True, maPhieuSC

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể lưu phiếu sửa chữa."


# ===Hoàn thành sửa chữa===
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
        if not laQuanLy and phieu.maNV != maNV:
            raise ValueError(
                "Bạn không có quyền cập nhật phiếu này."
            )
        if phieu.trangThaiPhieu != "CHUA_HOAN_THANH":
            raise ValueError(
                "Phiếu sửa chữa đã hoàn thành."
            )
        phieuTN = dao.getPhieuTiepNhanById(
            phieu.maPhieuTN,
            forUpdate=True
        )
        if not phieuTN or phieuTN.trangThaiPhieu != "DANG_SUA":
            raise ValueError(
                "Trạng thái phương tiện không hợp lệ."
            )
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
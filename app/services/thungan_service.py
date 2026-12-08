
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy.exc import SQLAlchemyError

from flask import current_app
from app.dao import thungan_dao as dao
from app.models.billing import HoaDon, ThanhToan


# === DASHBOARD ===
def getDashboard():
    phieuCho = dao.getPhieuChoLapHoaDon()
    chuaThanhToan = dao.countChuaThanhToan()

    return {
        "soXeCho": len(phieuCho) + chuaThanhToan,
        "hoaDonHomNay": dao.countHoaDonToday(),
        "daThanhToan": dao.countThanhToanToday(),
        "chuaThanhToan": chuaThanhToan,
        "doanhThuHomNay": dao.getDoanhThuToday()
    }


# === Danh sách phiếu chờ ===
def getPhieuCho():
    return dao.getPhieuChoLapHoaDon()


# === Danh sách hóa đơn ===
def getDanhSachHoaDon(keyword="", trangThai=""):
    danhSach = dao.getAllHoaDon(trangThai)

    keyword = keyword.strip().lower()

    if keyword:
        danhSach = [
            hd for hd in danhSach
            if keyword in str(hd.maHD)
            or keyword in f"hd{hd.maHD:05d}"
            or keyword in str(hd.maPhieuSC)
        ]

    return danhSach


# === Chi tiết hóa đơn ===
def getChiTietHoaDon(maHD):
    return dao.getHoaDon(maHD)


# === Tính tiền hóa đơn ===
def tinhTien(phieu):
    config = dao.getConfig()

    if config is None:
        raise ValueError("Chưa có cấu hình VAT!")

    tienCong = Decimal(
        phieu.tienCongSC or 0
    )

    tienLinhKien = sum(
        (
            Decimal(ct.soLuongLinhKien)
            * Decimal(ct.donGiaLinhKien)

            for ct in phieu.chiTietLinhKienList
        ),
        Decimal("0")
    )

    thueVAT = Decimal(config.thueVAT)

    if not Decimal("0") <= thueVAT <= Decimal("100"):
        raise ValueError("Thuế VAT không hợp lệ!")

    if tienCong < 0 or tienLinhKien < 0:
        raise ValueError("Chi phí sửa chữa không hợp lệ!")

    tamTinh = tienCong + tienLinhKien

    tienVAT = (
        tamTinh * thueVAT / Decimal("100")
    ).quantize(
        Decimal("1"),
        rounding=ROUND_HALF_UP
    )

    tongTien = tamTinh + tienVAT

    return {
        "tienCong": tienCong,
        "tienLinhKien": tienLinhKien,
        "tamTinh": tamTinh,
        "thueVAT": thueVAT,
        "tienVAT": tienVAT,
        "tongTien": tongTien
    }


# === Xem trước hóa đơn ===
def getThongTinLapHoaDon(maPhieuSC):
    phieu = dao.getPhieuSuaChua(maPhieuSC)

    if phieu is None:
        raise ValueError(
            "Không tìm thấy phiếu sửa chữa!"
        )

    if phieu.trangThaiPhieu != "DA_HOAN_THANH":
        raise ValueError(
            "Phiếu sửa chữa chưa hoàn thành!"
        )

    if dao.getHoaDonByPhieu(maPhieuSC):
        raise ValueError(
            "Phiếu sửa chữa đã có hóa đơn!"
        )

    return phieu, tinhTien(phieu)


# === Lập hóa đơn ===
def lapHoaDon(maPhieuSC, maNV):
    try:
        phieu = dao.getPhieuSuaChua(
            maPhieuSC,
            lock=True
        )

        if phieu is None:
            raise ValueError(
                "Không tìm thấy phiếu sửa chữa!"
            )

        if phieu.trangThaiPhieu != "DA_HOAN_THANH":
            raise ValueError(
                "Xe chưa hoàn thành sửa chữa!"
            )

        if dao.getHoaDonByPhieu(maPhieuSC):
            raise ValueError(
                "Phiếu sửa chữa đã có hóa đơn!"
            )

        data = tinhTien(phieu)

        hoaDon = HoaDon(
            maPhieuSC=maPhieuSC,
            maNV=maNV,

            tienCong=data["tienCong"],
            tienLinhKien=data["tienLinhKien"],
            thueVAT=data["thueVAT"],
            tienVAT=data["tienVAT"],
            tongTien=data["tongTien"],

            trangThaiThanhToan="CHUA_THANH_TOAN"
        )

        dao.add(hoaDon)
        dao.commit()

        return (
            True,
            "Lập hóa đơn thành công!",
            hoaDon.maHD
        )

    except ValueError as e:
        dao.rollback()

        return False, str(e), None

    except SQLAlchemyError:
        dao.rollback()

        current_app.logger.exception(
            "Lỗi khi lập hóa đơn"
        )

        return (
            False,
            "Không thể lưu hóa đơn!",
            None
        )


# === Xác nhận thanh toán ===
def thanhToan(maHD, maNV, phuongThuc):
    try:
        if phuongThuc not in (
            "TIEN_MAT",
            "CHUYEN_KHOAN"
        ):
            raise ValueError(
                "Phương thức thanh toán không hợp lệ!"
            )

        hoaDon = dao.getHoaDon(
            maHD,
            lock=True
        )

        if hoaDon is None:
            raise ValueError(
                "Không tìm thấy hóa đơn!"
            )

        if (
            hoaDon.trangThaiThanhToan == "DA_THANH_TOAN"
            or hoaDon.thanhToan is not None
        ):
            raise ValueError(
                "Hóa đơn đã được thanh toán!"
            )

        giaoDich = ThanhToan(
            maHD=maHD,
            maNV=maNV,
            soTien=hoaDon.tongTien,
            phuongThuc=phuongThuc
        )

        dao.add(giaoDich)

        hoaDon.trangThaiThanhToan = "DA_THANH_TOAN"

        dao.commit()

        return True, "Thanh toán thành công!"

    except ValueError as e:
        dao.rollback()

        return False, str(e)

    except SQLAlchemyError:
        dao.rollback()

        current_app.logger.exception(
            "Lỗi khi thanh toán hóa đơn"
        )

        return False, "Thanh toán thất bại!"


# === Thống kê doanh thu ===
def getThongKe(tuNgay, denNgay):
    if tuNgay > denNgay:
        raise ValueError(
            "Khoảng ngày không hợp lệ!"
        )

    danhSach = dao.getThanhToanTheoNgay(
        tuNgay,
        denNgay
    )

    tienMat = sum(
        (
            gd.soTien for gd in danhSach
            if gd.phuongThuc == "TIEN_MAT"
        ),
        Decimal("0")
    )

    chuyenKhoan = sum(
        (
            gd.soTien for gd in danhSach
            if gd.phuongThuc == "CHUYEN_KHOAN"
        ),
        Decimal("0")
    )

    return {
        "danhSach": danhSach,
        "soHoaDon": len(danhSach),
        "tienMat": tienMat,
        "chuyenKhoan": chuyenKhoan,
        "tongDoanhThu": tienMat + chuyenKhoan
    }

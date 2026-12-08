
from datetime import date
from sqlalchemy import func

from app.extensions import db
from app.models import PhieuSuaChua
from app.models.billing import HoaDon, ThanhToan
from app.models.config import CauHinh


# === Phiếu sửa chữa chưa lập hóa đơn ===
def getPhieuChoLapHoaDon():
    return (
        PhieuSuaChua.query
        .filter(
            PhieuSuaChua.trangThaiPhieu == "DA_HOAN_THANH",
            ~PhieuSuaChua.hoaDon.has()
        )
        .order_by(PhieuSuaChua.maPhieuSC.desc())
        .all()
    )


# === Lấy phiếu sửa chữa ===
def getPhieuSuaChua(maPhieuSC, lock=False):
    query = PhieuSuaChua.query.filter_by(
        maPhieuSC=maPhieuSC
    )

    if lock:
        query = query.with_for_update()

    return query.first()


# === Danh sách hóa đơn ===
def getAllHoaDon(trangThai=""):
    query = HoaDon.query

    if trangThai in (
        "CHUA_THANH_TOAN",
        "DA_THANH_TOAN"
    ):
        query = query.filter_by(
            trangThaiThanhToan=trangThai
        )

    return (
        query.order_by(
            HoaDon.ngayLap.desc(),
            HoaDon.maHD.desc()
        ).all()
    )


# === Chi tiết hóa đơn ===
def getHoaDon(maHD, lock=False):
    query = HoaDon.query.filter_by(maHD=maHD)

    if lock:
        query = query.with_for_update()

    return query.first()


# === Hóa đơn theo phiếu sửa chữa ===
def getHoaDonByPhieu(maPhieuSC):
    return HoaDon.query.filter_by(
        maPhieuSC=maPhieuSC
    ).first()


# === Lấy cấu hình VAT ===
def getConfig():
    return db.session.get(CauHinh, 1)


# === Thêm dữ liệu ===
def add(obj):
    db.session.add(obj)


# === Lưu dữ liệu ===
def commit():
    db.session.commit()


# === Hoàn tác giao dịch ===
def rollback():
    db.session.rollback()


# === Đếm số hóa đơn hôm nay ===
def countHoaDonToday():
    return HoaDon.query.filter(
        func.date(HoaDon.ngayLap) == date.today()
    ).count()


# === Đếm số hóa đơn chưa thanh toán ===
def countChuaThanhToan():
    return HoaDon.query.filter_by(
        trangThaiThanhToan="CHUA_THANH_TOAN"
    ).count()


# === Đếm số hóa đơn thanh toán hôm nay ===
def countThanhToanToday():
    return ThanhToan.query.filter(
        func.date(ThanhToan.ngayThanhToan) == date.today()
    ).count()


# === Doanh thu hôm nay ===
def getDoanhThuToday():
    return (
        db.session.query(
            func.coalesce(
                func.sum(ThanhToan.soTien), 0
            )
        )
        .filter(
            func.date(ThanhToan.ngayThanhToan) == date.today()
        )
        .scalar()
    )


# === Thống kê theo khoảng ngày ===
def getThanhToanTheoNgay(tuNgay, denNgay):
    return (
        ThanhToan.query
        .filter(
            func.date(ThanhToan.ngayThanhToan) >= tuNgay,
            func.date(ThanhToan.ngayThanhToan) <= denNgay
        )
        .order_by(
            ThanhToan.ngayThanhToan.desc()
        )
        .all()
    )

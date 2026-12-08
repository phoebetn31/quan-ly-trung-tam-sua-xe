from sqlalchemy import func

from app.extensions import db
from app.models.reception import Xe, PhieuTiepNhan, ChiTietLoiTiepNhan
from app.models.catalog import LoiHong
from app.models.billing import ThanhToan

#thong ke so luong tiep nhan theo loai xe
def thongKeLoaiXe(batDau, ketThuc):
    return (
        db.session.query(
            Xe.loaiXe,
            func.count(PhieuTiepNhan.maPhieuTN)
        )
        .select_from(PhieuTiepNhan)
        .join(Xe, Xe.maXe == PhieuTiepNhan.maXe)
        .filter(
                PhieuTiepNhan.ngayTiepNhan >= batDau,
                PhieuTiepNhan.ngayTiepNhan < ketThuc
        )
        .group_by(Xe.loaiXe)
        .all()
    )

#thong ke so luong theo nhom loi
def thongKeNhomLoi(batDau, ketThuc):
    return (
        db.session.query(
            LoiHong.nhomLoi,
            func.count(ChiTietLoiTiepNhan.maLoi)
        )
        .select_from(ChiTietLoiTiepNhan)
        .join(
            PhieuTiepNhan,
            ChiTietLoiTiepNhan.maPhieuTN == PhieuTiepNhan.maPhieuTN
        )
        .join(
            LoiHong,
            ChiTietLoiTiepNhan.maLoi == LoiHong.maLoi
        )
        .filter(
            PhieuTiepNhan.ngayTiepNhan >= batDau,
            PhieuTiepNhan.ngayTiepNhan < ketThuc
        )
        .group_by(LoiHong.nhomLoi)
        .order_by(
            func.count(ChiTietLoiTiepNhan.maLoi).desc()
        )
        .all()
    )

#Thong ke doanh thu
def thongKeDoanhThu(batDau, ketThuc, kieuThongKe):
    if kieuThongKe == "ngay":
        kyThongKe = func.date_format(
            ThanhToan.ngayThanhToan, "%Y-%m-%d"
        )
    elif kieuThongKe == "thang":
        kyThongKe = func.date_format(
            ThanhToan.ngayThanhToan, "%Y-%m"
        )
    else:
        raise ValueError("Kiểu thống kê không hợp lệ.")

    return (
        db.session.query(
            kyThongKe,
            func.sum(ThanhToan.soTien)
        )
        .filter(
            ThanhToan.ngayThanhToan >= batDau,
            ThanhToan.ngayThanhToan < ketThuc
        )
        .group_by(kyThongKe)
        .order_by(kyThongKe)
        .all()
    )
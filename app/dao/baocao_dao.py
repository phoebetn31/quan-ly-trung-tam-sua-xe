from itertools import count

from sqlalchemy import func

from app.extensions import db
from app.models.reception import Xe, PhieuTiepNhan, ChiTietLoiTiepNhan
from app.models.catalog import LoiHong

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
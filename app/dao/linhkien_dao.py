from sqlalchemy import or_, cast, String

from app.extensions import db
from app.models.catalog import LinhKien
from app.models.repair import ChiTietLinhKien

# Lay danh sach va tim kiem linh kien
def getDanhSach(tuKhoa="", trangThai="", page=1, perPage=10):
    query = LinhKien.query

    tuKhoa = tuKhoa.strip()

    if tuKhoa:
        query = query.filter(
            or_(
                cast(LinhKien.maLK, String).contains(
                    tuKhoa, autoescape=True
                ),
                LinhKien.tenLK.contains(
                    tuKhoa, autoescape=True
                )
            )
        )

    if trangThai:
        query = query.filter(
            LinhKien.trangThai == trangThai
        )

    return query.order_by(
        LinhKien.maLK.desc()
    ).paginate(
        page=page,
        per_page=perPage,
        error_out=False
    )

# Tim linh kien theo ma
def getById(maLK, forUpdate=False):
    query = LinhKien.query.filter_by(
        maLK=maLK
    )

    if forUpdate:
        query = query.with_for_update()

    return query.first()

# Them linh kien
def add(linhKien):
    db.session.add(linhKien)
    db.session.flush()

    return linhKien

# Kiem tra linh kien da duoc su dung
def daPhatSinhSuaChua(maLK):
    return (
        ChiTietLinhKien.query
        .filter_by(maLK=maLK)
        .first()
        is not None
    )

# Xoa linh kien
def delete(linhKien):
    db.session.delete(linhKien)
    db.session.flush()

# Cap nhat don gia linh kien
def updateDonGia(linhKien, donGia):
    linhKien.donGia = donGia
    db.session.flush()

    return linhKien
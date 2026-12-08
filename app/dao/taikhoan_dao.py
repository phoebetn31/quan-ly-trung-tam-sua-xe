from sqlalchemy import or_

from app.extensions import db
from app.models.auth import TaiKhoan, NhanVien, VaiTro


# Tim tai khoan theo ten dang nhap
def getByUsername(username, forUpdate=False):
    query = TaiKhoan.query.filter_by(
        tenDangNhap=username
    )

    if forUpdate:
        query = query.with_for_update()

    return query.first()


# Tim tai khoan theo ma
def getById(maTK):
    return db.session.get(TaiKhoan, maTK)


# Tim tai khoan de cap nhat
def getForUpdate(maTK):
    return (
        TaiKhoan.query
        .filter_by(maTK=maTK)
        .with_for_update()
        .first()
    )


# Lay tat ca tai khoan
def getAll():
    return TaiKhoan.query.all()


# Lay danh sach tai khoan co phan trang
def getDanhSach(
    keyword="", maVaiTro=None,
    trangThai="", page=1, perPage=10
):
    query = TaiKhoan.query.join(TaiKhoan.nhanVien)

    if keyword:
        query = query.filter(
            or_(
                TaiKhoan.tenDangNhap.contains(
                    keyword, autoescape=True
                ),
                NhanVien.hoTen.contains(
                    keyword, autoescape=True
                )
            )
        )

    if maVaiTro is not None:
        query = query.filter(
            TaiKhoan.maVaiTro == maVaiTro
        )

    if trangThai:
        query = query.filter(
            TaiKhoan.trangThai == trangThai
        )

    return query.order_by(
        TaiKhoan.maTK.desc()
    ).paginate(
        page=page,
        per_page=perPage,
        error_out=False
    )


# Lay danh sach vai tro
def getVaiTro():
    return VaiTro.query.order_by(
        VaiTro.maVaiTro
    ).all()


# Tim vai tro theo ma
def getVaiTroById(maVaiTro):
    return db.session.get(VaiTro, maVaiTro)


# Them nhan vien hoac tai khoan
def add(obj):
    db.session.add(obj)
    db.session.flush()

    return obj
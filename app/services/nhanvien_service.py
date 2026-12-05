from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.auth import NhanVien
from app.dao import nhanvien_dao as dao

# Lấy danh sách nhân viên
def get_nhanviens():
    return dao.get_nhanviens()

# Tìm nhân viên theo mã
def get_nhanviens_getID(maNV):
    return dao.get_nhanviens_getID(maNV)

# Kiểm tra dữ liệu nhân viên
def kiemTraDuLieu(data):
    hoTen = data.get('hoTen','').strip()
    email = data.get('email','').strip()
    soDienThoai = data.get('soDienThoai','').strip()

    if not hoTen:
        raise ValueError("Họ tên không được để trống!")

    if not soDienThoai.isascii() or not soDienThoai.isdigit():
        raise ValueError("Số điện thoại không hợp lệ!")

    if not 10 <= len(soDienThoai) <= 11:
        raise ValueError("Số điện thoại phải có từ 10 đến 11 chữ số!")

    if email and (len(email) > 254 or "@" not in email):
        raise ValueError("Email không hợp lệ!")

    return {
        'hoTen': hoTen,
        'email': email or None,
        'soDienThoai': soDienThoai,
    }

# Thêm nhân viên
def add_nhanviens(data):
    try:
        data = kiemTraDuLieu(data)
        nhanvien = NhanVien(**data)
        dao.add_nhanviens(nhanvien)
        db.session.add_nhanviens(nhanvien)
        db.session.commit()
        return True, "Thêm nhân viên thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)
    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể thêm nhân viên!"


# Cập nhật nhân viên
def update_nhanviens(maNV, data):
    try:
        data = kiemTraDuLieu(data)

        if not dao.update_nhanviens(maNV, data):
            return False, "Không tìm thấy nhân viên!"
        db.session.commit()

        return True, "Cập nhật nhân viên thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)
    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể cập nhật nhân viên!"


# Xóa nhân viên
def delete_nhanviens(maNV):
    try:
        if not dao.delete_nhanviens(maNV):
            db.session.rollback()
            return False, "Không thể xóa nhân viên!"
        db.session.commit()
        return True, "Xóa nhân viên thành công!"

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể xóa nhân viên!"

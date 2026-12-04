from app.extensions import db
from app.models.auth import NhanVien


# Lấy danh sách nhân viên
def get_nhanviens():
    return NhanVien.query.order_by(NhanVien.maNV.asc()).all()

# Tìm nhân viên theo mã
def get_nhanviens_getID(maNV):
    return db.session.get(NhanVien, maNV)

# Thêm nhân viên
def add_nhanviens(nhanvien):
    db.session.add(nhanvien)
    db.session.flush()
    return nhanvien

# Cập nhật nhân viên
def update_nhanviens(maNV, data):
    nhanvien = get_nhanviens_getID(maNV)

    if nhanvien is None:
        return False

    nhanvien.hoTen = data['hoTen']
    nhanvien.email = data['email'] or None
    nhanvien.soDienThoai = data['soDienThoai']

    db.session.flush()
    return True

# Xóa nhân viên
def delete_nhanviens(maNV):
    nhanvien = get_nhanviens_getID(maNV)

    if nhanvien is None:
        return False

    # Khoa tai khoan neu da co tai khoan
    if nhanvien.taiKhoan is not None:
        nhanvien.taiKhoan.trangThai = "BI_KHOA"
    else:
        # Chi xoa truc tiep khi khong co du lieu lien quan
        if (
            nhanvien.phieuTiepNhanList
            or nhanvien.phieuSuaChuaList
            or nhanvien.hoaDonList
            or nhanvien.thanhToanList
        ):
            return False

        db.session.delete(nhanvien)

    db.session.flush()

    return True


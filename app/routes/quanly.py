from flask import Blueprint, render_template, request, redirect, url_for, abort, flash
from flask_login import current_user, login_required
from functools import wraps
from app.models.auth import NhanVien, TaiKhoan

from app.services import nhanvien_service as nv


bp = Blueprint("quanly", __name__)


# === Kiểm tra quyền Admin và Quản lý ===

# kiem tra quyen quan ly
def manager_required(func):
    @wraps(func)
    @login_required
    def wrapper(*args, **kwargs):

        if current_user.vaiTro.tenVaiTro != "Quản lý":
            abort(403)

        return func(*args, **kwargs)

    return wrapper

# tam khoa cac chuc nang dang su dung JSON
@bp.before_request
@login_required
def kiemTraPhanHe():
    if current_user.vaiTro.tenVaiTro != "Quản lý":
        abort(403)

    if request.endpoint != "quanly.index":
        abort(503, description="Chức năng đang được chuyển đổi sang MySQL.")

# === Dashboard Quản lý ===
@bp.route('/')
@manager_required
def index():
    tongNhanVien = NhanVien.query.count()

    nhanVienDangLam = TaiKhoan.query.filter_by(
        trangThai="HOAT_DONG"
    ).count()

    return render_template(
        'quanly/index.html',
        tongNhanVien=tongNhanVien,
        nhanVienDangLam=nhanVienDangLam
    )

# === Danh sách nhân viên ===
@bp.route('/nhanvien')
@manager_required
def danhsach_nhanvien():
    tuKhoa = request.args.get('keyword', '').strip().lower()

    nhanviens = nv.get_nhanviens()

    if tuKhoa:
        ketQua = [
            nhanvien for nhanvien in nhanviens
            if tuKhoa in str(nhanvien.get('maNV', '')).lower()
            or tuKhoa in str(nhanvien.get('hoTen', '')).lower()
            or tuKhoa in str(nhanvien.get('sdt', '')).lower()
        ]
    else:
        ketQua = nhanviens

    return render_template(
        'quanly/nhanvien/danhsach.html',
        nhanviens=ketQua,
        keyword=tuKhoa
    )


# === Thêm nhân viên ===
@bp.route('/nhanvien/them', methods=['GET', 'POST'])
@manager_required
def them_nhanvien():
    if request.method == 'POST':
        nhanvien = {
            'maNV': request.form.get('maNV', '').strip(),
            'hoTen': request.form.get('hoTen', '').strip(),
            'ngaySinh': request.form.get('ngaySinh', ''),
            'gioiTinh': request.form.get('gioiTinh', ''),
            'sdt': request.form.get('sdt', '').strip(),
            'diaChi': request.form.get('diaChi', '').strip(),
            'chucVu': request.form.get('chucVu', ''),
            'ngayVaoLam': request.form.get('ngayVaoLam', ''),
            'trangThai': request.form.get('trangThai', 'Đang làm')
        }

        if not nhanvien['maNV'] or not nhanvien['hoTen']:
            return render_template(
                'quanly/nhanvien/them.html',
                err_msg='Mã nhân viên và họ tên không được để trống!'
            )

        if nv.add_nhanviens(nhanvien):
            flash('Thêm nhân viên thành công!', 'success')
            return redirect(url_for('quanly.danhsach_nhanvien'))

        return render_template(
            'quanly/nhanvien/them.html',
            err_msg='Mã nhân viên đã tồn tại!'
        )

    return render_template('quanly/nhanvien/them.html')


# === Cập nhật nhân viên ===
@bp.route('/nhanvien/capnhat/<maNV>', methods=['GET', 'POST'])
@manager_required
def capnhat_nhanvien(maNV):
    nhanvien = nv.get_nhanviens_getID(maNV)

    if nhanvien is None:
        abort(404)

    if request.method == 'POST':
        data = {
            'hoTen': request.form.get('hoTen', '').strip(),
            'ngaySinh': request.form.get('ngaySinh', ''),
            'gioiTinh': request.form.get('gioiTinh', ''),
            'sdt': request.form.get('sdt', '').strip(),
            'diaChi': request.form.get('diaChi', '').strip(),
            'chucVu': request.form.get('chucVu', ''),
            'ngayVaoLam': request.form.get('ngayVaoLam', ''),
            'trangThai': request.form.get('trangThai', '')
        }

        if not data['hoTen']:
            return render_template(
                'quanly/nhanvien/capnhat.html',
                nhanvien=nhanvien,
                err_msg='Họ tên không được để trống!'
            )

        nv.update_nhanviens(maNV, data)

        flash('Cập nhật nhân viên thành công!', 'success')
        return redirect(url_for('quanly.danhsach_nhanvien'))

    return render_template(
        'quanly/nhanvien/capnhat.html',
        nhanvien=nhanvien
    )


# === Xóa nhân viên ===
@bp.route('/nhanvien/xoa/<maNV>', methods=['POST'])
@manager_required
def xoa_nhanvien(maNV):
    nhanvien = nv.get_nhanviens_getID(maNV)

    if nhanvien is None:
        abort(404)

    nv.delete_nhanviens(maNV)

    flash('Xóa nhân viên thành công!', 'success')
    return redirect(url_for('quanly.danhsach_nhanvien'))

from flask import Blueprint, render_template, request, redirect, url_for, abort, flash
from flask_login import current_user, login_required

from app.models import TaiKhoan
from app.models.auth import NhanVien, TaiKhoan
from app.services import nhanvien_service as nv


bp = Blueprint("quanly", __name__)

# ========KIỂM TRA VAI TRÒ========

# ====Kiem tra quyen Admin va Quan ly====
@bp.before_request
@login_required
def kiemTraPhanHe():
    vaiTro = current_user.vaiTro.tenVaiTro

    if vaiTro.strip().upper() not in (
        "QUẢN TRỊ VIÊN",
        "QUẢN LÝ"
    ):
        abort(403)

# ====Kiểm tra quyền truy cập phân hệ quản lý====
@bp.before_request
@login_required
def kiemTraPhanHe():
    vaiTro = current_user.vaiTro.tenVaiTro

    if vaiTro.strip().upper() != "QUẢN LÝ":
        abort(403)

# === Dashboard Quản lý ===
@bp.route('/')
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
def danhsach_nhanvien():
    tuKhoa = request.args.get('keyword', '').strip().lower()

    nhanviens = nv.get_nhanviens()
    tongNhanVien = len(nhanviens)

    taiKhoanHoatDong = sum(
        1 for n in nhanviens
        if n.taiKhoan
        and n.taiKhoan.trangThai == "HOAT_DONG"
    )

    taiKhoanBiKhoa = sum(
        1 for n in nhanviens
        if n.taiKhoan
        and n.taiKhoan.trangThai == "BI_KHOA"
    )

    if tuKhoa:
        nhanviens = [
            n for n in nhanviens
            if tuKhoa in str(n.maNV)
            or tuKhoa in n.hoTen.lower()
            or tuKhoa in n.soDienThoai
            or tuKhoa in (n.email or "").lower()
        ]

    return render_template(
        'quanly/nhanvien/danhsach.html',
        nhanviens=nhanviens,
        keyword=tuKhoa,
        tongNhanVien=tongNhanVien,
        taiKhoanHoatDong=taiKhoanHoatDong,
        taiKhoanBiKhoa=taiKhoanBiKhoa
    )


# === Thêm nhân viên ===
@bp.route('/nhanvien/them', methods=['GET', 'POST'])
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
def capnhat_nhanvien(maNV):
    nhanvien = nv.get_nhanviens_getID(maNV)

    if nhanvien is None:
        abort(404)

    if request.method == 'POST':
        success, message = nv.update_nhanviens(maNV, request.form)

        if success:
            flash(message, 'success')
            return redirect(
                url_for("quanly.danhsach_nhanvien")
            )

        return render_template("quanly/nhanvien/capnhat.html", nhanvien=nhanvien, err_msg=message)

    return render_template(
        'quanly/nhanvien/capnhat.html',
        nhanvien=nhanvien
    )


# === Xóa nhân viên ===
@bp.route('/nhanvien/xoa/<maNV>', methods=['POST'])
def xoa_nhanvien(maNV):
    nhanvien = nv.get_nhanviens_getID(maNV)

    if nhanvien is None:
        abort(404)

    success, message = nv.update_nhanviens(maNV)
    flash(message, 'success' if success else 'danger')

    return redirect(url_for('quanly.danhsach_nhanvien'))

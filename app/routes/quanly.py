from flask import Blueprint, render_template, request, redirect, url_for, abort, flash

from app.permissions import permission_required
from app.services import nhanvien_service as nv


bp = Blueprint("quanly", __name__)


# === Kiểm tra quyền Admin và Quản lý ===

@bp.before_request
@permission_required(
    "CF01",
    role="Quản lý"
)
def kiemTraPhanHe():

    if request.endpoint != "quanly.index":

        abort(
            503,
            description=(
                "Chức năng đang được "
                "chuyển đổi sang MySQL."
            )
        )

# === Dashboard Quản lý ===
@bp.route('/')
def index():
    return render_template(
        'manager/index.html'
    )

# === Danh sách nhân viên ===
@bp.route('/nhanvien')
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
        'manager/nhanvien/danhsach.html',
        nhanviens=ketQua,
        keyword=tuKhoa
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
                'manager/nhanvien/them.html',
                err_msg='Mã nhân viên và họ tên không được để trống!'
            )

        if nv.add_nhanviens(nhanvien):
            flash('Thêm nhân viên thành công!', 'success')
            return redirect(url_for('quanly.danhsach_nhanvien'))

        return render_template(
            'manager/nhanvien/them.html',
            err_msg='Mã nhân viên đã tồn tại!'
        )

    return render_template('manager/nhanvien/them.html')


# === Cập nhật nhân viên ===
@bp.route('/nhanvien/capnhat/<maNV>', methods=['GET', 'POST'])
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
                'manager/nhanvien/capnhat.html',
                nhanvien=nhanvien,
                err_msg='Họ tên không được để trống!'
            )

        nv.update_nhanviens(maNV, data)

        flash('Cập nhật nhân viên thành công!', 'success')
        return redirect(url_for('quanly.danhsach_nhanvien'))

    return render_template(
        'manager/nhanvien/capnhat.html',
        nhanvien=nhanvien
    )


# === Xóa nhân viên ===
@bp.route('/nhanvien/xoa/<maNV>', methods=['POST'])
def xoa_nhanvien(maNV):
    nhanvien = nv.get_nhanviens_getID(maNV)

    if nhanvien is None:
        abort(404)

    nv.delete_nhanviens(maNV)

    flash('Xóa nhân viên thành công!', 'success')
    return redirect(url_for('quanly.danhsach_nhanvien'))

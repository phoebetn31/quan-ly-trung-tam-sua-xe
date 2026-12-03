from flask import Blueprint, render_template, request, redirect, url_for, abort, flash
from flask_login import current_user
from functools import wraps

from app.services import nhanvien_service as nv
from app.services import tiepnhanxe_service as tnx


bp = Blueprint("quanly", __name__)


# === Kiểm tra quyền Admin và Quản lý ===
def admin_or_Manager(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            abort(401)

        vaiTro = current_user.vaiTro.strip().upper()

        if vaiTro not in ("ADMIN", "QUẢN LÝ"):
            abort(403)

        return func(*args, **kwargs)

    return wrapper

# === Dashboard Quản lý ===
@bp.route('/')
@admin_or_Manager
def index():
    nhanviens = nv.get_nhanviens()

    tongNhanVien = len(nhanviens)
    nhanVienDangLam = sum(
        1 for nvien in nhanviens
        if nvien.get('trangThai', '').strip().lower()
        in ('đang làm', 'hoạt động')
    )

    return render_template(
        'quanly/index.html',
        tongNhanVien=tongNhanVien,
        nhanVienDangLam=nhanVienDangLam
    )

# === Danh sách nhân viên ===
@bp.route('/nhanvien')
@admin_or_Manager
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
@admin_or_Manager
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
@admin_or_Manager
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
@admin_or_Manager
def xoa_nhanvien(maNV):
    nhanvien = nv.get_nhanviens_getID(maNV)

    if nhanvien is None:
        abort(404)

    nv.delete_nhanviens(maNV)

    flash('Xóa nhân viên thành công!', 'success')
    return redirect(url_for('quanly.danhsach_nhanvien'))

# ====================== #
# ==== Tiếp nhận xe ==== #
# ====================== #
# ====Dashboard tiếp nhận xe====
@bp.route('/tiepnhan')
@admin_or_Manager
def tiepnhanxe():
    dashboard = tnx.getDashBoard()

    return render_template(
        'quanly/tiepnhanxe/dashboard.html',
        dashboard=dashboard
    )

# ====Danh sách phiếu tiếp nhận====
@bp.route('/tiepnhan/danhsach')
@admin_or_Manager
def danhsachphieu():
    phieuList = tnx.getAll()

    return render_template(
        'quanly/tiepnhanxe/danhsachphieu.html',
        phieuList=phieuList
    )

# ====Lập phiếu tiếp nhận====
@bp.route('/tiepnhanxe/lapphieu', methods=['GET', 'POST'])
@admin_or_Manager
def lapphieu():
    if request.method == 'POST':
        maNV = current_user.maNV

        success, message = tnx.lapPhieu(
            request.form,
            maNV
        )

        if success:
            flash(
                f'Lập phiếu tiếp nhận thành công! Mã phiếu: {message}',
                'success'
            )
            return redirect(url_for('quanly.danhsachphieu'))

        flash(message, 'danger')

    config = tnx.getConfig()

    return render_template(
        'quanly/tiepnhanxe/lapphieu.html',
        dashboard={
            "soXeHomNay": tnx.getDashBoard()["soXeHomNay"],
            "gioiHan": config.gioiHanXe
        }
    )

# ====Tra cứu khách hàng====
@bp.route('/tiepnhan/tracuukhachhang')
@admin_or_Manager
def tra_cuu_khach_hang():
    sdt = request.args.get('sdt', '').strip()
    phieu = tnx.traCuuKhachHang(sdt)

    if phieu is None:
        return {"found": False}

    return {
        "found": True,
        "hoTenKhachHang": phieu.hoTenKhachHang,
        "sdtKhachHang": phieu.sdtKhachHang,
        "diaChiKhachHang": phieu.diaChiKhachHang or ""
    }

# ====Tra cứu phương tiện====
@bp.route('/tiepnhan/tracuuphuongtien')
@admin_or_Manager
def tra_cuu_phuong_tien():
    bienSo = request.args.get('bienSo', '').strip()
    phieu = tnx.traCuuPhuongTien(bienSo)

    if phieu is None:
        return {"found": False}

    return {
        "found": True,
        "bienSoXe": phieu.bienSoXe,
        "loaiXe": phieu.loaiXe,
        "hangXe": phieu.hangXe or ""
    }


# ====Chi tiết phiếu tiếp nhận====
@bp.route('/tiepnhan/chitietphieu/<int:id>')
@admin_or_Manager
def chitietphieu(id):
    phieu = tnx.getByID(id)

    if phieu is None:
        abort(404)

    return render_template(
        'quanly/tiepnhanxe/chitietphieu.html',
        phieu=phieu
    )

# ====Chỉnh sửa phiếu tiếp nhận====
@bp.route('/tiepnhan/chinhsuaphieu/<int:id>',methods=['GET', 'POST'])
@admin_or_Manager
def chinhsuaphieu(id):
    phieu = tnx.getByID(id)

    if phieu is None:
        abort(404)

    if request.method == 'POST':
        success, message = tnx.chinhSuaPhieu(
            phieu,
            request.form
        )

        flash(
            message,
            'success' if success else 'danger'
        )

        if success:
            return redirect(
                url_for(
                    'quanly.chitietphieu',
                    id=phieu.id
                )
            )

    return render_template(
        'quanly/tiepnhanxe/chinhsuaphieu.html',
        phieu=phieu
    )

# ====Xóa phiếu tiếp nhận====
@bp.route('/tiepnhan/xoa/<int:id>',methods=['POST'])
@admin_or_Manager
def xoaphieutiepnhan(id):
    phieu = tnx.getByID(id)

    if phieu is None:
        abort(404)

    tnx.xoaPhieu(phieu)

    flash(
        'Xóa phiếu tiếp nhận thành công!',
        'success'
    )

    return redirect(
        url_for('quanly.danhsachphieu')
    )


# ==== Cấu hình tiếp nhận ====
@bp.route('/tiepnhan/cauhinh', methods=['GET', 'POST'])
@admin_or_Manager
def cauhinhtiepnhan():
    if request.method == 'POST':
        success, message = tnx.capNhatGioiHan(request.form)
        flash(message, 'success' if success else 'danger')

    config = tnx.getConfig()

    return render_template(
        'quanly/tiepnhanxe/cauhinhtiepnhan.html',
        config=config
    )
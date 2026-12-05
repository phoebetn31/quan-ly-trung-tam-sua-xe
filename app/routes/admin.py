from flask import render_template, Blueprint, request, redirect, url_for, flash
from app.services import admin_service
from flask import abort
from flask_login import current_user, login_required
from app.permissions import permission_required

bp = Blueprint('admin', __name__)

# kiem tra quyen quan tri vien
@bp.before_request
@permission_required(
    "CF01",
    role="Quản trị viên"
)
def kiemTraQuyen():

    if request.endpoint != "admin.index":

        abort(
            503,
            description=(
                "Chức năng đang được "
                "chuyển đổi sang MySQL."
            )
        )



# === Trang chủ Admin ===
@bp.route('/')
def index():
    return render_template('admin/index.html')


# === Cấu hình hệ thống ===
@bp.route('/cauhinh', methods=['GET', 'POST'])
def cauhinh():
    if request.method == 'POST':
        tenTrungTam = request.form.get('tenTrungTam', '').strip()
        diaChi = request.form.get('diaChi', '').strip()
        soDienThoai = request.form.get('soDienThoai', '').strip()

        try:
            vat = float(request.form.get('vat', 10))
            gioiHan = int(request.form.get('gioiHanXeNgay', 30))

            if not 0 <= vat <= 100:
                raise ValueError

            if gioiHan <= 0:
                raise ValueError

        except (ValueError, TypeError):
            flash(
                "VAT hoặc giới hạn xe không hợp lệ!",
                "danger"
            )
            return redirect(url_for('admin.cauhinh'))

        data = {
            "tenTrungTam": tenTrungTam,
            "diaChi": diaChi,
            "soDienThoai": soDienThoai,
            "vat": vat,
            "gioiHanXeNgay": gioiHan
        }

        admin_service.saveCauHinh(data)

        flash("Cập nhật cấu hình thành công!", "success")
        return redirect(url_for('admin.cauhinh'))

    cauhinh = admin_service.getCauHinh()

    return render_template(
        'admin/cauhinh.html',
        cau_hinh=cauhinh
    )

# === Thông tin hệ thống ===
@bp.route('/thongtin-he-thong')
def thongtin_he_thong():
    cauhinh = admin_service.getCauHinh()

    return render_template(
        'admin/thongtin.html',
        cau_hinh=cauhinh
    )

# === Danh sách tài khoản ===
@bp.route('/thongtin')
def danhsach_taikhoan():
    taiKhoans = admin_service.getTaiKhoan()

    keyword = request.args.get('keyword', '').strip().lower()

    if keyword:
        taiKhoans = [
            tk for tk in taiKhoans
            if keyword in str(tk.get('maTK', '')).lower()
            or keyword in str(tk.get('tenDangNhap', '')).lower()
            or keyword in str(tk.get('hoTen', '')).lower()
            or keyword in str(tk.get('vaiTro', '')).lower()
        ]

    return render_template(
        'admin/taikhoan/danhsach.html',
        taiKhoans=taiKhoans,
        keyword=keyword
    )



# === Tạo tài khoản ===
@bp.route('/thongtin/them', methods=['GET', 'POST'])
def themTaiKhoan():

    if request.method == 'GET':
        return render_template("admin/taikhoan/them.html")

    # Lấy dữ liệu từ form
    vaiTro = request.form.get("vaiTro", "").strip().upper()

    taiKhoan = {
        "maTK": request.form.get("maTK", "").strip(),
        "maNV": request.form.get("maNV", "").strip(),
        "tenDangNhap": request.form.get("tenDangNhap", "").strip(),
        "matKhau": request.form.get("matKhau", ""),
        "hoTen": "",
        "vaiTro": vaiTro,
        "quyen": vaiTro,
        "trangThai": "Đang hoạt động"
    }

    # Kiểm tra thông tin bắt buộc
    if not all([
        taiKhoan["maTK"],
        taiKhoan["maNV"],
        taiKhoan["tenDangNhap"],
        taiKhoan["matKhau"],
        taiKhoan["vaiTro"]
    ]):
        flash("Vui lòng nhập đầy đủ thông tin!", "danger")
        return render_template(
            "admin/taikhoan/them.html",
            taiKhoan=taiKhoan
        )

    # Kiểm tra độ dài mật khẩu
    if len(taiKhoan["matKhau"]) < 6:
        flash("Mật khẩu phải có ít nhất 6 ký tự!", "danger")
        return render_template(
            "admin/taikhoan/them.html",
            taiKhoan=taiKhoan
        )

    # Lưu tài khoản
    if admin_service.addTaiKhoan(taiKhoan):
        flash("Tạo tài khoản thành công!", "success")
        return redirect(url_for('admin.danhsach_taikhoan'))

    flash("Mã tài khoản hoặc tên đăng nhập đã tồn tại!", "danger")
    return render_template(
        "admin/taikhoan/them.html",
        taiKhoan=taiKhoan
    )



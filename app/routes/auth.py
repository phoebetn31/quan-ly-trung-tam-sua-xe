from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_user, login_required, logout_user

from app.services import taikhoan_service as tk
from app.models.user import User

bp = Blueprint("auth", __name__)


@bp.route('/')
def index():
    return redirect(url_for('auth.login'))


@bp.route('/login', methods=['GET', 'POST'])
def login():
    err_msg = None

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        danhSachTK = tk.getTaiKhoan()

        taiKhoan = next(
            (
                item for item in danhSachTK
                if (item.get('tenDangNhap') or item.get('username')) == username
                and (item.get('matKhau') or item.get('password')) == password
            ),
            None
        )

        if taiKhoan:
            print("Vai trò:", taiKhoan.get("vaiTro"))
            print("Trạng thái:", taiKhoan.get("trangThai"))
            if taiKhoan.get('trangThai') != "Đang hoạt động":
                err_msg = "Tài khoản đã bị khóa!"

            else:
                user = User(taiKhoan)
                login_user(user)

                vaiTro = user.vaiTro

                if vaiTro == 'ADMIN':
                    return redirect(url_for('admin.index'))

                elif vaiTro == 'QUẢN LÝ':
                    return redirect(url_for('quanly.index'))

                else:
                    return redirect(url_for('nhanvien.index'))

        else:
            err_msg = "Tài khoản hoặc mật khẩu không chính xác!"

    return render_template('auth/login.html', err_msg=err_msg)

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

from flask import Blueprint, render_template,request, redirect, url_for, abort, flash, session

from flask_login import login_user, login_required, logout_user, current_user

from app.services import taikhoan_service as tk


bp = Blueprint("auth", __name__)


# dieu huong theo vai tro
def dieuHuong():
    vaiTro = current_user.vaiTro.tenVaiTro

    if vaiTro == "Nhân viên tiếp nhận":
        return redirect(
            url_for("tiepnhanxe.danhsachphieu")
        )

    elif vaiTro == "Quản trị viên":
        return redirect(
            url_for("admin.index")
        )

    elif vaiTro == "Quản lý":
        return redirect(
            url_for("quanly.index")
        )

    elif vaiTro == "Nhân viên kỹ thuật":
        return redirect(
            url_for("suachua.danhsach")
        )


    elif vaiTro == "Nhân viên thu ngân":
        return redirect(
            url_for("thungan.chothanhtoan")
        )

    abort(403)


# trang chu
@bp.route("/")
def index():
    if current_user.is_authenticated:
        return dieuHuong()

    return redirect(url_for("auth.login"))


# dang nhap
@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return dieuHuong()

    err_msg = None

    if request.method == "POST":
        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        taiKhoan, err_msg = tk.dangNhap(
            username,
            password
        )

        if taiKhoan is not None:
            session.pop("_csrf_token", None)
            if login_user(taiKhoan):
                flash("Đăng nhập thành công!", "success")
                return dieuHuong()

            err_msg = "Tài khoản không thể đăng nhập!"

    return render_template(
        "auth/login.html",
        err_msg=err_msg
    )

# trang tam cho cac phan he chua hoan thanh
@bp.route("/chua-hoan-thanh")
@login_required
def chuaHoanThanh():
    return render_template(
        "auth/chua_hoan_thanh.html"
    )


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()

    session.pop("_csrf_token", None)

    return redirect(url_for("auth.login"))

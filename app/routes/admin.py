from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash,
    session, abort
)

from flask_login import current_user
from sqlalchemy.exc import SQLAlchemyError
from secrets import token_urlsafe, compare_digest

from app.extensions import db
from app.permissions import permission_required
from app.services import taikhoan_service as service


bp = Blueprint("admin", __name__)


# CSRF cho cac form quan ly tai khoan
@bp.context_processor
def inject_csrf():
    if "admin_csrf" not in session:
        session["admin_csrf"] = token_urlsafe(32)

    return {
        "admin_csrf": session["admin_csrf"]
    }


def validate_csrf():
    token = request.form.get("csrf_token", "")
    expected = session.get("admin_csrf", "")

    if not token or not expected:
        abort(400)

    if not compare_digest(
        token.encode("utf-8"),
        expected.encode("utf-8")
    ):
        abort(400)


# Trang chu Admin
@bp.route("/")
@permission_required(role="Quản trị viên")
def index():
    return render_template("admin/index.html")


# UI13 - Danh sach tai khoan
@bp.route("/thongtin")
@permission_required("CF02", role="Quản trị viên")
def danhsach_taikhoan():

    keyword = request.args.get("keyword", "").strip()

    maVaiTro = request.args.get(
        "maVaiTro", type=int
    )

    trangThai = request.args.get("trangThai", "")

    page = max(
        1,
        request.args.get("page", 1, type=int)
    )

    taiKhoans = []
    vaiTros = []
    pagination = None
    err_msg = None

    try:
        vaiTros = service.getVaiTro()

        pagination = service.getDanhSach(
            keyword,
            maVaiTro,
            trangThai,
            page,
            10
        )

        if page > pagination.pages and page > 1:
            pagination = service.getDanhSach(
                keyword,
                maVaiTro,
                trangThai,
                max(1, pagination.pages),
                10
            )

        taiKhoans = pagination.items

    except ValueError as e:
        err_msg = str(e)

    except SQLAlchemyError:
        db.session.rollback()

        err_msg = (
            "Không thể tải danh sách tài khoản."
        )

    return render_template(
        "admin/taikhoan/danhsach.html",
        taiKhoans=taiKhoans,
        vaiTros=vaiTros,
        pagination=pagination,
        keyword=keyword,
        maVaiTro=maVaiTro,
        trangThai=trangThai,
        err_msg=err_msg
    )


# Them tai khoan
@bp.route("/thongtin/them", methods=["POST"])
@permission_required("CF02", role="Quản trị viên")
def themTaiKhoan():

    validate_csrf()

    thanhCong, thongBao = service.themTaiKhoan(
        request.form
    )

    flash(
        thongBao,
        "success" if thanhCong else "danger"
    )

    return redirect(
        url_for("admin.danhsach_taikhoan")
    )


# Cap nhat tai khoan
@bp.route(
    "/thongtin/<int:maTK>/capnhat",
    methods=["POST"]
)
@permission_required("CF02", role="Quản trị viên")
def capNhatTaiKhoan(maTK):

    validate_csrf()

    thanhCong, thongBao = service.capNhatTaiKhoan(
        maTK,
        request.form,
        current_user.maTK
    )

    flash(
        thongBao,
        "success" if thanhCong else "danger"
    )

    return redirect(
        url_for("admin.danhsach_taikhoan")
    )


# Khoa va mo khoa tai khoan
@bp.route(
    "/thongtin/<int:maTK>/trangthai",
    methods=["POST"]
)
@permission_required("CF02", role="Quản trị viên")
def doiTrangThai(maTK):

    validate_csrf()

    thanhCong, thongBao = service.doiTrangThai(
        maTK,
        request.form.get("trangThai", ""),
        current_user.maTK
    )

    flash(
        thongBao,
        "success" if thanhCong else "danger"
    )

    return redirect(
        url_for("admin.danhsach_taikhoan")
    )
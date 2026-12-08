from flask import Blueprint, render_template, request,redirect, url_for, flash

from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.permissions import permission_required
from app.services import linhkien_service as service


bp = Blueprint("linhkien", __name__)

# Lay du lieu danh sach dung chung
def layDuLieuDanhSach():

    tuKhoa = request.args.get("tuKhoa", "")
    trangThai = request.args.get("trangThai", "")
    page = max(1, request.args.get("page", 1, type=int))

    danhSach = []
    pagination = None
    err_msg = None

    try:
        pagination = service.getDanhSach(
            tuKhoa, trangThai, page, 10
        )

        # Neu trang hien tai vuot qua tong so trang
        if page > pagination.pages and page > 1:
            pagination = service.getDanhSach(
                tuKhoa,
                trangThai,
                max(1, pagination.pages),
                10
            )

        danhSach = pagination.items

    except ValueError as e:
        err_msg = str(e)

    except SQLAlchemyError:
        db.session.rollback()
        err_msg = "Không thể tải danh sách linh kiện."

    return {
        "danhSach": danhSach,
        "pagination": pagination,
        "tuKhoa": tuKhoa,
        "trangThai": trangThai,
        "err_msg": err_msg
    }

#Quan ly danh muc linh kien
@bp.route("/danhmuc", methods=["GET"])
@permission_required("CF03", role="Quản trị viên")
def danhmuc():

    return render_template(
        "admin/linhkien.html",
        **layDuLieuDanhSach()
    )

@bp.route("/them", methods=["POST"])
@permission_required("CF03", role="Quản trị viên")
def them():

    thanhCong, thongBao = service.themLinhKien(
        request.form
    )

    flash(
        thongBao,
        "success" if thanhCong else "danger"
    )

    return redirect(url_for("linhkien.danhmuc"))

@bp.route("/<int:maLK>/capnhat", methods=["POST"])
@permission_required("CF03", role="Quản trị viên")
def capnhat(maLK):

    thanhCong, thongBao = service.capNhatLinhKien(
        maLK, request.form
    )

    flash(
        thongBao,
        "success" if thanhCong else "danger"
    )

    return redirect(url_for("linhkien.danhmuc"))

@bp.route("/<int:maLK>/trangthai", methods=["POST"])
@permission_required("CF03", role="Quản trị viên")
def trangthai(maLK):

    thanhCong, thongBao = service.doiTrangThai(
        maLK,
        request.form.get("trangThai", "")
    )

    flash(
        thongBao,
        "success" if thanhCong else "danger"
    )

    return redirect(url_for("linhkien.danhmuc"))

@bp.route("/<int:maLK>/xoa", methods=["POST"])
@permission_required("CF03", role="Quản trị viên")
def xoa(maLK):

    thanhCong, thongBao = service.xoaLinhKien(maLK)

    flash(
        thongBao,
        "success" if thanhCong else "danger"
    )

    return redirect(url_for("linhkien.danhmuc"))

#Quan ly don gia linh kien
@bp.route("/dongia", methods=["GET"])
@permission_required("CF04", role="Quản lý")
def dongia():

    return render_template(
        "manager/dongia.html",
        **layDuLieuDanhSach()
    )

@bp.route("/<int:maLK>/dongia", methods=["POST"])
@permission_required("CF04", role="Quản lý")
def capnhatdongia(maLK):

    thanhCong, thongBao = service.capNhatDonGia(
        maLK,
        request.form.get("donGia", "")
    )

    flash(
        thongBao,
        "success" if thanhCong else "danger"
    )

    return redirect(url_for("linhkien.dongia"))
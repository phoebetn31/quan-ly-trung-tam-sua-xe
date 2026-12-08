from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.permissions import permission_required, get_user_permissions
from app.services import cauhinh_service

bp = Blueprint("cauhinh", __name__)

#Cau hinh van hanh
@bp.route("/", methods=["GET"])
@permission_required(role="Quản lý")
def index():
    quyen = get_user_permissions()

    coQuyenCF05 = "CF05" in quyen
    coQuyenCF06 = "CF06" in quyen

    if not (coQuyenCF05 or coQuyenCF06):
        abort(403)

    config = None
    err_msg = None

    try:
        config = cauhinh_service.getConfig()

    except ValueError as e:
        err_msg = str(e)

    except SQLAlchemyError:
        db.session.rollback()
        err_msg = "Không thể tải cấu hình hệ thống."

    return render_template(
        "manager/cauhinh.html",
        config=config,
        coQuyenCF05=coQuyenCF05,
        coQuyenCF06=coQuyenCF06,
        err_msg=err_msg
    )

#Thay doi thue suat VAT
@bp.route("/vat", methods=["POST"])
@permission_required("CF05", role="Quản lý")
def capNhatVAT():
    thueVAT = request.form.get("thueVAT", "")

    thanhCong, thongBao = (
        cauhinh_service.capNhatVAT(thueVAT)
    )

    flash(
        thongBao,
        "success" if thanhCong else "danger"
    )

    return redirect(url_for("cauhinh.index"))

#Thay doi gioi han tiep nhan
@bp.route("/gioihan", methods=["POST"])
@permission_required("CF06", role="Quản lý")
def capNhatGioiHan():
    gioiHan = request.form.get("gioiHanXe", "")

    thanhCong, thongBao = (
        cauhinh_service.capNhatGioiHan(gioiHan)
    )

    flash(
        thongBao,
        "success" if thanhCong else "danger"
    )

    return redirect(url_for("cauhinh.index"))
from datetime import date

from flask import Blueprint, render_template, request, abort

from app.permissions import permission_required, get_user_permissions
from app.services import baocao_service

bp = Blueprint("baocao", __name__)

#bao cao va thong ke
@bp.route("/", methods=["GET"])
@permission_required(role="Quản lý")
def index():
    quyen = get_user_permissions()

    coQuyenBC02 = "BC02" in quyen
    coQuyenBC03 = "BC03" in quyen

    if not(coQuyenBC02 or coQuyenBC03):
        abort(403)

    #lay khoang thoi gian mac dinh
    homNay = date.today()

    tuNgay = request.args.get("tuNgay", homNay.replace(day=1).isoformat())
    denNgay = request.args.get("denNgay", homNay.isoformat())

    #khoi tao ket qua
    ketQuaLoaiXe = None
    ketQuaNhomLoi = None
    err_msg = None

    try:
        if coQuyenBC02:
            ketQuaLoaiXe = baocao_service.thongKeLoaiXe(tuNgay, denNgay)
        if coQuyenBC03:
            ketQuaNhomLoi = baocao_service.thongKeNhomLoi(tuNgay, denNgay)
    except ValueError as e:
        err_msg = str(e)

    return render_template(
        "quanly/baocao.html",
        tuNgay=tuNgay,
        denNgay=denNgay,
        ketQuaLoaiXe=ketQuaLoaiXe,
        ketQuaNhomLoi=ketQuaNhomLoi,
        coQuyenBC03=coQuyenBC03,
        coQuyenBC02=coQuyenBC02,
        err_msg=err_msg,
    )
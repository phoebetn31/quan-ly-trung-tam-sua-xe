from datetime import date

from flask import Blueprint, render_template, request, abort
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.permissions import permission_required, get_user_permissions
from app.services import baocao_service

bp = Blueprint("baocao", __name__)


# Bao cao va thong ke
@bp.route("/", methods=["GET"])
@permission_required(role="Quản lý")
def index():
    quyen = get_user_permissions()

    coQuyenBC01 = "BC01" in quyen
    coQuyenBC02 = "BC02" in quyen
    coQuyenBC03 = "BC03" in quyen

    if not (
        coQuyenBC01
        or coQuyenBC02
        or coQuyenBC03
    ):
        abort(403)

    # Lay khoang thoi gian mac dinh
    homNay = date.today()

    tuNgay = request.args.get(
        "tuNgay",
        homNay.replace(day=1).isoformat()
    )

    denNgay = request.args.get(
        "denNgay",
        homNay.isoformat()
    )

    kieuThongKe = request.args.get(
        "kieuThongKe", "ngay"
    )

    # Khoi tao ket qua
    ketQuaDoanhThu = None
    ketQuaLoaiXe = None
    ketQuaNhomLoi = None
    err_msg = None

    try:

        # BC01 - Thong ke doanh thu
        if coQuyenBC01:
            ketQuaDoanhThu = (
                baocao_service.thongKeDoanhThu(
                    tuNgay,
                    denNgay,
                    kieuThongKe
                )
            )

        # BC02 - Thong ke ty le loai xe
        if coQuyenBC02:
            ketQuaLoaiXe = (
                baocao_service.thongKeLoaiXe(
                    tuNgay, denNgay
                )
            )

        # BC03 - Thong ke loi thuong gap
        if coQuyenBC03:
            ketQuaNhomLoi = (
                baocao_service.thongKeNhomLoi(
                    tuNgay, denNgay
                )
            )

    except ValueError as e:

        ketQuaDoanhThu = None
        ketQuaLoaiXe = None
        ketQuaNhomLoi = None

        err_msg = str(e)

    except SQLAlchemyError:

        db.session.rollback()

        ketQuaDoanhThu = None
        ketQuaLoaiXe = None
        ketQuaNhomLoi = None

        err_msg = (
            "Không thể truy xuất dữ liệu thống kê. "
            "Vui lòng thử lại sau."
        )

    return render_template(
        "manager/baocao.html",

        tuNgay=tuNgay,
        denNgay=denNgay,
        kieuThongKe=kieuThongKe,

        ketQuaDoanhThu=ketQuaDoanhThu,
        ketQuaLoaiXe=ketQuaLoaiXe,
        ketQuaNhomLoi=ketQuaNhomLoi,

        coQuyenBC01=coQuyenBC01,
        coQuyenBC02=coQuyenBC02,
        coQuyenBC03=coQuyenBC03,

        err_msg=err_msg
    )
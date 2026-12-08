
from datetime import date
from functools import wraps
from secrets import token_urlsafe, compare_digest

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, abort, session
)

from flask_login import current_user, login_required
from app.services import thungan_service as tng


bp = Blueprint("thungan", __name__)


# === Kiểm tra quyền thu ngân ===
def thungan_required(func):
    @login_required
    @wraps(func)
    def decorated_function(*args, **kwargs):
        vaiTro = current_user.vaiTro.tenVaiTro

        if vaiTro.strip().upper() != "NHÂN VIÊN THU NGÂN":
            abort(403)

        return func(*args, **kwargs)

    return decorated_function


# === Bảo vệ form POST ===
@bp.context_processor
def inject_csrf():
    if "thungan_csrf" not in session:
        session["thungan_csrf"] = token_urlsafe(32)

    return {
        "thungan_csrf": session["thungan_csrf"]
    }


@bp.before_request
def validate_csrf():
    if request.method == "POST":
        expected = session.get("thungan_csrf", "")
        submitted = request.form.get("csrf_token", "")

        if not expected or not compare_digest(
            submitted.encode("utf-8"),
            expected.encode("utf-8")
        ):
            abort(400)


# === Dashboard ===
@bp.route("/")
@thungan_required
def index():
    return render_template(
        "quanly/thungan/index.html",
        dashboard=tng.getDashboard()
    )


# === Xe chờ thanh toán ===
@bp.route("/chothanhtoan")
@thungan_required
def chothanhtoan():
    return render_template(
        "quanly/thungan/chothanhtoan.html",
        dashboard=tng.getDashboard(),
        danhSach=tng.getPhieuCho(),
        hoaDons=tng.getDanhSachHoaDon(
            trangThai="CHUA_THANH_TOAN"
        )
    )


# === Lập hóa đơn ===
@bp.route(
    "/laphoadon/<int:maPhieuSC>",
    methods=["GET", "POST"]
)
@thungan_required
def laphoadon(maPhieuSC):

    if request.method == "POST":
        success, message, maHD = tng.lapHoaDon(
            maPhieuSC,
            current_user.maNV
        )

        flash(
            message,
            "success" if success else "danger"
        )

        if success:
            return redirect(
                url_for(
                    "thungan.chitiethoadon",
                    maHD=maHD
                )
            )

        return redirect(
            url_for("thungan.chothanhtoan")
        )

    try:
        phieu, data = tng.getThongTinLapHoaDon(
            maPhieuSC
        )

    except ValueError as e:
        flash(str(e), "danger")

        return redirect(
            url_for("thungan.chothanhtoan")
        )

    return render_template(
        "quanly/thungan/laphoadon.html",
        phieu=phieu,
        data=data
    )


# === Danh sách hóa đơn ===
@bp.route("/hoadon")
@thungan_required
def danhsachhoadon():

    keyword = request.args.get("keyword", "").strip()
    trangThai = request.args.get("trangThai", "").strip()

    danhSach = tng.getDanhSachHoaDon(
        keyword=keyword,
        trangThai=trangThai
    )

    return render_template(
        "quanly/thungan/danhsachhoadon.html",
        danhSach=danhSach,
        keyword=keyword,
        trangThai=trangThai
    )


# === Chi tiết hóa đơn ===
@bp.route("/hoadon/<int:maHD>")
@thungan_required
def chitiethoadon(maHD):

    hoaDon = tng.getChiTietHoaDon(maHD)

    if hoaDon is None:
        abort(404)

    return render_template(
        "quanly/thungan/chitiethoadon.html",
        hoaDon=hoaDon
    )


# === Thanh toán hóa đơn ===
@bp.route(
    "/hoadon/<int:maHD>/thanhtoan",
    methods=["POST"]
)
@thungan_required
def thanhToan(maHD):

    phuongThuc = request.form.get(
        "phuongThuc", ""
    ).strip()

    success, message = tng.thanhToan(
        maHD,
        current_user.maNV,
        phuongThuc
    )

    flash(
        message,
        "success" if success else "danger"
    )

    return redirect(
        url_for(
            "thungan.chitiethoadon",
            maHD=maHD
        )
    )


# === Thống kê doanh thu ===
@bp.route("/thongke")
@thungan_required
def thongke():

    today = date.today().isoformat()

    tuNgay = request.args.get("tuNgay", today)
    denNgay = request.args.get("denNgay", today)

    try:
        start = date.fromisoformat(tuNgay)
        end = date.fromisoformat(denNgay)

        if start > end:
            raise ValueError

    except ValueError:
        flash(
            "Khoảng ngày không hợp lệ!",
            "danger"
        )

        start = date.today()
        end = date.today()

        tuNgay = start.isoformat()
        denNgay = end.isoformat()

    thongKe = tng.getThongKe(start, end)

    return render_template(
        "quanly/thungan/thongke.html",
        thongKe=thongKe,
        tuNgay=tuNgay,
        denNgay=denNgay
    )

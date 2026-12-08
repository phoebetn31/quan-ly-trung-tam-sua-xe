from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import current_user
from app.permissions import permission_required
from app.services import thungan_service as tng


bp = Blueprint("thungan", __name__)

# === Xe chờ thanh toán ===
@bp.route("/chothanhtoan")
@permission_required("TT01", role="Nhân viên thu ngân")
def chothanhtoan():
    return render_template(
        "billing/chothanhtoan.html",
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
@permission_required("TT01", role="Nhân viên thu ngân")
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
        "billing/laphoadon.html",
        phieu=phieu,
        data=data
    )


# === Danh sách hóa đơn ===
@bp.route("/hoadon")
@permission_required("TT01", role="Nhân viên thu ngân")
def danhsachhoadon():

    keyword = request.args.get("keyword", "").strip()
    trangThai = request.args.get("trangThai", "").strip()

    danhSach = tng.getDanhSachHoaDon(
        keyword=keyword,
        trangThai=trangThai
    )

    return render_template(
        "billing/danhsachhoadon.html",
        danhSach=danhSach,
        keyword=keyword,
        trangThai=trangThai
    )


# === Chi tiết hóa đơn ===
@bp.route("/hoadon/<int:maHD>")
@permission_required("TT01", role="Nhân viên thu ngân")
def chitiethoadon(maHD):

    hoaDon = tng.getChiTietHoaDon(maHD)

    if hoaDon is None:
        abort(404)

    return render_template(
        "billing/chitiethoadon.html",
        hoaDon=hoaDon
    )


# === Thanh toán hóa đơn ===
@bp.route(
    "/hoadon/<int:maHD>/thanhtoan",
    methods=["POST"]
)
@permission_required("TT01", role="Nhân viên thu ngân")
def thanhToan(maHD):

    phuongThuc = request.form.get(
        "phuongThuc", ""
    ).strip()

    tienKhachDua = request.form.get("tienKhachDua", "")

    success, message = tng.thanhToan(
        maHD,
        current_user.maNV,
        phuongThuc,
        tienKhachDua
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
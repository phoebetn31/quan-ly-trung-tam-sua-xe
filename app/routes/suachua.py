from flask import Blueprint, render_template, request, redirect, url_for, abort, flash
from flask_login import current_user, login_required
from functools import wraps
from app.services import suachua_service as sc


bp = Blueprint("suachua", __name__)


# === Lay vai tro ===

def getVaiTro():

    vaiTro = current_user.vaiTro

    if not isinstance(vaiTro, str):
        vaiTro = vaiTro.tenVaiTro

    return vaiTro.strip().upper()


def isManager():

    return getVaiTro() == "QUẢN LÝ"


# === Kiem tra quyen ===

def repair_required(func):

    @wraps(func)
    @login_required
    def wrapper(*args, **kwargs):

        if getVaiTro() not in (
            "QUẢN LÝ",
            "NHÂN VIÊN KỸ THUẬT"
        ):
            abort(403)

        return func(*args, **kwargs)

    return wrapper


# === Danh sach sua chua ===

@bp.route("/")
@bp.route("/danhsach")
@repair_required
def danhsach():

    danhSach = sc.getDanhSach(
        current_user.maNV,
        isManager()
    )

    dashboard = sc.getDashBoard(danhSach)

    keyword = request.args.get(
        "keyword", ""
    ).strip().lower()

    trangThai = request.args.get(
        "trangThai", ""
    ).strip()


    if keyword:

        danhSach = [
            p for p in danhSach
            if keyword in str(p.maPhieuTN)
            or keyword in p.xe.bienSoXe.lower()
            or keyword in p.xe.khachHang.hoTen.lower()
        ]


    if trangThai:

        danhSach = [
            p for p in danhSach
            if p.trangThaiPhieu == trangThai
        ]


    return render_template(
        "quanly/suachua/danhsach.html",
        danhSach=danhSach,
        dashboard=dashboard,
        keyword=keyword,
        trangThai=trangThai,
        laQuanLy=isManager()
    )


# === Lap phieu sua chua ===

@bp.route("/lapphieu", methods=["GET", "POST"])
@repair_required
def lapphieu():

    if request.method == "POST":

        success, message = sc.lapPhieu(
            request.form,
            current_user.maNV,
            isManager()
        )

        if success:

            flash(
                "Lập phiếu sửa chữa thành công.",
                "success"
            )

            return redirect(
                url_for(
                    "suachua.chitietphieu",
                    id=message
                )
            )

        flash(message, "danger")


    maPhieuTN = request.values.get(
        "maPhieuTN",
        type=int
    )

    phieuTN = None

    if maPhieuTN:

        phieuTN = sc.getPhieuTiepNhan(maPhieuTN)

        if not phieuTN:
            abort(404)


    return render_template(
        "quanly/suachua/lapphieu.html",
        phieuTN=phieuTN,
        danhSachChoSua=sc.getPhieuChoSua(),
        danhSachKyThuat=sc.getDanhSachKyThuat()
            if isManager() else [],
        danhSachLinhKien=sc.getDanhSachLinhKien(),
        laQuanLy=isManager(),
        formData=request.form
    )


# === Chi tiet phieu sua chua ===

@bp.route("/chitietphieu/<int:id>")
@repair_required
def chitietphieu(id):

    phieu = sc.getById(id)

    if not phieu:
        abort(404)

    if not isManager() and phieu.maNV != current_user.maNV:
        abort(403)

    return render_template(
        "quanly/suachua/chitietphieu.html",
        phieu=phieu,
        chiPhi=sc.tinhChiPhi(phieu),
        laQuanLy=isManager()
    )


# === Hoan thanh sua chua ===

@bp.route("/hoanthanh/<int:id>", methods=["POST"])
@repair_required
def hoanthanh(id):

    phieu = sc.getById(id)

    if not phieu:
        abort(404)

    if not isManager() and phieu.maNV != current_user.maNV:
        abort(403)

    success, message = sc.hoanThanh(
        id,
        current_user.maNV,
        isManager()
    )

    flash(
        message,
        "success" if success else "danger"
    )

    return redirect(
        url_for(
            "suachua.chitietphieu",
            id=id
        )
    )
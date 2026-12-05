
from flask import Blueprint, render_template, request, redirect, url_for, abort, flash
from flask_login import current_user

from app.permissions import permission_required
from app.services import suachua_service as sc


bp = Blueprint("suachua", __name__)



# === UI05 - Xe cho sua chua ===
@bp.route("/")
@bp.route("/danhsach")
@permission_required("SC01", role="Nhân viên kỹ thuật")
def danhsach():
    return hienThiDanhSach(choSua=True)


# === UI07 - Danh sach phieu sua chua ===
@bp.route("/phieusuachua")
@permission_required("SC01", role="Nhân viên kỹ thuật")
def danhsachphieusuachua():
    return hienThiDanhSach(choSua=False)


# === Ham hien thi danh sach dung chung ===
def hienThiDanhSach(choSua):

    danhSach = sc.getDanhSach(
        current_user.maNV,
        False
    )

    dashboard = sc.getDashBoard(danhSach)

    if choSua:
        danhSach = [
            p for p in danhSach
            if p.trangThaiPhieu == "CHO_SUA"
            and not p.phieuSuaChua
        ]

        tieuDe = "Xe chờ sửa chữa"
        endpoint = "suachua.danhsach"

    else:
        danhSach = [
            p for p in danhSach
            if p.phieuSuaChua
            and p.phieuSuaChua.maNV == current_user.maNV
        ]

        tieuDe = "Danh sách phiếu sửa chữa"
        endpoint = "suachua.danhsachphieusuachua"

    keyword = request.args.get(
        "keyword", ""
    ).strip().lower()

    trangThai = request.args.get(
        "trangThai", ""
    ).strip()

    if keyword:
        danhSach = [
            p for p in danhSach
            if keyword in f"TN-{p.maPhieuTN}".lower()
               or keyword in p.xe.bienSoXe.lower()
               or keyword in p.xe.khachHang.hoTen.lower()
               or (
                       p.phieuSuaChua
                       and keyword in f"SC-{p.phieuSuaChua.maPhieuSC}".lower()
               )
        ]

    if trangThai and not choSua:
        danhSach = [
            p for p in danhSach
            if p.phieuSuaChua
               and p.phieuSuaChua.trangThaiPhieu == trangThai
        ]

    return render_template(
        "repair/danhsach.html",
        danhSach=danhSach,
        dashboard=dashboard,
        keyword=keyword,
        trangThai=trangThai,
        laQuanLy=False,
        choSua=choSua,
        tieuDe=tieuDe,
        endpoint=endpoint
    )



# ==================================
# UI06 - LAP PHIEU SUA CHUA
# ==================================

@bp.route("/lapphieu", methods=["GET", "POST"])
@permission_required("SC01", role="Nhân viên kỹ thuật")
def lapphieu():

    if request.method == "POST":

        success, message = sc.lapPhieu(
            request.form,
            current_user.maNV,
            False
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

        if (
                phieuTN.trangThaiPhieu != "CHO_SUA"
                or phieuTN.phieuSuaChua
        ):
            flash(
                "Phương tiện không còn đủ điều kiện lập phiếu sửa chữa.",
                "warning"
            )

            return redirect(
                url_for("suachua.danhsach")
            )

    return render_template(
        "repair/lapphieu.html",
        phieuTN=phieuTN,
        danhSachChoSua=sc.getPhieuChoSua(),
        danhSachKyThuat=[],
        danhSachLinhKien=sc.getDanhSachLinhKien(),
        laQuanLy=False,
        formData=request.form
    )


# ==================================
# UI07 - CHI TIET PHIEU SUA CHUA
# ==================================

@bp.route("/chitietphieu/<int:id>")
@permission_required("SC01", role="Nhân viên kỹ thuật")
def chitietphieu(id):

    phieu = sc.getById(id)

    if not phieu:
        abort(404)

    if phieu.maNV != current_user.maNV:
        abort(403)

    return render_template(
        "repair/chitietphieu.html",
        phieu=phieu,
        chiPhi=sc.tinhChiPhi(phieu),
        laQuanLy=False
    )


# ==================================
# HOAN THANH SUA CHUA
# ==================================

@bp.route("/hoanthanh/<int:id>", methods=["POST"])
@permission_required("SC01", role="Nhân viên kỹ thuật")
def hoanthanh(id):

    phieu = sc.getById(id)

    if not phieu:
        abort(404)

    if phieu.maNV != current_user.maNV:
        abort(403)

    success, message = sc.hoanThanh(
        id,
        current_user.maNV,
        False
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

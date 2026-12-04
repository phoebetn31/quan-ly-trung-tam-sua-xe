
from functools import wraps
from flask import Blueprint, render_template,request, redirect, url_for, abort, flash
from flask_login import current_user,login_required

from app.services import tiepnhanxe_service as tnx


bp = Blueprint("tiepnhanxe", __name__)


#kiem tra quyen tiep nhan
def reception_required(func):
    @wraps(func)
    @login_required
    def wrapper(*args, **kwargs):
        vaiTro = current_user.vaiTro

        if not isinstance(vaiTro, str):
            vaiTro = vaiTro.tenVaiTro

        if vaiTro.strip().upper() not in ("QUẢN LÝ", "NHÂN VIÊN TIẾP NHẬN"):
            abort(403)

        return func(*args, **kwargs)

    return wrapper

#danh sach phieu tiep nhan

@bp.route("/")
@bp.route("/danhsach")
@reception_required
def danhsachphieu():
    phieuList = tnx.getAll()
    dashboard = tnx.getDashBoard()

    keyword = request.args.get(
        "keyword", ""
    ).strip().lower()

    if keyword:
        phieuList = [
            p for p in phieuList
            if keyword in str(p.maPhieuTN)
            or keyword in p.xe.bienSoXe.lower()
            or keyword in p.xe.khachHang.hoTen.lower()
        ]

    return render_template(
        "quanly/tiepnhanxe/danhsachphieu.html",
        phieuList=phieuList,
        dashboard=dashboard,
        keyword=keyword
    )

#lap phieu tiep nhan

@bp.route("/lapphieu", methods=["GET", "POST"])
@reception_required
def lapphieu():
    dashboard = tnx.getDashBoard()

    if request.method == "POST":
        success, message = tnx.lapPhieu(
            request.form,
            current_user.maNV
        )

        if success:
            flash(
                "Lập phiếu tiếp nhận thành công!",
                "success"
            )

            return redirect(
                url_for(
                    "tiepnhanxe.chitietphieu",
                    id=message
                )
            )

        flash(message, "danger")

        dashboard = tnx.getDashBoard()


    return render_template(
        "quanly/tiepnhanxe/lapphieu.html",
        dashboard=dashboard,
        danhSachLoi=tnx.getDanhSachLoi(),
        formData=request.form
    )


#chi tiet phieu tiep nhan

@bp.route("/chitietphieu/<int:id>")
@reception_required
def chitietphieu(id):
    phieu = tnx.getByID(id)

    if phieu is None:
        abort(404)

    return render_template(
        "quanly/tiepnhanxe/chitietphieu.html",
        phieu=phieu
    )


#api tra cuu khach hang

@bp.route("/tracuukhachhang")
@reception_required
def tra_cuu_khach_hang():
    sdt = request.args.get(
        "sdt", ""
    ).strip()

    khachHang = tnx.traCuuKhachHang(sdt)

    if khachHang is None:
        return {"found": False}

    return {
        "found": True,
        "maKH": khachHang.maKH,
        "hoTenKhachHang": khachHang.hoTen,
        "sdtKhachHang": khachHang.soDienThoai,
        "diaChiKhachHang": khachHang.diaChi or ""
    }


#tra cuu phuong tien

@bp.route("/tracuuphuongtien")
@reception_required
def tra_cuu_phuong_tien():
    bienSo = request.args.get(
        "bienSo", ""
    ).strip()

    xe = tnx.traCuuPhuongTien(bienSo)

    if xe is None:
        return {"found": False}

    return {
        "found": True,
        "maXe": xe.maXe,
        "bienSoXe": xe.bienSoXe,
        "loaiXe": xe.loaiXe,
        "hangXe": xe.hangXe or "",
        "hoTenKhachHang": xe.khachHang.hoTen,
        "sdtKhachHang": xe.khachHang.soDienThoai,
        "diaChiKhachHang": xe.khachHang.diaChi or ""
    }


# cau hinh gioi han tiep nhan

@bp.route("/cauhinh", methods=["GET", "POST"])
@login_required
def cauhinh():

    # Chi quan ly duoc thay doi cau hinh
    vaiTro = current_user.vaiTro

    if not isinstance(vaiTro, str):
        vaiTro = vaiTro.tenVaiTro

    if vaiTro.strip().upper() != "QUẢN LÝ":
        abort(403)

    if request.method == "POST":

        success, message = tnx.capNhatGioiHan(
            request.form
        )

        if success:
            flash(message, "success")

        else:
            flash(message, "danger")

        return redirect(
            url_for("tiepnhanxe.cauhinh")
        )

    dashboard = tnx.getDashBoard()

    return render_template(
        "quanly/tiepnhanxe/cauhinhtiepnhan.html",
        dashboard=dashboard
    )


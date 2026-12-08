from flask import Blueprint, render_template, request, redirect, url_for, abort, flash
from flask_login import current_user
from app.permissions import permission_required

from app.services import tiepnhanxe_service as tnx


bp = Blueprint("tiepnhanxe", __name__)

#danh sach phieu tiep nhan

@bp.route("/")
@bp.route("/danhsach")
@permission_required(
    "TN01", "TN02",
    role="Nhân viên tiếp nhận"
)
def danhsachphieu():
    phieuList = tnx.getAll()
    dashboard = tnx.getDashBoard()

    keyword = request.args.get("keyword", "").strip()
    tuKhoa = keyword.lower()
    loaiXe = request.args.get("loaiXe", "").strip()
    ngayTiepNhan = request.args.get("ngayTiepNhan", "").strip()

    if tuKhoa:
        phieuList = [
            p for p in phieuList
            if tuKhoa in f"#{p.maPhieuTN}"
            or tuKhoa in p.xe.bienSoXe.lower()
            or tuKhoa in p.xe.khachHang.hoTen.lower()
        ]

    if loaiXe in ("O_TO", "XE_MAY"):
        phieuList = [p for p in phieuList if p.xe.loaiXe == loaiXe]
    else:
        loaiXe = ""

    if ngayTiepNhan:
        phieuList = [
            p for p in phieuList
            if p.ngayTiepNhan
            and p.ngayTiepNhan.strftime("%Y-%m-%d") == ngayTiepNhan
        ]

    # Moi trang hien thi 6 phieu theo wireframe UI02
    pageSize = 6
    tongKetQua = len(phieuList)
    tongTrang = max(1, (tongKetQua + pageSize - 1) // pageSize)
    page = request.args.get("page", 1, type=int)
    page = max(1, min(page, tongTrang))
    offset = (page - 1) * pageSize

    phieuList = phieuList[offset:offset + pageSize]

    return render_template(
        "reception/danhsachphieu.html",
        phieuList=phieuList,
        dashboard=dashboard,
        keyword=keyword,
        loaiXe=loaiXe,
        ngayTiepNhan=ngayTiepNhan,
        page=page,
        tongTrang=tongTrang,
        tongKetQua=tongKetQua,
        offset=offset
    )

#lap phieu tiep nhan

@bp.route("/lapphieu", methods=["GET", "POST"])
@permission_required(
    "TN01", "TN02",
    role="Nhân viên tiếp nhận"
)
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

    elif dashboard["soXeConLai"] <= 0:
        flash(
            "Đã đạt giới hạn tiếp nhận xe trong ngày!",
            "warning"
        )

        return redirect(
            url_for("tiepnhanxe.danhsachphieu")
        )

    return render_template(
        "reception/lapphieu.html",
        dashboard=dashboard,
        danhSachLoi=tnx.getDanhSachLoi(),
        formData=request.form
    )


#chi tiet phieu tiep nhan

@bp.route("/chitietphieu/<int:id>")
@permission_required(
    "TN01",
    role="Nhân viên tiếp nhận"
)
def chitietphieu(id):
    phieu = tnx.getByID(id)

    if phieu is None:
        abort(404)

    return render_template(
        "reception/chitietphieu.html",
        phieu=phieu
    )


#api tra cuu khach hang

@bp.route("/tracuukhachhang")
@permission_required(
    "TN01",
    role="Nhân viên tiếp nhận"
)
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
@permission_required(
    "TN01",
    role="Nhân viên tiếp nhận"
)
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

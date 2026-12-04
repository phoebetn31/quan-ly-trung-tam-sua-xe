
import json
from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.dao import tiepnhanxe_dao as dao

from app.models.auth import NhanVien
from app.models.reception import (
    KhachHang,
    Xe,
    PhieuTiepNhan,
    ChiTietLoiTiepNhan
)

#truy van du lieu

def getDashBoard():
    listPhieu = dao.getAll()
    config = dao.getConfig()

    now = datetime.now(
        timezone(timedelta(hours=7))
    )

    soXeHomNay = dao.countToday(now.date())

    return {
        "tongPhieu": len(listPhieu),
        "soXeHomNay": soXeHomNay,
        "gioiHan": config.gioiHanXe,
        "soXeConLai": max(
            0,
            config.gioiHanXe - soXeHomNay
        ),
        "soPhieuCho": sum(
            1 for p in listPhieu
            if p.trangThaiPhieu == "CHO_SUA"
        )
    }


def getByID(id):
    return dao.getById(id)


def getAll():
    return dao.getAll()


def getConfig():
    return dao.getConfig()


def getDanhSachLoi():
    return dao.getDanhSachLoi()


#tra cuu khach hang va xe

def traCuuKhachHang(sdt):
    if not sdt:
        return None

    return dao.getBySDT(sdt.strip())


def traCuuPhuongTien(bienSo):
    if not bienSo:
        return None

    return dao.getByBienSo(
        bienSo.strip().upper()
    )


#xu li du lieu dau vao

def _chuanHoaLoaiXe(loaiXe):
    mapping = {
        "Ô tô": "O_TO",
        "Xe máy": "XE_MAY",
        "O_TO": "O_TO",
        "XE_MAY": "XE_MAY"
    }

    return mapping.get(loaiXe)


def _layDanhSachLoi(data):
    raw = data.get("chiTietLoiJson", "[]")

    try:
        danhSach = json.loads(raw)

    except (ValueError, TypeError):
        return None

    if not isinstance(danhSach, list):
        return None

    ketQua = []

    for loi in danhSach:
        if not isinstance(loi, dict):
            return None

        nhomLoi = loi.get("nhomLoi", "")
        tenLoi = loi.get("tenLoi", "")
        moTa = loi.get(
            "moTaCuThe",
            loi.get("moTaChiTiet", "")
        )

        if not all(
            isinstance(v, str)
            for v in (nhomLoi, tenLoi, moTa)
        ):
            return None

        nhomLoi = nhomLoi.strip()
        tenLoi = tenLoi.strip()
        moTa = moTa.strip()

        if not nhomLoi or not tenLoi:
            return None

        ketQua.append({
            "nhomLoi": nhomLoi,
            "tenLoi": tenLoi,
            "moTaCuThe": moTa
        })

    return ketQua


#lap phieu tiep nhan

def lapPhieu(data, maNV=None):
    hoTen = data.get(
        "hoTenKhachHang", ""
    ).strip()

    sdt = data.get(
        "sdtKhachHang", ""
    ).strip()

    diaChi = data.get(
        "diaChiKhachHang", ""
    ).strip()

    bienSo = data.get(
        "bienSoXe", ""
    ).strip().upper()

    loaiXe = _chuanHoaLoaiXe(
        data.get("loaiXe", "").strip()
    )

    hangXe = data.get(
        "hangXe", ""
    ).strip()

    tinhTrang = data.get(
        "tinhTrangBanDau", ""
    ).strip()

    yeuCau = data.get(
        "yeuCauSuaChua", ""
    ).strip()

    danhSachLoi = _layDanhSachLoi(data)

    # kiem tra xem du lieu co bi thieu hay khong hop le khong
    if not all([
        hoTen, sdt, bienSo,
        loaiXe, tinhTrang
    ]):
        return False, (
            "Vui lòng nhập đầy đủ thông tin bắt buộc!"
        )

    if not sdt.isascii() or not sdt.isdigit():
        return False, "Số điện thoại không hợp lệ!"

    if not 10 <= len(sdt) <= 15:
        return False, "Số điện thoại không hợp lệ!"

    if (
        len(hoTen) > 100
        or len(bienSo) > 20
        or len(diaChi) > 255
        or len(hangXe) > 100
    ):
        return False, "Thông tin vượt quá độ dài cho phép!"

    if danhSachLoi is None:
        return False, "Danh sách lỗi không hợp lệ!"

    if not danhSachLoi:
        return False, (
            "Vui lòng thêm ít nhất một lỗi tiếp nhận!"
        )

    try:
        maNV = int(maNV)

    except (TypeError, ValueError):
        return False, "Nhân viên tiếp nhận không hợp lệ!"

    try:
        db.session.rollback()

        config = dao.getConfig(forUpdate=True)

        now = datetime.now(
            timezone(timedelta(hours=7))
        ).replace(tzinfo=None)

        soXeHomNay = dao.countToday(now.date())

        if soXeHomNay >= config.gioiHanXe:
            raise ValueError(
                "Đã đạt giới hạn tiếp nhận xe trong ngày!"
            )

        #kiem tra nhan vien ton tai khong
        nhanVien = db.session.get(
            NhanVien,
            maNV
        )

        if nhanVien is None:
            raise ValueError(
                "Không tìm thấy nhân viên tiếp nhận!"
            )

        #doi chieu danh muc loi
        chiTietLoiList = []

        for item in danhSachLoi:
            loiHong = dao.getLoiByName(
                item["nhomLoi"],
                item["tenLoi"]
            )

            if loiHong is None:
                raise ValueError(
                    "Lỗi không tồn tại trong danh mục: "
                    + item["tenLoi"]
                )

            chiTietLoiList.append(
                ChiTietLoiTiepNhan(
                    maLoi=loiHong.maLoi,
                    moTaCuThe=(
                        item["moTaCuThe"] or None
                    )
                )
            )

        #tra cuu khach hang va phuong tien
        xe = dao.getByBienSo(bienSo)

        if xe is not None:
            khachHang = xe.khachHang

            if khachHang.soDienThoai != sdt:
                raise ValueError(
                    "Phương tiện đã thuộc khách hàng khác!"
                )

            if khachHang.hoTen.strip().casefold() != hoTen.casefold():
                raise ValueError(
                    "Tên khách hàng không khớp hồ sơ xe!"
                )

            if xe.loaiXe != loaiXe:
                raise ValueError(
                    "Loại xe không khớp dữ liệu đã lưu!"
                )

        else:
            khachHang = dao.getBySDT(sdt)

            if khachHang is None:
                khachHang = KhachHang(
                    hoTen=hoTen,
                    soDienThoai=sdt,
                    diaChi=diaChi or None
                )

                dao.addKhachHang(khachHang)

            elif khachHang.hoTen.strip().casefold() != hoTen.casefold():
                raise ValueError(
                    "Tên khách hàng không khớp số điện thoại!"
                )

            xe = Xe(
                bienSoXe=bienSo,
                loaiXe=loaiXe,
                hangXe=hangXe or None,
                maKH=khachHang.maKH
            )

            dao.addXe(xe)

        #tao phieu tiep nhan
        phieu = PhieuTiepNhan(
            ngayTiepNhan=now,
            tinhTrangBanDau=tinhTrang,
            yeuCauSuaChua=yeuCau or None,
            trangThaiPhieu="CHO_SUA",
            maXe=xe.maXe,
            maNV=maNV
        )

        phieu.chiTietLoiList.extend(
            chiTietLoiList
        )

        dao.addPhieu(phieu)

        maPhieu = phieu.maPhieuTN

        # Chỉ commit khi toàn bộ dữ liệu hợp lệ
        db.session.commit()

        return True, maPhieu

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()

        return False, (
            "Không thể lưu phiếu tiếp nhận. "
            "Vui lòng thử lại!"
        )


#cau hinh gioi han tiep nhan

def capNhatGioiHan(data):
    try:
        gioiHan = int(data.get("gioiHan", ""))

        if not 0 < gioiHan <= 2147483647:
            raise ValueError(
                "Giới hạn xe phải là số nguyên dương hợp lệ!"
            )

        dao.updateGioiHan(gioiHan)

        db.session.commit()

        return True, (
            "Cập nhật giới hạn xe thành công!"
        )

    except (ValueError, TypeError) as e:
        db.session.rollback()

        return False, (
            "Giới hạn xe không hợp lệ hoặc chưa có cấu hình!"
        )

    except SQLAlchemyError:
        db.session.rollback()

        return False, (
            "Không thể cập nhật giới hạn xe!"
        )

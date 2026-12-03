import json
from datetime import datetime, date

from app.dao import tiepnhanxe_dao as dao
from app.models.phieutiepnhanxe import phieuTiepNhanXe
from app.models.chitietloitiepnhan import chiTietLoiTiepNhan


def getDashBoard():
    listPhieu = dao.getAll()
    config = dao.getConfig()

    return {
        "tongPhieu": len(listPhieu),
        "soXeHomNay": dao.countToday(),
        "gioiHan": config.gioiHanXe,
        "soPhieuCho": sum(
            1 for p in listPhieu
            if p.trangThai == "Chờ sửa chữa"
        )
    }


def getByID(id):
    return dao.getById(id)


def getAll():
    return dao.getAll()


def getConfig():
    return dao.getConfig()


def traCuuKhachHang(sdt):
    if not sdt:
        return None

    return dao.getBySDT(sdt.strip())


def traCuuPhuongTien(bienSo):
    if not bienSo:
        return None

    return dao.getByBienSo(bienSo.strip().upper())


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

        nhomLoi = str(loi.get("nhomLoi", "")).strip()
        tenLoi = str(loi.get("tenLoi", "")).strip()
        moTa = str(loi.get("moTaChiTiet", "")).strip()

        if not nhomLoi or not tenLoi:
            return None

        ketQua.append({
            "nhomLoi": nhomLoi,
            "tenLoi": tenLoi,
            "moTaChiTiet": moTa
        })

    return ketQua


def lapPhieu(data, maNV=None):
    hoTen = data.get("hoTenKhachHang", "").strip()
    sdt = data.get("sdtKhachHang", "").strip()
    diaChi = data.get("diaChiKhachHang", "").strip()
    bienSoXe = data.get("bienSoXe", "").strip().upper()
    loaiXe = data.get("loaiXe", "").strip()
    hangXe = data.get("hangXe", "").strip()
    yeuCau = data.get("yeuCauSuaChua", "").strip()

    danhSachLoi = _layDanhSachLoi(data)

    if not all([hoTen, sdt, bienSoXe, loaiXe]):
        return False, "Vui lòng nhập đầy đủ thông tin khách hàng và phương tiện!"

    if not sdt.isdigit() or not (10 <= len(sdt) <= 15):
        return False, "Số điện thoại không hợp lệ!"

    if danhSachLoi is None:
        return False, "Danh sách lỗi không hợp lệ!"

    if not danhSachLoi:
        return False, "Vui lòng thêm ít nhất một lỗi tiếp nhận!"

    config = dao.getConfig()
    soXeHomNay = dao.countToday()

    if soXeHomNay >= config.gioiHanXe:
        return False, "Đã đạt giới hạn tiếp nhận xe trong ngày!"

    ngayHienTai = date.today()
    maPhieu = (
        f"TN-{ngayHienTai.strftime('%Y%m%d')}-"
        f"{soXeHomNay + 1:04d}"
    )

    # Tránh trùng mã nếu có phiếu đã bị xóa.
    while dao.getByMaPhieu(maPhieu):
        soXeHomNay += 1
        maPhieu = (
            f"TN-{ngayHienTai.strftime('%Y%m%d')}-"
            f"{soXeHomNay + 1:04d}"
        )

    moTaTongHop = "; ".join(
        loi["tenLoi"] for loi in danhSachLoi
    )

    phieu = phieuTiepNhanXe(
        maPhieu=maPhieu,
        hoTenKhachHang=hoTen,
        sdtKhachHang=sdt,
        diaChiKhachHang=diaChi,
        bienSoXe=bienSoXe,
        loaiXe=loaiXe,
        hangXe=hangXe,
        moTaTinhTrangXe=moTaTongHop,
        yeuCauSuaChua=yeuCau,
        ngayTiepNhanXe=datetime.now(),
        trangThai="Chờ sửa chữa",
        maNhanVien=maNV
    )

    for loi in danhSachLoi:
        chiTiet = chiTietLoiTiepNhan(
            nhomLoi=loi["nhomLoi"],
            tenLoi=loi["tenLoi"],
            moTaChiTiet=loi["moTaChiTiet"]
        )
        phieu.chiTietLoi.append(chiTiet)

    try:
        dao.addPhieu(phieu)
        return True, maPhieu
    except Exception:
        return False, "Không thể lưu phiếu. Vui lòng kiểm tra dữ liệu!"


def chinhSuaPhieu(phieu, data):
    if phieu is None:
        return False, "Không tìm thấy phiếu tiếp nhận!"

    hoTen = data.get("hoTenKhachHang", "").strip()
    sdt = data.get("sdtKhachHang", data.get("sdt", "")).strip()
    bienSoXe = data.get("bienSoXe", "").strip().upper()
    loaiXe = data.get("loaiXe", "").strip()
    hangXe = data.get("hangXe", "").strip()
    moTa = data.get("moTaTinhTrangXe", data.get("moTa", "")).strip()
    trangThai = data.get("trangThai", "").strip()

    if not all([hoTen, sdt, bienSoXe, loaiXe, moTa, trangThai]):
        return False, "Vui lòng nhập đầy đủ thông tin!"

    if not sdt.isdigit() or not (10 <= len(sdt) <= 15):
        return False, "Số điện thoại không hợp lệ!"

    phieu.hoTenKhachHang = hoTen
    phieu.sdtKhachHang = sdt
    phieu.bienSoXe = bienSoXe
    phieu.loaiXe = loaiXe
    phieu.hangXe = hangXe
    phieu.moTaTinhTrangXe = moTa
    phieu.trangThai = trangThai

    try:
        dao.updatePhieu(phieu)
        return True, "Cập nhật phiếu thành công."
    except Exception:
        return False, "Không thể cập nhật phiếu!"


def xoaPhieu(phieu):
    if phieu is None:
        return False

    try:
        dao.deletePhieu(phieu)
        return True
    except Exception:
        return False


def capNhatGioiHan(data):
    try:
        gioiHan = int(data.get("gioiHan", 30))

        if gioiHan <= 0:
            return False, "Giới hạn xe phải lớn hơn 0!"

        dao.updateGioiHan(gioiHan)
        return True, "Cập nhật giới hạn xe thành công."

    except (ValueError, TypeError):
        return False, "Giới hạn xe phải là số nguyên dương!"
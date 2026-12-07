from datetime import datetime, timedelta

from app.dao import baocao_dao

#kiem tra va chuan hoa khoang thoi gian thong ke
def xuLyKhoangThoiGian(tuNgay, denNgay):
    #kiem tra da nhap day du chua
    if not tuNgay or not denNgay:
        raise ValueError(
            "Vui lòng nhập đầy đủ khoảng thời gian thống kê."
        )
    try:
        batDau = datetime.strptime(tuNgay, "%Y-%m-%d")
        ketThuc = datetime.strptime(denNgay, "%Y-%m-%d")
    except ValueError:
        raise ValueError(
            "Ngày thống kê không hợp lệ."
        )

    if batDau > ketThuc:
        raise ValueError(
            "'Từ ngày' không được lớn hơn 'Đến ngày'."
        )

    ketThuc = ketThuc + timedelta(days=1)
    return batDau, ketThuc

#thong ke ty le cac loai xe
def thongKeLoaiXe(tuNgay, denNgay):
    batDau, ketThuc = xuLyKhoangThoiGian(tuNgay, denNgay)

    duLieu = baocao_dao.thongKeLoaiXe(batDau, ketThuc)
    tongLuot = sum(soLuot for loaiXe, soLuot in duLieu)

    ketQua = []

    for loaiXe, soLuot in duLieu:
        tyLe = (
            round(soLuot / tongLuot * 100, 2)
            if tongLuot > 0 else 0
        )

        ketQua.append({
            "loaiXe": loaiXe,
            "soLuot": soLuot,
            "tyLe": tyLe
        })

    return {
        "tongLuot": tongLuot,
        "chiTiet": ketQua
    }

#thong ke va xep hang cac nhom loi
def thongKeNhomLoi(tuNgay, denNgay):
    batDau, ketThuc = xuLyKhoangThoiGian(tuNgay, denNgay)
    duLieu = baocao_dao.thongKeNhomLoi(batDau, ketThuc)
    tongLuot = sum(soLuot for nhomLoi, soLuot in duLieu)

    ketQua = []
    hang = 0
    soLuotTruoc = None

    for viTri, (nhomLoi, soLuot) in enumerate(duLieu, start=1):
        if soLuot != soLuotTruoc:
            hang = viTri

        ketQua.append({
            "hang": hang,
            "nhomLoi": nhomLoi,
            "soLuot": soLuot
        })

        soLuotTruoc = soLuot

    return {
        "tongLuot": tongLuot,
        "chiTiet": ketQua
    }
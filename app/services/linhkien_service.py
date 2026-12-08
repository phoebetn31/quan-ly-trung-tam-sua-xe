from decimal import Decimal, InvalidOperation
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.catalog import LinhKien
from app.dao import linhkien_dao as dao


TRANG_THAI_HOP_LE = (
    "DANG_SU_DUNG",
    "NGUNG_SU_DUNG"
)

# Lay danh sach linh kien
def getDanhSach(tuKhoa="", trangThai="", page=1, perPage=10):

    if trangThai and trangThai not in TRANG_THAI_HOP_LE:
        raise ValueError("Trạng thái linh kiện không hợp lệ.")

    return dao.getDanhSach(
        tuKhoa, trangThai, page, perPage
    )

# Kiem tra du lieu linh kien
def kiemTraThongTin(data):

    tenLK = data.get("tenLK", "").strip()
    loaiLK = data.get("loaiLK", "").strip()
    donViTinh = data.get("donViTinh", "").strip()
    moTa = data.get("moTa", "").strip()

    if not tenLK:
        raise ValueError("Tên linh kiện không được để trống.")

    if len(tenLK) > 150:
        raise ValueError("Tên linh kiện tối đa 150 ký tự.")

    if not loaiLK:
        raise ValueError("Loại linh kiện không được để trống.")

    if len(loaiLK) > 100:
        raise ValueError("Loại linh kiện tối đa 100 ký tự.")

    if not donViTinh:
        raise ValueError("Đơn vị tính không được để trống.")

    if len(donViTinh) > 30:
        raise ValueError("Đơn vị tính tối đa 30 ký tự.")

    return {
        "tenLK": tenLK,
        "loaiLK": loaiLK,
        "donViTinh": donViTinh,
        "moTa": moTa or None
    }

#Them linh kien
def themLinhKien(data):
    try:

        thongTin = kiemTraThongTin(data)

        linhKien = LinhKien(
            **thongTin,
            donGia=None,
            trangThai="DANG_SU_DUNG"
        )

        dao.add(linhKien)

        db.session.commit()

        return True, "Thêm linh kiện thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể thêm linh kiện!"

#Cap nhat thong tin linh kien
def capNhatLinhKien(maLK, data):
    try:

        thongTin = kiemTraThongTin(data)

        linhKien = dao.getById(
            maLK, forUpdate=True
        )

        if linhKien is None:
            raise ValueError("Linh kiện không tồn tại.")

        linhKien.tenLK = thongTin["tenLK"]
        linhKien.loaiLK = thongTin["loaiLK"]
        linhKien.donViTinh = thongTin["donViTinh"]
        linhKien.moTa = thongTin["moTa"]

        db.session.commit()

        return True, "Cập nhật linh kiện thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể cập nhật linh kiện!"

#Thay doi trang thai linh kien
def doiTrangThai(maLK, trangThai):
    try:

        if trangThai not in TRANG_THAI_HOP_LE:
            raise ValueError("Trạng thái không hợp lệ.")

        linhKien = dao.getById(
            maLK, forUpdate=True
        )

        if linhKien is None:
            raise ValueError("Linh kiện không tồn tại.")

        linhKien.trangThai = trangThai

        db.session.commit()

        return True, "Cập nhật trạng thái thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể thay đổi trạng thái!"

#Xoa linh kien
def xoaLinhKien(maLK):
    try:

        linhKien = dao.getById(
            maLK, forUpdate=True
        )

        if linhKien is None:
            raise ValueError("Linh kiện không tồn tại.")

        if dao.daPhatSinhSuaChua(maLK):
            raise ValueError(
                "Linh kiện đã phát sinh sửa chữa. "
                "Chỉ được chuyển sang ngừng sử dụng."
            )

        dao.delete(linhKien)

        db.session.commit()

        return True, "Xóa linh kiện thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể xóa linh kiện!"

#Cap nhat don gia linh kien
def capNhatDonGia(maLK, donGia):
    try:

        try:
            gia = Decimal(str(donGia).strip())

        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("Đơn giá phải là số hợp lệ.")

        if not gia.is_finite() or gia < 0:
            raise ValueError("Đơn giá không được âm.")

        if gia > Decimal("999999999999999"):
            raise ValueError("Đơn giá vượt giới hạn cho phép.")

        if gia != gia.to_integral_value():
            raise ValueError(
                "Đơn giá phải là số nguyên theo đơn vị đồng."
            )

        linhKien = dao.getById(
            maLK, forUpdate=True
        )

        if linhKien is None:
            raise ValueError("Linh kiện không tồn tại.")

        dao.updateDonGia(linhKien, gia)

        db.session.commit()

        return True, "Cập nhật đơn giá thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể cập nhật đơn giá!"
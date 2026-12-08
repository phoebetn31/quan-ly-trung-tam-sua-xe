
from datetime import datetime, timedelta, timezone

from werkzeug.security import check_password_hash, generate_password_hash
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.dao import taikhoan_dao as dao
from app.models.auth import TaiKhoan, NhanVien


# ham cu, tam giu de tuong thich
def getTaiKhoan():
    return dao.getAll()


# lay tai khoan theo khoa chinh
def getById(maTK):
    return dao.getById(maTK)


# xac thuc dang nhap
def dangNhap(username, password):

    username = username.strip()

    if not username or not password:
        return None, "Vui lòng nhập tài khoản và mật khẩu!"

    try:
        taiKhoan = dao.getByUsername(
            username,
            forUpdate=True
        )

        if taiKhoan is None:
            db.session.rollback()

            return None, (
                "Tài khoản hoặc mật khẩu không chính xác!"
            )

        # kiem tra tai khoan bi khoa boi Admin
        if taiKhoan.trangThai == "BI_KHOA":
            db.session.rollback()

            return None, "Tài khoản đã bị khóa!"

        now = datetime.now(
            timezone(timedelta(hours=7))
        ).replace(tzinfo=None)

        # kiem tra khoa dang nhap tam thoi
        if taiKhoan.khoaDen is not None:

            if now < taiKhoan.khoaDen:
                db.session.rollback()

                return None, (
                    "Tài khoản đang bị khóa tạm thời. "
                    "Vui lòng thử lại sau!"
                )

            # het thoi gian khoa
            taiKhoan.khoaDen = None
            taiKhoan.soLanDangNhapSai = 0

        # kiem tra mat khau
        if not check_password_hash(
            taiKhoan.matKhauHash,
            password
        ):

            taiKhoan.soLanDangNhapSai += 1

            if taiKhoan.soLanDangNhapSai >= 3:

                taiKhoan.khoaDen = now + timedelta(
                    minutes=5
                )

                db.session.commit()

                return None, (
                    "Đăng nhập sai 3 lần liên tiếp. "
                    "Tài khoản bị khóa tạm thời trong 5 phút!"
                )

            db.session.commit()

            return None, (
                "Tài khoản hoặc mật khẩu không chính xác!"
            )

        # dang nhap thanh cong
        taiKhoan.soLanDangNhapSai = 0
        taiKhoan.khoaDen = None

        db.session.commit()

        return taiKhoan, None

    except SQLAlchemyError:
        db.session.rollback()

        return None, (
            "Không thể xác thực tài khoản. "
            "Vui lòng thử lại!"
        )

# Trang thai tai khoan hop le
TRANG_THAI_HOP_LE = (
    "HOAT_DONG",
    "BI_KHOA"
)


# CF02 - Lay danh sach tai khoan
def getDanhSach(
    keyword="", maVaiTro=None,
    trangThai="", page=1, perPage=10
):
    if trangThai and trangThai not in TRANG_THAI_HOP_LE:
        raise ValueError("Trạng thái không hợp lệ.")

    return dao.getDanhSach(
        keyword.strip(),
        maVaiTro,
        trangThai,
        page,
        perPage
    )


# Lay danh sach vai tro
def getVaiTro():
    return dao.getVaiTro()


# Kiem tra thong tin tai khoan
def kiemTraThongTin(data, maTK=None):

    hoTen = data.get("hoTen", "").strip()
    email = data.get("email", "").strip()
    soDienThoai = data.get("soDienThoai", "").strip()
    tenDangNhap = data.get("tenDangNhap", "").strip()

    if not hoTen or len(hoTen) > 100:
        raise ValueError(
            "Họ tên không hợp lệ."
        )

    if not soDienThoai or len(soDienThoai) > 15:
        raise ValueError(
            "Số điện thoại không hợp lệ."
        )

    if not soDienThoai.isascii() or not soDienThoai.isdigit():
        raise ValueError(
            "Số điện thoại chỉ được chứa chữ số."
        )

    if email and (
        len(email) > 254
        or email.count("@") != 1
        or not all(email.split("@"))
        or any(c.isspace() for c in email)
    ):
        raise ValueError(
            "Email không hợp lệ."
        )

    if not tenDangNhap or len(tenDangNhap) > 50:
        raise ValueError(
            "Tên đăng nhập không hợp lệ."
        )

    if any(c.isspace() for c in tenDangNhap):
        raise ValueError(
            "Tên đăng nhập không được chứa khoảng trắng."
        )

    taiKhoanCu = dao.getByUsername(tenDangNhap)

    if taiKhoanCu and taiKhoanCu.maTK != maTK:
        raise ValueError(
            "Tên đăng nhập đã tồn tại."
        )

    try:
        maVaiTro = int(data.get("maVaiTro", ""))
    except (ValueError, TypeError):
        raise ValueError(
            "Vui lòng chọn vai trò hợp lệ."
        )

    vaiTro = dao.getVaiTroById(maVaiTro)

    if vaiTro is None:
        raise ValueError(
            "Vai trò không tồn tại."
        )

    return {
        "hoTen": hoTen,
        "email": email or None,
        "soDienThoai": soDienThoai,
        "tenDangNhap": tenDangNhap,
        "maVaiTro": maVaiTro
    }


# Kiem tra mat khau
def kiemTraMatKhau(matKhau):
    if not matKhau or len(matKhau) < 6:
        raise ValueError(
            "Mật khẩu phải có ít nhất 6 ký tự."
        )

    if len(matKhau) > 128:
        raise ValueError(
            "Mật khẩu tối đa 128 ký tự."
        )


# CF02 - Them tai khoan
def themTaiKhoan(data):
    try:
        thongTin = kiemTraThongTin(data)

        matKhau = data.get("matKhau", "")

        kiemTraMatKhau(matKhau)

        nhanVien = NhanVien(
            hoTen=thongTin["hoTen"],
            email=thongTin["email"],
            soDienThoai=thongTin["soDienThoai"]
        )

        dao.add(nhanVien)

        taiKhoan = TaiKhoan(
            tenDangNhap=thongTin["tenDangNhap"],
            matKhauHash=generate_password_hash(matKhau),
            maNV=nhanVien.maNV,
            maVaiTro=thongTin["maVaiTro"],
            trangThai="HOAT_DONG",
            soLanDangNhapSai=0
        )

        dao.add(taiKhoan)

        db.session.commit()

        return True, "Tạo tài khoản thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể tạo tài khoản!"


# CF02 - Cap nhat tai khoan
def capNhatTaiKhoan(maTK, data, maTKHienTai):
    try:
        taiKhoan = dao.getForUpdate(maTK)

        if taiKhoan is None:
            raise ValueError(
                "Tài khoản không tồn tại."
            )

        thongTin = kiemTraThongTin(data, maTK)

        # Khong tu thay doi vai tro cua minh
        if (
            maTK == maTKHienTai
            and thongTin["maVaiTro"] != taiKhoan.maVaiTro
        ):
            raise ValueError(
                "Không thể tự thay đổi vai trò của mình."
            )

        taiKhoan.tenDangNhap = thongTin["tenDangNhap"]
        taiKhoan.maVaiTro = thongTin["maVaiTro"]

        taiKhoan.nhanVien.hoTen = thongTin["hoTen"]
        taiKhoan.nhanVien.email = thongTin["email"]
        taiKhoan.nhanVien.soDienThoai = (
            thongTin["soDienThoai"]
        )

        # Chi doi mat khau khi co nhap mat khau moi
        matKhau = data.get("matKhau", "")

        if matKhau:
            kiemTraMatKhau(matKhau)

            taiKhoan.matKhauHash = (
                generate_password_hash(matKhau)
            )

            taiKhoan.soLanDangNhapSai = 0
            taiKhoan.khoaDen = None

        db.session.commit()

        return True, "Cập nhật tài khoản thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể cập nhật tài khoản!"


# CF02 - Khoa va mo khoa tai khoan
def doiTrangThai(maTK, trangThai, maTKHienTai):
    try:
        if trangThai not in TRANG_THAI_HOP_LE:
            raise ValueError(
                "Trạng thái tài khoản không hợp lệ."
            )

        if maTK == maTKHienTai and trangThai == "BI_KHOA":
            raise ValueError(
                "Không thể tự khóa tài khoản đang đăng nhập."
            )

        taiKhoan = dao.getForUpdate(maTK)

        if taiKhoan is None:
            raise ValueError(
                "Tài khoản không tồn tại."
            )

        taiKhoan.trangThai = trangThai

        if trangThai == "HOAT_DONG":
            taiKhoan.soLanDangNhapSai = 0
            taiKhoan.khoaDen = None

        db.session.commit()

        return True, "Cập nhật trạng thái thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)

    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể cập nhật trạng thái!"
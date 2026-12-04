
from datetime import datetime, timedelta, timezone

from werkzeug.security import check_password_hash
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.dao import taikhoan_dao as dao


# ham cu, tam giu de tuong thich
def getTaiKhoan():
    return dao.get_taikhoans()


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

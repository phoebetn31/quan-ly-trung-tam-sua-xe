
from flask import Flask
from pathlib import Path
from flask_login import current_user
from config import Config

from app.menu import get_menu_items
from app.permissions import get_user_permissions
from app.extensions import login_manager, db
from app.services import taikhoan_service as tk
from app.error_handlers import register_error_handlers


def create_app():
    app = Flask(__name__, instance_relative_config=True)

    # === Nap cau hinh ung dung ===
    app.config.from_object(Config)

    # === Duong dan JSON nhan vien cu ===
    # Tam giu de tuong thich trong qua trinh tich hop
    app.config["EMPLOYEE_DATA_PATH"] = str(
        Path(app.instance_path) / "nhanvien.json"
    )

    # === Khoi tao cac extensions ===
    db.init_app(app)

    # Dang ky toan bo Models ORM
    from app import models

    login_manager.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message = "Vui lòng đăng nhập!"
    login_manager.login_message_category = "warning"

    # === Tai nguoi dung tu MySQL ===
    @login_manager.user_loader
    def load_user(user_id):
        try:
            maTK = int(user_id)
        except (ValueError, TypeError):
            return None

        taiKhoan = tk.getById(maTK)

        if taiKhoan is None:
            return None

        if not taiKhoan.is_active:
            return None

        return taiKhoan

    # === Du lieu giao dien dung chung ===
    @app.context_processor
    def inject_global_data():

        if not current_user.is_authenticated:
            return {
                "menu_items": [],
                "user_info": None,
                "user_permissions": []
            }

        vai_tro = current_user.vaiTro

        user_info = {
            "maTK": current_user.maTK,
            "tenDangNhap": current_user.tenDangNhap,
            "hoTen": current_user.nhanVien.hoTen,
            "vaiTro": vai_tro.tenVaiTro
        }

        user_permissions = sorted(
            get_user_permissions()
        )

        return {
            "menu_items": get_menu_items(),
            "user_info": user_info,
            "user_permissions": user_permissions
        }

    # === Dang ky Blueprint ===
    from app.routes.auth import bp as auth_bp
    from app.routes.admin import bp as admin_bp
    from app.routes.quanly import bp as quanly_bp
    from app.routes.tiepnhanxe import bp as tiepnhanxe_bp
    from app.routes.suachua import bp as suachua_bp
    from app.routes.baocao import bp as baocao_bp
    from app.routes.cauhinh import bp as cauhinh_bp
    from app.routes.thungan import bp as thungan_bp
    from app.routes.linhkien import bp as linhkien_bp

    app.register_blueprint(auth_bp)

    app.register_blueprint(
        admin_bp,
        url_prefix="/admin"
    )

    app.register_blueprint(
        quanly_bp,
        url_prefix="/quanly"
    )

    app.register_blueprint(
        tiepnhanxe_bp,
        url_prefix="/tiepnhan"
    )

    app.register_blueprint(
        suachua_bp,
        url_prefix="/suachua"
    )

    app.register_blueprint(
        baocao_bp,
        url_prefix="/baocao"
    )

    app.register_blueprint(
        cauhinh_bp,
        url_prefix="/cauhinh"
    )

    app.register_blueprint(
        thungan_bp,
        url_prefix="/thungan"
    )

    app.register_blueprint(
        linhkien_bp,
        url_prefix="/linhkien"
    )

    # === Dang ky xu ly loi dung chung ===
    register_error_handlers(app)

    return app

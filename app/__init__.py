from flask import Flask
from app.extensions import login_manager, db
from config import Config
from app.services import taikhoan_service as tk


def create_app():
    app = Flask(__name__, instance_relative_config=True)

    # === Nạp cấu hình ứng dụng ===
    app.config.from_object(Config)


    # === Khởi tạo các extensions ===
    db.init_app(app)

    # Dang ky toan bo Models ORM
    from app import models

    login_manager.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message = "Vui lòng đăng nhập!"
    login_manager.login_message_category = "warning"

    # tai nguoi dung tu MySQL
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

    # === Đăng ký Blueprint ===
    from app.routes.auth import bp as auth_bp
    from app.routes.admin import bp as admin_bp
    from app.routes.quanly import bp as quanly_bp
    from app.routes.tiepnhanxe import bp as tiepnhanxe_bp
    from app.routes.suachua import bp as suachua_bp
    from app.routes.thungan import bp as thungan_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(quanly_bp, url_prefix="/quanly")
    app.register_blueprint(tiepnhanxe_bp, url_prefix="/tiepnhan")
    app.register_blueprint(suachua_bp, url_prefix="/suachua")
    app.register_blueprint(thungan_bp, url_prefix="/thungan")

    return app
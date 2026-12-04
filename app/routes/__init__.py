from app.routes.admin import bp as admin_bp
from app.routes.quanly import bp as quanly_bp
from app.routes.auth import bp as auth_bp
from app.routes.suachua import bp as suachua_bp

def init_app(app):
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(quanly_bp, url_prefix='/quanly')
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(suachua_bp, url_prefix='/suachua')
from functools import wraps

from flask import abort
from flask_login import current_user, login_required


# Lay danh sach quyen cua nguoi dung
def get_user_permissions():
    if not current_user.is_authenticated:
        return set()

    if current_user.vaiTro is None:
        return set()

    return {
        quyen.tenQuyen
        for quyen in current_user.vaiTro.quyenList
    }


# Kiem tra vai tro va quyen truy cap
def permission_required(*permissions, role=None):

    def decorator(func):

        @wraps(func)
        @login_required
        def wrapper(*args, **kwargs):

            vai_tro = current_user.vaiTro

            if vai_tro is None:
                abort(403)

            # Kiem tra vai tro neu co yeu cau
            if role is not None:
                if vai_tro.tenVaiTro != role:
                    abort(403)

            # Lay quyen thuc te tu MySQL
            user_permissions = get_user_permissions()

            # Phai co day du cac quyen yeu cau
            if not set(permissions).issubset(
                user_permissions
            ):
                abort(403)

            return func(*args, **kwargs)

        return wrapper

    return decorator
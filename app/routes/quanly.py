from flask import Blueprint, render_template
from app.permissions import permission_required


bp = Blueprint("quanly", __name__)


# Trang chu quan ly
@bp.route("/")
@permission_required("CF01", role="Quản lý")
def index():
    return render_template("manager/index.html")
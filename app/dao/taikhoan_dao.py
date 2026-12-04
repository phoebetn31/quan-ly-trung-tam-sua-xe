
import json
from pathlib import Path
from flask import current_app

from app.extensions import db
from app.models.auth import TaiKhoan


# doc du lieu JSON cu
def data_path():
    return Path(current_app.instance_path) / "taikhoan.json"


def load_taikhoans():
    with open(data_path(), encoding="utf-8") as f:
        return json.load(f)


def get_taikhoans():
    return load_taikhoans()


# truy van tai khoan tu MySQL
def getByUsername(username, forUpdate=False):
    query = TaiKhoan.query.filter_by(
        tenDangNhap=username
    )

    if forUpdate:
        query = query.with_for_update()

    return query.first()


def getById(maTK):
    return db.session.get(TaiKhoan, maTK)


def getAll():
    return TaiKhoan.query.all()

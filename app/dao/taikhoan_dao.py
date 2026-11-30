import json
from pathlib import Path
from flask import current_app


def data_path():
    return Path(current_app.instance_path) / "taikhoan.json"


def load_taikhoans():
    with open(data_path(), encoding="utf-8") as f:
        return json.load(f)


def get_taikhoans():
    return load_taikhoans()
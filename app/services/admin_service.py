
import json
from pathlib import Path
from flask import current_app
from werkzeug.security import generate_password_hash, check_password_hash


# === Đường dẫn cấu hình ===
def getConfigPath():
    return Path(current_app.instance_path) / "cauhinh.json"


# === Cấu hình mặc định ===
def defaultConfig():
    return {
        "tenTrungTam": "GARAGE MANAGEMENT",
        "diaChi": "",
        "soDienThoai": "",
        "vat": 10,
        "gioiHanXeNgay": 30
    }


# === Đọc cấu hình ===
def getCauHinh():
    path = getConfigPath()

    if not path.exists():
        saveCauHinh(defaultConfig())

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, dict):
            return data

        return defaultConfig()

    except (json.JSONDecodeError, OSError):
        saveCauHinh(defaultConfig())
        return defaultConfig()


# === Lưu cấu hình ===
def saveCauHinh(data):
    path = getConfigPath()
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    return True


# ==================================================
#                 QUẢN LÝ TÀI KHOẢN
# ==================================================

# === Đường dẫn tài khoản ===
def getTaiKhoanPath():
    return Path(current_app.instance_path) / "taikhoan.json"


# === Đọc danh sách tài khoản ===
def getTaiKhoan():
    path = getTaiKhoanPath()

    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w", encoding="utf-8") as file:
            json.dump([], file, ensure_ascii=False, indent=4)

        return []

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        return []


# === Lưu danh sách tài khoản ===
def saveTaiKhoan(data):
    path = getTaiKhoanPath()
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    return True


# === Tìm tài khoản theo mã ===
def getTaiKhoanByMa(maTK):
    for tk in getTaiKhoan():
        if tk.get("maTK") == maTK:
            return tk

    return None


# === Tìm tài khoản theo tên đăng nhập ===
def getTaiKhoanByUsername(tenDangNhap):
    tenDangNhap = tenDangNhap.strip().lower()

    for tk in getTaiKhoan():
        if str(tk.get("tenDangNhap", "")).lower() == tenDangNhap:
            return tk

    return None


# === Thêm tài khoản ===
def addTaiKhoan(data):
    taiKhoans = getTaiKhoan()

    maTK = data.get("maTK", "").strip()
    tenDangNhap = data.get("tenDangNhap", "").strip()

    # Kiểm tra mã tài khoản trùng
    if getTaiKhoanByMa(maTK):
        return False

    # Kiểm tra tên đăng nhập trùng
    if getTaiKhoanByUsername(tenDangNhap):
        return False

    # Hash mật khẩu trước khi lưu
    data["matKhau"] = generate_password_hash(data["matKhau"])

    taiKhoans.append(data)

    return saveTaiKhoan(taiKhoans)


# === Kiểm tra mật khẩu ===
def checkMatKhau(taiKhoan, matKhau):
    if not taiKhoan:
        return False

    password_hash = taiKhoan.get("matKhau", "")

    if not password_hash:
        return False

    return check_password_hash(password_hash, matKhau)


# === Cập nhật tài khoản ===
def updateTaiKhoan(maTK, data):
    taiKhoans = getTaiKhoan()

    for tk in taiKhoans:
        if tk.get("maTK") == maTK:
            tk.update(data)
            return saveTaiKhoan(taiKhoans)

    return False


# === Đổi mật khẩu ===
def updateMatKhau(maTK, matKhauMoi):
    password_hash = generate_password_hash(matKhauMoi)

    return updateTaiKhoan(
        maTK,
        {"matKhau": password_hash}
    )


# === Xóa tài khoản ===
def deleteTaiKhoan(maTK):
    taiKhoans = getTaiKhoan()

    ketQua = [
        tk for tk in taiKhoans
        if tk.get("maTK") != maTK
    ]

    if len(ketQua) == len(taiKhoans):
        return False

    return saveTaiKhoan(ketQua)


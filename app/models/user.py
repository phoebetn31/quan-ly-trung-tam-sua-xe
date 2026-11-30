from flask_login import UserMixin


class User:
    def __init__(self, data):
        self.id = data.get("maNV") or data.get("maTK")
        self.maNV = data.get("maNV", "")
        self.hoTen = data.get("hoTen", "")
        self.vaiTro = str(data.get("vaiTro", "")).strip().upper()
        self.trangThai =  data.get("trangThai", "")

    def get_id(self):
        return str(self.id)

    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return self.trangThai == "Đang hoạt động"

    @property
    def is_anonymous(self):
        return False
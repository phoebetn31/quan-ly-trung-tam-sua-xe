from datetime import datetime
from app.extensions import db


class phieuTiepNhanXe(db.Model):
    __tablename__ = "phieutiepnhanxe"

    id = db.Column(db.Integer, primary_key=True)

    maPhieu = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    hoTenKhachHang = db.Column(
        db.String(100),
        nullable=False
    )

    sdtKhachHang = db.Column(
        db.String(15),
        nullable=False
    )

    bienSoXe = db.Column(
        db.String(20),
        nullable=False
    )

    loaiXe = db.Column(
        db.String(30),
        nullable=False
    )

    hangXe = db.Column(
        db.String(50)
    )

    moTaTinhTrangXe = db.Column(
        db.Text
    )

    yeuCauSuaChua = db.Column(
        db.Text
    )

    ngayTiepNhanXe = db.Column(
        db.DateTime,
        default=datetime.now,
        nullable=False
    )

    trangThai = db.Column(
        db.String(50),
        default="Chờ sửa chữa",
        nullable=False
    )

    maNhanVien = db.Column(
        db.String(10)
    )

    chiTietLoi = db.relationship(
        "chiTietLoiTiepNhan",
        back_populates="phieu",
        cascade="all, delete-orphan"
    )

    # Tương thích với một số tên thuộc tính Service cũ
    @property
    def sdt(self):
        return self.sdtKhachHang

    @property
    def moTa(self):
        return self.moTaTinhTrangXe

    @property
    def ngayTiepNhan(self):
        return self.ngayTiepNhanXe

    @property
    def maNV(self):
        return self.maNhanVien
#file chứa các model liên quan đến tài khoản và phân quyền
from sqlalchemy import Column, Integer, String, ForeignKey, Enum, CheckConstraint, DateTime
from sqlalchemy.orm import relationship
from flask_login import UserMixin

from app.extensions import db

class NhanVien(db.Model):
    __tablename__ = 'nhan_vien'

    maNV = Column(Integer, primary_key=True, autoincrement=True)
    hoTen = Column(String(100), nullable=False)
    email = Column(String(254), nullable=True)
    soDienThoai = Column(String(15), nullable=False)

    taiKhoan = relationship(
        "TaiKhoan",
        back_populates="nhanVien",
        uselist=False
    )
    phieuTiepNhanList = relationship(
        "PhieuTiepNhan",
        back_populates="nhanVien",
    )
    phieuSuaChuaList = relationship(
        "PhieuSuaChua",
        back_populates="nhanVien"
    )
    hoaDonList = relationship(
        "HoaDon",
        back_populates="nhanVien"
    )
    thanhToanList = relationship(
        "ThanhToan",
        back_populates="nhanVien"
    )

class VaiTro(db.Model):
    __tablename__ = 'vai_tro'

    maVaiTro = Column(Integer, primary_key=True, autoincrement=True)
    tenVaiTro = Column(String(50), nullable=False, unique=True)
    moTa = Column(String(255), nullable=True)

    taiKhoanList = relationship(
        "TaiKhoan",
        back_populates="vaiTro",
    )

    quyenList = relationship(
        "Quyen",
        secondary = "vai_tro_quyen",
        back_populates="vaiTroList",
    )

class Quyen(db.Model):
    __tablename__ = 'quyen'

    maQuyen = Column(Integer, primary_key=True, autoincrement=True)
    tenQuyen = Column(String(100), nullable=False, unique=True)
    moTa = Column(String(255), nullable=True)

    vaiTroList = relationship(
        "VaiTro",
        secondary="vai_tro_quyen",
        back_populates="quyenList",
    )

class VaiTroQuyen(db.Model):
    __tablename__ = 'vai_tro_quyen'

    maVaiTro = Column(Integer,
                      ForeignKey("vai_tro.maVaiTro", name="fk_vtq_vai_tro", ondelete="CASCADE", onupdate="RESTRICT"),
                      primary_key=True,
                      autoincrement=False)
    maQuyen = Column(Integer,
                     ForeignKey("quyen.maQuyen", name="fk_vtq_quyen", ondelete="CASCADE", onupdate="RESTRICT"),
                     primary_key=True,
                     autoincrement=False)

class TaiKhoan(db.Model, UserMixin):
    __tablename__ = 'tai_khoan'

    maTK = Column(Integer, primary_key=True, autoincrement=True)
    tenDangNhap = Column(String(50), nullable=False, unique=True)
    matKhauHash = Column(String(255), nullable=False)
    trangThai = Column(Enum('HOAT_DONG', 'BI_KHOA'), nullable=False, server_default='HOAT_DONG')
    soLanDangNhapSai = Column(Integer, nullable=False, server_default='0')
    khoaDen = Column(DateTime, nullable=True)
    maNV = Column(Integer,
                  ForeignKey("nhan_vien.maNV", name="fk_tai_khoan_nhan_vien", ondelete="RESTRICT", onupdate="RESTRICT"),
                  nullable=False, unique=True)
    maVaiTro = Column(Integer,
    ForeignKey("vai_tro.maVaiTro", name="fk_tai_khoan_vai_tro", ondelete="RESTRICT", onupdate="RESTRICT"),
                      nullable=False)

    __table_args__ = (
        CheckConstraint(
          "soLanDangNhapSai >= 0", name="chk_tk_so_lan_sai"),
    )

    nhanVien = relationship(
        "NhanVien",
        back_populates="taiKhoan"
    )

    vaiTro = relationship(
        "VaiTro",
        back_populates="taiKhoanList"
    )

    def get_id(self):
        return str(self.maTK)

    @property
    def is_active(self):
        return self.trangThai == "HOAT_DONG"
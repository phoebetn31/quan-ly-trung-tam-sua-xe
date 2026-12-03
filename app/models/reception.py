#file chứa những model có liên quan đến chức năng tiếp nhận xe
from sqlalchemy import Column, Integer, String, ForeignKey, Enum, DateTime, text
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.mysql import MEDIUMTEXT, LONGTEXT

from app.extensions import db

class KhachHang(db.Model):
    __tablename__ = 'khach_hang'

    maKH = Column(Integer, primary_key=True, autoincrement=True)
    hoTen = Column(String(100), nullable=False)
    soDienThoai = Column(String(15), nullable=False)
    diaChi = Column(String(255), nullable=True)

    xeList = relationship(
        "Xe",
        back_populates="khachHang"
    )

class Xe(db.Model):
    __tablename__ = 'xe'

    maXe = Column(Integer, primary_key=True, autoincrement=True)
    bienSoXe = Column(String(20), nullable=False, unique=True)
    loaiXe = Column(Enum('O_TO', 'XE_MAY'), nullable=False)
    hangXe = Column(String(100), nullable=True)
    maKH = Column(Integer,
                  ForeignKey("khach_hang.maKH", name="fk_xe_khach_hang", ondelete="RESTRICT", onupdate="RESTRICT"),
                  nullable=False)

    khachHang = relationship(
        "KhachHang",
        back_populates="xeList"
    )
    phieuTiepNhanList = relationship(
        "PhieuTiepNhan",
        back_populates="xe"
    )

class PhieuTiepNhan(db.Model):
    __tablename__ = 'phieu_tiep_nhan'

    maPhieuTN = Column(Integer, primary_key=True, autoincrement=True)
    ngayTiepNhan = Column(DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    tinhTrangBanDau = Column(MEDIUMTEXT, nullable=False)
    yeuCauSuaChua = Column(MEDIUMTEXT, nullable=True)
    trangThaiPhieu = Column(Enum(
        'CHO_SUA',
        'DANG_SUA',
        'DA_SUA',
        'DA_THANH_TOAN'
    ), nullable=False, server_default='CHO_SUA')
    maXe = Column(Integer,
                  ForeignKey("xe.maXe", name="fk_ptn_xe", ondelete="RESTRICT", onupdate="RESTRICT"),
                  nullable=False)
    maNV = Column(Integer,
                  ForeignKey("nhan_vien.maNV", name="fk_ptn_nhan_vien", ondelete="RESTRICT", onupdate="RESTRICT"),
                  nullable=False)

    xe = relationship(
        "Xe",
        back_populates="phieuTiepNhanList"
    )
    nhanVien = relationship(
        "NhanVien",
        back_populates="phieuTiepNhanList"
    )
    chiTietLoiList = relationship(
        "ChiTietLoiTiepNhan",
        back_populates="phieuTiepNhan"
    )
    phieuSuaChua = relationship(
        "PhieuSuaChua",
        back_populates="phieuTiepNhan",
        uselist=False
    )

class ChiTietLoiTiepNhan(db.Model):
    __tablename__ = 'chi_tiet_loi_tiep_nhan'

    maCTLoi = Column(Integer, primary_key=True, autoincrement=True)
    moTaCuThe = Column(LONGTEXT, nullable=True)
    maPhieuTN = Column(Integer,
                       ForeignKey("phieu_tiep_nhan.maPhieuTN", name="fk_ctl_ptn", ondelete="RESTRICT", onupdate="RESTRICT"),
                       nullable=False)
    maLoi = Column(Integer,
                   ForeignKey("loi_hong.maLoi", name="fk_ctl_loi_hong", ondelete="RESTRICT", onupdate="RESTRICT"),
                   nullable=False)

    phieuTiepNhan = relationship(
        "PhieuTiepNhan",
        back_populates="chiTietLoiList"
    )
    loiHong = relationship(
        "LoiHong",
        back_populates="chiTietLoiList"
    )

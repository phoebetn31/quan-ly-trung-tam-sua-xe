#file này chứa các model liên quan đến chức năng sửa chữa
from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, Enum,DateTime, CheckConstraint, text
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.mysql import LONGTEXT

from app.extensions import db

class PhieuSuaChua(db.Model):
    __tablename__ = "phieu_sua_chua"

    maPhieuSC = Column(Integer, primary_key=True, autoincrement=True)
    ngaySuaChua = Column(DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    ketQuaKiemTra = Column(LONGTEXT, nullable=False)
    tienCongSC = Column(Numeric(15, 0), nullable=False)
    trangThaiPhieu = Column(Enum(
        'CHUA_HOAN_THANH',
        'DA_HOAN_THANH'
    ), nullable=False, server_default='CHUA_HOAN_THANH')
    maPhieuTN = Column(Integer,
                       ForeignKey("phieu_tiep_nhan.maPhieuTN", name="fk_psc_ptn", onupdate="RESTRICT", ondelete="RESTRICT")
                       , unique=True, nullable=False)
    maNV = Column(Integer,
                  ForeignKey("nhan_vien.maNV", name="fk_psc_nhan_vien", onupdate="RESTRICT", ondelete="RESTRICT"),
                  nullable=False)

    __table_args__ = (
        CheckConstraint('tienCongSC >= 0', name="chk_psc_tien_cong"),
    )

    phieuTiepNhan = relationship(
        "PhieuTiepNhan",
        back_populates="phieuSuaChua",
    )
    nhanVien = relationship(
        "NhanVien",
        back_populates="phieuSuaChuaList",
    )
    chiTietSuaChuaList = relationship(
        "ChiTietSuaChua",
        back_populates="phieuSuaChua",
    )
    chiTietLinhKienList = relationship(
        "ChiTietLinhKien",
        back_populates="phieuSuaChua",
    )
    hoaDon = relationship(
        "HoaDon",
        back_populates="phieuSuaChua",
        uselist=False
    )

class ChiTietSuaChua(db.Model):
    __tablename__ = "chi_tiet_sua_chua"

    maCTSC = Column(Integer, primary_key=True, autoincrement=True)
    tenHangMuc = Column(String(150), nullable=False)
    moTaCongViec = Column(LONGTEXT, nullable=True)
    tienCong = Column(Numeric(15,0), nullable=False)
    maPhieuSC = Column(Integer,
                       ForeignKey("phieu_sua_chua.maPhieuSC", name="fk_ctsc_psc", ondelete="RESTRICT", onupdate="RESTRICT")
                       ,nullable=False)

    __table_args__ = (
        CheckConstraint('tienCong >= 0', name="chk_ctsc_tien_cong"),
    )

    phieuSuaChua = relationship(
        "PhieuSuaChua",
        back_populates="chiTietSuaChuaList",
    )

class ChiTietLinhKien(db.Model):
    __tablename__ = "chi_tiet_linh_kien"

    maCTLK = Column(Integer, primary_key=True, autoincrement=True)
    soLuongLinhKien = Column(Integer, nullable=False)
    donGiaLinhKien = Column(Numeric(15,0), nullable=False)
    maLK = Column(Integer,
                  ForeignKey("linh_kien.maLK", name="fk_ctlk_linh_kien", ondelete="RESTRICT", onupdate="RESTRICT"),
                  nullable=False)
    maPhieuSC = Column(Integer,
                       ForeignKey("phieu_sua_chua.maPhieuSC", name="fk_ctlk_psc", ondelete="RESTRICT", onupdate="RESTRICT"),
                       nullable=False)

    __table_args__ = (
        CheckConstraint("donGiaLinhKien >= 0", name="chk_ctlk_don_gia"),
        CheckConstraint("soLuongLinhKien > 0", name="chk_ctlk_so_luong"),
    )

    phieuSuaChua = relationship(
        "PhieuSuaChua",
        back_populates="chiTietLinhKienList",
    )
    linhKien = relationship(
        "LinhKien",
        back_populates="chiTietLinhKienList",
    )

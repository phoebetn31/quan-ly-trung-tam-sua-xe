#model ánh xạ lỗi hỏng, linh kiện
from sqlalchemy import Column, Integer, String, Numeric, Enum, CheckConstraint
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import relationship

from app.extensions import db

class LoiHong(db.Model):
    __tablename__ = 'loi_hong'

    maLoi = Column(Integer, primary_key=True, autoincrement=True)
    tenLoi = Column(String(100), nullable=False)
    moTaLoi = Column(LONGTEXT, nullable=True)
    nhomLoi = Column(String(100), nullable=False)

    chiTietLoiList = relationship(
        "ChiTietLoiTiepNhan",
        back_populates="loiHong",
    )

class LinhKien(db.Model):
    __tablename__ = 'linh_kien'

    maLK = Column(Integer, primary_key=True, autoincrement=True)
    tenLK = Column(String(150), nullable=False)
    loaiLK = Column(String(100), nullable=False)
    donViTinh = Column(String(30), nullable=False)
    donGia = Column(Numeric(15, 0), nullable=True)
    moTa = Column(LONGTEXT, nullable=True)
    trangThai = Column(Enum('DANG_SU_DUNG', 'NGUNG_SU_DUNG'), nullable=False, server_default='DANG_SU_DUNG')

    __table_args__ = (
        CheckConstraint(
            "donGia IS NULL OR donGia >= 0", name = 'chk_lk_don_gia'
        ),
    )

    chiTietLinhKienList = relationship(
        "ChiTietLinhKien",
        back_populates="linhKien",
    )
#file chứa các model liên quan đến chức năng thanh toán
from sqlalchemy import Column, Integer, Numeric, ForeignKey, Enum,DateTime, CheckConstraint, text
from sqlalchemy.orm import relationship

from app.extensions import db

class HoaDon(db.Model):
    __tablename__ = 'hoa_don'

    maHD = Column(Integer, primary_key=True, autoincrement=True)
    ngayLap = Column(DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    tienCong = Column(Numeric(15,0), nullable=False)
    tienLinhKien = Column(Numeric(15,0), nullable=False)
    thueVAT = Column(Numeric(5,2), nullable=False)
    tienVAT = Column(Numeric(15,0), nullable=False)
    tongTien = Column(Numeric(15,0), nullable=False)
    trangThaiThanhToan = Column(Enum(
        'CHUA_THANH_TOAN',
        'DA_THANH_TOAN'
    ), nullable=False, server_default='CHUA_THANH_TOAN')
    maPhieuSC = Column(Integer,
                       ForeignKey("phieu_sua_chua.maPhieuSC", name="fk_hd_psc", ondelete="RESTRICT", onupdate="RESTRICT")
                       ,nullable=False, unique=True)
    maNV = Column(Integer,
                  ForeignKey("nhan_vien.maNV", name="fk_hd_nhan_vien", onupdate="RESTRICT", ondelete="RESTRICT"),
                  nullable=False)

    __table_args__ = (
        CheckConstraint("thueVAT BETWEEN 0 AND 100",name="chk_hd_thue_vat"),
        CheckConstraint("tienCong >= 0",name="chk_hd_tien_cong"),
        CheckConstraint("tienLinhKien >= 0",name="chk_hd_tien_linh_kien"),
        CheckConstraint("tienVAT >= 0",name="chk_hd_tien_vat"),
        CheckConstraint("tongTien >= 0",name="chk_hd_tong_tien"),
    )

    phieuSuaChua = relationship(
        "PhieuSuaChua",
        back_populates="hoaDon",
    )
    nhanVien = relationship(
        "NhanVien",
        back_populates="hoaDonList",
    )
    thanhToan = relationship(
        "ThanhToan",
        back_populates="hoaDon",
        uselist=False
    )

class ThanhToan(db.Model):
    __tablename__ = 'thanh_toan'

    maThanhToan = Column(Integer, primary_key=True, autoincrement=True)
    ngayThanhToan = Column(DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    soTien = Column(Numeric(15,0), nullable=False)
    phuongThuc = Column(Enum(
        'TIEN_MAT',
        'CHUYEN_KHOAN'
    ), nullable=False)
    maHD = Column(Integer,
                       ForeignKey("hoa_don.maHD", name="fk_tt_hoa_don", ondelete="RESTRICT", onupdate="RESTRICT")
                       ,nullable=False, unique=True)
    maNV = Column(Integer,
                  ForeignKey("nhan_vien.maNV", name="fk_tt_nhan_vien", onupdate="RESTRICT", ondelete="RESTRICT"),
                  nullable=False)

    __table_args__ = (
        CheckConstraint("soTien >= 0",name="chk_tt_so_tien"),
    )

    hoaDon = relationship(
        "HoaDon",
        back_populates="thanhToan",
    )
    nhanVien = relationship(
        "NhanVien",
        back_populates="thanhToanList",
    )
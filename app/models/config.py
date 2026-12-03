#model ánh xạ cấu hình
#import thư viện
from sqlalchemy import Column, Integer, Numeric, CheckConstraint, text
from app.extensions import db

class CauHinh(db.Model):
    __tablename__ = "cau_hinh"

    maCauHinh = Column(Integer, primary_key=True, autoincrement=False) #mã cấu hình chỉ có 1
    thueVAT = Column(Numeric(5,2), nullable=False, server_default=text("10.00")) #mặc định là 10%
    gioiHanXe = Column(Integer, nullable=False, server_default=text("30")) #mặc định là 1 ngày chỉ được tiếp nhânj 30 xe

    #ràng buộc của bảng
    __table_args__ = (
        CheckConstraint("maCauHinh = 1", name="chk_ch_ma"),
        CheckConstraint("gioiHanXe > 0", name="chk_ch_gioi_han_xe"),
        CheckConstraint("thueVAT BETWEEN 0 AND 100", name="chk_ch_thue_vat"),
    )


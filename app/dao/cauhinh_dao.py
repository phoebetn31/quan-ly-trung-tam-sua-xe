from app.extensions import db
from app.models.config import CauHinh

#lay cau hinh hien tai
def getConfig(forUpdate=False):
    query = CauHinh.query.filter_by(maCauHinh=1)
    if forUpdate:
        query = query.with_for_update()

    config = query.first()

    if config is None:
        raise ValueError(
            "Chưa khởi tạo cấu hình hệ thống."
        )
    return config

#cap nhat thue suat VAT
def updateVAT(config, thueVAT):
    config.thueVAT = thueVAT
    db.session.flush()
    return config

#cap nhat gioi han tiep nhan xe
def updateGioiHan(config, gioiHan):
    config.gioiHanXe = gioiHan
    db.session.flush()
    return config

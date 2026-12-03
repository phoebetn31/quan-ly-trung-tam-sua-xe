from datetime import datetime, date

from app.extensions import db
from app.models.phieutiepnhanxe import phieuTiepNhanXe
from app.models.cauhinhtiepnhanxe import cauHinhTiepNhanXe


def getAll():
    return phieuTiepNhanXe.query.order_by(
        phieuTiepNhanXe.id.desc()
    ).all()


def getById(id):
    return phieuTiepNhanXe.query.get(id)


def getByMaPhieu(maPhieu):
    return phieuTiepNhanXe.query.filter_by(
        maPhieu=maPhieu
    ).first()


def getBySDT(sdt):
    return phieuTiepNhanXe.query.filter_by(
        sdtKhachHang=sdt
    ).order_by(
        phieuTiepNhanXe.id.desc()
    ).first()


def getByBienSo(bienSo):
    return phieuTiepNhanXe.query.filter_by(
        bienSoXe=bienSo.upper()
    ).order_by(
        phieuTiepNhanXe.id.desc()
    ).first()


def countToday():
    today = date.today()

    start = datetime.combine(
        today,
        datetime.min.time()
    )

    end = datetime.combine(
        today,
        datetime.max.time()
    )

    return phieuTiepNhanXe.query.filter(
        phieuTiepNhanXe.ngayTiepNhanXe >= start,
        phieuTiepNhanXe.ngayTiepNhanXe <= end
    ).count()


def addPhieu(phieu):
    try:
        db.session.add(phieu)
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        raise


def updatePhieu(phieu):
    try:
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        raise


def deletePhieu(phieu):
    try:
        db.session.delete(phieu)
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        raise


def getConfig():
    config = cauHinhTiepNhanXe.query.first()

    if config is None:
        config = cauHinhTiepNhanXe(
            gioiHanXe=30
        )

        db.session.add(config)
        db.session.commit()

    return config


def updateGioiHan(limit):
    config = getConfig()
    config.gioiHanXe = limit

    db.session.commit()

    return config
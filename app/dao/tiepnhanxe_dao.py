
from datetime import datetime, date, time, timedelta

from app.extensions import db
from app.models.reception import (
    KhachHang,
    Xe,
    PhieuTiepNhan
)
from app.models.catalog import LoiHong
from app.models.config import CauHinh


#truy van phieu tiep nhan

def getAll():
    return PhieuTiepNhan.query.order_by(
        PhieuTiepNhan.maPhieuTN.desc()
    ).all()


def getById(maPhieuTN):
    return db.session.get(
        PhieuTiepNhan,
        maPhieuTN
    )


#tra cuu khach hang, phuong tien

def getBySDT(sdt):
    return KhachHang.query.filter_by(
        soDienThoai=sdt.strip()
    ).order_by(
        KhachHang.maKH.desc()
    ).first()


def getByBienSo(bienSo):
    return Xe.query.filter_by(
        bienSoXe=bienSo.strip().upper()
    ).first()


#kiem tra gioi gian tiep nhan

def countToday(ngay=None):
    ngay = ngay or date.today()

    start = datetime.combine(
        ngay,
        time.min
    )

    end = start + timedelta(days=1)

    return PhieuTiepNhan.query.filter(
        PhieuTiepNhan.ngayTiepNhan >= start,
        PhieuTiepNhan.ngayTiepNhan < end
    ).count()


#luu du lieu vao csdl

def addKhachHang(khachHang):
    db.session.add(khachHang)
    db.session.flush()

    return khachHang


def addXe(xe):
    db.session.add(xe)
    db.session.flush()

    return xe


def addPhieu(phieu):
    db.session.add(phieu)
    db.session.flush()

    return phieu


#cau hinh he thong

def getConfig(forUpdate=False):
    query = CauHinh.query.filter_by(
        maCauHinh=1
    )

    if forUpdate:
        query = query.with_for_update()

    config = query.first()

    if config is None:
        raise ValueError(
            "Chưa khởi tạo cấu hình hệ thống."
        )

    return config


def updateGioiHan(limit):
    config = getConfig(forUpdate=True)
    config.gioiHanXe = limit

    db.session.flush()

    return config


#danh muc loi hong

def getDanhSachLoi():
    return LoiHong.query.order_by(
        LoiHong.nhomLoi,
        LoiHong.tenLoi
    ).all()


def getLoiById(maLoi):
    return db.session.get(
        LoiHong,
        maLoi
    )


def getLoiByName(nhomLoi, tenLoi):
    return LoiHong.query.filter_by(
        nhomLoi=nhomLoi,
        tenLoi=tenLoi
    ).first()

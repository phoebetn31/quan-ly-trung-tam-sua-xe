from app.extensions import db
from app.models.repair import PhieuSuaChua,ChiTietSuaChua,ChiTietLinhKien
from app.models.reception import PhieuTiepNhan
from app.models.catalog import LinhKien
from app.models.auth import NhanVien, TaiKhoan, VaiTro


# === Danh sach phieu tiep nhan ===
def getAllPhieuTiepNhan():
    return PhieuTiepNhan.query.order_by(PhieuTiepNhan.maPhieuTN.desc()).all()


# === Danh sach xe cho sua ===
def getPhieuChoSua():
    return PhieuTiepNhan.query.filter_by(trangThaiPhieu="CHO_SUA").order_by(
        PhieuTiepNhan.ngayTiepNhan.asc()).all()


# === Tim phieu tiep nhan ===
def getPhieuTiepNhanById(maPhieuTN, forUpdate=False):
    query = PhieuTiepNhan.query.filter_by(maPhieuTN=maPhieuTN)

    if forUpdate:
        query = query.with_for_update()

    return query.first()


# === Danh sach phieu sua chua ===
def getAll():
    return PhieuSuaChua.query.order_by(
        PhieuSuaChua.maPhieuSC.desc()).all()


# === Tim phieu sua chua theo ID ===
def getById(maPhieuSC, forUpdate=False):
    query = PhieuSuaChua.query.filter_by(maPhieuSC=maPhieuSC)

    if forUpdate:
        query = query.with_for_update()

    return query.first()


# === Tim phieu sua chua theo phieu tiep nhan ===
def getByPhieuTiepNhan(maPhieuTN):
    return PhieuSuaChua.query.filter_by(maPhieuTN=maPhieuTN).first()


# === Danh sach nhan vien ky thuat ===
def getDanhSachKyThuat():
    return NhanVien.query.join(
        NhanVien.taiKhoan).join(
        TaiKhoan.vaiTro).filter(
        VaiTro.tenVaiTro == "Nhân viên kỹ thuật",
        TaiKhoan.trangThai == "HOAT_DONG").order_by(
        NhanVien.hoTen.asc()).all()


# === Tim nhan vien ky thuat ===
def getKyThuatById(maNV):
    return NhanVien.query.join(NhanVien.taiKhoan
    ).join(
        TaiKhoan.vaiTro
    ).filter(
        NhanVien.maNV == maNV,
        VaiTro.tenVaiTro == "Nhân viên kỹ thuật",
        TaiKhoan.trangThai == "HOAT_DONG"
    ).first()


# === Danh sach linh kien ===
def getDanhSachLinhKien():
    return LinhKien.query.filter(
        LinhKien.trangThai == "DANG_SU_DUNG",
        LinhKien.donGia.isnot(None)).order_by(LinhKien.tenLK.asc()).all()


# === Tim linh kien ===
def getLinhKienById(maLK):
    return LinhKien.query.filter(
        LinhKien.maLK == maLK,
        LinhKien.trangThai == "DANG_SU_DUNG",
        LinhKien.donGia.isnot(None)).first()


# === Them phieu sua chua ===
def addPhieu(phieu):
    db.session.add(phieu)
    db.session.flush()

    return phieu


# === Them chi tiet sua chua ===
def addChiTietSuaChua(chiTiet):
    db.session.add(chiTiet)

    return chiTiet


# === Them chi tiet linh kien ===
def addChiTietLinhKien(chiTiet):
    db.session.add(chiTiet)

    return chiTiet
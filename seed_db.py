
from decimal import Decimal
from getpass import getpass
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import (
    CauHinh,
    VaiTro,
    Quyen,
    NhanVien,
    TaiKhoan,
    LoiHong,
    LinhKien
)


# khoi tao cau hinh he thong
def seed_cau_hinh():
    cauHinh = db.session.get(CauHinh, 1)

    if cauHinh is None:
        cauHinh = CauHinh(
            maCauHinh=1,
            thueVAT=Decimal("10.00"),
            gioiHanXe=30
        )

        db.session.add(cauHinh)

        print("Da them cau hinh mac dinh.")
    else:
        print("Cau hinh da ton tai, giu nguyen.")


# khoi tao danh sach quyen
def seed_quyen():
    danhSachQuyen = [
        ("CF01", "Đăng nhập hệ thống"),
        ("CF02", "Quản lý tài khoản và phân quyền"),
        ("CF03", "Quản lý danh mục linh kiện"),
        ("CF04", "Cập nhật đơn giá linh kiện"),
        ("CF05", "Thay đổi thuế suất VAT"),
        ("CF06", "Thay đổi giới hạn xe tiếp nhận"),

        ("TN01", "Lập phiếu tiếp nhận"),
        ("TN02", "Kiểm tra giới hạn xe"),

        ("SC01", "Lập phiếu sửa chữa"),

        ("TT01", "Thanh toán và lập hóa đơn"),

        ("BC01", "Thống kê doanh thu"),
        ("BC02", "Thống kê tỷ lệ loại xe"),
        ("BC03", "Thống kê lỗi thường gặp")
    ]

    for tenQuyen, moTa in danhSachQuyen:

        quyen = Quyen.query.filter_by(
            tenQuyen=tenQuyen
        ).first()

        if quyen is None:
            quyen = Quyen(
                tenQuyen=tenQuyen,
                moTa=moTa
            )

            db.session.add(quyen)

    db.session.flush()

    print("Da khoi tao danh sach quyen.")


# khoi tao vai tro va gan quyen
def seed_vai_tro():
    danhSachVaiTro = [
        (
            "Nhân viên tiếp nhận",
            "Phụ trách tiếp nhận phương tiện",
            ["CF01", "TN01", "TN02"]
        ),
        (
            "Nhân viên kỹ thuật",
            "Phụ trách sửa chữa phương tiện",
            ["CF01", "SC01"]
        ),
        (
            "Nhân viên thu ngân",
            "Phụ trách thanh toán và hóa đơn",
            ["CF01", "TT01"]
        ),
        (
            "Quản trị viên",
            "Quản lý tài khoản và danh mục",
            ["CF01", "CF02", "CF03"]
        ),
        (
            "Quản lý",
            "Quản lý hoạt động của trung tâm",
            [
                "CF01", "CF04", "CF05", "CF06",
                "BC01", "BC02", "BC03"
            ]
        )
    ]

    for tenVaiTro, moTa, maQuyenList in danhSachVaiTro:

        vaiTro = VaiTro.query.filter_by(
            tenVaiTro=tenVaiTro
        ).first()

        if vaiTro is None:
            vaiTro = VaiTro(
                tenVaiTro=tenVaiTro,
                moTa=moTa
            )

            db.session.add(vaiTro)

            for maQuyen in maQuyenList:
                quyen = Quyen.query.filter_by(
                    tenQuyen=maQuyen
                ).one()

                vaiTro.quyenList.append(quyen)

    db.session.flush()

    print("Da khoi tao 5 vai tro va phan quyen.")


# khoi tao nhan vien va tai khoan
def seed_tai_khoan():
    danhSachTaiKhoan = [
        (
            "tiepnhan",
            "Nhân viên tiếp nhận mẫu",
            "0900000001",
            "Nhân viên tiếp nhận"
        ),
        (
            "kythuat",
            "Nhân viên kỹ thuật mẫu",
            "0900000002",
            "Nhân viên kỹ thuật"
        ),
        (
            "thungan",
            "Nhân viên thu ngân mẫu",
            "0900000003",
            "Nhân viên thu ngân"
        ),
        (
            "admin",
            "Quản trị viên mẫu",
            "0900000004",
            "Quản trị viên"
        ),
        (
            "quanly",
            "Quản lý mẫu",
            "0900000005",
            "Quản lý"
        )
    ]

    for username, hoTen, sdt, tenVaiTro in danhSachTaiKhoan:

        taiKhoan = TaiKhoan.query.filter_by(
            tenDangNhap=username
        ).first()

        if taiKhoan is not None:
            print(f"Tai khoan {username} da ton tai.")
            continue

        vaiTro = VaiTro.query.filter_by(
            tenVaiTro=tenVaiTro
        ).one()

        matKhau = getpass(
            f"Nhap mat khau cho {username}: "
        )

        while len(matKhau) < 8:
            print("Mat khau phai co it nhat 8 ky tu.")
            matKhau = getpass("Nhap lai mat khau: ")

        nhanVien = NhanVien(
            hoTen=hoTen,
            soDienThoai=sdt
        )

        taiKhoan = TaiKhoan(
            tenDangNhap=username,
            matKhauHash=generate_password_hash(matKhau),
            trangThai="HOAT_DONG",
            soLanDangNhapSai=0,
            nhanVien=nhanVien,
            vaiTro=vaiTro
        )

        db.session.add(taiKhoan)

        print(f"Da them tai khoan {username}.")

    db.session.flush()


# khoi tao danh muc loi hong
def seed_loi_hong():
    danhSachLoi = {
        "Động cơ": [
            "Khó khởi động",
            "Động cơ phát tiếng kêu",
            "Động cơ không nổ máy",
            "Động cơ quá nhiệt"
        ],

        "Hệ thống phanh": [
            "Phanh kêu",
            "Phanh không ăn",
            "Phanh bị bó",
            "Phanh rung"
        ],

        "Hệ thống điện": [
            "Không lên điện",
            "Đèn không sáng",
            "Ắc quy yếu",
            "Lỗi hệ thống khởi động"
        ],

        "Hệ thống truyền động": [
            "Khó sang số",
            "Trượt côn",
            "Tiếng kêu hộp số"
        ],

        "Lốp và bánh xe": [
            "Lốp bị thủng",
            "Lốp mòn",
            "Bánh xe rung"
        ],

        "Khác": [
            "Hư hỏng khác",
            "Kiểm tra tổng quát",
            "Chưa xác định"
        ]
    }

    for nhomLoi, tenLoiList in danhSachLoi.items():

        for tenLoi in tenLoiList:

            loiHong = LoiHong.query.filter_by(
                nhomLoi=nhomLoi,
                tenLoi=tenLoi
            ).first()

            if loiHong is None:

                loiHong = LoiHong(
                    tenLoi=tenLoi,
                    nhomLoi=nhomLoi
                )

                db.session.add(loiHong)

    db.session.flush()

    print("Da khoi tao danh muc loi hong.")


# khoi tao danh muc linh kien
def seed_linh_kien():
    danhSachLinhKien = [
        ("Bugi Denso", "Động cơ", "Cái", 200000),
        ("Lọc dầu", "Động cơ", "Cái", 150000),
        ("Lọc gió", "Động cơ", "Cái", 120000),
        ("Dầu động cơ", "Dầu nhớt", "Lít", 180000),

        ("Má phanh", "Hệ thống phanh", "Bộ", 350000),
        ("Dầu phanh", "Hệ thống phanh", "Chai", 120000),

        ("Ắc quy xe máy", "Hệ thống điện", "Bình", 450000),
        ("Ắc quy ô tô", "Hệ thống điện", "Bình", 1800000),
        ("Bóng đèn pha", "Hệ thống điện", "Cái", 150000),

        ("Dây curoa", "Truyền động", "Cái", 300000),

        ("Lốp xe máy", "Lốp xe", "Cái", 450000),
        ("Lốp ô tô", "Lốp xe", "Cái", 1500000)
    ]

    for tenLK, loaiLK, donViTinh, donGia in danhSachLinhKien:

        linhKien = LinhKien.query.filter_by(
            tenLK=tenLK,
            loaiLK=loaiLK
        ).first()

        if linhKien is None:

            linhKien = LinhKien(
                tenLK=tenLK,
                loaiLK=loaiLK,
                donViTinh=donViTinh,
                donGia=Decimal(str(donGia)),
                trangThai="DANG_SU_DUNG"
            )

            db.session.add(linhKien)

    db.session.flush()

    print("Da khoi tao danh muc linh kien.")


# thuc thi khoi tao du lieu
if __name__ == "__main__":
    app = create_app()

    with app.app_context():
        try:
            seed_cau_hinh()
            seed_quyen()
            seed_vai_tro()
            seed_loi_hong()
            seed_linh_kien()
            seed_tai_khoan()

            db.session.commit()

            print("Khoi tao du lieu mau thanh cong!")

        except Exception:
            db.session.rollback()

            print("Khoi tao du lieu that bai!")
            raise

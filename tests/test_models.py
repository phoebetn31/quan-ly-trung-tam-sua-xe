#file này dùng để test các model có chạy ko
from sqlalchemy import inspect
from app import create_app
from app.extensions import db
from app.models import (
    CauHinh,
    NhanVien,
    VaiTro,
    Quyen,
    VaiTroQuyen,
    TaiKhoan,
    KhachHang,
    Xe,
    PhieuTiepNhan,
    ChiTietLoiTiepNhan,
    LoiHong,
    LinhKien,
    PhieuSuaChua,
    ChiTietSuaChua,
    ChiTietLinhKien,
    HoaDon,
    ThanhToan
)

app = create_app()

with app.app_context():
    cau_hinh = db.session.get(CauHinh, 1)

    if cau_hinh is not None:
        print("Ma cau hinh:", cau_hinh.maCauHinh)
        print("Thue VAT:", cau_hinh.thueVAT)
        print("Gioi han xe:", cau_hinh.gioiHanXe)
    else:
        print("Khong tim thay cau hinh!")

    print("\n--- Kiem tra cac Model ---")

    models = [
        NhanVien,
        KhachHang,
        LoiHong,
        LinhKien,
        VaiTro,
        Quyen,
        VaiTroQuyen,
        TaiKhoan,
        Xe,
        PhieuTiepNhan,
        ChiTietLoiTiepNhan,
        PhieuSuaChua,
        ChiTietSuaChua,
        ChiTietLinhKien,
        HoaDon,
        ThanhToan
    ]

    for model in models:
        result = db.session.execute(
            db.select(model)
        ).scalars().all()

        print(model.__name__, ":", len(result), "ban ghi")

    print("\n--- Kiem tra relationship ---")

    for model in models:
        relationships = list(
            inspect(model).relationships.keys()
        )

        if relationships:
            print(model.__name__, relationships)

    print("\n--- Kiem tra quan he 1-1 ---")

    one_to_one = [
        (NhanVien, "taiKhoan"),
        (PhieuTiepNhan, "phieuSuaChua"),
        (PhieuSuaChua, "hoaDon"),
        (HoaDon, "thanhToan")
    ]

    for model, attr in one_to_one:
        rel = inspect(model).relationships[attr]

        assert rel.uselist is False, (
            f"{model.__name__}.{attr} "
            "phai co uselist=False"
        )

        print(f"{model.__name__}.{attr}: OK")

    print("\n--- Kiem tra so luong bang ---")

    print("So bang ORM:", len(db.metadata.tables))

    for table_name in sorted(db.metadata.tables):
        print(table_name)

    assert len(db.metadata.tables) == 17, (
        "So luong bang ORM khong dung"
    )
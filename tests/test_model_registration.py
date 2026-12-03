from app import create_app
from app.extensions import db
from sqlalchemy.orm import configure_mappers

app = create_app()

with app.app_context():
    # Kiem tra cac Mapper
    configure_mappers()

    # Lay danh sach bang ORM
    actual_tables = set(db.metadata.tables.keys())

    print("--- Kiem tra dang ky Models ---")
    print("So bang ORM:", len(actual_tables))

    for table_name in sorted(actual_tables):
        print(table_name)

    assert len(actual_tables) == 17, (
        "Ung dung chua dang ky dung 17 bang ORM"
    )


    expected_tables = {
        "cau_hinh",
        "chi_tiet_linh_kien",
        "chi_tiet_loi_tiep_nhan",
        "chi_tiet_sua_chua",
        "hoa_don",
        "khach_hang",
        "linh_kien",
        "loi_hong",
        "nhan_vien",
        "phieu_sua_chua",
        "phieu_tiep_nhan",
        "quyen",
        "tai_khoan",
        "thanh_toan",
        "vai_tro",
        "vai_tro_quyen",
        "xe"
    }

    missing_tables = expected_tables - actual_tables
    extra_tables = actual_tables - expected_tables

    print("Bang con thieu:", missing_tables)
    print("Bang bi du:", extra_tables)

    assert actual_tables == expected_tables, (
        "Danh sach bang ORM khong khop"
    )

    print("\nDang ky Models: OK")
    print("Cau hinh Mapper: OK")
from app import create_app
from app.extensions import db
from app.models.phieutiepnhanxe import phieuTiepNhanXe
from sqlalchemy import inspect, text

app = create_app()

with app.app_context():
    table = phieuTiepNhanXe.__table__
    inspector = inspect(db.engine)

    existing_columns = {
        column["name"]
        for column in inspector.get_columns(table.name)
    }

    with db.engine.begin() as connection:
        for column in table.columns:
            if column.name not in existing_columns:
                if column.primary_key:
                    continue

                column_type = column.type.compile(
                    dialect=db.engine.dialect
                )

                connection.execute(text(
                    f'ALTER TABLE "{table.name}" '
                    f'ADD COLUMN "{column.name}" {column_type}'
                ))

                print(f"Đã thêm cột: {column.name}")

    print("Cập nhật database hoàn tất!")
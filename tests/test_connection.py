from app import create_app
from app.extensions import db
from sqlalchemy import text

#khoi tao ung dung Flask
app = create_app()

with app.app_context():
    #thuc thi cau lenh SQL
    result = db.session.execute(
        text("SELECT DATABASE()")
    )

    print("Database:", result.scalar()) #Lay gia tri dau tien trong ket qua

    result = db.session.execute(
        text("SELECT * FROM cau_hinh")
    )

    for row in result:
        print(row)
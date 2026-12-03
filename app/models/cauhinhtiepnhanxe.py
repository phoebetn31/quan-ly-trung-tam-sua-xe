from app.extensions import db


class cauHinhTiepNhanXe(db.Model):
    __tablename__ = "cauhinhtiepnhanxe"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    gioiHanXe = db.Column(
        db.Integer,
        default=30,
        nullable=False
    )
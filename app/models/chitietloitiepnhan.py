from app.extensions import db


class chiTietLoiTiepNhan(db.Model):
    __tablename__ = "chitietloitiepnhan"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    phieuId = db.Column(
        db.Integer,
        db.ForeignKey("phieutiepnhanxe.id"),
        nullable=False
    )

    nhomLoi = db.Column(
        db.String(100),
        nullable=False
    )

    tenLoi = db.Column(
        db.String(150),
        nullable=False
    )

    moTaChiTiet = db.Column(
        db.Text
    )

    phieu = db.relationship(
        "phieuTiepNhanXe",
        back_populates="chiTietLoi"
    )
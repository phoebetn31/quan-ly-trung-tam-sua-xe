from decimal import Decimal, InvalidOperation

from jinja2.idtracking import VAR_LOAD_UNDEFINED
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.dao import cauhinh_dao
from app.dao import tiepnhanxe_dao

def getConfig():
    config = cauhinh_dao.getConfig()
    soXeDaNhan = tiepnhanxe_dao.countToday()

    return({
        "thueVAT": config.thueVAT,
        "gioiHanXe": config.gioiHanXe,
        "soXeDaNhan": soXeDaNhan,
        "soXeConLai": max(
            0, config.gioiHanXe - soXeDaNhan
        )
    })

#thay doi thue suat VAT
def capNhatVAT(thueVAT):
    try:
        try:
            vat = Decimal(str(thueVAT))
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("Thuế suất VAT phải là một số hợp lệ.")

        if not vat.is_finite() or not 0 <= vat <= 100:
            raise ValueError("Thuất suất VAT phải nằm trong khoảng 0 đến 100%.")
        if vat != vat.quantize(Decimal("0.01")):
            raise ValueError("Thuế suất VAT chỉ được có tối đa 2 chữ thập phân.")

        config = cauhinh_dao.getConfig(forUpdate=True)
        cauhinh_dao.updateVAT(config, vat)

        db.session.commit()

        return True, "Cập nhật thuế VAT thành công!"
    except ValueError as e:
        db.session.rollback()
        return False, str(e)
    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể cập nhật thuế VAT!"

#thay doi gioi han tiep nhan xe
def capNhatGioiHan(gioiHan):
    try:
        try:
            limit = int(str(gioiHan))
        except (ValueError, TypeError):
            raise ValueError("Giới hạn xe phải là số nguyên.")
        if not 0 < limit <= 2147483647:
            raise ValueError("Giới hạn xe phải là số nguyên dương hợp lệ.")

        #khoa ban ghi cau hinh
        config = cauhinh_dao.getConfig(forUpdate=True)
        #dem so xe da tiep nhan trong ngay
        soXeDaNhan = tiepnhanxe_dao.countToday()

        if limit < soXeDaNhan:
            raise ValueError(
                f"Giới hạn xe không được nhỏ hơn "
                f"số xe đã tiếp nhận hôm nay ({soXeDaNhan} xe)."
            )

        cauhinh_dao.updateGioiHan(config, limit)
        db.session.commit()
        return True, "Cập nhật giới hạn xe thành công!"

    except ValueError as e:
        db.session.rollback()
        return False, str(e)
    except SQLAlchemyError:
        db.session.rollback()
        return False, "Không thể cập nhật giới hạn xe!"
from app.dao import  taikhoan_dao as dao

def getTaiKhoan():
    return dao.get_taikhoans()
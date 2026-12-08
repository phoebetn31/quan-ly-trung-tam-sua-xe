from flask import current_app, request, url_for
from flask_login import current_user
from app.permissions import get_user_permissions

# Cau hinh menu theo vai tro va quyen
MENU_CONFIG = {
    "Nhân viên tiếp nhận": [
        {
            "ui": "UI02",
            "label": "Phiếu tiếp nhận",
            "icon": "bi-clipboard-list",
            "permissions": ["TN01", "TN02"],
            "require_all": True,
            "endpoint": "tiepnhanxe.danhsachphieu",
            "related_endpoints": [
                "tiepnhanxe.chitietphieu"
            ]
        },
        {
            "ui": "UI03",
            "label": "Lập phiếu tiếp nhận",
            "icon": "bi-file-earmark-plus",
            "permissions": ["TN01"],
            "endpoint": "tiepnhanxe.lapphieu"
        }
    ],

    "Nhân viên kỹ thuật": [
        {
            "ui": "UI05",
            "label": "Xe chờ sửa chữa",
            "icon": "bi-tools",
            "permissions": ["SC01"],
            "endpoint": "suachua.danhsach",
            "related_endpoints": [
                "suachua.lapphieu"
            ]
        },
        {
            "ui": "UI07",
            "label": "Phiếu sửa chữa",
            "icon": "bi-clipboard-check",
            "permissions": ["SC01"],
            "endpoint": "suachua.danhsachphieusuachua",
            "related_endpoints": [
                "suachua.chitietphieu",
                "suachua.hoanthanh"
            ]
        }
    ],

    "Nhân viên thu ngân": [
        {
            "ui": "UI09",
            "label": "Xe chờ lập hóa đơn",
            "icon": "bi-receipt",
            "permissions": ["TT01"],
            "endpoint": "thungan.chothanhtoan",
            "related_endpoints": [
                "thungan.laphoadon"
            ]
        },
        {
            "ui": "UI11",
            "label": "Danh sách hóa đơn",
            "icon": "bi-file-earmark-text",
            "permissions": ["TT01"],
            "endpoint": "thungan.danhsachhoadon",
            "related_endpoints": [
                "thungan.chitiethoadon",
                "thungan.thanhToan"
            ]
        }
    ],

    "Quản trị viên": [
        {
            "ui": "UI13",
            "label": "Tài khoản và phân quyền",
            "icon": "bi-people",
            "permissions": ["CF02"],
            "endpoint": "admin.danhsach_taikhoan",
            "related_endpoints": [
                "admin.themTaiKhoan",
                "admin.capNhatTaiKhoan",
                "admin.doiTrangThai"
            ]
        },
        {
            "ui": "UI14",
            "label": "Danh mục linh kiện",
            "icon": "bi-box-seam",
            "permissions": ["CF03"],
            "endpoint": "linhkien.danhmuc",
            "related_endpoints": [
                "linhkien.them",
                "linhkien.capnhat",
                "linhkien.trangthai",
                "linhkien.xoa"
            ]
        }
    ],

    "Quản lý": [
        {
            "ui": "UI15",
            "label": "Báo cáo và thống kê",
            "icon": "bi-bar-chart",
            "permissions":["BC01", "BC02", "BC03"],
            "endpoint": "baocao.index"
        },
        {
            "ui": "UI16",
            "label": "Đơn giá linh kiện",
            "icon": "bi-cash-stack",
            "permissions": ["CF04"],
            "endpoint": "linhkien.dongia",
            "related_endpoints": [
                "linhkien.capnhatdongia"
            ]
        },
        {
            "ui": "UI17",
            "label": "Cấu hình vận hành",
            "icon": "bi-gear",
            "permissions": ["CF05", "CF06"],
            "endpoint": "cauhinh.index",
            "related_endpoints": [
                "cauhinh.capNhatVAT",
                "cauhinh.capNhatGioiHan"
            ]
        }
    ]
}


# Lay menu theo vai tro va quyen
def get_menu_items():
    if not current_user.is_authenticated:
        return []

    if current_user.vaiTro is None:
        return []

    vai_tro = current_user.vaiTro.tenVaiTro

    user_permissions = get_user_permissions()

    items = MENU_CONFIG.get(vai_tro, [])

    result = []

    for item in items:

        required_permissions = set(
            item.get("permissions", [])
        )

        # Khong co quyen thi khong hien thi
        if required_permissions:

            if item.get("require_all", False):

                if not required_permissions.issubset(
                        user_permissions
                ):
                    continue

            else:

                if not (
                        required_permissions & user_permissions
                ):
                    continue

        endpoint = item.get("endpoint")

        available = (
                endpoint is not None
                and endpoint in current_app.view_functions
        )

        related = item.get("related_endpoints", [])

        active = available and (
                request.endpoint == endpoint
                or request.endpoint in related
        )

        result.append({
            **item,
            "available": available,
            "url": url_for(endpoint) if available else None,
            "active": active
        })

    return result

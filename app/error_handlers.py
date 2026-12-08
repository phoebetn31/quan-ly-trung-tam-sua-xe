from flask import render_template


def register_error_handlers(app):

    @app.errorhandler(403)
    def forbidden(error):
        return render_template(
            "errors/error.html",
            error_code=403,
            error_title="Không có quyền truy cập",
            error_message=(
                "Bạn không có quyền sử dụng "
                "chức năng này."
            ),
            error_icon="bi-shield-exclamation"
        ), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "errors/error.html",
            error_code=404,
            error_title="Không tìm thấy trang",
            error_message=(
                "Trang hoặc dữ liệu bạn yêu cầu "
                "không tồn tại."
            ),
            error_icon="bi-file-earmark-x"
        ), 404

    @app.errorhandler(503)
    def unavailable(error):
        return render_template(
            "errors/error.html",
            error_code=503,
            error_title="Chức năng tạm thời chưa khả dụng",
            error_message=(
                "Chức năng đang được phát triển. "
                "Vui lòng quay lại sau."
            ),
            error_icon="bi-tools"
        ), 503

    @app.errorhandler(400)
    def bad_request(error):
        return render_template(
            "errors/error.html",
            error_code=400,
            error_title="Yêu cầu không hợp lệ",
            error_message=(
                "Yêu cầu không hợp lệ hoặc mã bảo mật "
                "đã hết hiệu lực. Vui lòng tải lại trang "
                "và thực hiện lại."
            ),
            error_icon="bi-shield-exclamation"
        ), 400
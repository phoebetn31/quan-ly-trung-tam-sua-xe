# HỆ THỐNG QUẢN LÝ TRUNG TÂM SỬA XE

## 1. Giới thiệu đề tài

Đây là bài tập lớn thuộc học phần Công nghệ phần mềm, với đề tài **Quản lý trung tâm sửa xe**.

Hệ thống hỗ trợ quản lý toàn bộ quá trình tiếp nhận phương tiện, sửa chữa, lập hóa đơn, thanh toán và thống kê hoạt động của trung tâm.

## 2. Thành viên nhóm

- Đặng Thị Tâm Nhân
- Nguyễn Thị Trúc Mai

## 3. Công nghệ sử dụng

| Thành phần | Công nghệ |
|---|---|
| Ngôn ngữ lập trình | Python |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Template Engine | Jinja2 |
| Cơ sở dữ liệu | MySQL |
| ORM | SQLAlchemy |
| Xác thực | Flask-Login |
| Quản lý mã nguồn | Git, GitHub |

## 4. Các chức năng chính

| Mã | Chức năng |
|---|---|
| C01 | Đăng nhập và phân quyền |
| C02 | Quản lý tài khoản |
| C03 | Tiếp nhận xe |
| C04 | Kiểm tra giới hạn tiếp nhận |
| C05 | Lập phiếu sửa chữa |
| C06 | Hoàn thành sửa chữa |
| C07 | Lập hóa đơn |
| C08 | Thanh toán và tra cứu hóa đơn |
| C09 | Xem và in hóa đơn |
| C10 | Quản lý danh mục linh kiện |
| C11 | Cập nhật đơn giá linh kiện |
| C12 | Thay đổi quy định |
| C13 | Thống kê doanh thu |
| C14 | Thống kê tỷ lệ loại xe |
| C15 | Thống kê nhóm lỗi thường gặp |

## 5. Đối tượng sử dụng

- Quản trị viên.
- Quản lý.
- Nhân viên tiếp nhận.
- Nhân viên kỹ thuật.
- Nhân viên thu ngân.

Hệ thống sử dụng cơ chế phân quyền dựa trên vai trò (RBAC) để kiểm soát quyền truy cập và thực hiện nghiệp vụ.

## 6. Kiến trúc hệ thống

Hệ thống được tổ chức theo kiến trúc phân tầng:

**View → Route → Service → DAO → Model → MySQL**

- View: Hiển thị giao diện và tiếp nhận tương tác.
- Route: Tiếp nhận yêu cầu HTTP, kiểm tra quyền và điều hướng.
- Service: Xử lý các quy tắc nghiệp vụ.
- DAO: Truy xuất và thao tác dữ liệu.
- Model: Ánh xạ các đối tượng với cơ sở dữ liệu thông qua ORM.

## 7. Bảo mật và tính toàn vẹn dữ liệu

- Băm mật khẩu trước khi lưu trữ.
- Kiểm soát truy cập theo vai trò và quyền.
- Bảo vệ các yêu cầu thay đổi dữ liệu bằng CSRF Token.
- Kiểm tra dữ liệu đầu vào phía máy chủ.
- Sử dụng transaction, commit và rollback.
- Kiểm soát lập hóa đơn và thanh toán trùng.
- Bảo toàn đơn giá tại thời điểm lập phiếu sửa chữa.

## 8. Hướng dẫn cài đặt

Xem tài liệu [Hướng dẫn chạy project](HUONG_DAN_CHAY.md).

## 9. Tài liệu và kế hoạch thực hiện

[Google Drive của nhóm](https://drive.google.com/drive/folders/1gtaVLFuKvp0oisCUHWErpnZHJ20ax-pI?usp=sharing)

## 10. Trạng thái dự án

Đã triển khai 15 nghiệp vụ chính theo phạm vi bài tập lớn. Hệ thống đang trong giai đoạn kiểm thử tổng thể và hoàn thiện tài liệu bàn giao.
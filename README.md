# HỆ THỐNG QUẢN LÝ TRUNG TÂM SỬA XE

**Website trực tuyến:** [Repair Center](https://quan-ly-trung-tam-sua-xe-production.up.railway.app)

**Mã nguồn:** [GitHub](https://github.com/phoebetn31/quan-ly-trung-tam-sua-xe) · Nhánh `main`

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
| Máy chủ WSGI (production) | Gunicorn 23.0.0 |
| Nền tảng triển khai | Railway |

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

## 8. Hướng dẫn cài đặt và chạy trên máy local

Yêu cầu: Python, Git và MySQL Server; có thể dùng MySQL Workbench để quản trị CSDL.

### Bước 1: Tải mã nguồn và cài thư viện (Windows CMD)

```cmd
git clone https://github.com/phoebetn31/quan-ly-trung-tam-sua-xe.git
cd quan-ly-trung-tam-sua-xe
git switch main
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

### Bước 2: Tạo cơ sở dữ liệu MySQL

```sql
CREATE DATABASE IF NOT EXISTS quan_ly_trung_tam_sua_xe
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### Bước 3: Cấu hình môi trường

```cmd
copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Cập nhật file `.env` theo thông tin MySQL trên máy và sử dụng chuỗi bí mật vừa tạo cho `SECRET_KEY`.

```dotenv
SECRET_KEY=chuoi_bi_mat_vua_tao
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=mat_khau_mysql
DB_NAME=quan_ly_trung_tam_sua_xe
```

### Bước 4: Khởi tạo dữ liệu và chạy ứng dụng

```cmd
python init_db.py
python seed_db.py
python run.py
```

Nhập mật khẩu cho từng tài khoản khi chạy `seed_db.py` (ít nhất 8 ký tự). Truy cập [http://127.0.0.1:5000](http://127.0.0.1:5000).

Sử dụng CSDL local mới hoặc sao lưu dữ liệu cũ trước khi khởi tạo. `init_db.py` chỉ tạo bảng còn thiếu, không tự cập nhật cấu trúc bảng cũ. `seed_db.py` không đặt lại mật khẩu của tài khoản đã tồn tại.

Tham khảo thêm [Hướng dẫn chạy project](HUONG_DAN_CHAY.md). Sử dụng nhánh `main` thay cho nhánh tích hợp trước đây.

## 9. Triển khai trực tuyến

Hệ thống được triển khai trên Railway trong môi trường `production`, gồm hai dịch vụ:

- **Flask:** chạy bằng Gunicorn, lấy mã nguồn từ nhánh `main` trên GitHub.
- **MySQL 9.7.4:** lưu trữ dữ liệu trong 17 bảng, sử dụng volume và kết nối nội bộ Railway.

```text
Trình duyệt -- HTTPS --> Flask / Gunicorn -- Private Network --> MySQL
```

**Đường dẫn:** https://quan-ly-trung-tam-sua-xe-production.up.railway.app

Lệnh khởi chạy trên Railway:

```bash
gunicorn --bind 0.0.0.0:$PORT run:app
```

Biến môi trường của dịch vụ Flask:

| Biến | Giá trị cấu hình |
|---|---|
| `DB_HOST` | `${{MySQL.MYSQLHOST}}` |
| `DB_PORT` | `${{MySQL.MYSQLPORT}}` |
| `DB_USER` | `${{MySQL.MYSQLUSER}}` |
| `DB_PASSWORD` | `${{MySQL.MYSQLPASSWORD}}` |
| `DB_NAME` | `${{MySQL.MYSQLDATABASE}}` |
| `SECRET_KEY` | Chuỗi bí mật riêng cho môi trường production |

CSDL trực tuyến đã được import cấu trúc và khởi tạo dữ liệu bằng `seed_db.py`. Không cần chạy lại script khởi tạo khi chỉ truy cập website.

Không công khai mật khẩu, file `.env`, khóa SSH riêng tư hoặc chuỗi kết nối CSDL. Website có thể bị gián đoạn khi hết hạn mức tài nguyên của nền tảng.

## 10. Tài khoản và kiểm thử

| Tên đăng nhập mẫu | Vai trò |
|---|---|
| `tiepnhan` | Nhân viên tiếp nhận |
| `kythuat` | Nhân viên kỹ thuật |
| `thungan` | Nhân viên thu ngân |
| `admin` | Quản trị viên |
| `quanly` | Quản lý |

Mật khẩu được thiết lập khi khởi tạo dữ liệu. Thông tin đăng nhập website trực tuyến được cung cấp riêng cho người kiểm thử, không lưu trong repository.

Luồng kiểm thử chính: tiếp nhận xe → lập phiếu sửa chữa → hoàn thành sửa chữa → lập hóa đơn và thanh toán → thống kê doanh thu. Kiểm tra thêm chức năng quản trị tài khoản, phân quyền, danh mục linh kiện và cấu hình hệ thống theo vai trò tương ứng.

## 11. Tài liệu và kế hoạch thực hiện

[Google Drive của nhóm](https://drive.google.com/drive/folders/1gtaVLFuKvp0oisCUHWErpnZHJ20ax-pI?usp=sharing)

## 12. Trạng thái dự án

- Đã hiện thực 15 chức năng chính theo phạm vi bài tập lớn.
- Đã phát hành phiên bản `v1.0.0` (commit `31ca13a`).
- Đã bổ sung Gunicorn phục vụ triển khai trực tuyến (commit `da1066f`).
- Đã triển khai Flask và MySQL trên Railway, truy cập được website trực tuyến.
- Đang kiểm thử các vai trò và nghiệp vụ trên môi trường trực tuyến, hoàn thiện báo cáo và tài liệu bàn giao.

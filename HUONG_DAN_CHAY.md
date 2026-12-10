# HƯỚNG DẪN CÀI ĐẶT VÀ CHẠY PROJECT

> Website trực tuyến: https://quan-ly-trung-tam-sua-xe-production.up.railway.app. Hướng dẫn bên dưới dành cho môi trường local.

## 1. Yêu cầu môi trường

- Python.
- Git.
- MySQL Server.
- MySQL Workbench hoặc công cụ quản trị MySQL tương đương.
- VS Code, PyCharm hoặc trình soạn thảo mã nguồn tương đương.

## 2. Tải mã nguồn

Mở Command Prompt (CMD):

```cmd
git clone https://github.com/phoebetn31/quan-ly-trung-tam-sua-xe.git
cd quan-ly-trung-tam-sua-xe
```

Sử dụng nhánh chính đã hợp nhất:

```cmd
git switch main
```

## 3. Tạo môi trường ảo

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

Cài đặt thư viện:

```cmd
python -m pip install -r requirements.txt
python -m pip check
```

## 4. Tạo cơ sở dữ liệu

Khởi động MySQL Server, kết nối bằng MySQL Workbench và thực hiện:

```sql
CREATE DATABASE IF NOT EXISTS quan_ly_trung_tam_sua_xe
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

Nếu đã có dữ liệu từ phiên bản cũ, nên sao lưu hoặc tạo cơ sở dữ liệu riêng để kiểm thử.

## 5. Cấu hình môi trường

Nếu chưa có file .env, thực hiện:

```cmd
copy .env.example .env
```

Tạo SECRET_KEY:

```cmd
python -c "import secrets; print(secrets.token_hex(32))"
```

Mở file .env và cấu hình:

```dotenv
SECRET_KEY=chuoi_bi_mat_vua_tao
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=mat_khau_mysql
DB_NAME=quan_ly_trung_tam_sua_xe
```

Thay các giá trị tương ứng với môi trường MySQL trên máy.

Không chia sẻ hoặc đưa file .env lên GitHub.

## 6. Khởi tạo cơ sở dữ liệu

Thực hiện lần lượt:

```cmd
python init_db.py
python seed_db.py
```

Nhập mật khẩu cho các tài khoản mẫu khi chương trình yêu cầu.

Mật khẩu nhập trong terminal có thể không hiển thị ký tự. Đây là cơ chế bảo vệ mật khẩu.

Lưu ý: init_db.py tạo các bảng còn thiếu, không tự cập nhật cấu trúc bảng cũ. Seed không đặt lại mật khẩu của tài khoản đã tồn tại.

## 7. Chạy hệ thống

```cmd
python run.py
```

Truy cập:

http://127.0.0.1:5000

Dừng ứng dụng bằng Ctrl + C.

## 8. Tài khoản mẫu

| Tên đăng nhập | Vai trò |
|---|---|
| admin | Quản trị viên |
| quanly | Quản lý |
| tiepnhan | Nhân viên tiếp nhận |
| kythuat | Nhân viên kỹ thuật |
| thungan | Nhân viên thu ngân |

Mật khẩu được thiết lập trong quá trình chạy seed_db.py.

## 9. Luồng nghiệp vụ kiểm thử

1. Đăng nhập bằng tài khoản nhân viên tiếp nhận.
2. Lập phiếu tiếp nhận phương tiện.
3. Đăng nhập bằng tài khoản nhân viên kỹ thuật.
4. Lập phiếu sửa chữa và xác nhận hoàn thành.
5. Đăng nhập bằng tài khoản nhân viên thu ngân.
6. Lập hóa đơn, thanh toán và in hóa đơn.
7. Đăng nhập bằng tài khoản quản lý để xem báo cáo.
8. Đăng nhập bằng tài khoản quản trị viên để kiểm tra danh mục linh kiện và tài khoản.

## 10. Một số lỗi thường gặp

| Lỗi | Cách xử lý |
|---|---|
| ModuleNotFoundError | Kích hoạt môi trường ảo và cài requirements.txt |
| Access denied | Kiểm tra thông tin đăng nhập MySQL |
| Unknown database | Kiểm tra DB_NAME và cơ sở dữ liệu |
| Table doesn't exist | Kiểm tra và chạy init_db.py trên đúng database |
| Danh mục trống | Kiểm tra dữ liệu khởi tạo từ seed_db.py |
| HTTP 400 | Tải lại trang, kiểm tra dữ liệu đầu vào và CSRF Token |
| HTTP 403 | Kiểm tra vai trò và quyền của tài khoản |
| HTTP 500 | Kiểm tra traceback trong terminal |
| Port 5000 already in use | Dừng ứng dụng đang sử dụng cổng 5000 |

## 11. Cập nhật mã nguồn

Để cập nhật mã nguồn mới nhất từ main:

```cmd
git status
git switch main
git pull --ff-only origin main
python -m pip install -r requirements.txt
```

Kiểm tra các thay đổi chưa commit trước khi chuyển nhánh hoặc cập nhật source.

Git chỉ đồng bộ mã nguồn, không đồng bộ dữ liệu MySQL trên máy của từng thành viên.

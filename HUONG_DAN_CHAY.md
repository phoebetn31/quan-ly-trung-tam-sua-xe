# Hướng dẫn chạy project – Quản lý trung tâm sửa xe

Project sử dụng Flask, Flask-Login, SQLAlchemy ORM, MySQL và HTML/CSS/Bootstrap/Jinja2. Mỗi thành viên sử dụng một database local riêng; Git chỉ đồng bộ source code, không đồng bộ dữ liệu MySQL hay mật khẩu.

## 1. Chuẩn bị

- Python (ưu tiên cùng phiên bản với thành viên còn lại; kiểm tra bằng `python --version`).
- Git, PyCharm hoặc IDE tương đương.
- MySQL Server đang chạy; MySQL Workbench để thao tác database (Workbench không thay thế MySQL Server).

## 2. Pull source code

Mở Terminal tại thư mục project đã clone. Các lệnh dưới đây dùng cho Command Prompt (CMD).

```bat
git status --short
```

Nếu có thay đổi local, hãy commit trên nhánh làm việc hoặc stash trước khi chuyển nhánh; không dùng reset --hard để ép đồng bộ.

**Sau khi nhóm merge bản tích hợp vào main:**

```bat
git switch main
git pull --ff-only origin main
```

**Nếu nhóm mới push nhánh tích hợp, chưa merge main:**

```bat
git fetch origin
git switch -c integration/p05-p06 --track origin/integration/p05-p06
```

Nếu đã có nhánh tích hợp local, dùng `git switch integration/p05-p06` rồi `git pull --ff-only origin integration/p05-p06` thay cho lệnh tạo nhánh. Chỉ chọn một trong hai phương án trên. Nếu Git báo diverged hoặc conflict, trao đổi với thành viên còn lại trước khi xử lý.

Kiểm tra đã có `init_db.py`, `seed_db.py`, `run.py`, `config.py`, `.env.example` và `requirements.txt` tại thư mục gốc.

## 3. Tạo môi trường ảo và cài thư viện

Nếu chưa có `.venv`:

```bat
python -m venv .venv
```

Kích hoạt môi trường (CMD):

```bat
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

Nếu dùng PowerShell, lệnh kích hoạt là `.\.venv\Scripts\Activate.ps1`. Trong PyCharm có thể chọn interpreter `.venv\Scripts\python.exe`.

Kiểm tra các thư viện chính:

```bat
python -m pip show Flask Flask-Login Flask-SQLAlchemy SQLAlchemy PyMySQL python-dotenv Werkzeug
```

Nếu thiếu PyMySQL hoặc python-dotenv (hai gói từng thiếu trong requirements của nhánh cũ), chạy `python -m pip install PyMySQL python-dotenv` và báo nhóm để đồng bộ requirements. Nếu lỗi phiên bản khi cài, gửi log cho nhóm thay vì tự thay đổi toàn bộ phiên bản. Không copy thư mục `.venv` từ máy khác.

## 4. Tạo database MySQL

Mở Workbench, kết nối MySQL Server local rồi chạy:

```sql
CREATE DATABASE IF NOT EXISTS quan_ly_trung_tam_sua_xe
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Nếu máy đã có database từ source cũ, nên tạo database riêng (ví dụ `quan_ly_trung_tam_sua_xe_dev`) để kiểm thử và giữ dữ liệu cũ. Không DROP database hoặc chạy script migrate cũ. `db.create_all()` chỉ tạo bảng còn thiếu, không tự sửa cấu trúc bảng đã tồn tại.

## 5. Cấu hình file .env

Nếu chưa có `.env`, tại thư mục gốc chạy:

```bat
copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Dán chuỗi ngẫu nhiên vừa tạo vào SECRET_KEY. Mở `.env` và sửa theo MySQL của máy mình:

```dotenv
SECRET_KEY=thay_bang_chuoi_ngau_nhien_vua_tao
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=mat_khau_mysql_cua_may_ban
DB_NAME=quan_ly_trung_tam_sua_xe
```

Nếu đã có `.env`, kiểm tra lại thay vì ghi đè. DB_NAME phải trùng database ở bước 4; DB_PORT và DB_USER tùy máy. Nếu mật khẩu có ký tự đặc biệt như `#` hoặc khoảng trắng, dùng dấu nháy phù hợp trong `.env`. Mật khẩu MySQL khác mật khẩu tài khoản website. Không gửi `.env` hoặc SECRET_KEY lên GitHub.

## 6. Khởi tạo 17 bảng và dữ liệu mẫu

Kiểm tra kết nối trước (lệnh chỉ in tên database và kết quả SELECT 1):

```bat
python -c "from app import create_app; from app.extensions import db; from sqlalchemy import text; app=create_app(); ctx=app.app_context(); ctx.push(); print('Database:', db.engine.url.database); print('Connection:', db.session.execute(text('SELECT 1')).scalar()); ctx.pop()"
```

Xác nhận đúng database local, Connection: 1, rồi chạy lần lượt:

```bat
python init_db.py
python seed_db.py
```

Khi seed hỏi mật khẩu, tự nhập mật khẩu cho từng tài khoản mới (tối thiểu 8 ký tự). Terminal không hiện ký tự khi nhập là bình thường. Ghi nhớ mật khẩu của mình, không commit hay gửi mật khẩu vào repository. Seed chạy lại sẽ bỏ qua tài khoản đã tồn tại, không đặt lại mật khẩu hay tự sửa quyền cũ.

Dữ liệu dự kiến trên database mới: 5 vai trò, 13 quyền, 17 liên kết vai trò–quyền, 5 nhân viên, 5 tài khoản, 1 cấu hình (VAT 10%, giới hạn 30 xe/ngày), 21 lỗi hỏng, 12 linh kiện. Không bắt buộc có phiếu tiếp nhận/hóa đơn mẫu.

Kiểm tra bằng Workbench (chọn đúng schema):

```sql
SHOW TABLES;
SELECT tenDangNhap, trangThai FROM tai_khoan;
SELECT * FROM cau_hinh;
SELECT COUNT(*) AS soLoi FROM loi_hong;
SELECT COUNT(*) AS soLinhKien FROM linh_kien;
```

## 7. Chạy website

```bat
python run.py
```

Mở http://127.0.0.1:5000 trong cửa sổ ẩn danh để tránh session cũ. Dừng server bằng Ctrl+C.

| Tên đăng nhập | Vai trò | Trang dự kiến |
|---|---|---|
| tiepnhan | Nhân viên tiếp nhận | Danh sách phiếu tiếp nhận |
| kythuat | Nhân viên kỹ thuật | Trang tạm đang phát triển |
| thungan | Nhân viên thu ngân | Trang tạm đang phát triển |
| admin | Quản trị viên | Dashboard Admin |
| quanly | Quản lý | Dashboard Quản lý |

Mật khẩu là mật khẩu tự nhập ở bước seed, không có mật khẩu mặc định chung.

## 8. Kiểm thử nhanh sau khi pull

- Đăng nhập `tiepnhan`, kiểm tra danh sách phiếu và giới hạn tiếp nhận.
- Tạo phiếu thử với họ tên, số điện thoại 10–15 chữ số, biển số, loại xe, tình trạng ban đầu và ít nhất một lỗi từ danh mục. Địa chỉ, hãng xe, mô tả lỗi và yêu cầu sửa chữa là tùy chọn.
- Kiểm tra UI04 hiển thị phiếu vừa lưu với trạng thái Chờ sửa; tra cứu lại khách hàng và xe cũ.
- Kiểm tra dữ liệu trong `khach_hang`, `xe`, `phieu_tiep_nhan`, `chi_tiet_loi_tiep_nhan`.
- Khi đăng nhập `tiepnhan`, truy cập `/admin/` và `/quanly/` phải bị từ chối (403).

Phạm vi bàn giao: đăng nhập MySQL, phân quyền cơ bản và các UI tiếp nhận xe UI02–UI04. Kỹ thuật, thu ngân và nghiệp vụ Admin/Quản lý còn dùng JSON chưa hoàn thiện; các route cũ có thể trả 503 do đang tạm khóa. Đây không phải bản hoàn thiện toàn bộ Use Case. Giao diện chung P07 sẽ được thực hiện riêng.

## 9. Lỗi thường gặp

| Lỗi | Cách xử lý |
|---|---|
| ModuleNotFoundError | Kiểm tra interpreter `.venv`, cài requirements và gói còn thiếu. |
| Can't connect to MySQL server | Kiểm tra MySQL Server đang chạy, DB_HOST và DB_PORT. |
| Access denied for user | Kiểm tra DB_USER, DB_PASSWORD và quyền trên schema local. |
| Unknown database | Tạo schema đúng DB_NAME trong `.env`. |
| Table doesn't exist | Chạy `python init_db.py` trên đúng database. |
| Cấu hình/danh mục lỗi trống | Chạy `python seed_db.py` trên đúng database. |
| Quên mật khẩu website | Không chạy lại seed để mong đổi mật khẩu; dùng đoạn reset bên dưới. |
| BuildError / lỗi 500 | Gửi traceback ở Terminal cho nhóm, kèm URL và thao tác tái hiện; không gửi mật khẩu. |
| Port 5000 đã được dùng | Dừng server cũ hoặc trao đổi nhóm để chạy cổng khác. |

### Đặt lại mật khẩu tài khoản mẫu (chỉ trên database local)

Tạo file tạm `reset_password.py` ở thư mục gốc (không commit):

```python
from getpass import getpass
from werkzeug.security import generate_password_hash
from app import create_app
from app.extensions import db
from app.models.auth import TaiKhoan

with create_app().app_context():
    username = input('Ten dang nhap: ').strip()
    tk = TaiKhoan.query.filter_by(tenDangNhap=username).first()
    if tk is None:
        print('Khong tim thay tai khoan!')
    else:
        password = getpass('Mat khau moi: ')
        if len(password) < 8:
            print('Mat khau phai co it nhat 8 ky tu!')
        else:
            tk.matKhauHash = generate_password_hash(password)
            tk.soLanDangNhapSai = 0
            tk.khoaDen = None
            db.session.commit()
            print('Dat lai mat khau thanh cong!')
```

Chạy `python reset_password.py`. Script không mở khóa tài khoản bị Admin khóa. Kiểm tra đúng database local trước khi dùng.

## 10. Quy ước khi làm việc nhóm

- Pull code mới trước khi bắt đầu; làm việc trên nhánh riêng và trao đổi trước khi merge.
- Không commit `.env`, `.venv/`, `.idea/`, `__pycache__/`, database local, mật khẩu hoặc script reset tạm. Không xóa các file JSON cũ đang được code phụ thuộc khi chưa thống nhất.
- Nếu thêm thư viện, cập nhật `requirements.txt` và báo nhóm.
- Giữ kiến trúc Route → Service → DAO → Model/SQLAlchemy → MySQL; tận dụng source tham khảo của thầy và code chung.
- `init_db.py` tạo cấu trúc bảng; `seed_db.py` tạo dữ liệu ban đầu. Sau mỗi pull không cần tạo lại database nếu không có thay đổi schema; nếu schema đổi, thống nhất cách migration trước.
- Trước khi push: kiểm tra `git status`, `git diff --check` và kiểm thử chức năng đã sửa.

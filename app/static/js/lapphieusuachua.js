document.addEventListener("DOMContentLoaded", function () {

    // ===Lấy các thành phần HTML===
    const repairForm = document.getElementById("repairForm");

    // Chưa chọn phương tiện thì không xử lý form
    if (!repairForm) {
        return;
    }

    const hangMucList = document.getElementById("hangMucList");
    const linhKienList = document.getElementById("linhKienList");

    const addHangMuc = document.getElementById("addHangMuc");
    const addLinhKien = document.getElementById("addLinhKien");

    const chiTietSuaChuaJson = document.getElementById(
        "chiTietSuaChuaJson"
    );

    const chiTietLinhKienJson = document.getElementById(
        "chiTietLinhKienJson"
    );

    const tongTienCong = document.getElementById("tongTienCong");
    const tongTienLinhKien = document.getElementById("tongTienLinhKien");

    const summaryTienCong = document.getElementById("summaryTienCong");
    const summaryTienLinhKien = document.getElementById(
        "summaryTienLinhKien"
    );

    const tongChiPhi = document.getElementById("tongChiPhi");

    const linhKienEmpty = document.getElementById("linhKienEmpty");
    const formNotice = document.getElementById("formNotice");
    const btnConfirmRepair = document.getElementById("btnConfirmRepair");
    const ngaySuaChua = document.getElementById("ngaySuaChua");

    const GIOI_HAN_TIEN_CONG = 999999999999999;
    const GIOI_HAN_CHI_PHI = 999999999999999;
    const GIOI_HAN_SO_LUONG = 2147483647;


    // ===Đọc dữ liệu JSON===
    function docJson(value) {
        try {
            const data = JSON.parse(value);

            return Array.isArray(data) ? data : [];

        } catch (error) {
            return [];
        }
    }


    // ===Lấy danh mục linh kiện===
    const danhSachLinhKienData = document.getElementById(
        "danhSachLinhKienData"
    );

    const danhSachLinhKien = docJson(
        danhSachLinhKienData.textContent
    );


    // ===Hiển thị ngày lập phiếu===
    ngaySuaChua.value = new Date().toLocaleString("vi-VN", {
        timeZone: "Asia/Ho_Chi_Minh",
        day: "2-digit",
        month: "2-digit",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hour12: false
    });


    // ===Định dạng tiền Việt Nam===
    function dinhDangTien(value) {

        return Number(value).toLocaleString("vi-VN") + " đ";
    }


    // ===Kiểm tra số nguyên===
    function laSoNguyenHopLe(value, min, max) {

        if (!/^\d+$/.test(String(value).trim())) {
            return false;
        }

        const number = Number(value);

        return Number.isSafeInteger(number)
            && number >= min
            && number <= max;
    }


    // ===Hiển thị thông báo===
    function hienThongBao(message) {

        formNotice.textContent = message;
        formNotice.hidden = false;

        formNotice.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    }


    // ===Ẩn thông báo===
    function anThongBao() {

        formNotice.textContent = "";
        formNotice.hidden = true;
    }


    // ===Cập nhật số thứ tự===
    function capNhatSTT() {

        hangMucList.querySelectorAll("tr").forEach((row, index) => {

            row.querySelector(".stt").textContent = index + 1;
        });

        linhKienList.querySelectorAll("tr").forEach((row, index) => {

            row.querySelector(".stt").textContent = index + 1;
        });
    }


    // ===Thêm hạng mục sửa chữa===
    function themHangMuc(data = {}) {

        const row = document.createElement("tr");

        row.innerHTML = `
            <td class="stt"></td>

            <td>
                <input type="text"
                       class="tenHangMuc"
                       placeholder="Tên hạng mục"
                       maxlength="150"
                       required>
            </td>

            <td>
                <textarea class="moTaCongViec"
                          rows="2"
                          placeholder="Mô tả công việc"></textarea>
            </td>

            <td>
                <input type="number"
                       class="tienCong"
                       min="0"
                       max="${GIOI_HAN_TIEN_CONG}"
                       step="1"
                       placeholder="0"
                       required>
            </td>

            <td>
                <button type="button"
                        class="sc-remove-row"
                        title="Xóa hạng mục"
                        aria-label="Xóa hạng mục">

                    <i class="bi bi-trash"></i>

                </button>
            </td>
        `;

        // Khôi phục dữ liệu nếu form gửi thất bại
        row.querySelector(".tenHangMuc").value =
            data.tenHangMuc ?? "";

        row.querySelector(".moTaCongViec").value =
            data.moTaCongViec ?? "";

        row.querySelector(".tienCong").value =
            data.tienCong ?? 0;


        // ===Xóa hạng mục===
        row.querySelector(".sc-remove-row")
            .addEventListener("click", function () {

                if (hangMucList.children.length <= 1) {

                    hienThongBao(
                        "Phải có ít nhất một hạng mục sửa chữa."
                    );

                    return;
                }

                row.remove();

                anThongBao();
                capNhatSTT();
                tinhChiPhi();
            });


        hangMucList.appendChild(row);

        capNhatSTT();
        tinhChiPhi();
    }


    // ===Tìm linh kiện theo mã===
    function timLinhKien(maLK) {

        return danhSachLinhKien.find(function (lk) {

            return String(lk.maLK) === String(maLK);
        });
    }


    // ===Thêm linh kiện===
    function themLinhKien(data = {}) {

        if (danhSachLinhKien.length === 0) {

            hienThongBao(
                "Danh mục hiện không có linh kiện khả dụng."
            );

            return;
        }

        const row = document.createElement("tr");

        row.innerHTML = `
            <td class="stt"></td>

            <td>
                <select class="maLK" required>

                    <option value="">
                        -- Chọn linh kiện --
                    </option>

                </select>
            </td>

            <td>
                <input type="text" class="donViTinh" readonly aria-label="Đơn vị tính">
            </td>
            <td>
                <input type="number"
                       class="soLuongLinhKien"
                       min="1"
                       max="2147483647"
                       step="1"
                       value="1"
                       required>
            </td>

            <td>
                <input type="text"
                       class="donGiaLinhKien"
                       value="0"
                       readonly>
            </td>

            <td>
                <input type="text"
                       class="thanhTien"
                       value="0"
                       readonly>
            </td>

            <td>
                <button type="button"
                        class="sc-remove-row"
                        title="Xóa linh kiện"
                        aria-label="Xóa linh kiện">

                    <i class="bi bi-trash"></i>

                </button>
            </td>
        `;

        const selectLinhKien = row.querySelector(".maLK");


        // ===Đưa danh mục linh kiện vào select===
        danhSachLinhKien.forEach(function (lk) {

            const option = document.createElement("option");

            option.value = lk.maLK;

            option.textContent =
                lk.tenLK + " - " + dinhDangTien(lk.donGia);

            selectLinhKien.appendChild(option);
        });


        // ===Khôi phục dữ liệu===
        selectLinhKien.value = data.maLK ?? "";

        row.querySelector(".soLuongLinhKien").value =
            data.soLuongLinhKien ?? 1;


        // ===Kiểm tra khi chọn linh kiện===
        selectLinhKien.addEventListener("change", function () {

            const maLK = selectLinhKien.value;

            const biTrung = Array.from(
                linhKienList.querySelectorAll(".maLK")
            ).some(function (select) {

                return select !== selectLinhKien
                    && maLK !== ""
                    && select.value === maLK;
            });

            if (biTrung) {

                selectLinhKien.value = "";

                hienThongBao(
                    "Linh kiện đã được chọn. "
                    + "Vui lòng tăng số lượng ở dòng hiện có."
                );

            } else {

                anThongBao();
            }

            tinhChiPhi();
        });


        // ===Xóa linh kiện===
        row.querySelector(".sc-remove-row")
            .addEventListener("click", function () {

                row.remove();

                anThongBao();
                capNhatSTT();
                tinhChiPhi();
            });


        linhKienList.appendChild(row);

        capNhatSTT();
        tinhChiPhi();
    }


    // ===Tính chi phí sửa chữa===
    function tinhChiPhi() {

        let tienCong = 0;
        let tienLinhKien = 0;


        // ===Tính tổng tiền công===
        hangMucList.querySelectorAll("tr").forEach(function (row) {

            const value = row.querySelector(".tienCong").value;

            if (laSoNguyenHopLe(value, 0, GIOI_HAN_TIEN_CONG)) {

                tienCong += Number(value);
            }
        });


        // ===Tính tổng tiền linh kiện===
        linhKienList.querySelectorAll("tr").forEach(function (row) {

            const maLK = row.querySelector(".maLK").value;

            const soLuong = row.querySelector(
                ".soLuongLinhKien"
            ).value;

            const linhKien = timLinhKien(maLK);

            const donGia = linhKien
                ? Number(linhKien.donGia)
                : 0;

            let thanhTien = 0;

            if (
                linhKien &&
                laSoNguyenHopLe(
                    soLuong,
                    1,
                    GIOI_HAN_SO_LUONG
                )
            ) {

                thanhTien = Number(soLuong) * donGia;
            }

            row.querySelector(".donViTinh").value = linhKien ? (linhKien.donViTinh || "") : "";

            row.querySelector(".donGiaLinhKien").value =
                dinhDangTien(donGia);

            row.querySelector(".thanhTien").value =
                dinhDangTien(thanhTien);

            tienLinhKien += thanhTien;
        });


        // ===Cập nhật tổng tiền===
        tongTienCong.textContent = dinhDangTien(tienCong);

        tongTienLinhKien.textContent = dinhDangTien(tienLinhKien);

        summaryTienCong.textContent = dinhDangTien(tienCong);

        summaryTienLinhKien.textContent = dinhDangTien(tienLinhKien);

        tongChiPhi.textContent = dinhDangTien(
            tienCong + tienLinhKien
        );


        // ===Thông báo khi chưa chọn linh kiện===
        linhKienEmpty.hidden = linhKienList.children.length > 0;

        return {
            tienCong: tienCong,
            tienLinhKien: tienLinhKien,
            tongTien: tienCong + tienLinhKien
        };
    }


    // ===Sự kiện thêm hạng mục===
    addHangMuc.addEventListener("click", function () {

        anThongBao();

        themHangMuc();
    });


    // ===Sự kiện thêm linh kiện===
    addLinhKien.addEventListener("click", function () {

        anThongBao();

        themLinhKien();
    });


    // ===Tự động tính tiền khi nhập dữ liệu===
    hangMucList.addEventListener("input", function () {

        anThongBao();
        tinhChiPhi();
    });

    linhKienList.addEventListener("input", function (event) {

        if (event.target.classList.contains("soLuongLinhKien")) {

            anThongBao();
            tinhChiPhi();
        }
    });


    // ===Kiểm tra và gửi form===
    repairForm.addEventListener("submit", function (event) {

        anThongBao();

        const danhSachHangMuc = [];
        const danhSachLinhKienSuDung = [];

        const maLinhKienDaChon = new Set();


        // ===Kiểm tra kết quả kiểm tra xe===
        const ketQuaKiemTra = document.getElementById(
            "ketQuaKiemTra"
        ).value.trim();

        if (!ketQuaKiemTra) {

            event.preventDefault();

            hienThongBao(
                "Vui lòng nhập kết quả kiểm tra xe."
            );

            return;
        }


        // ===Kiểm tra danh sách hạng mục===
        const hangMucRows = hangMucList.querySelectorAll("tr");

        if (hangMucRows.length === 0) {

            event.preventDefault();

            hienThongBao(
                "Vui lòng nhập ít nhất một hạng mục sửa chữa."
            );

            return;
        }

        for (const row of hangMucRows) {

            const tenHangMuc = row.querySelector(
                ".tenHangMuc"
            ).value.trim();

            const moTaCongViec = row.querySelector(
                ".moTaCongViec"
            ).value.trim();

            const tienCong = row.querySelector(
                ".tienCong"
            ).value;


            if (!tenHangMuc || tenHangMuc.length > 150) {

                event.preventDefault();

                hienThongBao(
                    "Tên hạng mục sửa chữa không hợp lệ."
                );

                return;
            }


            if (!laSoNguyenHopLe(
                tienCong,
                0,
                GIOI_HAN_TIEN_CONG
            )) {

                event.preventDefault();

                hienThongBao(
                    "Tiền công phải là số nguyên không âm và nằm trong giới hạn cho phép."
                );

                return;
            }


            danhSachHangMuc.push({

                tenHangMuc: tenHangMuc,
                moTaCongViec: moTaCongViec,
                tienCong: Number(tienCong)

            });
        }


        // ===Kiểm tra danh sách linh kiện===
        const linhKienRows = linhKienList.querySelectorAll("tr");

        for (const row of linhKienRows) {

            const maLK = row.querySelector(".maLK").value;

            const soLuong = row.querySelector(
                ".soLuongLinhKien"
            ).value;


            if (!maLK || !timLinhKien(maLK)) {

                event.preventDefault();

                hienThongBao(
                    "Vui lòng chọn linh kiện hợp lệ."
                );

                return;
            }


            if (maLinhKienDaChon.has(maLK)) {

                event.preventDefault();

                hienThongBao(
                    "Danh sách có linh kiện bị trùng."
                );

                return;
            }


            if (!laSoNguyenHopLe(
                soLuong,
                1,
                GIOI_HAN_SO_LUONG
            )) {

                event.preventDefault();

                hienThongBao(
                    "Số lượng linh kiện không hợp lệ."
                );

                return;
            }


            maLinhKienDaChon.add(maLK);

            danhSachLinhKienSuDung.push({

                maLK: Number(maLK),
                soLuongLinhKien: Number(soLuong)

            });
        }


        // ===Kiểm tra tổng chi phí===
        const chiPhi = tinhChiPhi();

        if (chiPhi.tienCong > GIOI_HAN_TIEN_CONG) {

            event.preventDefault();

            hienThongBao(
                "Tổng tiền công vượt giới hạn lưu trữ."
            );

            return;
        }


        if (
            !Number.isSafeInteger(chiPhi.tongTien) ||
            chiPhi.tongTien > GIOI_HAN_CHI_PHI
        ) {

            event.preventDefault();

            hienThongBao(
                "Tổng chi phí sửa chữa vượt giới hạn."
            );

            return;
        }


        // ===Chuyển danh sách thành JSON===
        chiTietSuaChuaJson.value = JSON.stringify(
            danhSachHangMuc
        );

        chiTietLinhKienJson.value = JSON.stringify(
            danhSachLinhKienSuDung
        );


        // ===Ngăn gửi phiếu nhiều lần===
        btnConfirmRepair.disabled = true;

        btnConfirmRepair.textContent = "Đang lưu phiếu...";
    });


    // ===Khôi phục dữ liệu khi lập phiếu thất bại===
    const hangMucCu = docJson(chiTietSuaChuaJson.value);

    const linhKienCu = docJson(chiTietLinhKienJson.value);


    if (hangMucCu.length > 0) {

        hangMucCu.forEach(function (item) {

            themHangMuc(item);
        });

    } else {

        // Mặc định có một hạng mục sửa chữa
        themHangMuc();
    }


    linhKienCu.forEach(function (item) {

        themLinhKien(item);
    });


    // ===Khởi tạo giao diện===
    capNhatSTT();
    tinhChiPhi();

    // Cho phép xác nhận sau khi JavaScript khởi tạo
    btnConfirmRepair.disabled = false;


    // ===Khôi phục nút khi quay lại bằng trình duyệt===
    window.addEventListener("pageshow", function () {

        btnConfirmRepair.disabled = false;

        btnConfirmRepair.innerHTML = `
            <i class="bi bi-check-lg"></i>
            Xác nhận lập phiếu
        `;
    });

});
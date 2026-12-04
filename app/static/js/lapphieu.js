document.addEventListener("DOMContentLoaded", function () {

    const issueList = document.getElementById("issueList");
    const addIssueBtn = document.getElementById("addIssue");
    const intakeForm = document.getElementById("intakeForm");
    const issueJson = document.getElementById("chiTietLoiJson");
    const notice = document.getElementById("formNotice");

    const ngayTiepNhan = document.getElementById("ngayTiepNhan");

    // =========================
    // THỜI ĐIỂM TIẾP NHẬN
    // =========================

    function capNhatThoiGian() {
        const now = new Date();

        ngayTiepNhan.value =
            now.toLocaleDateString("vi-VN") + " " +
            now.toLocaleTimeString("vi-VN", {
                hour: "2-digit",
                minute: "2-digit"
            });
    }

    capNhatThoiGian();

    // =========================
    // DANH SÁCH NHÓM LỖI
    // =========================

    const danhSachLoi = JSON.parse(
        document.getElementById("danhSachLoiData").textContent
    );

    const nhomLoiData = Object.create(null);

    danhSachLoi.forEach(function (loi) {

        if (!nhomLoiData[loi.nhomLoi]) {
            nhomLoiData[loi.nhomLoi] = [];
        }

        nhomLoiData[loi.nhomLoi].push(loi.tenLoi);

    });

// =========================
// HIỂN THỊ THÔNG BÁO
// =========================

function hienThongBao(message, type = "error") {
    notice.textContent = message;
    notice.className = "form-notice " + type;
}

// =========================
// CẬP NHẬT STT
// =========================

function capNhatSTT() {
    const rows = issueList.querySelectorAll("tr");

    rows.forEach((row, index) => {
        row.querySelector(".issue-number").textContent = index + 1;
    });
}

// =========================
// TẠO DÒNG LỖI
// =========================

function taoDongLoi() {
    const row = document.createElement("tr");

    row.innerHTML = `
            <td class="issue-number"></td>

            <td>
                <select class="issue-group" required>
                    <option value="">Chọn nhóm lỗi</option>
                </select>
            </td>

            <td>
                <select class="issue-name" required disabled>
                    <option value="">Chọn tên lỗi</option>
                </select>
            </td>

            <td>
                <input type="text"
                       class="issue-description"
                       placeholder="Nhập mô tả cụ thể">
            </td>

            <td>
                <button type="button"
                        class="delete-issue"
                        title="Xóa lỗi">
                    🗑
                </button>
            </td>
        `;

    const groupSelect = row.querySelector(".issue-group");
    const nameSelect = row.querySelector(".issue-name");

    Object.keys(nhomLoiData).forEach(function (nhom) {

        const option = document.createElement("option");

        option.value = nhom;
        option.textContent = nhom;

        groupSelect.appendChild(option);

    });

    groupSelect.addEventListener("change", function () {
        const selectedGroup = this.value;

        nameSelect.innerHTML =
            '<option value="">Chọn tên lỗi</option>';

        if (selectedGroup && nhomLoiData[selectedGroup]) {
            nhomLoiData[selectedGroup].forEach(function (name) {
                const option = document.createElement("option");
                option.value = name;
                option.textContent = name;
                nameSelect.appendChild(option);
            });

            nameSelect.disabled = false;
        } else {
            nameSelect.disabled = true;
        }
    });

    row.querySelector(".delete-issue")
        .addEventListener("click", function () {
            row.remove();

            capNhatSTT();

            if (issueList.children.length === 0) {
                hienThongBao(
                    "Vui lòng thêm ít nhất một lỗi tiếp nhận!",
                    "error"
                );
            }
        });

    issueList.appendChild(row);
    capNhatSTT();
}


// Khôi phục danh sách lỗi đã nhập

let loiDaNhap = [];

try {
    loiDaNhap = JSON.parse(issueJson.value || "[]");
} catch (error) {
    loiDaNhap = [];
}

if (Array.isArray(loiDaNhap) && loiDaNhap.length > 0) {

    loiDaNhap.forEach(function (loi) {

        taoDongLoi();

        const row = issueList.lastElementChild;

        const groupSelect =
            row.querySelector(".issue-group");

        const nameSelect =
            row.querySelector(".issue-name");

        groupSelect.value = loi.nhomLoi;

        groupSelect.dispatchEvent(
            new Event("change")
        );

        nameSelect.value = loi.tenLoi;

        row.querySelector(".issue-description").value =
            loi.moTaCuThe || loi.moTaChiTiet || "";

    });

} else {
    taoDongLoi();
}

addIssueBtn.addEventListener("click", taoDongLoi);


// =========================
// TRA CỨU KHÁCH HÀNG
// =========================

async function traCuuKhachHang() {
    const sdt = document.getElementById("searchCustomer").value.trim();

    if (!sdt) {
        hienThongBao("Vui lòng nhập số điện thoại cần tra cứu!");
        return;
    }

    try {
        const response = await fetch(
            `${intakeForm.dataset.customerUrl}?sdt=${encodeURIComponent(sdt)}`
        );

        if (!response.ok) {
            throw new Error("Không thể tra cứu khách hàng");
        }

        const data = await response.json();

        if (!data.found) {
            hienThongBao(
                "Chưa tìm thấy khách hàng trong các phiếu đã lưu.",
                "error"
            );
            return;
        }

        document.getElementById("hoTenKhachHang").value =
            data.hoTenKhachHang;

        document.getElementById("sdtKhachHang").value =
            data.sdtKhachHang;

        document.getElementById("diaChiKhachHang").value =
            data.diaChiKhachHang || "";


        hienThongBao("Đã tìm thấy thông tin khách hàng!", "success");

    } catch (error) {
        hienThongBao("Không thể tra cứu khách hàng!", "error");
    }
}

document.getElementById("btnSearchCustomer")
    .addEventListener("click", traCuuKhachHang);

// =========================
// TRA CỨU PHƯƠNG TIỆN
// =========================


async function traCuuPhuongTien() {
    const bienSo = document.getElementById("searchVehicle")
        .value.trim();

    if (!bienSo) {
        hienThongBao("Vui lòng nhập biển số xe cần tra cứu!");
        return;
    }

    try {
        const response = await fetch(
            `${intakeForm.dataset.vehicleUrl}?bienSo=${encodeURIComponent(bienSo)}`
        );

        if (!response.ok) {
            throw new Error("Không thể tra cứu phương tiện");
        }

        const data = await response.json();

        if (!data.found) {
            hienThongBao(
                "Chưa tìm thấy phương tiện trong hệ thống.",
                "error"
            );
            return;
        }

        document.getElementById("bienSoXe").value =
            data.bienSoXe;

        document.getElementById("loaiXe").value =
            data.loaiXe;

        document.getElementById("hangXe").value =
            data.hangXe || "";

        document.getElementById("hoTenKhachHang").value =
            data.hoTenKhachHang || "";

        document.getElementById("sdtKhachHang").value =
            data.sdtKhachHang || "";

        document.getElementById("diaChiKhachHang").value =
            data.diaChiKhachHang || "";

        hienThongBao(
            "Đã tìm thấy thông tin phương tiện!",
            "success"
        );

    } catch (error) {
        hienThongBao(
            "Không thể tra cứu phương tiện!",
            "error"
        );
    }
}

document.getElementById("btnSearchVehicle")
    .addEventListener("click", traCuuPhuongTien);

// =========================
// ĐÓNG GÓI DANH SÁCH LỖI
// =========================

intakeForm.addEventListener("submit", function (event) {
    const rows = issueList.querySelectorAll("tr");

    if (rows.length === 0) {
        event.preventDefault();
        hienThongBao("Vui lòng thêm ít nhất một lỗi tiếp nhận!");
        return;
    }

    const danhSachLoi = [];

    for (const row of rows) {
        const nhomLoi = row.querySelector(".issue-group").value;
        const tenLoi = row.querySelector(".issue-name").value;
        const moTa = row.querySelector(".issue-description").value.trim();

        if (!nhomLoi || !tenLoi) {
            event.preventDefault();
            hienThongBao(
                "Vui lòng chọn đầy đủ nhóm lỗi và tên lỗi!",
                "error"
            );
            return;
        }

        danhSachLoi.push({
            nhomLoi: nhomLoi,
            tenLoi: tenLoi,
            moTaCuThe: moTa
        });
    }

    issueJson.value = JSON.stringify(danhSachLoi);
});

// =========================
// HỦY THAO TÁC
// =========================

document.getElementById("resetForm")
    .addEventListener("click", function () {
        setTimeout(function () {
            issueList.innerHTML = "";
            taoDongLoi();

            document.getElementById("searchCustomer").value = "";
            document.getElementById("searchVehicle").value = "";

            issueJson.value = "";

            hienThongBao(
                "Khu vực hiển thị thông báo",
                ""
            );
        }, 0);
    });

})
;
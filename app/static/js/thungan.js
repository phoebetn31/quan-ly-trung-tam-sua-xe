
document.addEventListener("DOMContentLoaded", function () {

    const tienKhachDua = document.getElementById("tienKhachDua");
    const tienThua = document.getElementById("tienThua");
    const cashPayment = document.getElementById("cashPayment");

    const methods = document.querySelectorAll(
        'input[name="phuongThuc"]'
    );

    const formatter = new Intl.NumberFormat("vi-VN");

    function tinhTienThua() {

        if (!cashPayment || !tienKhachDua || !tienThua) {
            return;
        }

        const tongTien = Number(cashPayment.dataset.total);
        const tienDua = Number(tienKhachDua.value || 0);

        const chenhLech = tienDua - tongTien;

        if (chenhLech < 0) {
            tienThua.textContent =
                "Còn thiếu " + formatter.format(-chenhLech) + " đ";

            tienThua.style.color = "#dc3545";
        } else {
            tienThua.textContent =
                formatter.format(chenhLech) + " đ";

            tienThua.style.color = "#15966b";
        }
    }

    if (tienKhachDua) {
        tienKhachDua.addEventListener("input", tinhTienThua);
    }

    function capNhatPhuongThuc() {

        const selected = document.querySelector(
            'input[name="phuongThuc"]:checked'
        );

        if (!selected || !cashPayment) {
            return;
        }

        const isCash = selected.value === "TIEN_MAT";

        cashPayment.style.display = isCash ? "block" : "none";

        if (tienKhachDua) {
            tienKhachDua.required = isCash;
        }
    }

    methods.forEach(function (method) {
        method.addEventListener("change", capNhatPhuongThuc);
    });

    capNhatPhuongThuc();

    // Xác nhận các thao tác lưu và thanh toán
    document.querySelectorAll("form[data-confirm]")
        .forEach(function (form) {

            form.addEventListener("submit", function (event) {

                const selected = form.querySelector(
                    'input[name="phuongThuc"]:checked'
                );

                if (
                    selected &&
                    selected.value === "TIEN_MAT" &&
                    cashPayment &&
                    tienKhachDua
                ) {

                    const tongTien = Number(cashPayment.dataset.total);
                    const tienDua = Number(tienKhachDua.value || 0);

                    if (tienDua < tongTien) {
                        event.preventDefault();

                        alert("Tiền khách đưa chưa đủ!");

                        return;
                    }
                }

                if (!confirm(form.dataset.confirm)) {
                    event.preventDefault();
                    return;
                }

                const button = form.querySelector(
                    'button[type="submit"]'
                );

                if (button) {
                    button.disabled = true;
                    button.textContent = "Đang xử lý...";
                }
            });
        });

    // In hóa đơn
    const printInvoice = document.getElementById("printInvoice");

    if (printInvoice) {
        printInvoice.addEventListener("click", function () {
            window.print();
        });
    }
});

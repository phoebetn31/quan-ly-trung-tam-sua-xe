document.addEventListener("DOMContentLoaded", () => {
    const edit = document.getElementById("lkEdit");
    if (edit) edit.addEventListener("show.bs.modal", event => {
        const d = event.relatedTarget.dataset;
        edit.querySelector("form").action = d.action;
        for (const [name, value] of Object.entries({tenLK:d.ten, loaiLK:d.loai, donViTinh:d.dvt, moTa:d.mota})) {
            edit.querySelector(`[name="${name}"]`).value = value || "";
        }
    });
    const price = document.getElementById("lkPrice");
    if (price) price.addEventListener("show.bs.modal", event => {
        const d = event.relatedTarget.dataset;
        price.querySelector("form").action = d.action;
        document.getElementById("lkPriceName").textContent = `${d.ma} – ${d.ten}`;
        document.getElementById("lkPriceCurrent").textContent = d.gia === "" ? "Chưa thiết lập" : Number(d.gia).toLocaleString("vi-VN") + " đ";
        document.getElementById("lkPriceValue").value = d.gia;
    });
    document.querySelectorAll("form[data-confirm]").forEach(form => {
        form.addEventListener("submit", event => {
            if (!window.confirm(form.dataset.confirm)) event.preventDefault();
        });
    });
});

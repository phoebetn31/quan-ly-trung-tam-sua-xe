// Doc du lieu thong ke tu HTML
const reportData = document.getElementById("reportData");

const duLieu = reportData
    ? JSON.parse(reportData.textContent)
    : {};

// Chuan bi Canvas theo kich thuoc hien thi
function chuanBiCanvas(id) {
    const canvas = document.getElementById(id);

    if (!canvas) {
        return null;
    }

    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    const dpr = window.devicePixelRatio || 1;

    if (!width || !height) {
        return null;
    }

    canvas.width = width * dpr;
    canvas.height = height * dpr;

    const ctx = canvas.getContext("2d");

    ctx.scale(dpr, dpr);
    ctx.clearRect(0, 0, width, height);

    return {ctx, width, height};
}

//Ve bieu do ty le loai xe
function veBieuDoLoaiXe() {
    const data = duLieu.loaiXe;

    if (!data || data.tongLuot === 0) {
        return;
    }

    const chart = chuanBiCanvas("loaiXeChart");

    if (!chart) {
        return;
    }

    const {ctx, width, height} = chart;

    const tamX = width / 2;
    const tamY = height / 2;

    const banKinh = Math.min(width, height) * 0.32;

    const mauSac = {
        "O_TO": "#C4B5FD",
        "XE_MAY": "#7C3AED"
    };

    let gocBatDau = -Math.PI / 2;

    data.chiTiet.forEach(item => {
        const goc =
            item.soLuot / data.tongLuot * 2 * Math.PI;

        ctx.beginPath();

        ctx.arc(
            tamX,
            tamY,
            banKinh,
            gocBatDau,
            gocBatDau + goc
        );

        ctx.strokeStyle =
            mauSac[item.loaiXe] || "#A78BFA";

        ctx.lineWidth = banKinh * 0.45;

        ctx.stroke();

        gocBatDau += goc;
    });

    // Hien thi tong luot xe o giua
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";

    ctx.fillStyle = "#292943";
    ctx.font = "bold 28px sans-serif";

    ctx.fillText(
        data.tongLuot,
        tamX,
        tamY - 8
    );

    ctx.fillStyle = "#6B7280";
    ctx.font = "13px sans-serif";

    ctx.fillText(
        "Lượt xe",
        tamX,
        tamY + 18
    );
}

//Ve bieu do thanh ngang nhom loi
function veBieuDoNhomLoi() {
    const data = duLieu.nhomLoi;

    if (!data || data.tongLuot === 0) {
        return;
    }

    const canvas = document.getElementById("nhomLoiChart");

    if (!canvas) {
        return;
    }

    const danhSach = data.chiTiet;

    // Dieu chinh chieu cao theo so nhom loi
    canvas.parentElement.style.height =
        Math.max(240, danhSach.length * 40 + 30) + "px";

    const chart = chuanBiCanvas("nhomLoiChart");

    if (!chart) {
        return;
    }

    const {ctx, width, height} = chart;

    const maxLuot = Math.max(
        ...danhSach.map(item => item.soLuot)
    );

    const leTrai = Math.min(150, width * 0.4);
    const lePhai = 36;

    const chieuRongToiDa = Math.max(
        1, width - leTrai - lePhai
    );

    const khoangCach = height / danhSach.length;
    const chieuCaoThanh = Math.min(26, khoangCach * 0.6);

    danhSach.forEach((item, index) => {
        const y = index * khoangCach +
            khoangCach / 2;

        const chieuRong =
            item.soLuot / maxLuot * chieuRongToiDa;

        // Ten nhom loi
        ctx.fillStyle = "#374151";
        ctx.font = "12px sans-serif";
        ctx.textAlign = "right";
        ctx.textBaseline = "middle";

        ctx.fillText(
            item.nhomLoi || "Chưa phân nhóm",
            leTrai - 10,
            y,
            leTrai - 15
        );

        // Thanh bieu do
        ctx.fillStyle = "#8B5CF6";

        ctx.fillRect(
            leTrai,
            y - chieuCaoThanh / 2,
            chieuRong,
            chieuCaoThanh
        );

        // So luot ghi nhan
        ctx.fillStyle = "#292943";
        ctx.textAlign = "left";

        ctx.fillText(
            item.soLuot,
            leTrai + chieuRong + 8,
            y
        );
    });
}

// Hien thi cac bieu do
function veBieuDo() {
    veBieuDoLoaiXe();
    veBieuDoNhomLoi();
}

veBieuDo();

// Ve lai khi thay doi kich thuoc cua so
window.addEventListener("resize", veBieuDo);
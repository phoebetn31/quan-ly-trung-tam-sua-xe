
document.addEventListener("DOMContentLoaded", function () {

    const sidebarToggle = document.getElementById("sidebarToggle");
    const sidebar = document.getElementById("appSidebar");
    const mobile = window.matchMedia("(max-width: 767px)");

    if (!sidebarToggle || !sidebar) {
        return;
    }

    function updateExpanded() {
        const expanded = mobile.matches
            ? document.body.classList.contains("sidebar-mobile-open")
            : !document.body.classList.contains("sidebar-collapsed");

        sidebarToggle.setAttribute("aria-expanded", String(expanded));
    }

    sidebarToggle.addEventListener("click", function () {

        if (mobile.matches) {
            document.body.classList.toggle("sidebar-mobile-open");
        } else {
            document.body.classList.toggle("sidebar-collapsed");
        }

        updateExpanded();

    });

    mobile.addEventListener("change", function () {
        document.body.classList.remove("sidebar-mobile-open");
        updateExpanded();
    });

    updateExpanded();

});

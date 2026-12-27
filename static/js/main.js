document.addEventListener("DOMContentLoaded", function () {
    const navToggle = document.getElementById("navToggle");
    const primaryNav = document.getElementById("primaryNav");

    if (navToggle && primaryNav) {
        navToggle.addEventListener("click", function () {
            const isOpen = primaryNav.classList.toggle("open");
            navToggle.setAttribute("aria-expanded", String(isOpen));
        });

        document.addEventListener("click", function (event) {
            if (
                primaryNav.classList.contains("open") &&
                !primaryNav.contains(event.target) &&
                !navToggle.contains(event.target)
            ) {
                primaryNav.classList.remove("open");
                navToggle.setAttribute("aria-expanded", "false");
            }
        });
    }

    document.querySelectorAll(".alert-close").forEach(function (button) {
        button.addEventListener("click", function () {
            const alertEl = button.closest(".alert");
            if (alertEl) {
                alertEl.remove();
            }
        });
    });
});

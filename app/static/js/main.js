// main.js - our own JavaScript

document.addEventListener("DOMContentLoaded", function () {

    // 1. Count-up animation for numbers like <h2 class="counter" data-target="5">
    document.querySelectorAll(".counter").forEach(function (element) {
        const target = parseInt(element.getAttribute("data-target"), 10) || 0;
        if (target === 0) {
            element.textContent = "0";
            return;
        }
        let current = 0;
        const step = Math.max(1, Math.ceil(target / 40));
        const timer = setInterval(function () {
            current += step;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            element.textContent = current;
        }, 30);
    });

    // 2. Auto-hide flash messages after 6 seconds
    document.querySelectorAll(".alert-dismissible").forEach(function (alertBox) {
        setTimeout(function () {
            const alert = bootstrap.Alert.getOrCreateInstance(alertBox);
            alert.close();
        }, 6000);
    });
});
// ---------- Show / hide password and password strength ----------
document.addEventListener("DOMContentLoaded", function () {

    // Eye button: toggles password visibility
    document.querySelectorAll(".toggle-password").forEach(function (button) {
        button.addEventListener("click", function () {
            const input = document.getElementById(button.getAttribute("data-target"));
            const icon = button.querySelector("i");
            if (input.type === "password") {
                input.type = "text";
                icon.className = "bi bi-eye-slash";
            } else {
                input.type = "password";
                icon.className = "bi bi-eye";
            }
        });
    });

    // Password strength meter (only on the register page)
    const passwordInput = document.getElementById("password");
    const bar = document.getElementById("strengthBar");
    const text = document.getElementById("strengthText");

    if (passwordInput && bar && text) {
        passwordInput.addEventListener("input", function () {
            const value = passwordInput.value;
            let score = 0;
            if (value.length >= 8) score++;
            if (/[A-Za-z]/.test(value) && /[0-9]/.test(value)) score++;
            if (/[A-Z]/.test(value) && /[a-z]/.test(value)) score++;
            if (/[^A-Za-z0-9]/.test(value)) score++;

            const levels = [
                { width: "10%", color: "bg-danger",  label: "Very weak" },
                { width: "35%", color: "bg-danger",  label: "Weak" },
                { width: "60%", color: "bg-warning", label: "Fair" },
                { width: "80%", color: "bg-info",    label: "Good" },
                { width: "100%", color: "bg-success", label: "Strong" },
            ];
            const level = value.length === 0 ? null : levels[score];

            bar.className = "progress-bar " + (level ? level.color : "");
            bar.style.width = level ? level.width : "0%";
            text.textContent = level ? "Strength: " + level.label
                                     : "At least 8 characters with a letter and a number.";
        });
    }
});
// ---------- Show income in words (profile form) ----------
document.addEventListener("DOMContentLoaded", function () {
    const incomeInput = document.getElementById("annual_family_income");
    const incomeWords = document.getElementById("incomeWords");
    if (!incomeInput || !incomeWords) return;

    function toIndianWords(value) {
        if (value >= 10000000) return (value / 10000000).toFixed(2).replace(/\.00$/, "") + " Crore";
        if (value >= 100000)   return (value / 100000).toFixed(2).replace(/\.00$/, "") + " Lakh";
        if (value >= 1000)     return (value / 1000).toFixed(1).replace(/\.0$/, "") + " Thousand";
        return String(value);
    }

    function update() {
        const value = parseFloat(incomeInput.value);
        if (isNaN(value) || value < 0) {
            incomeWords.textContent = "";
        } else {
            incomeWords.textContent = "= ₹ " + toIndianWords(value);
        }
    }

    incomeInput.addEventListener("input", update);
    update();
});
// ---------- Auto-submit scholarship filters when a dropdown changes ----------
document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".auto-submit").forEach(function (element) {
        element.addEventListener("change", function () {
            element.closest("form").submit();
        });
    });
});
// ---------- Remember scroll position on the document checklist ----------
document.addEventListener("DOMContentLoaded", function () {
    const saved = sessionStorage.getItem("docScroll");

    if (saved !== null) {
        window.scrollTo(0, parseInt(saved, 10) || 0);
        sessionStorage.removeItem("docScroll");
    }

    document.querySelectorAll(".doc-form input[type='checkbox']").forEach(function (box) {
        box.addEventListener("change", function () {
            sessionStorage.setItem("docScroll", String(window.scrollY));
        });
    });
});
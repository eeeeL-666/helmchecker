// Utilitas bersama: status backend API, toggle navigasi mobile, dan formatter.

(function () {
  function setupMobileNav() {
    const toggle = document.getElementById("menu-toggle");
    const nav = document.getElementById("nav-links");
    if (!toggle || !nav) return;
    toggle.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
    });
  }

  async function refreshApiStatus() {
    const chip = document.getElementById("api-status-chip");
    const label = document.getElementById("api-status-text");
    if (!chip || !label) return null;

    try {
      const res = await fetch("/api/health", { cache: "no-store" });
      if (!res.ok) throw new Error("HTTP " + res.status);
      const data = await res.json();
      const cnnReady = Boolean(data?.models?.cnn?.loaded);
      const mobReady = Boolean(data?.models?.mobilenetv2?.loaded);

      chip.classList.remove("ready", "pending", "offline");
      if (cnnReady && mobReady) {
        chip.classList.add("ready");
        label.textContent = "2 Model Siap";
      } else if (cnnReady || mobReady) {
        chip.classList.add("pending");
        label.textContent = cnnReady ? "CNN Siap" : "MobileNetV2 Siap";
      } else {
        chip.classList.add("pending");
        label.textContent = "Model Belum Dimuat";
      }
      return data;
    } catch {
      chip.classList.remove("ready", "pending", "offline");
      chip.classList.add("offline");
      label.textContent = "API Offline";
      return null;
    }
  }

  function formatPercent(value) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
    return (Number(value) * 100).toFixed(2) + "%";
  }

  function formatNumber(value) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
    return Number(value).toLocaleString("id-ID");
  }

  window.HelmetApp = {
    refreshApiStatus,
    formatPercent,
    formatNumber,
  };

  document.addEventListener("DOMContentLoaded", () => {
    setupMobileNav();
    refreshApiStatus();
  });
})();

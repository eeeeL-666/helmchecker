// Interaksi kecil untuk halaman tentang.html (salin sitasi dataset & paper).

(function () {
  document.querySelectorAll("[data-copy-target]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const targetId = btn.getAttribute("data-copy-target");
      const target = targetId ? document.getElementById(targetId) : null;
      if (!target) return;

      const original = btn.textContent;
      try {
        await navigator.clipboard.writeText(target.textContent.trim());
        btn.textContent = "Sitasi Tersalin";
      } catch {
        btn.textContent = "Gagal Menyalin";
      }
      setTimeout(() => {
        btn.textContent = original;
      }, 1800);
    });
  });
})();

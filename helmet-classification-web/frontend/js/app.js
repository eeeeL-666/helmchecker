// Logika halaman utama (index.html): upload gambar, pratinjau, pilih model, dan tampilkan hasil prediksi.

(function () {
  const MAX_BYTES = 5 * 1024 * 1024;
  const ALLOWED_TYPES = new Set(["image/jpeg", "image/png", "image/webp"]);

  let selectedFile = null;
  let previewUrl = null;

  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("image-input");
  const dropzoneEmpty = document.getElementById("dropzone-empty");
  const previewImg = document.getElementById("preview-img");
  const fileMeta = document.getElementById("file-meta");
  const fileMetaName = document.getElementById("file-meta-name");
  const clearBtn = document.getElementById("clear-image-btn");
  const analyzeBtn = document.getElementById("analyze-btn");
  const resultArea = document.getElementById("result-area");

  if (!dropzone || !fileInput) return;

  function setErrorState(title, message, tone = "danger") {
    resultArea.innerHTML = `
      <div class="callout ${tone}">
        <strong>${escapeHtml(title)}</strong>
        <div>${escapeHtml(message)}</div>
      </div>
    `;
  }

  function escapeHtml(str) {
    return String(str).replace(/[&<>"']/g, (ch) => {
      const map = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
      return map[ch];
    });
  }

  function clearImage() {
    selectedFile = null;
    fileInput.value = "";
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
      previewUrl = null;
    }
    previewImg.src = "";
    previewImg.classList.add("hidden");
    dropzoneEmpty.classList.remove("hidden");
    dropzone.classList.remove("has-image");
    fileMeta.classList.add("hidden");
    analyzeBtn.disabled = true;
    resultArea.innerHTML = `
      <div class="result-placeholder">
        <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
          <path d="M12 3a7 7 0 0 1 7 7v2.5a3.5 3.5 0 0 1-3.5 3.5h-7A3.5 3.5 0 0 1 5 12.5V10a7 7 0 0 1 7-7Z"/>
          <path d="M9 16v2a3 3 0 0 0 6 0v-2"/>
        </svg>
        <h3>Siap Menganalisis Gambar</h3>
        <p>Unggah foto pengendara sepeda motor atau pilih gambar contoh di samping, lalu klik <strong>Analisis Gambar</strong>.</p>
      </div>
    `;
  }

  function applyFile(file) {
    if (!file) return;
    if (!ALLOWED_TYPES.has(file.type)) {
      setErrorState("Format tidak didukung", "Pilih file gambar dengan format JPG, JPEG, PNG, atau WEBP.");
      return;
    }
    if (file.size > MAX_BYTES) {
      setErrorState("Ukuran file terlalu besar", "Maksimal ukuran gambar adalah 5 MB.");
      return;
    }

    selectedFile = file;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = URL.createObjectURL(file);

    previewImg.src = previewUrl;
    previewImg.classList.remove("hidden");
    dropzoneEmpty.classList.add("hidden");
    dropzone.classList.add("has-image");

    const kb = Math.round(file.size / 1024);
    fileMetaName.textContent = `${file.name} (${kb.toLocaleString("id-ID")} KB)`;
    fileMeta.classList.remove("hidden");
    analyzeBtn.disabled = false;
  }

  function getSelectedModel() {
    const checked = document.querySelector('input[name="model_choice"]:checked');
    return checked ? checked.value : "both";
  }

  function renderPredictionResults(payload) {
    const items = payload.results || [];
    let banner = "";

    if (items.length === 2) {
      if (payload.agreement) {
        banner = `
          <div class="callout info agreement-banner">
            <strong>Kedua model sepakat</strong>
            <div>CNN Baseline dan MobileNetV2 menghasilkan klasifikasi yang sama untuk gambar <span class="mono">${escapeHtml(payload.filename)}</span> (${payload.image_width}×${payload.image_height} px).</div>
          </div>
        `;
      } else {
        banner = `
          <div class="callout warn agreement-banner">
            <strong>Hasil kedua model berbeda</strong>
            <div>Tinjau tingkat keyakinan masing-masing model di bawah. Perbedaan ini dapat dibandingkan dengan metrik evaluasi pada halaman Evaluasi.</div>
          </div>
        `;
      }
    }

    const cards = items
      .map((item) => {
        const isCorrect = item.predicted_class === 0;
        const tone = isCorrect ? "correct" : "incorrect";
        const barTone = isCorrect ? "safe" : "danger";
        const confPct = (item.confidence * 100).toFixed(2);
        const pCorrect = (item.prob_correct * 100).toFixed(2);
        const pIncorrect = (item.prob_incorrect * 100).toFixed(2);

        return `
          <article class="prediction-item ${tone}">
            <div class="prediction-head">
              <span class="model-tag">${escapeHtml(item.model_name)}</span>
              <span class="latency-tag">${item.inference_ms.toFixed(1)} ms</span>
            </div>
            <h3 class="prediction-verdict">${escapeHtml(item.label_id)}</h3>
            <p class="prediction-sub">Kelas dataset: <span class="mono">${escapeHtml(item.label_en)}</span> &middot; Threshold <span class="mono">${item.threshold}</span></p>
            <div class="meter-row">
              <span>Tingkat keyakinan (Confidence)</span>
              <span class="mono">${confPct}%</span>
            </div>
            <div class="meter-track">
              <div class="meter-fill ${barTone}" style="width: ${confPct}%"></div>
            </div>
            <div class="prob-split">
              <span>Benar: ${pCorrect}%</span>
              <span>Tidak Benar: ${pIncorrect}%</span>
            </div>
          </article>
        `;
      })
      .join("");

    resultArea.innerHTML = `${banner}<div class="result-stack">${cards}</div>`;
  }

  async function runPrediction() {
    if (!selectedFile) return;

    const modelChoice = getSelectedModel();
    analyzeBtn.disabled = true;
    resultArea.innerHTML = `
      <div class="result-placeholder">
        <div class="spinner" aria-hidden="true"></div>
        <h3>Sedang Memproses Citra...</h3>
        <p>Gambar sedang diubah ke 224×224 piksel, dinormalisasi, dan dianalisis oleh model.</p>
      </div>
    `;

    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("model", modelChoice);

    try {
      const response = await fetch("/api/predict", {
        method: "POST",
        body: formData,
      });

      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        if (response.status === 503) {
          setErrorState(
            "Model belum siap digunakan",
            data.detail ||
              "File model .keras belum ditemukan di folder models/. Jalankan notebook training di Google Colab, salin cnn_baseline.keras dan mobilenetv2_tl.keras ke models/, lalu restart server.",
            "warn"
          );
        } else {
          setErrorState("Gagal menganalisis gambar", data.detail || `Terjadi kesalahan (HTTP ${response.status}).`);
        }
        return;
      }

      renderPredictionResults(data);
    } catch {
      setErrorState(
        "Tidak dapat terhubung ke server API",
        "Pastikan backend FastAPI sedang berjalan dengan perintah: uvicorn backend.main:app --reload --port 8000"
      );
    } finally {
      analyzeBtn.disabled = !selectedFile;
    }
  }

  // Event bindings
  dropzone.addEventListener("click", () => fileInput.click());
  dropzone.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      fileInput.click();
    }
  });

  fileInput.addEventListener("change", () => {
    if (fileInput.files && fileInput.files[0]) {
      applyFile(fileInput.files[0]);
    }
  });

  ["dragenter", "dragover"].forEach((evt) => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.add("dragover");
    });
  });

  ["dragleave", "drop"].forEach((evt) => {
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
    });
  });

  dropzone.addEventListener("drop", (e) => {
    const file = e.dataTransfer?.files?.[0];
    if (file) applyFile(file);
  });

  clearBtn.addEventListener("click", clearImage);
  analyzeBtn.addEventListener("click", runPrediction);

  document.querySelectorAll(".sample-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const url = btn.getAttribute("data-sample-url");
      const name = btn.getAttribute("data-sample-name") || "sample.jpg";
      if (!url) return;
      try {
        const res = await fetch(url);
        const blob = await res.blob();
        const file = new File([blob], name, { type: blob.type || "image/jpeg" });
        applyFile(file);
      } catch {
        setErrorState("Gagal memuat contoh", "Gambar contoh tidak ditemukan di folder frontend/assets/.");
      }
    });
  });
})();

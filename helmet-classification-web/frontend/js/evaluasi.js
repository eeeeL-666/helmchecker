// Logika halaman evaluasi (evaluasi.html): memuat /api/metrics dan menampilkan tabel, bar perbandingan, dan confusion matrix.

(function () {
  const bannerEl = document.getElementById("eval-status-banner");
  const tbodyEl = document.getElementById("metrics-table-body");
  const barsEl = document.getElementById("bars-container");
  const cmEl = document.getElementById("cm-container");
  const historyEl = document.getElementById("history-container");

  if (!tbodyEl) return;

  const { formatPercent, formatNumber } = window.HelmetApp;

  const METRIC_LABELS = [
    ["accuracy", "Accuracy"],
    ["precision", "Precision"],
    ["recall", "Recall"],
    ["f1_score", "F1-Score"],
  ];

  function renderTable(models) {
    const order = ["cnn", "mobilenetv2"];
    tbodyEl.innerHTML = order
      .filter((key) => models[key])
      .map((key) => {
        const m = models[key];
        const inf = m.avg_inference_ms !== null && m.avg_inference_ms !== undefined ? `${m.avg_inference_ms} ms` : "—";
        const params = m.params_count !== null && m.params_count !== undefined ? formatNumber(m.params_count) : "—";
        return `
          <tr>
            <td><strong>${m.name}</strong><br><small style="color:var(--ink-soft)">${m.approach || ""}</small></td>
            <td class="num">${m.input_scaling || "—"}</td>
            <td class="num">${formatPercent(m.accuracy)}</td>
            <td class="num">${formatPercent(m.precision)}</td>
            <td class="num">${formatPercent(m.recall)}</td>
            <td class="num">${formatPercent(m.f1_score)}</td>
            <td class="num">${inf}</td>
            <td class="num">${params}</td>
          </tr>
        `;
      })
      .join("");
  }

  function renderBars(models) {
    const cnn = models.cnn || {};
    const mob = models.mobilenetv2 || {};

    barsEl.innerHTML = METRIC_LABELS.map(([key, label]) => {
      const cnnVal = cnn[key] !== null && cnn[key] !== undefined ? Number(cnn[key]) * 100 : null;
      const mobVal = mob[key] !== null && mob[key] !== undefined ? Number(mob[key]) * 100 : null;

      return `
        <div class="metric-compare-item">
          <h3>${label}</h3>
          <div class="bar-row">
            <div class="bar-label">
              <span>CNN Baseline</span>
              <strong>${cnnVal !== null ? cnnVal.toFixed(2) + "%" : "—"}</strong>
            </div>
            <div class="bar-track">
              <div class="bar-fill-cnn" style="width:${cnnVal !== null ? cnnVal : 0}%"></div>
            </div>
          </div>
          <div class="bar-row">
            <div class="bar-label">
              <span>MobileNetV2 (TL)</span>
              <strong>${mobVal !== null ? mobVal.toFixed(2) + "%" : "—"}</strong>
            </div>
            <div class="bar-track">
              <div class="bar-fill-mob" style="width:${mobVal !== null ? mobVal : 0}%"></div>
            </div>
          </div>
        </div>
      `;
    }).join("");
  }

  function renderConfusionMatrix(models) {
    const items = [
      ["CNN Baseline", models.cnn?.confusion_matrix],
      ["MobileNetV2 (Transfer Learning)", models.mobilenetv2?.confusion_matrix],
    ];

    const hasAny = items.some(([, cm]) => cm && cm.matrix);
    if (!hasAny) {
      cmEl.innerHTML = `
        <div class="callout warn" style="grid-column: 1 / -1;">
          <strong>Confusion Matrix belum tersedia</strong>
          <div>Jalankan <span class="mono">notebooks/04_evaluate_compare.ipynb</span> untuk mengisi nilai TP, TN, FP, dan FN kedua model dari data uji yang sama.</div>
        </div>
      `;
      return;
    }

    cmEl.innerHTML = items
      .map(([title, cm]) => {
        if (!cm || !cm.matrix) return "";
        const [[tn, fp], [fn, tp]] = cm.matrix;
        return `
          <div class="cm-box">
            <h3>${title}</h3>
            <table class="cm-table" aria-label="Confusion matrix ${title}">
              <thead>
                <tr>
                  <th></th>
                  <th>Pred: Benar</th>
                  <th>Pred: Tidak Benar</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <th>Aktual: Benar</th>
                  <td class="cm-cell hit">${formatNumber(tn)}<small>TN</small></td>
                  <td class="cm-cell miss">${formatNumber(fp)}<small>FP</small></td>
                </tr>
                <tr>
                  <th>Aktual: Tidak Benar</th>
                  <td class="cm-cell miss">${formatNumber(fn)}<small>FN</small></td>
                  <td class="cm-cell hit">${formatNumber(tp)}<small>TP</small></td>
                </tr>
              </tbody>
            </table>
          </div>
        `;
      })
      .join("");
  }

  function renderHistoryPlots(plots) {
    if (!Array.isArray(plots) || plots.length === 0) return;
    historyEl.classList.remove("hidden");
    historyEl.innerHTML = plots
      .map((item) => `<figure style="margin:0"><img src="${item.url}" alt="${item.alt}"></figure>`)
      .join("");
  }

  async function init() {
    try {
      const res = await fetch("/api/metrics", { cache: "no-store" });
      if (!res.ok) throw new Error("HTTP " + res.status);
      const data = await res.json();

      if (data.status === "ready") {
        const split = data.test_split || {};
        bannerEl.innerHTML = `
          <div class="callout safe">
            <strong>Hasil evaluasi terbaru dimuat</strong>
            <div>Kedua model diuji pada data uji yang sama sebanyak <span class="mono">${formatNumber(split.total_test_samples)}</span> citra (${formatNumber(split.correct_way)} benar, ${formatNumber(split.incorrect_way)} tidak benar).</div>
          </div>
        `;
      } else {
        bannerEl.innerHTML = `
          <div class="callout warn">
            <strong>Menunggu hasil training dari Google Colab</strong>
            <div>Halaman ini membaca file <span class="mono">outputs/metrics_summary.json</span> secara otomatis. Tidak ada angka dummy yang ditampilkan—jalankan notebook <span class="mono">01</span> s.d. <span class="mono">04</span> lalu salin hasilnya ke folder <span class="mono">outputs/</span>.</div>
          </div>
        `;
      }

      const models = data.models || {};
      renderTable(models);
      renderBars(models);
      renderConfusionMatrix(models);
      renderHistoryPlots(data.history_plots);
    } catch {
      bannerEl.innerHTML = `
        <div class="callout danger">
          <strong>Gagal memuat data evaluasi</strong>
          <div>Pastikan server FastAPI sedang berjalan di port 8000.</div>
        </div>
      `;
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();

# Klasifikasi Ketepatan Penggunaan Helm — CNN vs MobileNetV2

Proyek tugas akhir Pengolahan Citra Digital (PCD) berbasis website untuk membantu mengenali ketepatan penggunaan helm pada pengendara sepeda motor menggunakan perbandingan **CNN Baseline (*from scratch*)** dan **MobileNetV2 (*Transfer Learning*)**.

## Dataset
- **Nama:** HelmetML – *Helmet Wearing Image Dataset* (Version 3, 1 Juli 2024)
- **Sumber:** https://data.mendeley.com/datasets/tm72fkfxd5/3
- **DOI:** `10.17632/tm72fkfxd5.3`
- **Lisensi:** CC BY 4.0
- **Jumlah:** 28.736 citra (7.212 citra asli + augmentasi bawaan rasio 1:3) pada 2 kelas (`Correct way` / `Incorrect way`) dan 4 subfolder jenis helm (*Full-Face, Half-Face, Modular, Off-Road*).

> **Catatan Penting:** Saat membagi data menjadi *train / validation / test*, pastikan memeriksa pola nama file di `notebooks/01_eda_audit_data.ipynb` agar versi augmentasi dari satu citra asli tidak tersebar ke *train* dan *test* (*data leakage*).

## Struktur Proyek
```text
helmet-classification-web/
├── data/                # Dataset lokal (raw/) & manifest split CSV (splits/)
├── notebooks/           # 01 audit data, 02 CNN, 03 MobileNetV2, 04 evaluasi
├── src/                 # Modul bersama (config, preprocessing, models, evaluate)
├── models/              # File model .keras hasil training + metadata.json
├── outputs/             # metrics_summary.json & grafik hasil evaluasi
├── backend/             # REST API FastAPI (main.py, predictor.py, schemas.py)
└── frontend/            # Website HTML, CSS, Vanilla JS (3 halaman)
```

## Cara Menjalankan Website (Lokal)
1. Buat *virtual environment* & pasang dependensi:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Letakkan model hasil training dari Google Colab ke:
   - `models/cnn_baseline.keras`
   - `models/mobilenetv2_tl.keras`
   - dan hasil evaluasi ke `outputs/metrics_summary.json` (plus gambar grafik di `outputs/`).
3. Jalankan server backend + frontend sekaligus:
   ```bash
   uvicorn backend.main:app --reload --port 8000
   ```
4. Buka `http://127.0.0.1:8000` di browser. Dokumentasi API otomatis tersedia di `http://127.0.0.1:8000/docs`.

## Alur Training di Google Colab
1. Unduh dataset HelmetML V3 ke Google Drive atau langsung ke Colab.
2. Jalankan berurutan:
   - `notebooks/01_eda_audit_data.ipynb` → audit file & buat `data/splits/{train,val,test}.csv` yang sama untuk kedua model.
   - `notebooks/02_train_cnn.ipynb` → simpan `models/cnn_baseline.keras`.
   - `notebooks/03_train_mobilenetv2.ipynb` → simpan `models/mobilenetv2_tl.keras`.
   - `notebooks/04_evaluate_compare.ipynb` → hasilkan `outputs/metrics_summary.json`, grafik riwayat training, dan *confusion matrix*.
3. Unduh hasil dari `models/` dan `outputs/` ke proyek lokal ini, lalu refresh website.

## Sitasi
Khare, G., Suryawanshi, Y., & Patil, K. (2024). *Helmet Wearing Image Dataset* (V3). Mendeley Data. https://doi.org/10.17632/tm72fkfxd5.3

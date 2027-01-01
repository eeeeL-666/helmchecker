# Panduan Lengkap dari Nol — HelmCheck

Panduan ini ditulis dengan bahasa sederhana agar kamu bisa menjalankan seluruh proyek tugas akhir dari awal sampai websitenya berfungsi penuh.

---

## Ringkasan Isi Folder (Apa Fungsi Masing-Masing?)

| Folder / File | Fungsi Sederhana |
|---|---|
| `frontend/` | Tampilan website (HTML, CSS, JS) yang dibuka di browser: `index.html`, `evaluasi.html`, `tentang.html`. |
| `backend/` | Mesin Python di belakang layar yang menerima foto, memanggil model, lalu mengirim hasil ke website. |
| `notebooks/colab_training_lengkap.ipynb` | **File utama untuk melatih model di Google Colab** (cukup upload 1 file ini saja). |
| `models/` | Tempat menaruh 2 file hasil latihan model (`cnn_baseline.keras` dan `mobilenetv2_tl.keras`). |
| `outputs/` | Tempat menaruh hasil evaluasi (`metrics_summary.json` dan gambar grafik). |
| `src/` | Kumpulan rumus Python bersama (konfigurasi, olah gambar, arsitektur, evaluasi). |
| `jalankan_web.bat` / `jalankan_web.sh` | Skrip sekali klik/perintah untuk menyalakan website di laptopmu. |

---

## Tahap 1 — Latih Model di Google Colab (Cuma 1 File!)

Kamu **tidak perlu** laptop berspesifikasi tinggi karena proses belajar model memakai GPU gratis dari Google Colab.

1. Unduh dataset **HelmetML V3** dari Mendeley Data:
   `https://data.mendeley.com/datasets/tm72fkfxd5/3`
2. Buat folder baru di **Google Drive** bernama `helmetml`, lalu upload file `.zip` dataset (atau folder hasil ekstraknya) ke sana.
3. Buka **Google Colab** (`https://colab.research.google.com/`), pilih **Upload**, lalu upload file:
   `notebooks/colab_training_lengkap.ipynb`
4. Aktifkan GPU gratis: klik menu **Runtime → Change runtime type → T4 GPU → Save**.
5. Di **Langkah 2** notebook, sesuaikan baris `DATASET_SOURCE` dengan nama file zip/folder di Google Drive kamu. Contoh:
   ```python
   DATASET_SOURCE = "/content/drive/MyDrive/helmetml/nama_file_dataset.zip"
   ```
6. Jalankan seluruh sel dari **Langkah 1 sampai Langkah 8** secara berurutan (klik tombol **Play** di kiri tiap sel).
7. Di **Langkah 8**, browser akan otomatis mengunduh file bernama:
   `hasil_model_helmetml.zip`

---

## Tahap 2 — Masukkan Hasil Training ke Folder Proyek

1. Ekstrak file `hasil_model_helmetml.zip`.
2. Pindahkan **2 file model** ke folder **`models/`**:
   - `cnn_baseline.keras`
   - `mobilenetv2_tl.keras`
3. Pindahkan **4 file evaluasi** ke folder **`outputs/`** (timpa `metrics_summary.json` yang lama):
   - `metrics_summary.json`
   - `cnn_history.png`
   - `mobilenetv2_history.png`
   - `confusion_matrices.png`

---

## Tahap 3 — Jalankan Website di Laptop

Pastikan **Python 3.10–3.12** sudah terpasang di laptopmu.

- **Pengguna Windows:** cukup **klik 2×** file `jalankan_web.bat`.
- **Pengguna Mac / Linux:** buka terminal di dalam folder proyek lalu jalankan:
  ```bash
  chmod +x jalankan_web.sh
  ./jalankan_web.sh
  ```

Setelah server menyala:
- Browser akan membuka `http://127.0.0.1:8000`
- Indikator di kanan atas website berubah menjadi hijau: **`2 Model Siap`**
- Sekarang kamu bisa:
  1. Upload foto atau klik tombol contoh (**Helm Benar** / **Helm Tidak Benar**), lalu klik **Analisis Gambar**.
  2. Buka halaman **Evaluasi** untuk melihat tabel nilai *Accuracy, Precision, Recall, F1-Score*, grafik batang, *Confusion Matrix*, dan kurva latihan asli.
  3. Buka halaman **Tentang** untuk melihat informasi dataset, alur kerja, dan menyalin sitasi resmi.

---

## Masalah Umum & Solusinya

- **Badge di website bertuliskan `Model Belum Dimuat`:**
  Cek apakah file `cnn_baseline.keras` dan `mobilenetv2_tl.keras` sudah benar-benar ada di dalam folder `models/` (bukan di dalam subfolder lagi), lalu restart `jalankan_web`.
- **Halaman Evaluasi masih menampilkan `—`:**
  Cek apakah `outputs/metrics_summary.json` sudah diganti dengan versi hasil Langkah 7 dari Colab (`"status": "ready"`).
- **Gagal install `tensorflow` saat menjalankan skrip di laptop:**
  Pastikan versi Python yang dipakai **3.10, 3.11, atau 3.12** (Python terbaru kadang belum didukung versi TensorFlow lama) dan koneksi internet aktif.
- **Port `8000` sudah dipakai aplikasi lain:**
  Jalankan manual dengan port lain: `uvicorn backend.main:app --reload --port 8001` lalu buka `http://127.0.0.1:8001`.

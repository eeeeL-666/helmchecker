"""Konfigurasi terpusat untuk pipeline training dan inferensi website."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
SPLITS_DIR = DATA_DIR / "splits"

MODELS_DIR = ROOT_DIR / "models"
OUTPUTS_DIR = ROOT_DIR / "outputs"
FRONTEND_DIR = ROOT_DIR / "frontend"

# Nama file model hasil training (simpan dari Google Colab ke folder models/)
CNN_MODEL_PATH = MODELS_DIR / "cnn_baseline.keras"
MOBILENET_MODEL_PATH = MODELS_DIR / "mobilenetv2_tl.keras"
METADATA_PATH = MODELS_DIR / "metadata.json"
METRICS_PATH = OUTPUTS_DIR / "metrics_summary.json"

# Konfigurasi citra & klasifikasi (konsisten antara training dan backend)
IMG_HEIGHT = 224
IMG_WIDTH = 224
IMG_SIZE = (IMG_WIDTH, IMG_HEIGHT)
IMG_CHANNELS = 3

# Urutan kelas biner:
# 0 = Correct way (negatif / aman)
# 1 = Incorrect way (positif / pelanggaran yang perlu terdeteksi tinggi recall-nya)
CLASS_NAMES = ["Correct way", "Incorrect way"]
CLASS_LABELS_ID = {
    0: "Penggunaan Helm Benar",
    1: "Penggunaan Helm Tidak Benar",
}

HELMET_TYPES = [
    "Full-Face Helmet",
    "Half-Face Helmet",
    "Modular Helmet",
    "Off-Road Helmet",
]

# Hyperparameter default
RANDOM_SEED = 42
BATCH_SIZE = 32
DEFAULT_THRESHOLD = 0.5
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

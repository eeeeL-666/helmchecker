"""Fungsi prapemrosesan citra bersama untuk training dan backend API.

Penting: fungsi preprocessing saat inferensi di website harus 100% konsisten
dengan preprocessing saat training agar hasil prediksi valid.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Literal

import numpy as np
from PIL import Image, ImageOps

from src.config import IMG_SIZE

ModelKind = Literal["cnn", "mobilenetv2"]


def load_rgb_image(source: bytes | str | Path) -> Image.Image:
    """Membaca citra dari bytes atau path, memperbaiki orientasi EXIF, lalu konversi ke RGB."""
    if isinstance(source, (bytes, bytearray)):
        image = Image.open(io.BytesIO(source))
    else:
        image = Image.open(source)

    image = ImageOps.exif_transpose(image)
    if image.mode != "RGB":
        image = image.convert("RGB")
    return image


def resize_image(image: Image.Image, size: tuple[int, int] = IMG_SIZE) -> Image.Image:
    """Mengubah ukuran citra menjadi seragam (default 224x224) menggunakan resampling bicubic."""
    return image.resize(size, resample=Image.Resampling.BICUBIC)


def apply_clahe_rgb(image_array: np.ndarray, clip_limit: float = 2.0) -> np.ndarray:
    """Opsional (eksperimen PCD): peningkatan kontras lokal menggunakan CLAHE pada kanal L (LAB).

    Memerlukan paket opencv-python (cv2). Jika tidak diaktifkan, tidak wajib terpasang.
    """
    import cv2  # import lokal agar server web tidak wajib memasang OpenCV bila tidak dipakai

    rgb_uint8 = np.clip(image_array, 0, 255).astype(np.uint8)
    lab = cv2.cvtColor(rgb_uint8, cv2.COLOR_RGB2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(8, 8))
    l_enhanced = clahe.apply(l_channel)
    merged = cv2.merge((l_enhanced, a_channel, b_channel))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2RGB)


def scale_pixels(array_rgb: np.ndarray, model_kind: ModelKind) -> np.ndarray:
    """Normalisasi piksel sesuai arsitektur model.

    - CNN Baseline  : skala [0, 1]
    - MobileNetV2   : skala [-1, 1] (identik dengan mobilenet_v2.preprocess_input)
    """
    arr = array_rgb.astype(np.float32)
    if model_kind == "cnn":
        return arr / 255.0
    if model_kind == "mobilenetv2":
        return (arr / 127.5) - 1.0
    raise ValueError(f"Tipe model tidak dikenal: {model_kind}")


def preprocess_for_inference(
    source: bytes | str | Path,
    model_kind: ModelKind,
    *,
    use_clahe: bool = False,
    size: tuple[int, int] = IMG_SIZE,
) -> np.ndarray:
    """Pipeline lengkap inferensi: decode -> EXIF fix -> RGB -> resize -> (CLAHE) -> normalize -> batch dim."""
    image = load_rgb_image(source)
    image = resize_image(image, size=size)
    arr = np.asarray(image, dtype=np.float32)
    if use_clahe:
        arr = apply_clahe_rgb(arr).astype(np.float32)
    arr = scale_pixels(arr, model_kind=model_kind)
    return np.expand_dims(arr, axis=0)

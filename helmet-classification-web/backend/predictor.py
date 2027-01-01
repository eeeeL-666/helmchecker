"""Service pemuat model & inferensi CNN Baseline dan MobileNetV2.

Model hanya dimuat satu kali saat server startup agar waktu inferensi cepat.
Jika file .keras belum tersedia (belum selesai training), service tidak akan
membuat prediksi palsu—statusnya dilaporkan apa adanya ke endpoint API.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from backend.schemas import ModelHealth, SinglePrediction
from src.config import (
    CLASS_LABELS_ID,
    CLASS_NAMES,
    CNN_MODEL_PATH,
    DEFAULT_THRESHOLD,
    IMG_SIZE,
    METADATA_PATH,
    MOBILENET_MODEL_PATH,
)
from src.preprocessing import ModelKind, preprocess_for_inference


MODEL_SPECS: dict[ModelKind, tuple[str, Path]] = {
    "cnn": ("CNN Baseline", CNN_MODEL_PATH),
    "mobilenetv2": ("MobileNetV2 (Transfer Learning)", MOBILENET_MODEL_PATH),
}


class HelmetPredictor:
    def __init__(self) -> None:
        self._models: dict[ModelKind, Any] = {}
        self._errors: dict[ModelKind, str | None] = {"cnn": None, "mobilenetv2": None}
        self.threshold: float = DEFAULT_THRESHOLD
        self.use_clahe: bool = False
        self.image_size: tuple[int, int] = IMG_SIZE
        self._load_metadata()

    def _load_metadata(self) -> None:
        if not METADATA_PATH.exists():
            return
        try:
            meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
            self.threshold = float(meta.get("threshold", DEFAULT_THRESHOLD))
            self.use_clahe = bool(meta.get("use_clahe", False))
            size = meta.get("image_size")
            if isinstance(size, list) and len(size) == 2:
                self.image_size = (int(size[0]), int(size[1]))
        except Exception:
            pass

    def load_all(self) -> None:
        """Memuat seluruh file model .keras yang tersedia saat startup."""
        for key, (_, path) in MODEL_SPECS.items():
            if not path.exists():
                self._errors[key] = (
                    f"File model belum ditemukan di {path.name}. "
                    "Jalankan notebook training di Google Colab lalu salin file .keras ke folder models/."
                )
                continue
            try:
                import tensorflow as tf

                self._models[key] = tf.keras.models.load_model(path, compile=False)
                self._errors[key] = None
            except Exception as exc:
                self._errors[key] = f"Gagal memuat model: {exc}"

    def health_map(self) -> dict[str, ModelHealth]:
        return {
            key: ModelHealth(
                loaded=key in self._models,
                path=str(path.relative_to(path.parent.parent)),
                error=self._errors.get(key),
            )
            for key, (_, path) in MODEL_SPECS.items()
        }

    def is_loaded(self, key: ModelKind) -> bool:
        return key in self._models

    def predict_one(self, image_bytes: bytes, key: ModelKind) -> SinglePrediction:
        if key not in self._models:
            raise RuntimeError(self._errors.get(key) or f"Model {key} belum tersedia.")

        model_name, _ = MODEL_SPECS[key]
        t0 = time.perf_counter()
        batch = preprocess_for_inference(
            image_bytes,
            model_kind=key,
            use_clahe=self.use_clahe,
            size=self.image_size,
        )
        raw = self._models[key].predict(batch, verbose=0)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        prob_incorrect = float(min(max(raw.reshape(-1)[0], 0.0), 1.0))
        prob_correct = 1.0 - prob_incorrect
        pred_class = 1 if prob_incorrect >= self.threshold else 0
        confidence = prob_incorrect if pred_class == 1 else prob_correct

        return SinglePrediction(
            model_key=key,
            model_name=model_name,
            predicted_class=pred_class,
            label_en=CLASS_NAMES[pred_class],
            label_id=CLASS_LABELS_ID[pred_class],
            confidence=round(confidence, 4),
            prob_correct=round(prob_correct, 4),
            prob_incorrect=round(prob_incorrect, 4),
            threshold=self.threshold,
            inference_ms=round(elapsed_ms, 2),
        )

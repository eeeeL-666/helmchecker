"""Entry point server FastAPI untuk website klasifikasi ketepatan penggunaan helm.

Jalankan dari root proyek:
    uvicorn backend.main:app --reload --port 8000
"""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.predictor import HelmetPredictor
from backend.schemas import HealthResponse, ModelChoice, PredictResponse
from src.config import (
    ALLOWED_IMAGE_EXTENSIONS,
    FRONTEND_DIR,
    MAX_UPLOAD_SIZE_BYTES,
    METRICS_PATH,
    OUTPUTS_DIR,
)
from src.preprocessing import ModelKind, load_rgb_image

predictor = HelmetPredictor()


@asynccontextmanager
async def lifespan(_: FastAPI):
    predictor.load_all()
    yield


app = FastAPI(
    title="API Klasifikasi Ketepatan Penggunaan Helm",
    description=(
        "REST API untuk membandingkan model CNN Baseline dan MobileNetV2 (Transfer Learning) "
        "pada dataset HelmetML V3."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _read_metrics_json() -> dict:
    if not METRICS_PATH.exists():
        return {"status": "pending_training", "models": {}}
    try:
        return json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"status": "error", "error": str(exc), "models": {}}


@app.get("/api/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    metrics = _read_metrics_json()
    return HealthResponse(
        status="ok",
        models=predictor.health_map(),
        metrics_status=metrics.get("status", "pending_training"),
    )


@app.get("/api/metrics")
async def get_metrics() -> dict:
    data = _read_metrics_json()
    history_plots = []
    for filename, alt in [
        ("cnn_history.png", "Kurva training CNN Baseline"),
        ("mobilenetv2_history.png", "Kurva training MobileNetV2 Transfer Learning"),
    ]:
        if (OUTPUTS_DIR / filename).exists():
            history_plots.append({"url": f"/outputs/{filename}", "alt": alt})
    data["history_plots"] = history_plots
    return data


@app.post("/api/predict", response_model=PredictResponse)
async def predict_helmet(
    file: UploadFile = File(...),
    model: ModelChoice = Form("both"),
) -> PredictResponse:
    filename = file.filename or "upload.jpg"
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Format file tidak didukung. Gunakan JPG, JPEG, PNG, atau WEBP.",
        )

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="File gambar kosong.")
    if len(image_bytes) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Ukuran gambar melebihi batas 5 MB.",
        )

    try:
        pil_img = load_rgb_image(image_bytes)
        width, height = pil_img.size
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="File tidak dapat dibaca sebagai gambar yang valid.",
        )

    target_keys: list[ModelKind] = ["cnn", "mobilenetv2"] if model == "both" else [model]
    missing = [k for k in target_keys if not predictor.is_loaded(k)]
    if missing:
        missing_str = ", ".join(missing)
        raise HTTPException(
            status_code=503,
            detail=(
                f"Model belum dimuat ({missing_str}). "
                "Jalankan notebook training di folder notebooks/ lalu letakkan file .keras di folder models/."
            ),
        )

    results = [predictor.predict_one(image_bytes, k) for k in target_keys]
    agreement = (
        results[0].predicted_class == results[1].predicted_class
        if len(results) == 2
        else None
    )

    return PredictResponse(
        filename=filename,
        image_width=width,
        image_height=height,
        requested_model=model,
        results=results,
        agreement=agreement,
    )


# Menyajikan grafik hasil evaluasi dari outputs/ (jika sudah dihasilkan notebook 04)
if OUTPUTS_DIR.exists():
    app.mount("/outputs", StaticFiles(directory=str(OUTPUTS_DIR)), name="outputs")

# Menyajikan website HTML/CSS/JS di root "/"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")

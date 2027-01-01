"""Skema Pydantic untuk request dan response API."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


ModelChoice = Literal["cnn", "mobilenetv2", "both"]


class ModelHealth(BaseModel):
    loaded: bool
    path: str
    error: str | None = None


class HealthResponse(BaseModel):
    status: str
    models: dict[str, ModelHealth]
    metrics_status: str


class SinglePrediction(BaseModel):
    model_key: Literal["cnn", "mobilenetv2"]
    model_name: str
    predicted_class: int = Field(description="0 = Correct way, 1 = Incorrect way")
    label_en: str
    label_id: str
    confidence: float = Field(ge=0.0, le=1.0)
    prob_correct: float = Field(ge=0.0, le=1.0)
    prob_incorrect: float = Field(ge=0.0, le=1.0)
    threshold: float
    inference_ms: float


class PredictResponse(BaseModel):
    filename: str
    image_width: int
    image_height: int
    requested_model: ModelChoice
    results: list[SinglePrediction]
    agreement: bool | None = None

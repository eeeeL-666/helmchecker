"""Utilitas evaluasi untuk menghitung Accuracy, Precision, Recall, F1-score,
dan Confusion Matrix, serta menyimpan hasil ke JSON/PNG untuk laporan & website.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from src.config import CLASS_NAMES, DEFAULT_THRESHOLD


def compute_classification_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = DEFAULT_THRESHOLD,
) -> dict[str, Any]:
    """Menghitung metrik utama klasifikasi biner (kelas positif = 1 / Incorrect way)."""
    from sklearn.metrics import (
        accuracy_score,
        confusion_matrix,
        f1_score,
        precision_score,
        recall_score,
    )

    y_true = np.asarray(y_true).astype(int)
    y_prob = np.asarray(y_prob).reshape(-1)
    y_pred = (y_prob >= threshold).astype(int)

    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = (int(v) for v in cm.ravel())

    return {
        "threshold": float(threshold),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "confusion_matrix": {
            "labels": CLASS_NAMES,
            "matrix": [[tn, fp], [fn, tp]],
            "tn": tn,
            "fp": fp,
            "fn": fn,
            "tp": tp,
        },
        "support": {
            "total": int(len(y_true)),
            "correct_way": int(np.sum(y_true == 0)),
            "incorrect_way": int(np.sum(y_true == 1)),
        },
    }


def save_metrics_summary(summary: dict[str, Any], output_path: str | Path) -> Path:
    """Menyimpan ringkasan metrik evaluasi dalam format JSON agar otomatis dibaca website."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    return path


def plot_training_history(history: dict[str, list[float]], title: str, output_path: str | Path) -> Path:
    """Menyimpan grafik kurva accuracy dan loss dari objek Keras History."""
    import matplotlib.pyplot as plt

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].plot(history.get("accuracy", []), label="Train")
    axes[0].plot(history.get("val_accuracy", []), label="Validation")
    axes[0].set_title(f"{title} — Accuracy")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Accuracy")
    axes[0].legend()
    axes[0].grid(alpha=0.25)

    axes[1].plot(history.get("loss", []), label="Train")
    axes[1].plot(history.get("val_loss", []), label="Validation")
    axes[1].set_title(f"{title} — Loss")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Loss")
    axes[1].legend()
    axes[1].grid(alpha=0.25)

    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_confusion_matrices(
    cnn_cm: list[list[int]],
    mobilenet_cm: list[list[int]],
    output_path: str | Path,
) -> Path:
    """Menyimpan gambar perbandingan Confusion Matrix CNN vs MobileNetV2."""
    import matplotlib.pyplot as plt

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    items = [("CNN Baseline", np.array(cnn_cm)), ("MobileNetV2 (TL)", np.array(mobilenet_cm))]
    for ax, (title, cm) in zip(axes, items):
        ax.imshow(cm, cmap="Blues")
        ax.set_title(title)
        ax.set_xticks([0, 1], labels=CLASS_NAMES)
        ax.set_yticks([0, 1], labels=CLASS_NAMES)
        ax.set_xlabel("Prediksi")
        ax.set_ylabel("Aktual")
        thresh = cm.max() / 2.0 if cm.max() else 0
        for i in range(2):
            for j in range(2):
                ax.text(
                    j, i, f"{cm[i, j]:,}",
                    ha="center", va="center",
                    color="white" if cm[i, j] > thresh else "#111827",
                    fontsize=12, fontweight="bold",
                )

    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close(fig)
    return path

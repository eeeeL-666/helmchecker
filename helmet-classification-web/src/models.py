"""Definisi arsitektur CNN Baseline dan MobileNetV2 (Transfer Learning).

Dipakai pada notebook training (Google Colab / lokal) agar kedua model memiliki
classification head yang seragam sehingga perbandingan berlangsung adil.
"""

from __future__ import annotations

from src.config import IMG_CHANNELS, IMG_HEIGHT, IMG_WIDTH


def build_cnn_baseline(
    input_shape: tuple[int, int, int] = (IMG_HEIGHT, IMG_WIDTH, IMG_CHANNELS),
    dropout_rate: float = 0.4,
    learning_rate: float = 1e-3,
):
    """CNN sederhana (from scratch) sebagai model baseline."""
    import tensorflow as tf
    from tensorflow.keras import layers, models

    inputs = layers.Input(shape=input_shape, name="input_image")

    x = layers.Conv2D(32, 3, padding="same", use_bias=False)(inputs)
    x = layers.BatchNormalization()(x)
    x = layers.ReLU()(x)
    x = layers.MaxPooling2D(2)(x)

    x = layers.Conv2D(64, 3, padding="same", use_bias=False)(x)
    x = layers.BatchNormalization()(x)
    x = layers.ReLU()(x)
    x = layers.MaxPooling2D(2)(x)

    x = layers.Conv2D(128, 3, padding="same", use_bias=False)(x)
    x = layers.BatchNormalization()(x)
    x = layers.ReLU()(x)
    x = layers.MaxPooling2D(2)(x)

    x = layers.Conv2D(256, 3, padding="same", use_bias=False)(x)
    x = layers.BatchNormalization()(x)
    x = layers.ReLU()(x)
    x = layers.GlobalAveragePooling2D()(x)

    x = layers.Dropout(dropout_rate)(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(dropout_rate * 0.75)(x)
    outputs = layers.Dense(1, activation="sigmoid", name="prob_incorrect")(x)

    model = models.Model(inputs=inputs, outputs=outputs, name="cnn_baseline")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="binary_crossentropy",
        metrics=[
            "accuracy",
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(name="recall"),
        ],
    )
    return model


def build_mobilenetv2_tl(
    input_shape: tuple[int, int, int] = (IMG_HEIGHT, IMG_WIDTH, IMG_CHANNELS),
    dropout_rate: float = 0.4,
    learning_rate: float = 1e-3,
    trainable_base: bool = False,
):
    """MobileNetV2 dengan Transfer Learning (bobot ImageNet)."""
    import tensorflow as tf
    from tensorflow.keras import layers, models

    base_model = tf.keras.applications.MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = trainable_base

    inputs = layers.Input(shape=input_shape, name="input_image")
    x = base_model(inputs, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(dropout_rate)(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(dropout_rate * 0.75)(x)
    outputs = layers.Dense(1, activation="sigmoid", name="prob_incorrect")(x)

    model = models.Model(inputs=inputs, outputs=outputs, name="mobilenetv2_tl")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="binary_crossentropy",
        metrics=[
            "accuracy",
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(name="recall"),
        ],
    )
    return model, base_model


def unfreeze_top_layers(model, base_model, unfreeze_last_n: int = 30, learning_rate: float = 1e-5):
    """Membuka sebagian layer teratas MobileNetV2 untuk tahap fine-tuning."""
    import tensorflow as tf

    base_model.trainable = True
    for layer in base_model.layers[:-unfreeze_last_n]:
        layer.trainable = False

    # BatchNorm tetap dibekukan agar statistik ImageNet tidak rusak saat batch kecil
    for layer in base_model.layers:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="binary_crossentropy",
        metrics=[
            "accuracy",
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(name="recall"),
        ],
    )
    return model

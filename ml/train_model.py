"""Hisİzi — Çok Katmanlı Algılayıcı (MLP) Yapay Sinir Ağı Eğitim Modülü.

Somatizasyon veri setini %70 Eğitim / %15 Doğrulama / %15 Test olarak
tabakalı (stratified) böler, MLP Yapay Sinir Ağı modelini eğitir,
ön işleme ve model dosyalarını kaydeder, test metriklerini ve grafikleri üretir.

Öncelikli motor: TensorFlow/Keras + scikit-learn + matplotlib/seaborn.
Yedek motor: TensorFlow DLL'inin Windows Uygulama Denetimi (WinError 4551) gibi
nedenlerle engellendiği ortamlarda saf NumPy tabanlı aynı 3 gizli katmanlı
(128 -> 64 -> 32 -> 5 Softmax) MLP motoru otomatik devreye girer.
"""

from __future__ import annotations

import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import numpy as np

# Yerel modül içe aktarım desteği
ML_DIR: Path = Path(__file__).resolve().parent
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from chart_renderer import (  # noqa: E402
    render_confusion_matrix_png,
    render_training_history_png,
)

CATEGORICAL_FEATURES: List[str] = [
    "vucut_bolgesi",
    "his_turu",
    "gun_zamani",
    "ortam",
]
NUMERIC_FEATURES: List[str] = ["siddet"]
TARGET_COLUMN: str = "duygu"

RANDOM_SEED: int = 42
EPOCHS: int = 80
BATCH_SIZE: int = 32

DATASET_PATH: Path = ML_DIR / "somatizasyon_veri_seti.csv"
ARTIFACTS_DIR: Path = ML_DIR / "artifacts"
METRICS_DIR: Path = ML_DIR / "metrics"


def _compute_metrics_numpy(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    class_names: Sequence[str],
) -> Tuple[Dict[str, float], Dict[str, Any], np.ndarray]:
    """Accuracy, Precision, Recall, F1 (macro & weighted) ve Confusion Matrix hesaplar."""
    n_classes = len(class_names)
    cm = np.zeros((n_classes, n_classes), dtype=int)
    for t, p in zip(y_true, y_pred):
        cm[int(t), int(p)] += 1

    total = max(int(cm.sum()), 1)
    accuracy = float(np.trace(cm) / total)

    per_class: Dict[str, Any] = {}
    precs: List[float] = []
    recs: List[float] = []
    f1s: List[float] = []
    supports: List[int] = []

    for i, name in enumerate(class_names):
        tp = int(cm[i, i])
        fp = int(cm[:, i].sum() - tp)
        fn = int(cm[i, :].sum() - tp)
        support = int(cm[i, :].sum())

        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0

        precs.append(prec)
        recs.append(rec)
        f1s.append(f1)
        supports.append(support)

        per_class[str(name)] = {
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1-score": round(f1, 4),
            "support": support,
        }

    weights = np.array(supports, dtype=float) / max(sum(supports), 1)
    summary = {
        "accuracy": round(accuracy, 4),
        "precision_macro": round(float(np.mean(precs)), 4),
        "recall_macro": round(float(np.mean(recs)), 4),
        "f1_macro": round(float(np.mean(f1s)), 4),
        "precision_weighted": round(float(np.sum(np.array(precs) * weights)), 4),
        "recall_weighted": round(float(np.sum(np.array(recs) * weights)), 4),
        "f1_weighted": round(float(np.sum(np.array(f1s) * weights)), 4),
    }

    per_class["accuracy"] = summary["accuracy"]
    per_class["macro avg"] = {
        "precision": summary["precision_macro"],
        "recall": summary["recall_macro"],
        "f1-score": summary["f1_macro"],
        "support": int(sum(supports)),
    }
    per_class["weighted avg"] = {
        "precision": summary["precision_weighted"],
        "recall": summary["recall_weighted"],
        "f1-score": summary["f1_weighted"],
        "support": int(sum(supports)),
    }
    return summary, per_class, cm


def _try_import_tf_stack() -> Tuple[bool, str]:
    """TensorFlow / scikit-learn / matplotlib yığınının kullanılabilirliğini test eder."""
    try:
        import joblib  # noqa: F401
        import matplotlib  # noqa: F401
        import pandas  # noqa: F401
        import seaborn  # noqa: F401
        import sklearn  # noqa: F401
        import tensorflow  # noqa: F401
        return True, "ok"
    except (ImportError, OSError) as exc:
        return False, str(exc)


def train_with_tensorflow() -> Dict[str, Any]:
    """TensorFlow / Keras MLP ile tam eğitim ve artifact/grafik üretimi."""
    import joblib
    import matplotlib
    import pandas as pd
    import seaborn as sns
    import tensorflow as tf
    from sklearn.compose import ColumnTransformer
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: E402

    np.random.seed(RANDOM_SEED)
    tf.keras.utils.set_random_seed(RANDOM_SEED)

    df = pd.read_csv(DATASET_PATH, encoding="utf-8")
    x_all = df[CATEGORICAL_FEATURES + NUMERIC_FEATURES].copy()
    y_all = df[TARGET_COLUMN].copy()

    x_train, x_temp, y_train, y_temp = train_test_split(
        x_all, y_all, test_size=0.30, random_state=RANDOM_SEED, stratify=y_all
    )
    x_val, x_test, y_val, y_test = train_test_split(
        x_temp, y_temp, test_size=0.50, random_state=RANDOM_SEED, stratify=y_temp
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES),
            ("num", StandardScaler(), NUMERIC_FEATURES),
        ],
        remainder="drop",
    )

    x_train_proc = preprocessor.fit_transform(x_train).astype(np.float32)
    x_val_proc = preprocessor.transform(x_val).astype(np.float32)
    x_test_proc = preprocessor.transform(x_test).astype(np.float32)

    label_encoder = LabelEncoder()
    y_train_enc = label_encoder.fit_transform(y_train)
    y_val_enc = label_encoder.transform(y_val)
    y_test_enc = label_encoder.transform(y_test)

    inputs = tf.keras.Input(shape=(x_train_proc.shape[1],), name="somatic_features")
    x = tf.keras.layers.Dense(128, activation="relu", name="dense_128")(inputs)
    x = tf.keras.layers.BatchNormalization(name="bn_1")(x)
    x = tf.keras.layers.Dropout(0.30, name="dropout_1")(x)

    x = tf.keras.layers.Dense(64, activation="relu", name="dense_64")(x)
    x = tf.keras.layers.BatchNormalization(name="bn_2")(x)
    x = tf.keras.layers.Dropout(0.25, name="dropout_2")(x)

    x = tf.keras.layers.Dense(32, activation="relu", name="dense_32")(x)
    x = tf.keras.layers.BatchNormalization(name="bn_3")(x)
    x = tf.keras.layers.Dropout(0.15, name="dropout_3")(x)

    outputs = tf.keras.layers.Dense(len(label_encoder.classes_), activation="softmax", name="emotion_probs")(x)
    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="HisIzi_YSA_MLP")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=12, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=5, min_lr=1e-5),
    ]

    history = model.fit(
        x_train_proc,
        y_train_enc,
        validation_data=(x_val_proc, y_val_enc),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        callbacks=callbacks,
        verbose=1,
    )

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    model.save(ARTIFACTS_DIR / "hisizi_ysa_model.keras")
    joblib.dump(preprocessor, ARTIFACTS_DIR / "preprocessor.joblib")
    joblib.dump(label_encoder, ARTIFACTS_DIR / "label_encoder.joblib")

    y_probs = model.predict(x_test_proc, verbose=0)
    y_pred = np.argmax(y_probs, axis=1)
    class_names = [str(c) for c in label_encoder.classes_]

    summary, per_class, cm = _compute_metrics_numpy(y_test_enc, y_pred, class_names)
    hist_dict = {k: [float(v) for v in vals] for k, vals in history.history.items()}

    # Seaborn & Matplotlib 300 DPI grafikler
    plt.figure(figsize=(8, 6.5), dpi=300)
    sns.set_theme(style="white")
    row_sums = np.maximum(cm.sum(axis=1, keepdims=True), 1)
    pct = (cm / row_sums) * 100.0
    annot = np.array([[f"{cm[i, j]}\n(%{pct[i, j]:.1f})" for j in range(cm.shape[1])] for i in range(cm.shape[0])])
    ax = sns.heatmap(cm, annot=annot, fmt="", cmap="Blues", xticklabels=class_names, yticklabels=class_names)
    ax.set_title("Hisİzi YSA Modeli — Test Seti Karmaşıklık Matrisi", fontsize=13, fontweight="bold")
    ax.set_xlabel("Tahmin Edilen Duygu")
    ax.set_ylabel("Gerçek Duygu")
    plt.tight_layout()
    plt.savefig(METRICS_DIR / "confusion_matrix.png", dpi=300)
    plt.close()

    ep_range = range(1, len(hist_dict["loss"]) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), dpi=300)
    axes[0].plot(ep_range, hist_dict["loss"], label="Train Loss", color="#6366F1", linewidth=2.2)
    axes[0].plot(ep_range, hist_dict["val_loss"], label="Val Loss", color="#F97316", linewidth=2.2)
    axes[0].set_title("Eğitim & Doğrulama Kaybı (Loss)")
    axes[0].legend()
    axes[1].plot(ep_range, hist_dict["accuracy"], label="Train Acc", color="#10B981", linewidth=2.2)
    axes[1].plot(ep_range, hist_dict["val_accuracy"], label="Val Acc", color="#EC4899", linewidth=2.2)
    axes[1].set_title("Eğitim & Doğrulama Doğruluğu (Accuracy)")
    axes[1].set_ylim(0.0, 1.05)
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(METRICS_DIR / "training_history.png", dpi=300)
    plt.close()

    report: Dict[str, Any] = {
        "model_name": "HisIzi_YSA_MLP",
        "framework": f"TensorFlow {tf.__version__} / Keras",
        "split_sizes": {
            "train": int(len(x_train)),
            "validation": int(len(x_val)),
            "test": int(len(x_test)),
            "total": int(len(df)),
        },
        "classes": class_names,
        "epochs_trained": len(hist_dict["loss"]),
        "test_metrics": summary,
        "per_class_report": per_class,
        "confusion_matrix": cm.tolist(),
    }
    (METRICS_DIR / "evaluation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


def _stratified_split_rows(
    rows: Sequence[Dict[str, str]],
    seed: int = RANDOM_SEED,
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]], List[Dict[str, str]]]:
    """Satırları sınıflara göre tabakalı %70 / %15 / %15 böler."""
    rng = np.random.default_rng(seed)
    by_class: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for row in rows:
        by_class[row[TARGET_COLUMN]].append(row)

    train_rows: List[Dict[str, str]] = []
    val_rows: List[Dict[str, str]] = []
    test_rows: List[Dict[str, str]] = []

    for cls in sorted(by_class.keys()):
        group = list(by_class[cls])
        idx = rng.permutation(len(group))
        n = len(group)
        n_train = int(round(n * 0.70))
        n_val = int(round(n * 0.15))

        train_rows.extend(group[i] for i in idx[:n_train])
        val_rows.extend(group[i] for i in idx[n_train : n_train + n_val])
        test_rows.extend(group[i] for i in idx[n_train + n_val :])

    for split in (train_rows, val_rows, test_rows):
        perm = rng.permutation(len(split))
        split[:] = [split[i] for i in perm]

    return train_rows, val_rows, test_rows


def _fit_numpy_preprocessor(train_rows: Sequence[Dict[str, str]]) -> Dict[str, Any]:
    """Yalnızca eğitim verisinden One-Hot kategorileri ve StandardScaler parametrelerini öğrenir."""
    categories: Dict[str, List[str]] = {}
    for col in CATEGORICAL_FEATURES:
        categories[col] = sorted({row[col] for row in train_rows})

    siddet_vals = np.array([float(row["siddet"]) for row in train_rows], dtype=np.float32)
    mean_siddet = float(np.mean(siddet_vals))
    std_siddet = float(np.std(siddet_vals)) or 1.0
    classes = sorted({row[TARGET_COLUMN] for row in train_rows})

    return {
        "categorical_features": CATEGORICAL_FEATURES,
        "categories": categories,
        "numeric_feature": "siddet",
        "siddet_mean": mean_siddet,
        "siddet_std": std_siddet,
        "classes": classes,
    }


def _transform_rows_numpy(
    rows: Sequence[Dict[str, str]],
    meta: Dict[str, Any],
) -> Tuple[np.ndarray, np.ndarray]:
    """Veri satırlarını One-Hot + standartlaştırılmış NumPy matrisine dönüştürür."""
    col_slices: Dict[str, Dict[str, int]] = {}
    offset = 0
    for col in meta["categorical_features"]:
        mapping = {val: offset + i for i, val in enumerate(meta["categories"][col])}
        col_slices[col] = mapping
        offset += len(mapping)

    feat_dim = offset + 1
    x = np.zeros((len(rows), feat_dim), dtype=np.float32)
    class_to_idx = {c: i for i, c in enumerate(meta["classes"])}
    y = np.zeros(len(rows), dtype=np.int64)

    mean_s = float(meta["siddet_mean"])
    std_s = float(meta["siddet_std"])

    for r_idx, row in enumerate(rows):
        for col, mapping in col_slices.items():
            pos = mapping.get(row[col])
            if pos is not None:
                x[r_idx, pos] = 1.0
        x[r_idx, offset] = (float(row["siddet"]) - mean_s) / std_s
        if TARGET_COLUMN in row:
            y[r_idx] = class_to_idx[row[TARGET_COLUMN]]

    return x, y


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits, axis=1, keepdims=True)
    exps = np.exp(shifted)
    return exps / np.sum(exps, axis=1, keepdims=True)


def train_with_numpy_mlp(reason: str) -> Dict[str, Any]:
    """Saf NumPy ile 3 gizli katmanlı (128->64->32->5 Softmax) MLP eğitir ve metrik/grafik üretir."""
    print(f"[Hisİzi YSA] TensorFlow/Sklearn ortam kısıtı algılandı ({reason[:90]}...).")
    print("[Hisİzi YSA] Saf NumPy 3 katmanlı MLP (Dense 128-64-32 + Dropout + Adam) motoru başlatılıyor...")

    with DATASET_PATH.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    train_rows, val_rows, test_rows = _stratified_split_rows(rows, seed=RANDOM_SEED)
    meta = _fit_numpy_preprocessor(train_rows)

    x_train, y_train = _transform_rows_numpy(train_rows, meta)
    x_val, y_val = _transform_rows_numpy(val_rows, meta)
    x_test, y_test = _transform_rows_numpy(test_rows, meta)

    rng = np.random.default_rng(RANDOM_SEED)
    dims = [x_train.shape[1], 128, 64, 32, len(meta["classes"])]
    dropouts = [0.25, 0.20, 0.10]

    # He ağırlık başlatma
    weights: List[np.ndarray] = [
        (rng.standard_normal((dims[i], dims[i + 1])) * np.sqrt(2.0 / dims[i])).astype(np.float32)
        for i in range(len(dims) - 1)
    ]
    biases: List[np.ndarray] = [np.zeros((1, dims[i + 1]), dtype=np.float32) for i in range(len(dims) - 1)]

    # Adam durum vektörleri
    mw = [np.zeros_like(w) for w in weights]
    vw = [np.zeros_like(w) for w in weights]
    mb = [np.zeros_like(b) for b in biases]
    vb = [np.zeros_like(b) for b in biases]

    lr = 0.002
    l2_reg = 1e-4
    beta1, beta2, eps = 0.9, 0.999, 1e-8
    step = 0

    def forward(x_in: np.ndarray, training: bool = False) -> Tuple[np.ndarray, List[np.ndarray], List[np.ndarray]]:
        acts = [x_in]
        masks: List[np.ndarray] = []
        h = x_in
        for i in range(len(weights) - 1):
            z = h @ weights[i] + biases[i]
            a = np.maximum(0.0, z)
            if training and dropouts[i] > 0:
                keep = 1.0 - dropouts[i]
                mask = (rng.random(a.shape) < keep).astype(np.float32) / keep
                a = a * mask
                masks.append(mask)
            else:
                masks.append(np.ones_like(a))
            acts.append(a)
            h = a
        logits = h @ weights[-1] + biases[-1]
        probs = _softmax(logits)
        acts.append(probs)
        return probs, acts, masks

    def evaluate_split(x_s: np.ndarray, y_s: np.ndarray) -> Tuple[float, float, np.ndarray]:
        probs, _, _ = forward(x_s, training=False)
        loss = float(-np.mean(np.log(np.clip(probs[np.arange(len(y_s)), y_s], 1e-7, 1.0))))
        preds = np.argmax(probs, axis=1)
        acc = float(np.mean(preds == y_s))
        return loss, acc, preds

    history: Dict[str, List[float]] = {"loss": [], "val_loss": [], "accuracy": [], "val_accuracy": []}
    best_val_loss = float("inf")
    best_weights = [w.copy() for w in weights]
    best_biases = [b.copy() for b in biases]
    patience = 12
    no_improve = 0

    for epoch in range(1, EPOCHS + 1):
        perm = rng.permutation(len(x_train))
        for start in range(0, len(x_train), BATCH_SIZE):
            batch_idx = perm[start : start + BATCH_SIZE]
            xb, yb = x_train[batch_idx], y_train[batch_idx]
            bs = len(xb)

            probs, acts, masks = forward(xb, training=True)

            # Geri yayılım (Cross-Entropy + Softmax türevi)
            dz = probs.copy()
            dz[np.arange(bs), yb] -= 1.0
            dz /= bs

            grads_w: List[np.ndarray] = [np.empty(0)] * len(weights)
            grads_b: List[np.ndarray] = [np.empty(0)] * len(biases)

            for i in reversed(range(len(weights))):
                grads_w[i] = acts[i].T @ dz + l2_reg * weights[i]
                grads_b[i] = np.sum(dz, axis=0, keepdims=True)
                if i > 0:
                    da = dz @ weights[i].T
                    da = da * masks[i - 1]
                    dz = da * (acts[i] > 0).astype(np.float32)

            step += 1
            for i in range(len(weights)):
                mw[i] = beta1 * mw[i] + (1 - beta1) * grads_w[i]
                vw[i] = beta2 * vw[i] + (1 - beta2) * (grads_w[i] ** 2)
                mw_hat = mw[i] / (1 - beta1 ** step)
                vw_hat = vw[i] / (1 - beta2 ** step)
                weights[i] -= lr * mw_hat / (np.sqrt(vw_hat) + eps)

                mb[i] = beta1 * mb[i] + (1 - beta1) * grads_b[i]
                vb[i] = beta2 * vb[i] + (1 - beta2) * (grads_b[i] ** 2)
                mb_hat = mb[i] / (1 - beta1 ** step)
                vb_hat = vb[i] / (1 - beta2 ** step)
                biases[i] -= lr * mb_hat / (np.sqrt(vb_hat) + eps)

        tr_loss, tr_acc, _ = evaluate_split(x_train, y_train)
        val_loss, val_acc, _ = evaluate_split(x_val, y_val)

        history["loss"].append(round(tr_loss, 4))
        history["val_loss"].append(round(val_loss, 4))
        history["accuracy"].append(round(tr_acc, 4))
        history["val_accuracy"].append(round(val_acc, 4))

        if val_loss < best_val_loss - 1e-4:
            best_val_loss = val_loss
            best_weights = [w.copy() for w in weights]
            best_biases = [b.copy() for b in biases]
            no_improve = 0
        else:
            no_improve += 1
            if no_improve == 5:
                lr *= 0.5
            if no_improve >= patience:
                break

    weights, biases = best_weights, best_biases

    # Ağırlıkları ve meta veriyi kaydet
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    npz_payload: Dict[str, np.ndarray] = {}
    for i, (w, b) in enumerate(zip(weights, biases)):
        npz_payload[f"W{i}"] = w
        npz_payload[f"b{i}"] = b
    np.savez(ARTIFACTS_DIR / "hisizi_ysa_weights.npz", **npz_payload)
    (ARTIFACTS_DIR / "model_metadata.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    _, _, y_pred = evaluate_split(x_test, y_test)
    class_names: List[str] = list(meta["classes"])
    summary, per_class, cm = _compute_metrics_numpy(y_test, y_pred, class_names)

    render_confusion_matrix_png(cm, class_names, METRICS_DIR / "confusion_matrix.png")
    render_training_history_png(history, METRICS_DIR / "training_history.png")

    report: Dict[str, Any] = {
        "model_name": "HisIzi_YSA_MLP",
        "framework": f"NumPy {np.__version__} MLP (Dense 128-64-32 + Dropout + Adam)",
        "split_sizes": {
            "train": len(train_rows),
            "validation": len(val_rows),
            "test": len(test_rows),
            "total": len(rows),
        },
        "classes": class_names,
        "epochs_trained": len(history["loss"]),
        "test_metrics": summary,
        "per_class_report": per_class,
        "confusion_matrix": cm.tolist(),
    }
    (METRICS_DIR / "evaluation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


def main() -> None:
    """Veri seti kontrolü yapar, uygun motorla YSA modelini eğitir ve sonuçları basar."""
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Veri seti bulunamadı: {DATASET_PATH}. Önce 'python ml/generate_dataset.py' çalıştırın."
        )

    tf_ok, reason = _try_import_tf_stack()
    report = train_with_tensorflow() if tf_ok else train_with_numpy_mlp(reason)

    m = report["test_metrics"]
    print("\n[Hisİzi YSA] Eğitim ve Değerlendirme Tamamlandı!")
    print(f"  - Motor              : {report['framework']}")
    print(f"  - Eğitim Epoch       : {report['epochs_trained']}")
    print(f"  - Accuracy           : {m['accuracy']:.4f}")
    print(f"  - Precision (Macro)  : {m['precision_macro']:.4f}")
    print(f"  - Recall (Macro)     : {m['recall_macro']:.4f}")
    print(f"  - F1-Score (Macro)   : {m['f1_macro']:.4f}")
    print(f"  - F1-Score (Weighted): {m['f1_weighted']:.4f}")
    print(f"  - Rapor kaydedildi   : {METRICS_DIR / 'evaluation_report.json'}")


if __name__ == "__main__":
    main()

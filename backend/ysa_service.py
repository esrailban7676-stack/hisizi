"""Hisİzi Backend — Eğitilmiş Yapay Sinir Ağı (MLP) Çıkarım Servisi.

FastAPI başlangıcında eğitilmiş modeli belleğe yükler:
1) Öncelik: `ml/artifacts/hisizi_ysa_model.keras` + `preprocessor.joblib` + `label_encoder.joblib`
2) Yedek (TensorFlow kısıtlı ortamlarda): `ml/artifacts/hisizi_ysa_weights.npz` + `model_metadata.json`
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

# Faz-1 eski his/bölge adlarını YSA veri seti özellik adlarına eşler
LEGACY_REGION_MAP: Dict[str, str] = {
    "mide": "karin",
    "bas": "bas",
    "karin": "karin",
    "gogus": "gogus",
    "eller": "eller",
    "bogaz": "bogaz",
    "omuzlar": "omuzlar",
    "bacaklar": "bacaklar",
}

LEGACY_SENSATION_MAP: Dict[str, str] = {
    "sicak": "sicaklik",
    "soguk": "titreme",
    "dikenli": "agri",
    "agir": "agirlik",
    "hizli": "kelebeklenme",
    "karincalanan": "karincalanma",
    "agri": "agri",
    "sikisma": "sikisma",
    "terleme": "terleme",
    "agirlik": "agirlik",
    "kelebeklenme": "kelebeklenme",
    "titreme": "titreme",
    "sicaklik": "sicaklik",
    "karincalanma": "karincalanma",
}


@dataclass(frozen=True)
class YSAPrediction:
    """Yapay Sinir Ağı modelinin tek bir girdi için tahmin çıktısı."""

    duygu: str
    confidence: float
    olasiliklar: Dict[str, float]
    model_kaynagi: str


class YSAInferenceService:
    """Eğitilmiş MLP modelini bellekte tutan ve gerçek zamanlı tahmin üreten servis."""

    def __init__(self, artifacts_dir: Path) -> None:
        self._artifacts_dir = artifacts_dir
        self._engine: str = "unloaded"
        self._keras_model: Any = None
        self._preprocessor: Any = None
        self._label_encoder: Any = None
        self._np_weights: List[np.ndarray] = []
        self._np_biases: List[np.ndarray] = []
        self._np_meta: Optional[Dict[str, Any]] = None

    @property
    def is_loaded(self) -> bool:
        return self._engine in {"tensorflow_keras", "numpy_mlp"}

    @property
    def engine_name(self) -> str:
        return self._engine

    def load(self) -> None:
        """Önce Keras modelini, mümkün değilse eğitilmiş NumPy MLP ağırlıklarını yükler."""
        keras_path = self._artifacts_dir / "hisizi_ysa_model.keras"
        prep_path = self._artifacts_dir / "preprocessor.joblib"
        le_path = self._artifacts_dir / "label_encoder.joblib"

        if keras_path.exists() and prep_path.exists() and le_path.exists():
            try:
                import joblib
                import tensorflow as tf

                self._keras_model = tf.keras.models.load_model(keras_path)
                self._preprocessor = joblib.load(prep_path)
                self._label_encoder = joblib.load(le_path)
                self._engine = "tensorflow_keras"
                return
            except (ImportError, OSError):
                # TensorFlow yerel DLL kısıtı varsa eğitilmiş NumPy ağırlıklarına geç
                pass

        npz_path = self._artifacts_dir / "hisizi_ysa_weights.npz"
        meta_path = self._artifacts_dir / "model_metadata.json"
        if npz_path.exists() and meta_path.exists():
            data = np.load(npz_path)
            self._np_meta = json.loads(meta_path.read_text(encoding="utf-8"))
            self._np_weights = []
            self._np_biases = []
            layer_idx = 0
            while f"W{layer_idx}" in data:
                self._np_weights.append(data[f"W{layer_idx}"].astype(np.float32))
                self._np_biases.append(data[f"b{layer_idx}"].astype(np.float32))
                layer_idx += 1
            self._engine = "numpy_mlp"
            return

        self._engine = "fallback_rules"

    def _normalize_features(
        self,
        vucut_bolgesi: str,
        his_turu: str,
        siddet: int,
        gun_zamani: str,
        ortam: str,
    ) -> Dict[str, Any]:
        return {
            "vucut_bolgesi": LEGACY_REGION_MAP.get(vucut_bolgesi, "karin"),
            "his_turu": LEGACY_SENSATION_MAP.get(his_turu, "sikisma"),
            "siddet": int(max(1, min(5, siddet))),
            "gun_zamani": gun_zamani,
            "ortam": ortam,
        }

    def _predict_numpy(self, features: Dict[str, Any]) -> YSAPrediction:
        assert self._np_meta is not None
        meta = self._np_meta

        offset = 0
        col_slices: Dict[str, Dict[str, int]] = {}
        for col in meta["categorical_features"]:
            mapping = {val: offset + i for i, val in enumerate(meta["categories"][col])}
            col_slices[col] = mapping
            offset += len(mapping)

        x = np.zeros((1, offset + 1), dtype=np.float32)
        for col, mapping in col_slices.items():
            pos = mapping.get(str(features[col]))
            if pos is not None:
                x[0, pos] = 1.0
        x[0, offset] = (float(features["siddet"]) - float(meta["siddet_mean"])) / float(meta["siddet_std"])

        h = x
        for i in range(len(self._np_weights) - 1):
            h = np.maximum(0.0, h @ self._np_weights[i] + self._np_biases[i])
        logits = h @ self._np_weights[-1] + self._np_biases[-1]
        shifted = logits - np.max(logits, axis=1, keepdims=True)
        probs = np.exp(shifted) / np.sum(np.exp(shifted), axis=1, keepdims=True)
        prob_vec = probs[0]

        classes: List[str] = list(meta["classes"])
        best_idx = int(np.argmax(prob_vec))
        olasiliklar = {cls: round(float(prob_vec[i]), 4) for i, cls in enumerate(classes)}

        return YSAPrediction(
            duygu=classes[best_idx],
            confidence=round(float(prob_vec[best_idx]), 4),
            olasiliklar=olasiliklar,
            model_kaynagi="HisIzi_YSA_MLP (NumPy Weights)",
        )

    def _predict_keras(self, features: Dict[str, Any]) -> YSAPrediction:
        import pandas as pd

        df = pd.DataFrame([features])
        x_proc = self._preprocessor.transform(df).astype(np.float32)
        probs = self._keras_model.predict(x_proc, verbose=0)[0]
        classes = [str(c) for c in self._label_encoder.classes_]
        best_idx = int(np.argmax(probs))
        olasiliklar = {cls: round(float(probs[i]), 4) for i, cls in enumerate(classes)}

        return YSAPrediction(
            duygu=classes[best_idx],
            confidence=round(float(probs[best_idx]), 4),
            olasiliklar=olasiliklar,
            model_kaynagi="HisIzi_YSA_MLP (TensorFlow/Keras)",
        )

    def predict(
        self,
        vucut_bolgesi: str,
        his_turu: str,
        siddet: int,
        gun_zamani: str = "okul_saati",
        ortam: str = "okul",
    ) -> YSAPrediction:
        """Bedensel sinyallerden duygu sınıfını ve güven skorunu tahmin eder."""
        features = self._normalize_features(
            vucut_bolgesi=vucut_bolgesi,
            his_turu=his_turu,
            siddet=siddet,
            gun_zamani=gun_zamani,
            ortam=ortam,
        )

        if self._engine == "tensorflow_keras":
            return self._predict_keras(features)
        if self._engine == "numpy_mlp":
            return self._predict_numpy(features)

        # Model dosyası henüz yoksa güvenli yerel kural yedeği
        fallback_emotion = "Kaygı"
        if features["his_turu"] in {"kelebeklenme", "karincalanma"}:
            fallback_emotion = "Heyecan"
        elif features["his_turu"] == "sicaklik":
            fallback_emotion = "Öfke"
        elif features["vucut_bolgesi"] == "bogaz":
            fallback_emotion = "Üzüntü"
        elif features["vucut_bolgesi"] in {"omuzlar", "bacaklar"} and features["his_turu"] == "agirlik":
            fallback_emotion = "Yalnızlık"

        return YSAPrediction(
            duygu=fallback_emotion,
            confidence=0.65,
            olasiliklar={fallback_emotion: 0.65},
            model_kaynagi="Pedagojik Kural Yedeği",
        )

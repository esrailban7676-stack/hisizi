"""Hisİzi — Çocuk Somatizasyon Sentetik Veri Seti Üreticisi.

7–10 yaş çocuk psikolojisindeki somatizasyon (duygunun bedenselleşmesi)
literatürüne dayalı olarak, 5 duygu sınıfı arasında dengeli ve gerçekçi
~2.000 satırlık eğitim/doğrulama/test veri seti oluşturur.
"""

from __future__ import annotations

import argparse
import csv
import random
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

TARGET_EMOTIONS: Tuple[str, ...] = (
    "Kaygı",
    "Öfke",
    "Üzüntü",
    "Yalnızlık",
    "Heyecan",
)

BODY_REGIONS: Tuple[str, ...] = (
    "bas",
    "karin",
    "gogus",
    "eller",
    "bogaz",
    "omuzlar",
    "bacaklar",
)

SENSATION_TYPES: Tuple[str, ...] = (
    "agri",
    "sikisma",
    "terleme",
    "agirlik",
    "kelebeklenme",
    "titreme",
    "sicaklik",
    "karincalanma",
)

TIME_OF_DAY: Tuple[str, ...] = (
    "sabah",
    "okul_saati",
    "aksam",
    "gece",
)

ENVIRONMENTS: Tuple[str, ...] = (
    "ev",
    "okul",
    "oyun_alani",
    "uyku_oncesi",
)


@dataclass(frozen=True)
class SomaticProfile:
    """Her duygu sınıfının ağırlıklı bedensel ve bağlamsal dağılım profili."""

    region_weights: Dict[str, float]
    sensation_weights: Dict[str, float]
    intensity_weights: Dict[int, float]
    time_weights: Dict[str, float]
    env_weights: Dict[str, float]


# Pedagojik ve somatizasyon literatürüne uyumlu olasılık profilleri.
# Doğal örtüşmeler (ör. karın + kelebeklenme: hem Kaygı hem Heyecan) korunarak
# YSA modelinin çoklu özellik etkileşimlerini öğrenmesi sağlanır.
EMOTION_PROFILES: Dict[str, SomaticProfile] = {
    "Kaygı": SomaticProfile(
        region_weights={
            "karin": 0.44,
            "eller": 0.30,
            "gogus": 0.12,
            "bogaz": 0.08,
            "bas": 0.04,
            "omuzlar": 0.01,
            "bacaklar": 0.01,
        },
        sensation_weights={
            "terleme": 0.36,
            "agri": 0.30,
            "sikisma": 0.20,
            "titreme": 0.08,
            "kelebeklenme": 0.03,
            "agirlik": 0.01,
            "karincalanma": 0.01,
            "sicaklik": 0.01,
        },
        intensity_weights={1: 0.03, 2: 0.12, 3: 0.30, 4: 0.35, 5: 0.20},
        time_weights={"sabah": 0.48, "okul_saati": 0.36, "aksam": 0.08, "gece": 0.08},
        env_weights={"okul": 0.62, "ev": 0.20, "uyku_oncesi": 0.14, "oyun_alani": 0.04},
    ),
    "Öfke": SomaticProfile(
        region_weights={
            "bas": 0.40,
            "eller": 0.32,
            "gogus": 0.18,
            "omuzlar": 0.06,
            "bogaz": 0.02,
            "karin": 0.01,
            "bacaklar": 0.01,
        },
        sensation_weights={
            "sicaklik": 0.50,
            "titreme": 0.24,
            "sikisma": 0.16,
            "agri": 0.06,
            "terleme": 0.02,
            "karincalanma": 0.01,
            "agirlik": 0.005,
            "kelebeklenme": 0.005,
        },
        intensity_weights={1: 0.01, 2: 0.06, 3: 0.18, 4: 0.38, 5: 0.37},
        time_weights={"sabah": 0.10, "okul_saati": 0.46, "aksam": 0.38, "gece": 0.06},
        env_weights={"okul": 0.38, "oyun_alani": 0.36, "ev": 0.24, "uyku_oncesi": 0.02},
    ),
    "Üzüntü": SomaticProfile(
        region_weights={
            "bogaz": 0.46,
            "gogus": 0.34,
            "bas": 0.10,
            "omuzlar": 0.06,
            "karin": 0.02,
            "bacaklar": 0.01,
            "eller": 0.01,
        },
        sensation_weights={
            "sikisma": 0.44,
            "agirlik": 0.32,
            "agri": 0.16,
            "titreme": 0.04,
            "sicaklik": 0.01,
            "terleme": 0.01,
            "karincalanma": 0.01,
            "kelebeklenme": 0.01,
        },
        intensity_weights={1: 0.08, 2: 0.30, 3: 0.38, 4: 0.18, 5: 0.06},
        time_weights={"sabah": 0.08, "okul_saati": 0.16, "aksam": 0.58, "gece": 0.18},
        env_weights={"ev": 0.62, "uyku_oncesi": 0.20, "okul": 0.14, "oyun_alani": 0.04},
    ),
    "Yalnızlık": SomaticProfile(
        region_weights={
            "omuzlar": 0.44,
            "bacaklar": 0.26,
            "gogus": 0.16,
            "karin": 0.10,
            "bogaz": 0.02,
            "bas": 0.01,
            "eller": 0.01,
        },
        sensation_weights={
            "agirlik": 0.58,
            "agri": 0.16,
            "karincalanma": 0.10,
            "sikisma": 0.08,
            "terleme": 0.03,
            "titreme": 0.02,
            "kelebeklenme": 0.02,
            "sicaklik": 0.01,
        },
        intensity_weights={1: 0.12, 2: 0.34, 3: 0.34, 4: 0.15, 5: 0.05},
        time_weights={"sabah": 0.04, "okul_saati": 0.24, "aksam": 0.18, "gece": 0.54},
        env_weights={"uyku_oncesi": 0.50, "oyun_alani": 0.36, "ev": 0.10, "okul": 0.04},
    ),
    "Heyecan": SomaticProfile(
        region_weights={
            "karin": 0.40,
            "bacaklar": 0.30,
            "eller": 0.20,
            "gogus": 0.07,
            "bas": 0.01,
            "omuzlar": 0.01,
            "bogaz": 0.01,
        },
        sensation_weights={
            "kelebeklenme": 0.52,
            "karincalanma": 0.34,
            "sicaklik": 0.06,
            "terleme": 0.04,
            "titreme": 0.02,
            "sikisma": 0.01,
            "agirlik": 0.005,
            "agri": 0.005,
        },
        intensity_weights={1: 0.05, 2: 0.18, 3: 0.32, 4: 0.28, 5: 0.17},
        time_weights={"sabah": 0.44, "okul_saati": 0.34, "aksam": 0.18, "gece": 0.04},
        env_weights={"oyun_alani": 0.54, "ev": 0.26, "okul": 0.18, "uyku_oncesi": 0.02},
    ),
}


def weighted_choice(rng: random.Random, weights: Dict[str | int, float]) -> str | int:
    """Ağırlık sözlüğünden tek bir öğe örnekler."""
    items: Sequence[str | int] = list(weights.keys())
    probs: Sequence[float] = list(weights.values())
    return rng.choices(items, weights=probs, k=1)[0]


def apply_domain_correlations(
    rng: random.Random,
    emotion: str,
    region: str,
    sensation: str,
    intensity: int,
    time_of_day: str,
    environment: str,
) -> Tuple[str, str, int, str, str]:
    """Çocuk somatizasyonundaki gerçekçi bağlam-beden korelasyonlarını uygular."""
    # Gece seçildiyse ortamın uyku_oncesi veya ev olma olasılığını tutarlı tut
    if time_of_day == "gece" and environment in ("okul", "oyun_alani"):
        environment = rng.choices(["uyku_oncesi", "ev"], weights=[0.75, 0.25], k=1)[0]

    # Okul saati seçildiyse ortamın uyku_oncesi olmasını engelle
    if time_of_day == "okul_saati" and environment == "uyku_oncesi":
        environment = rng.choices(["okul", "oyun_alani"], weights=[0.75, 0.25], k=1)[0]

    # Duygu-özgü güçlü etkileşim ipuçları (gerçek çocuk deneyimleri)
    if emotion == "Kaygı" and region == "karin" and rng.random() < 0.35:
        sensation = rng.choice(["agri", "sikisma"])
    elif emotion == "Öfke" and region == "eller" and rng.random() < 0.40:
        sensation = rng.choice(["sicaklik", "titreme", "sikisma"])
    elif emotion == "Heyecan" and region == "karin" and rng.random() < 0.45:
        sensation = "kelebeklenme"
    elif emotion == "Üzüntü" and region == "bogaz" and rng.random() < 0.45:
        sensation = "sikisma"
    elif emotion == "Yalnızlık" and environment == "oyun_alani" and rng.random() < 0.45:
        sensation = "agirlik"

    return region, sensation, intensity, time_of_day, environment


def generate_dataset(
    total_samples: int = 2000,
    seed: int = 42,
    noise_rate: float = 0.04,
) -> List[Dict[str, str | int]]:
    """5 duygu sınıfında dengeli sentetik somatizasyon veri seti üretir.

    Args:
        total_samples: Toplam üretilecek satır sayısı (varsayılan 2000).
        seed: Tekrarlanabilirlik için rastgelelik tohumu.
        noise_rate: Gerçekçi belirsizlik için düşük gürültü oranı.

    Returns:
        CSV satır sözlüklerinden oluşan karıştırılmış liste.
    """
    rng = random.Random(seed)
    per_class = total_samples // len(TARGET_EMOTIONS)
    remainder = total_samples % len(TARGET_EMOTIONS)

    rows: List[Dict[str, str | int]] = []

    for idx, emotion in enumerate(TARGET_EMOTIONS):
        count = per_class + (1 if idx < remainder else 0)
        profile = EMOTION_PROFILES[emotion]

        for _ in range(count):
            # Düşük oranlı gerçekçi somatizasyon örtüşmesi / gürültüsü
            if rng.random() < noise_rate:
                region = rng.choice(BODY_REGIONS)
                sensation = rng.choice(SENSATION_TYPES)
                intensity = rng.randint(1, 5)
                time_of_day = rng.choice(TIME_OF_DAY)
                environment = rng.choice(ENVIRONMENTS)
            else:
                region = str(weighted_choice(rng, profile.region_weights))
                sensation = str(weighted_choice(rng, profile.sensation_weights))
                intensity = int(weighted_choice(rng, profile.intensity_weights))
                time_of_day = str(weighted_choice(rng, profile.time_weights))
                environment = str(weighted_choice(rng, profile.env_weights))

            region, sensation, intensity, time_of_day, environment = (
                apply_domain_correlations(
                    rng, emotion, region, sensation, intensity, time_of_day, environment
                )
            )

            rows.append(
                {
                    "vucut_bolgesi": region,
                    "his_turu": sensation,
                    "siddet": intensity,
                    "gun_zamani": time_of_day,
                    "ortam": environment,
                    "duygu": emotion,
                }
            )

    rng.shuffle(rows)
    return rows


def save_csv(rows: Sequence[Dict[str, str | int]], output_path: Path) -> None:
    """Üretilen satırları UTF-8 CSV dosyasına yazar."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "vucut_bolgesi",
        "his_turu",
        "siddet",
        "gun_zamani",
        "ortam",
        "duygu",
    ]
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    """Komut satırı argümanlarını ayrıştırır."""
    default_out = Path(__file__).resolve().parent / "somatizasyon_veri_seti.csv"
    parser = argparse.ArgumentParser(
        description="Hisİzi çocuk somatizasyon sentetik veri seti üreticisi"
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=2000,
        help="Toplam örnek sayısı (varsayılan: 2000)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Rastgelelik tohumu (varsayılan: 42)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=default_out,
        help="Çıktı CSV dosya yolu",
    )
    return parser.parse_args()


def main() -> None:
    """Veri setini üretir, kaydeder ve sınıf dağılımını raporlar."""
    args = parse_args()
    rows = generate_dataset(total_samples=args.samples, seed=args.seed)
    save_csv(rows, args.output)

    counts = Counter(row["duygu"] for row in rows)
    print(f"[Hisİzi ML] Veri seti oluşturuldu: {args.output}")
    print(f"[Hisİzi ML] Toplam satır: {len(rows)}")
    for emotion in TARGET_EMOTIONS:
        print(f"  - {emotion}: {counts[emotion]} örnek")


if __name__ == "__main__":
    main()

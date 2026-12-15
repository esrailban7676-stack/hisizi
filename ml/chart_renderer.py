"""Hisİzi — Bağımlılıksız PNG Grafik Üretici (Confusion Matrix & Eğitim Grafikleri).

Matplotlib/Seaborn kurulu olmadığında bile test metriklerinden temiz, yüksek
çözünürlüklü Confusion Matrix ve Loss/Accuracy grafik PNG dosyaları üretir.
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np

# 5x7 kompakt piksel yazı tipi (ASCII + Türkçe harf karşılıkları)
FONT_5X7: Dict[str, List[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "10101", "11001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "%": ["11001", "11010", "00100", "00100", "01011", "10011", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "/": ["00001", "00010", "00100", "00100", "01000", "10000", "00000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}

TR_TO_ASCII = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def _write_png(path: Path, img: np.ndarray) -> None:
    """(H, W, 3) uint8 dizisini PNG dosyasına yazar."""
    h, w, _ = img.shape
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw.extend(img[y].tobytes())

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack("!I", len(data))
            + tag
            + data
            + struct.pack("!I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def _draw_rect(
    img: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: Tuple[int, int, int],
) -> None:
    h, w, _ = img.shape
    x0c, x1c = max(0, x0), min(w, x1)
    y0c, y1c = max(0, y0), min(h, y1)
    if x0c < x1c and y0c < y1c:
        img[y0c:y1c, x0c:x1c] = color


def _draw_line(
    img: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: Tuple[int, int, int],
    thickness: int = 2,
) -> None:
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    xs = np.linspace(x0, x1, steps + 1)
    ys = np.linspace(y0, y1, steps + 1)
    r = max(1, thickness // 2)
    h, w, _ = img.shape
    for x, y in zip(xs, ys):
        ix, iy = int(round(x)), int(round(y))
        img[max(0, iy - r) : min(h, iy + r + 1), max(0, ix - r) : min(w, ix + r + 1)] = color


def _draw_text(
    img: np.ndarray,
    text: str,
    x: int,
    y: int,
    color: Tuple[int, int, int],
    scale: int = 2,
    center: bool = False,
) -> None:
    clean = text.translate(TR_TO_ASCII).upper()
    char_w = 6 * scale
    total_w = len(clean) * char_w - scale
    start_x = x - total_w // 2 if center else x
    h, w, _ = img.shape

    for idx, ch in enumerate(clean):
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        gx = start_x + idx * char_w
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    px = gx + col_i * scale
                    py = y + row_i * scale
                    if 0 <= px < w and 0 <= py < h:
                        img[py : min(h, py + scale), px : min(w, px + scale)] = color


def render_confusion_matrix_png(
    cm: np.ndarray,
    class_names: Sequence[str],
    output_path: Path,
) -> None:
    """Karmaşıklık matrisini temiz ve okunabilir PNG olarak kaydeder."""
    n = len(class_names)
    width, height = 920, 740
    img = np.full((height, width, 3), 255, dtype=np.uint8)

    _draw_text(img, "HISIZI YSA MODELI - KARMASIKLIK MATRISI (TEST SETI)", width // 2, 26, (30, 41, 59), scale=2, center=True)

    left, top = 260, 110
    cell = 100
    max_val = max(int(cm.max()), 1)
    row_sums = np.maximum(cm.sum(axis=1), 1)

    for i in range(n):
        # Satır etiketi (Gerçek) — sol başlıkla çakışmayacak mesafede
        lbl = str(class_names[i])
        _draw_text(img, lbl, left - 18 - len(lbl) * 12, top + i * cell + cell // 2 - 7, (51, 65, 85), scale=2)
        for j in range(n):
            val = int(cm[i, j])
            ratio = val / max_val
            # Yumuşak mavi ısı haritası
            r = int(241 - ratio * 204)
            g = int(245 - ratio * 146)
            b = int(249 - ratio * 14)
            x0, y0 = left + j * cell, top + i * cell
            _draw_rect(img, x0 + 2, y0 + 2, x0 + cell - 2, y0 + cell - 2, (r, g, b))

            txt_col = (255, 255, 255) if ratio > 0.55 else (15, 23, 42)
            pct = (val / row_sums[i]) * 100.0
            _draw_text(img, str(val), x0 + cell // 2, y0 + 28, txt_col, scale=3, center=True)
            _draw_text(img, f"%{pct:.1f}", x0 + cell // 2, y0 + 62, txt_col, scale=2, center=True)

    # Sütun etiketleri (Tahmin)
    for j in range(n):
        cx = left + j * cell + cell // 2
        _draw_text(img, str(class_names[j]), cx, top + n * cell + 18, (51, 65, 85), scale=2, center=True)

    _draw_text(img, "TAHMIN EDILEN DUYGU", left + (n * cell) // 2, top + n * cell + 58, (30, 41, 59), scale=2, center=True)
    _draw_text(img, "GERCEK", 26, top + (n * cell) // 2 - 14, (30, 41, 59), scale=2)
    _draw_text(img, "DUYGU", 32, top + (n * cell) // 2 + 10, (30, 41, 59), scale=2)

    _write_png(output_path, img)


def render_training_history_png(
    history: Dict[str, List[float]],
    output_path: Path,
) -> None:
    """Eğitim & doğrulama Loss ve Accuracy eğrilerini yan yana PNG olarak kaydeder."""
    width, height = 1120, 480
    img = np.full((height, width, 3), 255, dtype=np.uint8)

    _draw_text(img, "HISIZI YAPAY SINIR AGI (MLP) EGITIM SURECI", width // 2, 22, (30, 41, 59), scale=2, center=True)

    panels = [
        {
            "title": "KAYIP (CROSS-ENTROPY LOSS)",
            "x0": 80,
            "y0": 85,
            "pw": 440,
            "ph": 310,
            "train": history["loss"],
            "val": history["val_loss"],
            "train_col": (99, 102, 241),
            "val_col": (249, 115, 22),
            "y_min": 0.0,
            "y_max": max(max(history["loss"] + history["val_loss"]), 0.5) * 1.1,
            "legend": ("TRAIN LOSS", "VAL LOSS"),
        },
        {
            "title": "DOGRULUK (ACCURACY)",
            "x0": 620,
            "y0": 85,
            "pw": 440,
            "ph": 310,
            "train": history["accuracy"],
            "val": history["val_accuracy"],
            "train_col": (16, 185, 129),
            "val_col": (236, 72, 153),
            "y_min": 0.0,
            "y_max": 1.05,
            "legend": ("TRAIN ACC", "VAL ACC"),
        },
    ]

    for p in panels:
        x0, y0, pw, ph = p["x0"], p["y0"], p["pw"], p["ph"]
        _draw_text(img, p["title"], x0 + pw // 2, y0 - 26, (51, 65, 85), scale=2, center=True)
        _draw_rect(img, x0, y0, x0 + pw, y0 + ph, (248, 250, 252))

        # Yatay ızgara çizgileri ve Y ekseni değerleri
        for k in range(5):
            frac = k / 4.0
            gy = int(y0 + ph - frac * ph)
            _draw_line(img, x0, gy, x0 + pw, gy, (226, 232, 240), thickness=1)
            yval = p["y_min"] + frac * (p["y_max"] - p["y_min"])
            _draw_text(img, f"{yval:.2f}", x0 - 54, gy - 6, (100, 116, 139), scale=2)

        # Eksen çizgileri
        _draw_line(img, x0, y0, x0, y0 + ph, (100, 116, 139), thickness=2)
        _draw_line(img, x0, y0 + ph, x0 + pw, y0 + ph, (100, 116, 139), thickness=2)

        n_ep = len(p["train"])
        for series, col in ((p["train"], p["train_col"]), (p["val"], p["val_col"])):
            pts: List[Tuple[int, int]] = []
            for idx, val in enumerate(series):
                px = x0 + int((idx / max(n_ep - 1, 1)) * (pw - 12)) + 6
                norm_y = (val - p["y_min"]) / max(p["y_max"] - p["y_min"], 1e-6)
                py = y0 + ph - int(np.clip(norm_y, 0.0, 1.0) * (ph - 12)) - 6
                pts.append((px, py))
            for a, b in zip(pts[:-1], pts[1:]):
                _draw_line(img, a[0], a[1], b[0], b[1], col, thickness=3)

        # X ekseni etiketi & Lejant
        _draw_text(img, f"EPOCH (1 - {n_ep})", x0 + pw // 2, y0 + ph + 16, (71, 85, 105), scale=2, center=True)
        _draw_rect(img, x0 + 18, y0 + ph + 44, x0 + 38, y0 + ph + 54, p["train_col"])
        _draw_text(img, p["legend"][0], x0 + 46, y0 + ph + 42, (51, 65, 85), scale=2)
        _draw_rect(img, x0 + 225, y0 + ph + 44, x0 + 245, y0 + ph + 54, p["val_col"])
        _draw_text(img, p["legend"][1], x0 + 253, y0 + ph + 42, (51, 65, 85), scale=2)

    _write_png(output_path, img)

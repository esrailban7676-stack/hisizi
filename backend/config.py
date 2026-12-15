"""Hisİzi Backend — Ortam Değişkenleri ve Uygulama Yapılandırması."""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass
from pathlib import Path
from typing import List

from dotenv import load_dotenv

BACKEND_DIR: Path = Path(__file__).resolve().parent
PROJECT_ROOT: Path = BACKEND_DIR.parent

# .env dosyasını öncelikle backend/ ardından proje kökünden yükle
load_dotenv(BACKEND_DIR / ".env")
load_dotenv(PROJECT_ROOT / ".env")


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Tüm gizli anahtarlar ve bağlantılar yalnızca ortam değişkenlerinden okunur."""

    db_host: str
    db_port: int
    db_user: str
    db_password: str
    db_name: str
    db_use_ssl: bool
    db_ssl_ca: str | None
    db_fallback_in_memory: bool
    gemini_api_key: str | None
    jwt_secret: str
    allowed_origins: List[str]
    ml_artifacts_dir: Path


def load_settings() -> Settings:
    """Ortam değişkenlerinden güvenli yapılandırma nesnesi oluşturur."""
    raw_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    origins = [o.strip() for o in raw_origins.split(",") if o.strip()]

    raw_jwt = os.getenv("JWT_SECRET", "").strip()
    if not raw_jwt or raw_jwt == "guclu_rastgele_bir_gizli_anahtar_belirleyin":
        # Geliştirme ortamında sabit sır gömmek yerine oturuma özel rastgele anahtar üret
        raw_jwt = secrets.token_urlsafe(32)

    raw_gemini = os.getenv("GEMINI_API_KEY", "").strip()
    gemini_key = (
        None
        if (not raw_gemini or raw_gemini == "buraya_api_anahtarinizi_yazin")
        else raw_gemini
    )

    ssl_ca = os.getenv("DB_SSL_CA", "").strip() or None

    return Settings(
        db_host=os.getenv("DB_HOST", "localhost").strip(),
        db_port=int(os.getenv("DB_PORT", "3306")),
        db_user=os.getenv("DB_USER", "root").strip(),
        db_password=os.getenv("DB_PASSWORD", ""),
        db_name=os.getenv("DB_NAME", "hisizi_db").strip(),
        db_use_ssl=_parse_bool(os.getenv("DB_USE_SSL"), default=False),
        db_ssl_ca=ssl_ca,
        db_fallback_in_memory=_parse_bool(os.getenv("DB_FALLBACK_IN_MEMORY"), default=True),
        gemini_api_key=gemini_key,
        jwt_secret=raw_jwt,
        allowed_origins=origins,
        ml_artifacts_dir=PROJECT_ROOT / "ml" / "artifacts",
    )


settings: Settings = load_settings()

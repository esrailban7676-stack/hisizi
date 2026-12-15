"""Hisİzi — FastAPI Hibrit Yapay Zekâ Çekirdek API Sunucusu.

Özellikler:
- Başlangıçta (lifespan) eğitilmiş YSA modelini belleğe yükler.
- Pydantic v2 ile sıkı girdi doğrulaması, `bcrypt` PIN hashleme, JWT veli oturumu.
- KVKK uyumlu veri minimizasyonu ve IP tabanlı hız sınırlama (rate-limiting).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from collections import defaultdict
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator, Dict, List, Literal, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from config import settings
from database import DatabaseManager
from pedagogy import translate_emotion
from ysa_service import YSAInferenceService

try:
    import bcrypt  # type: ignore[import-untyped]

    BCRYPT_AVAILABLE = True
except ImportError:
    bcrypt = None  # type: ignore[assignment]
    BCRYPT_AVAILABLE = False

try:
    import jwt as pyjwt  # type: ignore[import-untyped]

    PYJWT_AVAILABLE = True
except ImportError:
    pyjwt = None  # type: ignore[assignment]
    PYJWT_AVAILABLE = False


# İzin verilen vücut bölgeleri, his türleri, gün zamanı ve ortam değerleri
AllowedRegion = Literal[
    "bas", "bogaz", "gogus", "mide", "karin", "eller", "omuzlar", "bacaklar"
]
AllowedSensation = Literal[
    "sicak",
    "soguk",
    "dikenli",
    "agir",
    "hizli",
    "karincalanan",
    "agri",
    "sikisma",
    "terleme",
    "agirlik",
    "kelebeklenme",
    "titreme",
    "sicaklik",
    "karincalanma",
]
AllowedTime = Literal["sabah", "okul_saati", "aksam", "gece"]
AllowedEnv = Literal["ev", "okul", "oyun_alani", "uyku_oncesi"]


# ---------- Güvenlik Yardımcıları (PIN Hashleme, JWT & Rate-Limiting) ----------


def hash_pin(pin: str) -> str:
    """4-6 haneli veli PIN kodunu bcrypt (veya yedek PBKDF2-HMAC) ile hashler."""
    if BCRYPT_AVAILABLE:
        return bcrypt.hashpw(pin.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), salt.encode("utf-8"), 120_000).hex()
    return f"pbkdf2_sha256${salt}${digest}"


def verify_pin(pin: str, stored_hash: str) -> bool:
    """Veli PIN kodunu saklanan hash ile sabit zamanlı doğrular."""
    if stored_hash.startswith("pbkdf2_sha256$"):
        _, salt, expected = stored_hash.split("$", 2)
        actual = hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), salt.encode("utf-8"), 120_000).hex()
        return hmac.compare_digest(actual, expected)

    if BCRYPT_AVAILABLE:
        return bool(bcrypt.checkpw(pin.encode("utf-8"), stored_hash.encode("utf-8")))
    return False


def create_access_token(profil_id: int, expires_in_seconds: int = 3600) -> str:
    """Veli oturumu için HS256 imzalı JWT üretir."""
    payload = {
        "sub": str(profil_id),
        "role": "veli",
        "exp": int(time.time()) + expires_in_seconds,
    }
    if PYJWT_AVAILABLE:
        return str(pyjwt.encode(payload, settings.jwt_secret, algorithm="HS256"))

    # PyJWT kurulu değilse standart HS256 JWT üretimi
    header_b64 = base64.urlsafe_b64encode(
        json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode()
    ).rstrip(b"=")
    payload_b64 = base64.urlsafe_b64encode(
        json.dumps(payload, separators=(",", ":")).encode()
    ).rstrip(b"=")
    signing_input = header_b64 + b"." + payload_b64
    sig = hmac.new(settings.jwt_secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    sig_b64 = base64.urlsafe_b64encode(sig).rstrip(b"=")
    return (signing_input + b"." + sig_b64).decode("ascii")


def decode_access_token(token: str) -> Dict[str, Any]:
    """Veli JWT tokenını doğrular."""
    if PYJWT_AVAILABLE:
        try:
            return dict(pyjwt.decode(token, settings.jwt_secret, algorithms=["HS256"]))
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Geçersiz veya süresi dolmuş oturum anahtarı.",
            ) from exc

    try:
        header_b64, payload_b64, sig_b64 = token.split(".")
        signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
        expected_sig = hmac.new(
            settings.jwt_secret.encode("utf-8"), signing_input, hashlib.sha256
        ).digest()
        expected_b64 = base64.urlsafe_b64encode(expected_sig).rstrip(b"=").decode("ascii")
        if not hmac.compare_digest(sig_b64, expected_b64):
            raise ValueError("İmza uyuşmuyor")

        padded = payload_b64 + "=" * (-len(payload_b64) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
        if int(payload.get("exp", 0)) < int(time.time()):
            raise ValueError("Token süresi doldu")
        return dict(payload)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz veya süresi dolmuş oturum anahtarı.",
        ) from exc


class SimpleRateLimiter:
    """Kayan pencereli hafif bellek-içi hız sınırlayıcı (dakikada 60 istek)."""

    def __init__(self, max_requests: int = 60, window_seconds: int = 60) -> None:
        self._max = max_requests
        self._window = window_seconds
        self._hits: Dict[str, List[float]] = defaultdict(list)

    def check(self, client_key: str) -> None:
        now = time.monotonic()
        cutoff = now - self._window
        recent = [ts for ts in self._hits[client_key] if ts > cutoff]
        if len(recent) >= self._max:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Çok fazla istek gönderildi. Lütfen kısa bir süre sonra tekrar deneyin.",
            )
        recent.append(now)
        self._hits[client_key] = recent


# ---------- Pydantic v2 İstek & Yanıt Modelleri ----------


class ProfileCreateRequest(BaseModel):
    takma_ad: str = Field(..., min_length=2, max_length=40, pattern=r"^[A-Za-zÇĞİÖŞÜçğıöşü0-9 _-]+$")
    yas: int = Field(..., ge=6, le=12)
    veli_pin: str = Field(..., min_length=4, max_length=6, pattern=r"^\d{4,6}$")


class ParentVerifyRequest(BaseModel):
    profil_id: int = Field(..., ge=1)
    veli_pin: str = Field(..., min_length=4, max_length=6, pattern=r"^\d{4,6}$")


class FeelingAnalyzeRequest(BaseModel):
    profil_id: Optional[int] = Field(default=None, ge=1)
    bolge: AllowedRegion
    his_turu: AllowedSensation
    renk_kodu: str = Field(default="#6366F1", pattern=r"^#[0-9A-Fa-f]{6}$")
    siddet: int = Field(default=3, ge=1, le=5)
    gun_zamani: AllowedTime = Field(default="okul_saati")
    ortam: AllowedEnv = Field(default="okul")


class FeelingAnalyzeResponse(BaseModel):
    tahmin_edilen_duygu: str
    confidence: float
    olasiliklar: Dict[str, float]
    model_kaynagi: str
    guzel_soz: str
    ai_mesaji: str
    rahatlama_gorevi: str
    veli_ipucu: str
    tercuman_kaynagi: str
    kayit_id: Optional[int] = None


# ---------- Uygulama Yaşam Döngüsü ve Servisler ----------

db_manager = DatabaseManager(settings)
ysa_service = YSAInferenceService(settings.ml_artifacts_dir)
rate_limiter = SimpleRateLimiter(max_requests=60, window_seconds=60)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Uygulama başlangıcında YSA modelini ve veritabanı bağlantısını hazırlar."""
    ysa_service.load()
    db_manager.initialize()
    yield


app = FastAPI(
    title="Hisİzi — Hibrit Yapay Zekâ Duygu Tercümanı API",
    version="2.0.0",
    description="7–10 yaş çocuklar için özel YSA (MLP) + pedagojik duygu tercümanı REST API.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


def enforce_rate_limit(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    rate_limiter.check(client_ip)


def require_parent_token(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Veli paneli için oturum doğrulaması gereklidir.",
        )
    token = authorization.removeprefix("Bearer ").strip()
    return decode_access_token(token)


# ---------- API Uç Noktaları ----------


@app.get("/api/health")
def health_check() -> Dict[str, Any]:
    """Sistem, YSA modeli ve veritabanı sağlık kontrolü."""
    return {
        "status": "ok",
        "service": "Hisİzi Hibrit Duygu API",
        "ysa_model_loaded": ysa_service.is_loaded,
        "ysa_engine": ysa_service.engine_name,
        "database_mode": db_manager.mode,
    }


@app.post("/api/profil", status_code=status.HTTP_201_CREATED, dependencies=[Depends(enforce_rate_limit)])
def create_profile(payload: ProfileCreateRequest) -> Dict[str, Any]:
    """KVKK uyumlu anonim çocuk profili ve hashlenmiş veli PIN kodu oluşturur."""
    pin_hash = hash_pin(payload.veli_pin)
    profile = db_manager.create_profile(
        takma_ad=payload.takma_ad.strip(),
        yas=payload.yas,
        veli_pin_hash=pin_hash,
    )
    return {
        "message": "Anonim profil başarıyla oluşturuldu.",
        "profil": profile,
    }


@app.post("/api/veli-dogrula", dependencies=[Depends(enforce_rate_limit)])
def verify_parent(payload: ParentVerifyRequest) -> Dict[str, Any]:
    """Veli PIN kodunu doğrular ve süreli JWT oturum anahtarı döndürür."""
    profile = db_manager.get_profile(payload.profil_id)
    if not profile or not verify_pin(payload.veli_pin, str(profile["veli_pin_hash"])):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Profil veya veli PIN kodu hatalı.",
        )
    token = create_access_token(profil_id=payload.profil_id)
    return {
        "access_token": token,
        "token_type": "bearer",
        "profil_id": payload.profil_id,
    }


@app.post(
    "/api/his-analiz",
    response_model=FeelingAnalyzeResponse,
    dependencies=[Depends(enforce_rate_limit)],
)
def analyze_feeling(payload: FeelingAnalyzeRequest) -> FeelingAnalyzeResponse:
    """Hibrit akış: Önce YSA (MLP) ile duygu + güven skoru, sonra pedagojik tercüme üretir."""
    prediction = ysa_service.predict(
        vucut_bolgesi=payload.bolge,
        his_turu=payload.his_turu,
        siddet=payload.siddet,
        gun_zamani=payload.gun_zamani,
        ortam=payload.ortam,
    )

    ped = translate_emotion(
        duygu=prediction.duygu,
        vucut_bolgesi=payload.bolge,
        his_turu=payload.his_turu,
        siddet=payload.siddet,
        gemini_api_key=settings.gemini_api_key,
    )

    kayit_id: Optional[int] = None
    if payload.profil_id is not None:
        if db_manager.get_profile(payload.profil_id) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profil bulunamadı.")
        kayit_id = db_manager.save_feeling_record(
            profil_id=payload.profil_id,
            bolge=payload.bolge,
            his_turu=payload.his_turu,
            renk_kodu=payload.renk_kodu,
            siddet=payload.siddet,
            gun_zamani=payload.gun_zamani,
            ortam=payload.ortam,
            tahmin_edilen_duygu=prediction.duygu,
            guven_skoru=prediction.confidence,
            ai_mesaji=ped.ai_mesaji,
            rahatlama_gorevi=ped.rahatlama_gorevi,
        )

    return FeelingAnalyzeResponse(
        tahmin_edilen_duygu=prediction.duygu,
        confidence=prediction.confidence,
        olasiliklar=prediction.olasiliklar,
        model_kaynagi=prediction.model_kaynagi,
        guzel_soz=ped.guzel_soz,
        ai_mesaji=ped.ai_mesaji,
        rahatlama_gorevi=ped.rahatlama_gorevi,
        veli_ipucu=ped.veli_ipucu,
        tercuman_kaynagi=ped.kaynak,
        kayit_id=kayit_id,
    )


@app.get("/api/analiz/{profil_id}", dependencies=[Depends(enforce_rate_limit)])
def get_parent_analysis(
    profil_id: int,
    gun: int = Query(default=30, ge=7, le=30),
    token_data: Dict[str, Any] = Depends(require_parent_token),
) -> Dict[str, Any]:
    """Veli/Öğretmen paneli için son 7–30 günün özetini ve PDR uyarı durumunu döndürür."""
    if str(token_data.get("sub")) != str(profil_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu profilin analizine erişim yetkiniz yok.",
        )
    return db_manager.get_analysis_summary(profil_id=profil_id, days=gun)

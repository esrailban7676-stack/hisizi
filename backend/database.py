"""Hisİzi Backend — Bulut MySQL (SSL) ve Yerel MySQL Veritabanı Katmanı.

Tüm SQL sorguları SQL Injection koruması için yalnızca parametreli (%s)
olarak çalıştırılır. Bulut MySQL (Aiven / TiDB Cloud) SSL bağlantılarını
destekler; yerel hızlı demo/test için isteğe bağlı bellek içi yedek sunar.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from config import Settings

try:
    import mysql.connector  # type: ignore[import-untyped]
    from mysql.connector import Error as MySQLError  # type: ignore[import-untyped]

    MYSQL_DRIVER_AVAILABLE = True
except ImportError:
    mysql = None  # type: ignore[assignment]
    MySQLError = Exception  # type: ignore[assignment]
    MYSQL_DRIVER_AVAILABLE = False


class DatabaseManager:
    """MySQL (Bulut SSL / Yerel) ve güvenli bellek-içi demo veri erişim yöneticisi."""

    def __init__(self, cfg: Settings) -> None:
        self._cfg = cfg
        self._mode: str = "uninitialized"
        self._mem_profiles: Dict[int, Dict[str, Any]] = {}
        self._mem_records: List[Dict[str, Any]] = []
        self._next_profile_id: int = 1
        self._next_record_id: int = 1

    @property
    def mode(self) -> str:
        """Aktif veritabanı modunu döndürür ('mysql' veya 'in_memory_demo')."""
        return self._mode

    def _connect_mysql(self) -> Any:
        """SSL destekli Bulut MySQL veya yerel MySQL bağlantısı açar."""
        if not MYSQL_DRIVER_AVAILABLE:
            raise RuntimeError("mysql-connector-python kurulu değil.")

        conn_kwargs: Dict[str, Any] = {
            "host": self._cfg.db_host,
            "port": self._cfg.db_port,
            "user": self._cfg.db_user,
            "password": self._cfg.db_password,
            "database": self._cfg.db_name,
            "connection_timeout": 5,
            "autocommit": False,
        }
        if self._cfg.db_use_ssl:
            conn_kwargs["ssl_disabled"] = False
            if self._cfg.db_ssl_ca:
                conn_kwargs["ssl_ca"] = self._cfg.db_ssl_ca
        else:
            conn_kwargs["ssl_disabled"] = True

        return mysql.connector.connect(**conn_kwargs)

    def initialize(self) -> None:
        """Başlangıçta MySQL erişimini test eder; gerekirse demo yedeğini etkinleştirir."""
        try:
            conn = self._connect_mysql()
            conn.close()
            self._mode = "mysql"
        except Exception:
            if self._cfg.db_fallback_in_memory:
                self._mode = "in_memory_demo"
            else:
                raise

    def create_profile(self, takma_ad: str, yas: int, veli_pin_hash: str) -> Dict[str, Any]:
        """KVKK uyumlu anonim çocuk profili (yalnızca takma ad, yaş ve hashli PIN) kaydeder."""
        if self._mode == "mysql":
            conn = self._connect_mysql()
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO profiller (takma_ad, yas, veli_pin_hash) VALUES (%s, %s, %s)",
                    (takma_ad, yas, veli_pin_hash),
                )
                profile_id = int(cursor.lastrowid)
                conn.commit()
                return {"id": profile_id, "takma_ad": takma_ad, "yas": yas}
            finally:
                conn.close()

        profile_id = self._next_profile_id
        self._next_profile_id += 1
        self._mem_profiles[profile_id] = {
            "id": profile_id,
            "takma_ad": takma_ad,
            "yas": yas,
            "veli_pin_hash": veli_pin_hash,
            "olusturma_tarihi": datetime.now(timezone.utc),
        }
        return {"id": profile_id, "takma_ad": takma_ad, "yas": yas}

    def get_profile(self, profil_id: int) -> Optional[Dict[str, Any]]:
        """Profil kimliğine göre kayıt döndürür."""
        if self._mode == "mysql":
            conn = self._connect_mysql()
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(
                    "SELECT id, takma_ad, yas, veli_pin_hash FROM profiller WHERE id = %s",
                    (profil_id,),
                )
                row = cursor.fetchone()
                return dict(row) if row else None
            finally:
                conn.close()

        return self._mem_profiles.get(profil_id)

    def save_feeling_record(
        self,
        profil_id: int,
        bolge: str,
        his_turu: str,
        renk_kodu: str,
        siddet: int,
        gun_zamani: str,
        ortam: str,
        tahmin_edilen_duygu: str,
        guven_skoru: float,
        ai_mesaji: str,
        rahatlama_gorevi: str,
    ) -> int:
        """Analiz edilen bedensel his kaydını parametreli sorguyla kaydeder."""
        if self._mode == "mysql":
            conn = self._connect_mysql()
            try:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO his_kayitlari
                        (profil_id, bolge, his_turu, renk_kodu, siddet, gun_zamani, ortam,
                         tahmin_edilen_duygu, guven_skoru, ai_mesaji, rahatlama_gorevi)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        profil_id,
                        bolge,
                        his_turu,
                        renk_kodu,
                        siddet,
                        gun_zamani,
                        ortam,
                        tahmin_edilen_duygu,
                        round(guven_skoru, 4),
                        ai_mesaji,
                        rahatlama_gorevi,
                    ),
                )
                record_id = int(cursor.lastrowid)
                conn.commit()
                return record_id
            finally:
                conn.close()

        record_id = self._next_record_id
        self._next_record_id += 1
        self._mem_records.append(
            {
                "id": record_id,
                "profil_id": profil_id,
                "bolge": bolge,
                "his_turu": his_turu,
                "renk_kodu": renk_kodu,
                "siddet": siddet,
                "gun_zamani": gun_zamani,
                "ortam": ortam,
                "tahmin_edilen_duygu": tahmin_edilen_duygu,
                "guven_skoru": round(guven_skoru, 4),
                "ai_mesaji": ai_mesaji,
                "rahatlama_gorevi": rahatlama_gorevi,
                "kayit_tarihi": datetime.now(timezone.utc),
            }
        )
        return record_id

    def get_analysis_summary(self, profil_id: int, days: int = 30) -> Dict[str, Any]:
        """Son N günlük (7 veya 30 gün) bölge, duygu ve PDR uyarı özetini döndürür."""
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        records: List[Dict[str, Any]] = []

        if self._mode == "mysql":
            conn = self._connect_mysql()
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(
                    """
                    SELECT bolge, his_turu, siddet, tahmin_edilen_duygu, guven_skoru, kayit_tarihi
                    FROM his_kayitlari
                    WHERE profil_id = %s AND kayit_tarihi >= %s
                    ORDER BY kayit_tarihi DESC
                    """,
                    (profil_id, cutoff.replace(tzinfo=None)),
                )
                records = [dict(r) for r in cursor.fetchall()]
            finally:
                conn.close()
        else:
            records = [
                r
                for r in self._mem_records
                if r["profil_id"] == profil_id and r["kayit_tarihi"] >= cutoff
            ]

        region_counts = Counter(r["bolge"] for r in records)
        emotion_counts = Counter(r["tahmin_edilen_duygu"] for r in records)

        high_distress_count = sum(
            1
            for r in records
            if r["tahmin_edilen_duygu"] in {"Kaygı", "Üzüntü", "Yalnızlık"}
            and int(r["siddet"]) >= 4
        )
        pdr_uyarisi = high_distress_count >= 3

        return {
            "profil_id": profil_id,
            "gun_araligi": days,
            "toplam_kayit": len(records),
            "sik_bolgeler": dict(region_counts.most_common()),
            "baskin_duygular": dict(emotion_counts.most_common()),
            "pdr_onerisi_gerekli": pdr_uyarisi,
            "pdr_bilgilendirme": (
                "Son günlerde yüksek şiddetli kaygı, üzüntü veya yalnızlık sinyalleri tekrarlanıyor. "
                "Çocuğunuzu desteklemek için okul psikolojik danışmanı (PDR) ile görüşmeniz önerilir."
                if pdr_uyarisi
                else "Tekrarlayan yüksek şiddetli uyarı örüntüsü tespit edilmedi."
            ),
        }

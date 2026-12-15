"""Hisİzi Backend — Pedagojik Duygu Tercümanı (7–10 Yaş).

YSA modelinin tahmin ettiği duyguyu tıbbi teşhis koymaksızın
7–10 yaş ilkokul çocuğunun anlayacağı sıcak, yargısız bir mesaja,
güzel bir söze ve 30–60 saniyelik rahatlama mikro-görevine çevirir.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass(frozen=True)
class PedagogicalResponse:
    """Çocuğa ve veliye sunulacak pedagojik tercüme paketi."""

    duygu: str
    guzel_soz: str
    ai_mesaji: str
    rahatlama_gorevi: str
    veli_ipucu: str
    kaynak: str


# Yerel pedagojik yedek sözlüğü (API anahtarı yokken veya çevrimdışı durumlarda devreye girer)
PEDAGOGICAL_DICTIONARY: Dict[str, Dict[str, str]] = {
    "Kaygı": {
        "guzel_soz": "“En fırtınalı bulutlar bile derin bir nefesle dağılır; gökyüzü hep seninle.”",
        "ai_mesaji": (
            "Bedeninin sana biraz endişeli ya da gergin hissettiğini fısıldadığını görüyorum. "
            "Yeni ya da zor görünen şeyler karşısında böyle hissetmek çok normal; yalnız değilsin!"
        ),
        "rahatlama_gorevi": "Balon Nefesi: 4 saniye burnundan nefes alıp karnını balon gibi şişir, 2 saniye tut, 4 saniyede yavaşça üfle (3 tekrar).",
        "veli_ipucu": "Çocuğunuzun kaygısını küçümsemeden 'Şu an aklını en çok ne kurcalıyor, birlikte bakalım mı?' diye açık uçlu bir sohbet başlatabilirsiniz.",
    },
    "Öfke": {
        "guzel_soz": "“Güçlü enerjin senin süper gücündür; onu nazikçe yönlendirdiğinde harikalar yaratabilirsin.”",
        "ai_mesaji": (
            "İçinde sıcak bir kıvılcım gibi yükselen güçlü bir kızgınlık ya da sabırsızlık olabilir. "
            "Kızgın hissetmek seni kötü biri yapmaz; sadece bir şeye çok önem verdiğini gösterir."
        ),
        "rahatlama_gorevi": "Yıldız Silkeleme: Ellerini havaya kaldırıp 10 saniye su damlası silkeliyormuş gibi salla, sonra omuzlarını serbest bırak.",
        "veli_ipucu": "Önce duygusunu kabul edin ('Şu an çok kızgın olduğunu görüyorum'), sakinleştikten sonra sınırları birlikte konuşun.",
    },
    "Üzüntü": {
        "guzel_soz": "“Yağmur yağdığında çiçekler büyür; üzgün olduğun anlarda bile kalbin güçlenmeye devam eder.”",
        "ai_mesaji": (
            "Kalbinde ya da boğazında biraz ağırlık ve sessiz bir yağmur bulutu dolaşıyor gibi. "
            "Üzülmek de gülmek kadar doğal bir histir; güvendiğin bir büyüğünle paylaşırsan hafifler."
        ),
        "rahatlama_gorevi": "Kelebek Sarılması: Kollarını çapraz yapıp kendi omuzlarına koy, 30 saniye boyunca kendine sımsıkı sarılıp yavaşça nefes al.",
        "veli_ipucu": "Aceleyle neşelendirmeye çalışmak yerine sessizce yanında olup dinlemek çocuğa en büyük güveni verir.",
    },
    "Yalnızlık": {
        "guzel_soz": "“Bazen bulutlar güneşi saklar ama sevgi ve dostluk her zaman yakındadır.”",
        "ai_mesaji": (
            "Bugün biraz tek başına kalmış ya da anlaşılmamış hissediyor olabilirsin. "
            "Sen çok değerlisin ve bu hissi sevdiğin birine anlattığında kalbin hemen ısınacaktır."
        ),
        "rahatlama_gorevi": "Sıcak Battaniye Nefesi: Gözlerini kapat, sevdiğin bir kişiyi veya oyuncağı hayal et ve 4 derin nefes boyunca kalbinde tut.",
        "veli_ipucu": "Teneffüslerde veya uyku öncesinde yalnızlık hissi sıklaşıyorsa çocuğun sosyal çevresi ve arkadaş ilişkileri üzerine sohbet edebilirsiniz.",
    },
    "Heyecan": {
        "guzel_soz": "“Heyecan, yeni maceralara açılan en neşeli kapıdır!”",
        "ai_mesaji": (
            "İçinde kanat çırpan kıpır kıpır kelebekler ve harika bir enerji var! "
            "Seni mutlu eden ya da meraklandıran güzel bir şeyler oluyor gibi görünüyor."
        ),
        "rahatlama_gorevi": "Güneş Kavanozu: 20 saniye gözlerini kapatıp seni en çok heyecanlandıran anı hayali bir kavanoza sakla ve kocaman gülümse!",
        "veli_ipucu": "Çocuğunuzun coşkusunu dinleyip 'Seni en çok ne heyecanlandırdı?' diye sorarak bu olumlu anı paylaşabilirsiniz.",
    },
}

# Tıbbi teşhis güvenliği filtresi (LLM çıktısı bu kelimeleri içerirse yerel yedek kullanılır)
FORBIDDEN_CLINICAL_TERMS = (
    "depresyon",
    "anksiyete bozukluğu",
    "panik atak",
    "dehb",
    "otizm",
    "ilaç",
    "psikiyatri",
    "teşhis",
    "hastalık",
)


def translate_emotion(
    duygu: str,
    vucut_bolgesi: str,
    his_turu: str,
    siddet: int,
    gemini_api_key: Optional[str] = None,
) -> PedagogicalResponse:
    """YSA duygu tahminini 7–10 yaş pedagojik yanıtına çevirir."""
    base = PEDAGOGICAL_DICTIONARY.get(duygu, PEDAGOGICAL_DICTIONARY["Kaygı"])

    if gemini_api_key:
        llm_msg = _try_gemini_enrichment(
            duygu=duygu,
            vucut_bolgesi=vucut_bolgesi,
            his_turu=his_turu,
            siddet=siddet,
            api_key=gemini_api_key,
        )
        if llm_msg:
            return PedagogicalResponse(
                duygu=duygu,
                guzel_soz=base["guzel_soz"],
                ai_mesaji=llm_msg,
                rahatlama_gorevi=base["rahatlama_gorevi"],
                veli_ipucu=base["veli_ipucu"],
                kaynak="YSA + Gemini Pedagojik Tercüman",
            )

    return PedagogicalResponse(
        duygu=duygu,
        guzel_soz=base["guzel_soz"],
        ai_mesaji=base["ai_mesaji"],
        rahatlama_gorevi=base["rahatlama_gorevi"],
        veli_ipucu=base["veli_ipucu"],
        kaynak="YSA + Pedagojik Kural Motoru",
    )


def _try_gemini_enrichment(
    duygu: str,
    vucut_bolgesi: str,
    his_turu: str,
    siddet: int,
    api_key: str,
) -> Optional[str]:
    """İsteğe bağlı Gemini API ile 7–10 yaş empatik cümle üretir; hata/teşhis riskinde None döner."""
    try:
        from google import genai  # type: ignore[import-untyped]

        client = genai.Client(api_key=api_key)
        prompt = (
            "Sen 7-10 yaş çocuklar için sıcak ve yargılayıcı olmayan bir duygu rehberisin. "
            "KESİNLİKLE tıbbi veya psikiyatrik teşhis koyma, hastalık adı veya ilaç önerme. "
            f"Yapay sinir ağı çocuğun '{vucut_bolgesi}' bölgesindeki '{his_turu}' (şiddet {siddet}/5) "
            f"sinyalini '{duygu}' duygusu olarak tahmin etti. "
            "Çocuğa doğrudan hitap eden, en fazla 2 kısa ve sıcak Türkçe cümle yaz."
        )
        resp = client.models.generate_content(model="gemini-2.0-flash", contents=prompt)
        text = (resp.text or "").strip()
        if not text:
            return None
        lowered = text.lower()
        if any(term in lowered for term in FORBIDDEN_CLINICAL_TERMS):
            return None
        return text
    except Exception:
        return None

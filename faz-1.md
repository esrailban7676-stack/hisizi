# Faz 1: Veritabanı, Güvenlik Altyapısı ve FastAPI Çekirdek API

## Hedef
XAMPP/MySQL veritabanı tablolarını oluşturmak, `.env` ve güvenlik kurallarını yapılandırmak ve çocuk/veli temel API uç noktalarını ayağa kaldırmak.

## Adımlar
1. **Proje İskeleti & `.env` Kurulumu:**
   - `backend/` klasöründe `requirements.txt` ve `.env.example` oluştur.
   - `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME=hisizi_db`, `GEMINI_API_KEY`, `JWT_SECRET` değişkenlerini tanımla.
2. **MySQL Veritabanı Şeması (`backend/schema.sql`):**
   - `profiller` tablosu (`id`, `takma_ad`, `yas`, `veli_pin_hash`, `olusturma_tarihi`) — Gerçek ad-soyad veya TC kimlik tutulmaz (veri minimizasyonu).
   - `his_kayitlari` tablosu (`id`, `profil_id`, `bolge`, `his_turu`, `renk_kodu`, `siddet`, `tahmin_edilen_duygu`, `ai_mesaji`, `tarih`).
3. **Güvenlik ve Doğrulama Katmanı:**
   - Tüm SQL sorgularında `%s` yer tutucuları (prepared statements) kullan.
   - Veli paneli PIN kodunu düz metin yerine `bcrypt` ile hashleyerek sakla.
   - Pydantic modelleri ile sadece izin verilen vücut bölgelerini (`bas`, `bogaz`, `gogus`, `mide`, `eller`, `bacaklar`) ve his türlerini (`sicak`, `soguk`, `dikenli`, `agir`, `hizli`, `karincalanan`) kabul et.
4. **Çekirdek API Uç Noktaları (`backend/main.py`):**
   - `GET /api/health` — Sistem sağlık kontrolü.
   - `POST /api/profil` — Anonim çocuk profili ve veli PIN oluşturma.
   - `POST /api/veli-dogrula` — Veli PIN doğrulama ve oturum token üretimi.
5. **GitHub Kaydı:**
   - Faz 1 tamamlandığında test et ve `feat(faz-1): veritabani semasi ve guvenli fastapi cekirdegi` mesajıyla GitHub'a pushla.

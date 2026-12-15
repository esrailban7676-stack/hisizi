# Hisİzi — Ana Yol Haritası (Master TODO)

## Teknoloji Yığını ve Sürümler
- **Yapay Sinir Ağı (ML / DL):** Python 3.11+, TensorFlow / Keras (MLP: Dense + BatchNormalization + Dropout), `scikit-learn`, `pandas`, `numpy`, `joblib`, `matplotlib`, `seaborn`
- **Backend:** FastAPI 0.115+, Uvicorn, Pydantic v2, `mysql-connector-python` 9.0+, `python-dotenv`, `bcrypt`, `PyJWT`
- **Veri Tabanı:** Cloud MySQL (Aiven MySQL / TiDB Cloud SSL destekli) ve yerel MySQL 8.0+ / MariaDB 10.4+ (XAMPP)
- **Frontend (Mobil PWA):** Mobil-öncelikli PWA (React + Vite + Tailwind / etkileşimli Canvas & SVG), Service Worker, Manifest
- **Canlı Yayın (Cloud Deployment):** Backend için Render / Hugging Face Spaces (`render.yaml` / `Dockerfile`), Frontend için Vercel / Netlify (`vercel.json`, `VITE_API_URL`)
- **Versiyon Kontrol:** Git & GitHub (Her faz sonunda temiz commit ve push)

## Öncelikli Geliştirme İlkeleri
1. **Güvenlik (En Yüksek Öncelik):** Çocuk verisi gizliliği (KVKK uyumu), `.env` yönetimi, parametreli SQL sorguları (`%s`), PIN hashleme (`bcrypt`), Pydantic v2 girdi doğrulama ve rate-limiting.
2. **Ölçülebilir Yapay Zekâ Kalitesi:** Veri sızıntısı (data leakage) olmadan `%70 / %15 / %15` tabakalı ayrım, kaydedilmiş `.keras` modeli ve `preprocessor.joblib`, doğrulanmış Accuracy / Precision / Recall / F1 metrikleri ve görsel grafikler.
3. **Performans ve Hız:** Mobil cihazlarda <1.5 sn açılış süresi, hafif SVG/Canvas karakter bileşenleri, başlangıçta belleğe yüklenen YSA modeli, indekslenmiş SQL sorguları.
4. **Kullanıcı Deneyimi (UX) ve Pedagojik Sınırlar:** 7–10 yaş okuma seviyesine uygun kısa ve yargısız cümleler, tıbbi teşhis yasağı, 30–60 sn rahatlama mikro-görevleri, `48×48px` dokunma hedefleri.

## Fazlar
- [x] **Faz 0:** Veri Seti Hazırlama, YSA Model Eğitimi ve Metrik Üretimi (`ml/`)
  - [x] `ml/generate_dataset.py` ile ~2.000 satırlık dengeli somatizasyon veri setini (`ml/somatizasyon_veri_seti.csv`) üret.
  - [x] `ml/train_model.py` ile TensorFlow/Keras (ve yedek NumPy) MLP modelini (`Dense + BatchNormalization + Dropout`) kur.
  - [x] Modeli eğitip `ml/artifacts/` ve `ml/metrics/` (`evaluation_report.json`, `confusion_matrix.png`, `training_history.png`) çıktılarını oluştur (`Accuracy: %82.67`, `F1: %82.57`).
- [x] **Faz 1:** Veritabanı Şeması, Güvenlik Altyapısı ve FastAPI Hibrit Çekirdek API (`backend/`)
  - FastAPI başlangıcında YSA modeli yükleme ve hibrit tahmin uç noktası (`YSA + güven skoru + pedagojik tercüman`).
- [x] **Faz 2:** Mobil-Öncelikli Çocuk Karakter/Avatar Arayüzü ve Yapay Zekâ Duygu Tercümanı (`frontend/`)
- [x] **Faz 3:** PWA Mobil Kurulum (`manifest.json`, `sw.js`, 192/512 PNG ikonlar) ve Güvenlik Denetimi
- [x] **Faz 4:** Bulut Canlı Yayın (Vercel/Netlify + Render/HF Spaces + Cloud MySQL) ve Yarışma Sunum Hazırlığı
  - [x] SSL destekli Bulut MySQL (Aiven / TiDB Cloud) yapılandırması ve yerel yedek/demo desteği.
  - [x] Backend için `render.yaml`, `Dockerfile` ve güncel `backend/requirements.txt`.
  - [x] Frontend için `frontend/vercel.json` (SPA yönlendirmesi) ve `VITE_API_URL` entegrasyonu.
  - [x] Canlı demo bağlantılarının yayın sonrası `README.md` dosyasına eklenmesi ve son yarışma denetimi.

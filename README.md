# Hisİzi — Çocuklar İçin Bedensel Sinyal Tabanlı Hibrit Yapay Zekâ Duygu Tercümanı

> **“Yapay Zekâ ile Duygu Analizi” Proje Yarışması — Teknik Dokümantasyon ve Kurulum Rehberi**

**Hisİzi**, 7–10 yaş ilkokul öğrencilerinin kelimelere dökmekte zorlandığı duyguları **bedensel sinyaller (somatizasyon)** üzerinden ifade etmesini sağlayan, **kendi eğittiğimiz TensorFlow/Keras Yapay Sinir Ağı (MLP)** ile **pedagojik duygu tercümanını** birleştiren mobil öncelikli (PWA) bir web uygulamasıdır.

---

## 1. Proje Özeti ve Yenilikçi Yönü

- **Problem:** 7–10 yaş arası çocuklar kaygı, öfke, üzüntü veya yalnızlık gibi soyut duyguları doğrudan adlandırmak yerine *“karnım ağrıyor”, “ellerim terliyor”, “göğsümde ağırlık var”* gibi bedensel belirtilerle yaşar.
- **Hibrit Çözüm:** Hisİzi, yalnızca hazır bir LLM API çağrısına dayanmaz. Önce **özel eğitilmiş Çok Katmanlı Algılayıcı (MLP) Yapay Sinir Ağı** bedensel ve bağlamsal sinyallerden duyguyu ve **güven skorunu (`confidence`)** tahmin eder; ardından **pedagojik tercüman katmanı** bu sonucu 7–10 yaş düzeyinde sıcak bir mesaja ve 1 dakikalık rahatlama mikro-görevine dönüştürür.
- **Sosyal Etki:** Çocuklara erken yaşta duygusal okuryazarlık kazandırır, veli ve okul PDR uzmanlarına tekrarlayan stres örüntülerini erken fark etme olanağı sunar.

---

## 2. Hibrit Sistem Mimarisi

```mermaid
flowchart LR
    A["Çocuk Mobil PWA Arayüzü\n(Beden Bölgesi, His, Şiddet, Zaman, Ortam)"] --> B["FastAPI REST API\n(Pydantic v2 Doğrulama)"]
    B --> C["Katman 1: Özel YSA (MLP)\nTensorFlow/Keras + preprocessor.joblib\n5 Duygu Sınıfı + Güven Skoru"]
    C --> D["Katman 2: Pedagojik Tercüman\n(Kural Motoru + LLM)\n7-10 Yaş Empatik Mesaj + 1 dk Nefes Görevi"]
    D --> A
    B --> E["Bulut MySQL (SSL)\nAiven / TiDB / Yerel MySQL\nKVKK Uyumlu Anonim Kayıtlar"]
    E --> F["PIN Korumalı Veli / PDR Paneli\n(bcrypt + Haftalık Örüntüler)"]
```

---

## 3. Veri Seti Açıklaması (`ml/somatizasyon_veri_seti.csv`)

Çocuk psikolojisindeki somatizasyon literatürüne uygun olarak [ml/generate_dataset.py](ml/generate_dataset.py) ile üretilen, **5 duygu sınıfında tam dengeli 2.000 örnekli** veri setidir.

| Özellik / Sütun | Tip | Değer Aralığı / Kategoriler |
|---|---|---|
| `vucut_bolgesi` | Kategorik | `bas`, `karin`, `gogus`, `eller`, `bogaz`, `omuzlar`, `bacaklar` |
| `his_turu` | Kategorik | `agri`, `sikisma`, `terleme`, `agirlik`, `kelebeklenme`, `titreme`, `sicaklik`, `karincalanma` |
| `siddet` | Sayısal | `1` (çok hafif) – `5` (çok yoğun) |
| `gun_zamani` | Kategorik | `sabah`, `okul_saati`, `aksam`, `gece` |
| `ortam` | Kategorik | `ev`, `okul`, `oyun_alani`, `uyku_oncesi` |
| **`duygu` (Hedef)** | **5 Sınıf** | **`Kaygı` (400), `Öfke` (400), `Üzüntü` (400), `Yalnızlık` (400), `Heyecan` (400)** |

- **Veri Bölme Stratejisi (Stratified Split):** `%70 Eğitim (1.400)` / `%15 Doğrulama (300)` / `%15 Test (300)`.
- **Veri Sızıntısı Koruması:** `OneHotEncoder` + `StandardScaler` ön işleme hattı (`ColumnTransformer`) yalnızca eğitim kümesi üzerinde `fit` edilir ve `ml/artifacts/preprocessor.joblib` olarak kaydedilir.

---

## 4. Yapay Sinir Ağı (YSA / MLP) Katman Yapısı

[ml/train_model.py](ml/train_model.py) içerisinde TensorFlow / Keras ile kurulan model mimarisi:

| Katman | Tip | Çıktı Boyutu / Parametre | Görevi |
|---|---|---|---|
| Girdi | `Input` | Ön işlenmiş öznitelik vektörü | One-Hot + ölçeklenmiş bedensel & bağlamsal sinyaller |
| Gizli Blok 1 | `Dense(128, ReLU)` → `BatchNormalization` → `Dropout(0.30)` | 128 | Yüksek seviyeli bölge × his × ortam etkileşimleri |
| Gizli Blok 2 | `Dense(64, ReLU)` → `BatchNormalization` → `Dropout(0.25)` | 64 | Örüntü sıkıştırma ve genelleme |
| Gizli Blok 3 | `Dense(32, ReLU)` → `BatchNormalization` → `Dropout(0.15)` | 32 | Karar sınırlarının ince ayarı |
| Çıktı | `Dense(5, Softmax)` | 5 | 5 duygu sınıfı için olasılık dağılımı ve `confidence` |

- **Optimizasyon:** `Adam (lr=0.001)`, `sparse_categorical_crossentropy`, `EarlyStopping (patience=12, restore_best_weights=True)` ve `ReduceLROnPlateau`.
- **Kaydedilen Model Çıktıları (`ml/artifacts/`):**
  - `hisizi_ysa_model.keras`
  - `preprocessor.joblib`
  - `label_encoder.joblib`

---

## 5. Değerlendirme Metrikleri ve Grafikler (`ml/metrics/`)

Model eğitimi tamamlandığında test kümesi (`%15`, 300 örnek) üzerindeki tüm metrikler otomatik olarak [ml/metrics/evaluation_report.json](ml/metrics/evaluation_report.json) dosyasına yazılır ve yüksek çözünürlüklü (300 DPI) grafikler üretilir:

| Metrik | Test Sonucu (300 Örnek / %15 Test) | Kaynak |
|---|---|---|
| **Accuracy** | **0.8267 (%82.67)** | `ml/metrics/evaluation_report.json` |
| **Precision (Macro / Weighted)** | **0.8308 (%83.08) / 0.8308 (%83.08)** | `ml/metrics/evaluation_report.json` |
| **Recall (Macro / Weighted)** | **0.8267 (%82.67) / 0.8267 (%82.67)** | `ml/metrics/evaluation_report.json` |
| **F1-Score (Macro / Weighted)** | **0.8257 (%82.57) / 0.8257 (%82.57)** | `ml/metrics/evaluation_report.json` |

### Eğitim ve Test Görselleri
- **Karmaşıklık Matrisi (Confusion Matrix):** `ml/metrics/confusion_matrix.png`
  ![Confusion Matrix](ml/metrics/confusion_matrix.png)
- **Eğitim / Doğrulama Loss & Accuracy Grafiği:** `ml/metrics/training_history.png`
  ![Training History](ml/metrics/training_history.png)

---

## 6. Güvenlik, KVKK ve Pedagojik İlkeler

- **Veri Minimizasyonu (KVKK):** Çocukların gerçek ad-soyad, TC kimlik, okul adı, fotoğraf veya konum verileri kesinlikle istenmez ve saklanmaz; yalnızca takma ad ve yaş aralığı kullanılır.
- **Güvenli Altyapı:** Parametreli SQL sorguları (`%s`), `bcrypt` ile hashlenmiş veli PIN kodu, Pydantic v2 girdi doğrulaması ve `.env` tabanlı gizli anahtar yönetimi.
- **Pedagojik Sınırlar:** Uygulama tıbbi veya psikiyatrik teşhis **koymaz**, ilaç veya klinik etiket önermez; her çıktıda 7–10 yaş dilinde empatik destek ve 30–60 saniyelik rahatlama mikro-görevi sunar.

---

## 7. Kurulum ve Çalıştırma Adımları

### 7.1. Veri Setini Üretme ve YSA Modelini Eğitme
```bash
# 1) ML bağımlılıklarını kur
pip install -r ml/requirements.txt

# 2) ~2.000 satırlık somatizasyon veri setini oluştur
python ml/generate_dataset.py

# 3) TensorFlow/Keras MLP modelini eğit, artifact ve grafikleri üret
python ml/train_model.py
```

### 7.2. Arka Uç (FastAPI) Kurulumu
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# .env dosyasındaki DB, GEMINI_API_KEY ve JWT_SECRET alanlarını doldurun
uvicorn main:app --reload
```

### 7.3. Ön Yüz (Mobil PWA) Çalıştırma
```bash
# frontend/index.html doğrudan açılabilir veya yerel sunucu ile servis edilebilir:
python -m http.server 5173 --directory frontend
```

---

## 8. Canlı Demo Bağlantıları (Bulut Yayın — Faz 4)

| Bileşen | Platform | Bağlantı |
|---|---|---|
| **Mobil Web / PWA Uygulaması** | Vercel / Netlify | *(Faz 4 yayın sonrası eklenecek)* |
| **Backend API & Swagger (`/docs`)** | Render / Hugging Face Spaces | *(Faz 4 yayın sonrası eklenecek)* |
| **Sistem Sağlık Kontrolü (`/api/health`)** | Render / Hugging Face Spaces | *(Faz 4 yayın sonrası eklenecek)* |

---

## 9. Proje Dizin Yapısı

```text
hisizi/
├── ml/
│   ├── generate_dataset.py          # 2.000 satırlık somatizasyon veri seti üreticisi
│   ├── train_model.py               # TensorFlow/Keras MLP eğitim & metrik pipeline'ı
│   ├── requirements.txt             # ML / DL bağımlılıkları
│   ├── somatizasyon_veri_seti.csv   # Üretilen dengeli eğitim/test veri seti
│   ├── artifacts/                   # hisizi_ysa_model.keras, preprocessor.joblib, label_encoder.joblib
│   └── metrics/                     # evaluation_report.json, confusion_matrix.png, training_history.png
├── backend/
│   ├── schema.sql                   # MySQL veritabanı şeması
│   ├── requirements.txt             # FastAPI & sunucu bağımlılıkları
│   └── .env.example                 # Ortam değişkenleri şablonu
├── frontend/
│   ├── index.html                   # Mobil-öncelikli PWA arayüzü
│   ├── manifest.json                # PWA kurulum bildirimi
│   ├── sw.js                        # Çevrimdışı Service Worker
│   ├── styles.css                   # Çocuk dostu pastel tasarım
│   ├── icons/                       # 192x192 ve 512x512 PWA uygulama ikonları
│   └── js/                          # Karakter, boyama tuvali ve pedagojik analiz motoru
├── PROJE_MAKALESI.md                # Akademik / yarışma proje makalesi
├── TODO.md                          # Faz 0–4 geliştirme yol haritası
└── README.md                        # Yarışma jürisi teknik rehberi
```

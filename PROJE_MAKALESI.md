# Hisİzi — Çocuklar İçin Bedensel Sinyal Tabanlı Hibrit Yapay Zekâ Duygu Tercümanı (Mobil Web / PWA Uygulaması)

## 1. Problem Tanımı
İlkokul çağındaki (7–10 yaş) çocuklar, soyut duygu kavramlarını (kaygı, öfke, üzüntü, yalnızlık, heyecan) yetişkinler gibi kelimelere dökmekte zorlanır. Psikolojide **somatizasyon (duygunun bedenselleşmesi)** olarak bilinen bu süreçte çocuklar duygularını önce fiziksel belirtilerle ("karnım ağrıyor", "ellerim terliyor", "göğsümde ağırlık var") deneyimler. Mevcut uygulamalar yüzeysel emoji seçimlerine veya yalnızca hazır sohbet botu çağrılarına odaklandığından, çocuğun bedensel sinyallerini bilimsel ve ölçülebilir bir sinir ağı modeliyle sınıflandırıp pedagojik dile çevirmekte ve ebeveyn/öğretmenlere gizli stres faktörlerini (akran zorbalığı, sınav kaygısı vb.) erken fark ettirmekte yetersiz kalmaktadır.

## 2. Hibrit Yapay Zekâ Çözüm Mimarisi
**Hisİzi**, 7–10 yaş grubu çocukların bedensel hislerini etkileşimli bir karakter/avatar üzerinden işaretlemesini veya boyamasını sağlayan ve bu sinyalleri **iki katmanlı hibrit yapay zekâ** ile analiz eden bulut tabanlı mobil uyumlu (PWA) bir uygulamadır:

1. **Katman 1 — Özel Eğitilmiş Yapay Sinir Ağı (YSA / Derin Öğrenme — `ml/`):**
   - Çocuk psikolojisindeki somatizasyon literatürüne uygun olarak hazırlanan 2.000 satırlık dengeli veri seti (`ml/somatizasyon_veri_seti.csv`) üzerinde **TensorFlow / Keras** ile eğitilmiş Çok Katmanlı Algılayıcı (MLP: `Dense + BatchNormalization + Dropout`) mimarisi.
   - Girdiler: `vucut_bolgesi`, `his_turu`, `siddet (1-5)`, `gun_zamani`, `ortam`.
   - Çıktılar: 5 temel duygu sınıfı (`Kaygı`, `Öfke`, `Üzüntü`, `Yalnızlık`, `Heyecan`) ve olasılık temelli **güven skoru (`confidence`)**.
   - Model başarımı `%70 Eğitim / %15 Doğrulama / %15 Test` (stratified split) ayrımıyla **Accuracy, Precision, Recall, F1-Score (macro & weighted)** ve **Confusion Matrix** üzerinden doğrulanır.

2. **Katman 2 — Pedagojik Duygu Tercümanı (Kural Motoru + LLM):**
   - YSA modelinin ürettiği duygu sınıfı ve güven skorunu alır; tıbbi/psikiyatrik teşhis koymaksızın 7–10 yaş ilkokul seviyesinde yargısız, sıcak ve empatik bir mesaja çevirir.
   - Her analiz sonunda 30–60 saniyelik etkileşimli nefes/gevşeme mikro-görevi üretir.

3. **Ön Yüz (Mobil / PWA — Vercel / Netlify):**
   - Dokunmatik ekran uyumlu, çevrimdışı (Service Worker) destekli, telefon ana ekranına kurulabilir çocuk arayüzü ve PIN korumalı Veli/Öğretmen analiz paneli.

4. **Arka Uç ve Bulut Veri Tabanı (Render / Hugging Face Spaces + Cloud MySQL):**
   - Python 3.11+ ve FastAPI tabanlı REST API; başlangıçta `.keras` YSA modelini ve `preprocessor.joblib` ön işleme hattını belleğe yükler.
   - Bulut MySQL (Aiven MySQL / TiDB Cloud — SSL destekli) ve yerel geliştirme (XAMPP/MySQL) ile tam uyumlu, parametreli sorgulara (`%s`) ve `bcrypt` PIN hashlemeye dayalı KVKK uyumlu veri katmanı.

## 3. Hedef Kitle
- **Birincil Kullanıcı:** İlkokul öğrencileri (7–10 yaş).
- **İkincil Kullanıcı:** Sınıf öğretmenleri, okul psikolojik danışmanları (PDR) ve veliler.

## 4. Beklenen Çıktılar ve Sosyal Fayda
- Çocukların kendi beden sinyallerini tanıyarak erken yaşta duygusal okuryazarlık kazanması.
- Pedagojik 1 dakikalık nefes ve rahatlama mikro-görevleri ile anlık duygu düzenleme becerisi edinmesi.
- Tekrarlayan fiziksel şikâyetlerin (örneğin her Pazartesi sabahı okul öncesi mide sıkışması) haftalık grafiklerle tespit edilerek veli ve PDR uzmanlarına erken müdahale imkânı sunulması.
- Hazır API bağımlılığının ötesine geçen, ölçülebilir metriklerle doğrulanmış yerli ve pedagojik bir Yapay Sinir Ağı mimarisinin sunulması.

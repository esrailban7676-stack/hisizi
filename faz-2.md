# Faz 2: Mobil Avatar Arayüzü ve Pedagojik Duygu Tercümanı

## Hedef
7–10 yaş çocukların bedensel hislerini kolayca işaretleyebileceği mobil arayüzü geliştirmek ve seçilen sinyalleri pedagojik duygu yanıtına çeviren yapay zekâ entegrasyonunu tamamlamak.

## Adımlar
1. **Mobil-Öncelikli React + Vite Kurulumu (`frontend/`):**
   - `npm create vite@latest` ile React projesi kur, Tailwind CSS yapılandır.
   - Mobil ekran boyutlarına (`360px - 430px`) tam oturan, alt navigasyon barlı (bottom-tab) uygulama düzeni oluştur.
2. **Etkileşimli Beden Haritası (SVG Avatar):**
   - Çocuğun dokunabileceği 6 ana bölge (`Baş`, `Boğaz`, `Göğüs`, `Mide`, `Eller`, `Bacaklar`) içeren sade ve sevimli SVG silüet bileşeni yaz.
   - Dokunulan bölgede görsel parlama (pulse efekti) ve his seçici kartlar (*Sıcak, Soğuk, Dikenli, Ağır, Hızlı Çarpan, Karıncalanan*) ekle.
3. **Pedagojik Yapay Zekâ Tercümanı (`POST /api/his-analiz`):**
   - Beden bölgesi + his türü + renk seçimini alan FastAPI uç noktasını yaz.
   - Sistem isteminde (system prompt) tıbbi teşhis koymayı yasakla; sadece 7–10 yaş seviyesinde empatik duygu tercümesi ve 1 dakikalık nefes/gevşeme görevi üretmesini sağla.
   - API anahtarı yoksa veya bağlantı kesilirse devreye giren kural tabanlı yerel yedek (fallback) duygu sözlüğü ekle.
4. **GitHub Kaydı:**
   - Mobil görünümü tarayıcı geliştirici araçlarında test et ve `feat(faz-2): etkilesimli beden avatari ve duygu tercumani` mesajıyla GitHub'a pushla.

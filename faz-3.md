# Faz 3: Veli/Öğretmen Analiz Paneli, PWA Mobil Paketleme ve Final Testleri

## Hedef
Veli ve öğretmenlerin tekrarlayan bedensel sinyalleri takip edebileceği korumalı analiz ekranını oluşturmak, uygulamayı telefona kurulabilir PWA haline getirmek ve güvenlik testlerini tamamlamak.

## Adımlar
1. **PIN Korumalı Veli/Öğretmen Paneli:**
   - Çocuk ekranından geçişte 4 haneli Veli PIN doğrulaması iste.
   - `GET /api/analiz/{profil_id}` uç noktası üzerinden son 7 ve 30 günün en sık işaretlenen vücut bölgelerini ve baskın duyguları görselleştir.
   - Tekrarlayan yüksek şiddetli kaygı/üzüntü sinyallerinde okul PDR uzmanına danışmayı öneren bilgilendirme kartı ekle.
2. **Mobil PWA (Progressive Web App) Yapılandırması:**
   - `manifest.json` (uygulama adı: `Hisİzi`, tema rengi, ikonlar, `display: standalone`) ve Service Worker yapılandır.
   - Mobil cihazda ana ekrana eklenebilir ve tam ekran çalışabilir hale getir.
3. **Güvenlik ve Kalite Denetimi:**
   - `.env` dosyasının `.gitignore` içinde olduğunu doğrula.
   - CORS ayarlarını yalnızca izin verilen frontend adresine kısıtla.
   - XSS ve SQL Injection testlerini gerçekleştir.
4. **Final GitHub Push:**
   - `README.md` kurulum talimatlarını güncelle ve `feat(faz-3): veli analiz paneli ve mobil pwa paketi` mesajıyla GitHub'a pushla.

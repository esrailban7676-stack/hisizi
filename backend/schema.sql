CREATE DATABASE IF NOT EXISTS hisizi_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE hisizi_db;

CREATE TABLE IF NOT EXISTS profiller (
    id INT AUTO_INCREMENT PRIMARY KEY,
    takma_ad VARCHAR(40) NOT NULL,
    yas TINYINT UNSIGNED NOT NULL CHECK (yas BETWEEN 6 AND 12),
    veli_pin_hash VARCHAR(255) NOT NULL,
    olusturma_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS his_kayitlari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    profil_id INT NOT NULL,
    bolge ENUM('bas', 'bogaz', 'gogus', 'mide', 'karin', 'eller', 'omuzlar', 'bacaklar') NOT NULL,
    his_turu ENUM(
        'sicak', 'soguk', 'dikenli', 'agir', 'hizli', 'karincalanan',
        'agri', 'sikisma', 'terleme', 'agirlik', 'kelebeklenme',
        'titreme', 'sicaklik', 'karincalanma'
    ) NOT NULL,
    renk_kodu VARCHAR(7) NOT NULL DEFAULT '#6366F1',
    siddet TINYINT UNSIGNED NOT NULL CHECK (siddet BETWEEN 1 AND 5),
    gun_zamani ENUM('sabah', 'okul_saati', 'aksam', 'gece') NOT NULL DEFAULT 'okul_saati',
    ortam ENUM('ev', 'okul', 'oyun_alani', 'uyku_oncesi') NOT NULL DEFAULT 'okul',
    tahmin_edilen_duygu VARCHAR(50) NOT NULL,
    guven_skoru DECIMAL(5,4) NOT NULL DEFAULT 0.0000,
    ai_mesaji TEXT NOT NULL,
    rahatlama_gorevi VARCHAR(255) NOT NULL,
    kayit_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_profil_tarih (profil_id, kayit_tarihi),
    CONSTRAINT fk_profil FOREIGN KEY (profil_id) REFERENCES profiller(id) ON DELETE CASCADE
) ENGINE=InnoDB;

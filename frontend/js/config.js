/**
 * Hisİzi Frontend — Ortam ve Canlı API Yapılandırması
 * Vercel / Netlify / yerel ortamda VITE_API_URL veya window.HISIZI_API_URL
 * üzerinden FastAPI Hibrit YSA sunucusuna bağlanmayı destekler.
 */
(function () {
  window.HisIzi = window.HisIzi || {};

  const configuredApiUrl =
    (typeof window.VITE_API_URL === "string" && window.VITE_API_URL.trim()) ||
    (typeof window.HISIZI_API_URL === "string" && window.HISIZI_API_URL.trim()) ||
    "";

  window.HisIzi.Config = {
    API_URL: configuredApiUrl.replace(/\/+$/, ""),
    APP_VERSION: "2.0.0"
  };
})();

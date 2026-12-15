/**
 * Hisİzi — Karakter Geometrisi, Bölge Haritası ve SVG Katmanı
 * 360x500 mantıksal koordinat uzayında çizim maskesi ve bölge algılama sağlar.
 */
(function () {
  window.HisIzi = window.HisIzi || {};

  const CANVAS_WIDTH = 360;
  const CANVAS_HEIGHT = 500;

  // Her vücut bölgesi için benzersiz RGB kimliği (gizli hit-map tuvali için)
  const REGIONS = {
    bas: {
      id: "bas",
      label: "Baş & Zihin",
      shortLabel: "Baş",
      rgb: [255, 40, 40],
      center: { x: 180, y: 108 },
      meaningHint: "düşünceler, merak ve zihinsel yoğunluk"
    },
    bogaz: {
      id: "bogaz",
      label: "Boğaz & Ses",
      shortLabel: "Boğaz",
      rgb: [40, 255, 40],
      center: { x: 180, y: 175 },
      meaningHint: "söylemek istediklerin ve ifade etme hissi"
    },
    gogus: {
      id: "gogus",
      label: "Göğüs & Kalp",
      shortLabel: "Kalp",
      rgb: [40, 40, 255],
      center: { x: 180, y: 224 },
      meaningHint: "kalp atışın, sevgi, cesaret veya sıkışma hissi"
    },
    mide: {
      id: "mide",
      label: "Karın & Mide",
      shortLabel: "Karın",
      rgb: [255, 220, 40],
      center: { x: 180, y: 300 },
      meaningHint: "kelebekler, heyecan, gerginlik veya endişe"
    },
    eller: {
      id: "eller",
      label: "Kollar & Eller",
      shortLabel: "Eller",
      rgb: [255, 40, 255],
      center: { x: 75, y: 274 },
      meaningHint: "hareket enerjisi, tutma veya paylaşma isteği"
    },
    bacaklar: {
      id: "bacaklar",
      label: "Bacaklar & Ayaklar",
      shortLabel: "Bacaklar",
      rgb: [40, 230, 255],
      center: { x: 152, y: 400 },
      meaningHint: "koşma enerjisi, durgunluk veya yerinde duramama"
    }
  };

  // Ortak karakter silüet şekilleri (hem canvas clip hem hit-map hem SVG için)
  const PATHS = {
    torso:
      "M 122 206 C 122 188, 144 184, 180 184 C 216 184, 238 188, 238 206 L 242 316 C 242 336, 222 344, 180 344 C 138 344, 118 336, 118 316 Z",
    leftArm:
      "M 128 198 C 110 202, 92 222, 62 268 C 46 286, 52 308, 70 314 C 86 318, 98 304, 102 292 L 128 248 Z",
    rightArm:
      "M 232 198 C 250 202, 268 222, 298 268 C 314 286, 308 308, 290 314 C 274 318, 262 304, 258 292 L 232 248 Z",
    leftLeg:
      "M 134 334 L 172 334 L 169 446 C 169 458, 134 458, 134 446 Z",
    rightLeg:
      "M 188 334 L 226 334 L 226 446 C 226 458, 191 458, 191 446 Z"
  };

  /**
   * Canvas 2D bağlamında karakterin tüm boyanabilir silüetini clip yolu olarak kurar.
   */
  function applyBodyClipPath(ctx) {
    ctx.beginPath();

    // Sol ve sağ kulak
    ctx.ellipse(121, 112, 11, 14, 0, 0, Math.PI * 2);
    ctx.moveTo(239 + 11, 112);
    ctx.ellipse(239, 112, 11, 14, 0, 0, Math.PI * 2);

    // Baş
    ctx.moveTo(180 + 58, 108);
    ctx.ellipse(180, 108, 58, 55, 0, 0, Math.PI * 2);

    // Boyun / Boğaz
    ctx.rect(162, 156, 36, 36);

    // Ayaklar
    ctx.moveTo(146 + 26, 454);
    ctx.ellipse(146, 454, 26, 15, 0, 0, Math.PI * 2);
    ctx.moveTo(214 + 26, 454);
    ctx.ellipse(214, 454, 26, 15, 0, 0, Math.PI * 2);

    // Path2D ile karmaşık parçalar için yardımcı çizim yerine tam kapalı silüet clip'i:
    // Canvas clip() birden fazla alt yolu birleştirerek destekler.
    addPathToCtx(ctx);
    ctx.clip();
  }

  function addPathToCtx(ctx) {
    // Gövde
    ctx.moveTo(122, 206);
    ctx.bezierCurveTo(122, 188, 144, 184, 180, 184);
    ctx.bezierCurveTo(216, 184, 238, 188, 238, 206);
    ctx.lineTo(242, 316);
    ctx.bezierCurveTo(242, 336, 222, 344, 180, 344);
    ctx.bezierCurveTo(138, 344, 118, 336, 118, 316);
    ctx.closePath();

    // Sol kol (saat yönünde - clip çakışma koruması için)
    ctx.moveTo(128, 198);
    ctx.lineTo(128, 248);
    ctx.lineTo(102, 292);
    ctx.bezierCurveTo(98, 304, 86, 318, 70, 314);
    ctx.bezierCurveTo(52, 308, 46, 286, 62, 268);
    ctx.bezierCurveTo(92, 222, 110, 202, 128, 198);
    ctx.closePath();

    // Sağ kol
    ctx.moveTo(232, 198);
    ctx.bezierCurveTo(250, 202, 268, 222, 298, 268);
    ctx.bezierCurveTo(314, 286, 308, 308, 290, 314);
    ctx.bezierCurveTo(274, 318, 262, 304, 258, 292);
    ctx.lineTo(232, 248);
    ctx.closePath();

    // Sol bacak
    ctx.moveTo(134, 334);
    ctx.lineTo(172, 334);
    ctx.lineTo(169, 446);
    ctx.bezierCurveTo(169, 458, 134, 458, 134, 446);
    ctx.closePath();

    // Sağ bacak
    ctx.moveTo(188, 334);
    ctx.lineTo(226, 334);
    ctx.lineTo(226, 446);
    ctx.bezierCurveTo(226, 458, 191, 458, 191, 446);
    ctx.closePath();
  }

  /**
   * Bölge tespiti için gizli (offscreen) Hit-Map tuvali üretir.
   * Her pikselin RGB değeri, hangi vücut bölgesine ait olduğunu kesin olarak verir.
   */
  function createRegionHitMap() {
    const canvas = document.createElement("canvas");
    canvas.width = CANVAS_WIDTH;
    canvas.height = CANVAS_HEIGHT;
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    ctx.imageSmoothingEnabled = false;

    const fillRgb = (rgb) => `rgb(${rgb[0]}, ${rgb[1]}, ${rgb[2]})`;

    // 1. Bacaklar & Ayaklar
    ctx.fillStyle = fillRgb(REGIONS.bacaklar.rgb);
    ctx.fill(new Path2D(PATHS.leftLeg));
    ctx.fill(new Path2D(PATHS.rightLeg));
    ctx.beginPath();
    ctx.ellipse(146, 454, 26, 15, 0, 0, Math.PI * 2);
    ctx.ellipse(214, 454, 26, 15, 0, 0, Math.PI * 2);
    ctx.fill();

    // 2. Kollar & Eller
    ctx.fillStyle = fillRgb(REGIONS.eller.rgb);
    ctx.fill(new Path2D(PATHS.leftArm));
    ctx.fill(new Path2D(PATHS.rightArm));

    // 3. Karın & Mide (Gövdenin alt yarısı: y >= 262)
    ctx.save();
    ctx.clip(new Path2D(PATHS.torso));
    ctx.fillStyle = fillRgb(REGIONS.mide.rgb);
    ctx.fillRect(100, 262, 160, 100);

    // 4. Göğüs & Kalp (Gövdenin üst yarısı: y < 262)
    ctx.fillStyle = fillRgb(REGIONS.gogus.rgb);
    ctx.fillRect(100, 180, 160, 82);
    ctx.restore();

    // 5. Boğaz (Boyun)
    ctx.fillStyle = fillRgb(REGIONS.bogaz.rgb);
    ctx.fillRect(162, 156, 36, 36);

    // 6. Baş & Kulaklar (en üstte)
    ctx.fillStyle = fillRgb(REGIONS.bas.rgb);
    ctx.beginPath();
    ctx.ellipse(121, 112, 11, 14, 0, 0, Math.PI * 2);
    ctx.ellipse(239, 112, 11, 14, 0, 0, Math.PI * 2);
    ctx.ellipse(180, 108, 58, 55, 0, 0, Math.PI * 2);
    ctx.fill();

    const imageData = ctx.getImageData(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);
    const totalPixelsByRegion = {};
    Object.keys(REGIONS).forEach((k) => (totalPixelsByRegion[k] = 0));

    const data = imageData.data;
    for (let i = 0; i < data.length; i += 4) {
      if (data[i + 3] < 128) continue;
      const rId = matchRegionRgb(data[i], data[i + 1], data[i + 2]);
      if (rId) totalPixelsByRegion[rId]++;
    }

    return {
      canvas,
      imageData,
      totalPixelsByRegion
    };
  }

  function matchRegionRgb(r, g, b) {
    let bestId = null;
    let bestDist = 80; // Antialias toleransı
    for (const key in REGIONS) {
      const target = REGIONS[key].rgb;
      const dist =
        Math.abs(r - target[0]) +
        Math.abs(g - target[1]) +
        Math.abs(b - target[2]);
      if (dist < bestDist) {
        bestDist = dist;
        bestId = key;
      }
    }
    return bestId;
  }

  /**
   * Karakterin yüz ifadesini duygu durumuna göre döndürür.
   */
  function getExpressionMarkup(mood = "neutral") {
    switch (mood) {
      case "happy":
        return `
          <path d="M 152 104 Q 160 95 168 104" fill="none" stroke="#334155" stroke-width="3.4" stroke-linecap="round"/>
          <path d="M 192 104 Q 200 95 208 104" fill="none" stroke="#334155" stroke-width="3.4" stroke-linecap="round"/>
          <path d="M 164 125 Q 180 142 196 125" fill="none" stroke="#334155" stroke-width="3.6" stroke-linecap="round"/>
        `;
      case "excited":
        return `
          <circle cx="159" cy="103" r="5.5" fill="#334155"/>
          <circle cx="157" cy="101" r="2" fill="#FFFFFF"/>
          <circle cx="201" cy="103" r="5.5" fill="#334155"/>
          <circle cx="199" cy="101" r="2" fill="#FFFFFF"/>
          <path d="M 166 124 Q 180 139 194 124 Z" fill="#FDA4AF" stroke="#334155" stroke-width="3" stroke-linejoin="round"/>
        `;
      case "calm":
        return `
          <path d="M 152 105 Q 160 111 168 105" fill="none" stroke="#334155" stroke-width="3.2" stroke-linecap="round"/>
          <path d="M 192 105 Q 200 111 208 105" fill="none" stroke="#334155" stroke-width="3.2" stroke-linecap="round"/>
          <path d="M 169 127 Q 180 135 191 127" fill="none" stroke="#334155" stroke-width="3.2" stroke-linecap="round"/>
        `;
      case "tender":
        return `
          <circle cx="159" cy="104" r="4.8" fill="#334155"/>
          <circle cx="157.5" cy="102" r="1.8" fill="#FFFFFF"/>
          <circle cx="201" cy="104" r="4.8" fill="#334155"/>
          <circle cx="199.5" cy="102" r="1.8" fill="#FFFFFF"/>
          <path d="M 171 131 Q 180 125 189 131" fill="none" stroke="#334155" stroke-width="3.2" stroke-linecap="round"/>
        `;
      case "intense":
        return `
          <path d="M 151 95 L 168 99" stroke="#334155" stroke-width="3" stroke-linecap="round"/>
          <path d="M 209 95 L 192 99" stroke="#334155" stroke-width="3" stroke-linecap="round"/>
          <circle cx="159" cy="106" r="4.6" fill="#334155"/>
          <circle cx="201" cy="106" r="4.6" fill="#334155"/>
          <path d="M 169 130 Q 180 124 191 130" fill="none" stroke="#334155" stroke-width="3.2" stroke-linecap="round"/>
        `;
      case "curious":
        return `
          <circle cx="159" cy="104" r="5" fill="#334155"/>
          <circle cx="157.5" cy="102" r="2" fill="#FFFFFF"/>
          <circle cx="201" cy="104" r="5" fill="#334155"/>
          <circle cx="199.5" cy="102" r="2" fill="#FFFFFF"/>
          <ellipse cx="180" cy="129" rx="6" ry="5" fill="none" stroke="#334155" stroke-width="3"/>
        `;
      case "neutral":
      default:
        return `
          <circle cx="159" cy="104" r="4.8" fill="#334155"/>
          <circle cx="157.5" cy="102" r="1.8" fill="#FFFFFF"/>
          <circle cx="201" cy="104" r="4.8" fill="#334155"/>
          <circle cx="199.5" cy="102" r="1.8" fill="#FFFFFF"/>
          <path d="M 167 125 Q 180 136 193 125" fill="none" stroke="#334155" stroke-width="3.3" stroke-linecap="round"/>
        `;
    }
  }

  /**
   * 3 sevimli karakter saç/aksesuar stili
   */
  function getStyleMarkup(styleId = "bulut") {
    switch (styleId) {
      case "yildiz":
        // Yıldızlı sevimli bere
        return `
          <path d="M 122 96 C 124 44, 236 44, 238 96 C 216 82, 144 82, 122 96 Z" fill="#FDE68A" stroke="#334155" stroke-width="3.2" stroke-linejoin="round"/>
          <circle cx="180" cy="46" r="10" fill="#F59E0B" stroke="#334155" stroke-width="3"/>
          <polygon points="180,62 183,69 191,70 185,75 186,83 180,79 174,83 175,75 169,70 177,69" fill="#F59E0B" stroke="#334155" stroke-width="1.6"/>
        `;
      case "kivircik":
        // Neşeli kıvırcık saçlar
        return `
          <g fill="#7C5338" stroke="#334155" stroke-width="3" stroke-linejoin="round">
            <circle cx="136" cy="70" r="16"/>
            <circle cx="158" cy="56" r="18"/>
            <circle cx="182" cy="52" r="19"/>
            <circle cx="206" cy="57" r="18"/>
            <circle cx="226" cy="72" r="15"/>
            <circle cx="126" cy="88" r="12"/>
            <circle cx="234" cy="88" r="12"/>
          </g>
        `;
      case "bulut":
      default:
        // Yumuşak kâküllü çocuk saçı
        return `
          <path d="M 124 94 C 122 54, 152 46, 180 46 C 208 46, 238 54, 236 94 C 224 76, 206 72, 192 78 C 184 68, 168 68, 158 78 C 144 72, 132 80, 124 94 Z" fill="#5C4033" stroke="#334155" stroke-width="3.2" stroke-linejoin="round"/>
          <path d="M 176 47 C 178 34, 194 34, 192 47" fill="none" stroke="#334155" stroke-width="3.2" stroke-linecap="round"/>
        `;
    }
  }

  /**
   * Karakterin arka taban (boyanmamış kağıt dokusu) SVG'sini üretir.
   */
  function renderBaseLayerSvg() {
    return `
      <svg viewBox="0 0 ${CANVAS_WIDTH} ${CANVAS_HEIGHT}" class="char-svg" aria-hidden="true">
        <ellipse cx="180" cy="474" rx="78" ry="12" fill="#E2E8F0" opacity="0.7"/>
        <g fill="#FFFFFF">
          <path d="${PATHS.leftLeg}"/>
          <path d="${PATHS.rightLeg}"/>
          <ellipse cx="146" cy="454" rx="26" ry="15"/>
          <ellipse cx="214" cy="454" rx="26" ry="15"/>
          <path d="${PATHS.leftArm}"/>
          <path d="${PATHS.rightArm}"/>
          <path d="${PATHS.torso}"/>
          <rect x="162" y="156" width="36" height="36" rx="10"/>
          <ellipse cx="121" cy="112" rx="11" ry="14"/>
          <ellipse cx="239" cy="112" rx="11" ry="14"/>
          <ellipse cx="180" cy="108" rx="58" ry="55"/>
        </g>
      </svg>
    `;
  }

  /**
   * Boyamanın ÜSTÜNDE duran çizgiler, yüz ifadesi, saç ve isteğe bağlı bölge rehberi SVG'sini üretir.
   */
  function renderOutlineLayerSvg(styleId = "bulut", mood = "neutral", showGuides = false) {
    const guidesMarkup = showGuides
      ? `
        <g class="region-guides" opacity="0.78">
          <line x1="122" y1="262" x2="238" y2="262" stroke="#6366F1" stroke-width="2" stroke-dasharray="6 5"/>
          <line x1="162" y1="160" x2="198" y2="160" stroke="#6366F1" stroke-width="1.8" stroke-dasharray="4 4"/>
          <text x="180" y="148" text-anchor="middle" class="guide-label">Baş</text>
          <text x="180" y="179" text-anchor="middle" class="guide-label">Boğaz</text>
          <text x="180" y="230" text-anchor="middle" class="guide-label">Kalp / Göğüs</text>
          <text x="180" y="306" text-anchor="middle" class="guide-label">Karın</text>
          <text x="80" y="286" text-anchor="middle" class="guide-label">El</text>
          <text x="280" y="286" text-anchor="middle" class="guide-label">El</text>
          <text x="152" y="405" text-anchor="middle" class="guide-label">Bacak</text>
          <text x="208" y="405" text-anchor="middle" class="guide-label">Bacak</text>
        </g>
      `
      : "";

    return `
      <svg viewBox="0 0 ${CANVAS_WIDTH} ${CANVAS_HEIGHT}" class="char-svg char-overlay" aria-hidden="true">
        <!-- Dış konturlar (boyama altından taşmadan net görünür) -->
        <g fill="none" stroke="#334155" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">
          <path d="${PATHS.leftLeg}"/>
          <path d="${PATHS.rightLeg}"/>
          <ellipse cx="146" cy="454" rx="26" ry="15"/>
          <ellipse cx="214" cy="454" rx="26" ry="15"/>
          <path d="${PATHS.leftArm}"/>
          <path d="${PATHS.rightArm}"/>
          <path d="${PATHS.torso}"/>
          <path d="M 162 158 L 162 186 M 198 158 L 198 186"/>
          <ellipse cx="121" cy="112" rx="11" ry="14"/>
          <ellipse cx="239" cy="112" rx="11" ry="14"/>
          <ellipse cx="180" cy="108" rx="58" ry="55"/>
        </g>

        <!-- Kalp bölgesi nazik simgesi -->
        <path d="M 180 232 C 172 224, 165 218, 168 212 C 171 207, 177 209, 180 214 C 183 209, 189 207, 192 212 C 195 218, 188 224, 180 232 Z"
              fill="none" stroke="#94A3B8" stroke-width="2" stroke-dasharray="3 3" opacity="0.65"/>

        <!-- Sevimli yanaklar -->
        <ellipse cx="143" cy="118" rx="8" ry="5" fill="#FDA4AF" opacity="0.45"/>
        <ellipse cx="217" cy="118" rx="8" ry="5" fill="#FDA4AF" opacity="0.45"/>

        <!-- Yüz ifadesi -->
        <g id="character-face">${getExpressionMarkup(mood)}</g>

        <!-- Saç / Bere -->
        <g id="character-style">${getStyleMarkup(styleId)}</g>

        <!-- İsteğe bağlı bölge rehberi -->
        ${guidesMarkup}
      </svg>
    `;
  }

  /**
   * Günlük küçük önizleme resmi için basit karakter dış çizgisini çizer.
   */
  function drawSimpleOutline(ctx) {
    ctx.save();
    ctx.strokeStyle = "#475569";
    ctx.lineWidth = 5;
    ctx.lineJoin = "round";
    ctx.lineCap = "round";

    ctx.stroke(new Path2D(PATHS.leftLeg));
    ctx.stroke(new Path2D(PATHS.rightLeg));
    ctx.stroke(new Path2D(PATHS.leftArm));
    ctx.stroke(new Path2D(PATHS.rightArm));
    ctx.stroke(new Path2D(PATHS.torso));

    ctx.beginPath();
    ctx.ellipse(180, 108, 58, 55, 0, 0, Math.PI * 2);
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(159, 104, 4.5, 0, Math.PI * 2);
    ctx.arc(201, 104, 4.5, 0, Math.PI * 2);
    ctx.fillStyle = "#475569";
    ctx.fill();
    ctx.restore();
  }

  window.HisIzi.Character = {
    CANVAS_WIDTH,
    CANVAS_HEIGHT,
    REGIONS,
    applyBodyClipPath,
    createRegionHitMap,
    matchRegionRgb,
    renderBaseLayerSvg,
    renderOutlineLayerSvg,
    drawSimpleOutline
  };
})();

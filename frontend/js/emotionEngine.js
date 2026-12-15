/**
 * Hisİzi — Pedagojik Renk & Bölge Duygu Tercümanı Motoru
 * 7–10 yaş çocukların karakter üzerine yaptığı boyamaları
 * renk, vücut bölgesi ve yoğunluk açısından analiz eder.
 * Tıbbi/psikiyatrik teşhis koymaz; empatik, sıcak ve eğitici yansıtma sunar.
 */
(function () {
  window.HisIzi = window.HisIzi || {};

  const PALETTE = [
    {
      id: "kirmizi",
      name: "Ateş Kırmızısı",
      shortName: "Kırmızı",
      hex: "#EF4444",
      rgb: [239, 68, 68],
      energy: "yüksek",
      vibe: "güçlü sıcaklık, öfke ya da yoğun enerji"
    },
    {
      id: "turuncu",
      name: "Kıvılcım Turuncusu",
      shortName: "Turuncu",
      hex: "#F97316",
      rgb: [249, 115, 22],
      energy: "yüksek",
      vibe: "heyecan, kıpırtı ve hareket isteği"
    },
    {
      id: "sari",
      name: "Güneş Sarısı",
      shortName: "Sarı",
      hex: "#FACC15",
      rgb: [250, 204, 21],
      energy: "canlı",
      vibe: "neşe, merak ve parlak bir ışıltı"
    },
    {
      id: "yesil",
      name: "Doğa Yeşili",
      shortName: "Yeşil",
      hex: "#22C55E",
      rgb: [34, 197, 94],
      energy: "dengeli",
      vibe: "huzur, güven ve rahatlama"
    },
    {
      id: "mavi",
      name: "Okyanus Mavisi",
      shortName: "Mavi",
      hex: "#3B82F6",
      rgb: [59, 130, 246],
      energy: "sakin",
      vibe: "durgunluk, hüzün ya da derin sessizlik"
    },
    {
      id: "mor",
      name: "Hayal Moru",
      shortName: "Mor",
      hex: "#A855F7",
      rgb: [168, 85, 247],
      energy: "derin",
      vibe: "hayal gücü, şaşkınlık veya gizemli düşünceler"
    },
    {
      id: "pembe",
      name: "Pamuk Pembe",
      shortName: "Pembe",
      hex: "#EC4899",
      rgb: [236, 72, 153],
      energy: "yumuşak",
      vibe: "sevgi, şefkat ve yakınlık isteği"
    },
    {
      id: "gri",
      name: "Bulut Grisi",
      shortName: "Gri",
      hex: "#475569",
      rgb: [71, 85, 105],
      energy: "ağır",
      vibe: "yorgunluk, ağırlık ya da endişe bulutu"
    }
  ];

  const COLOR_MAP = {};
  PALETTE.forEach((c) => (COLOR_MAP[c.id] = c));

  // Vücut bölgeleri için sıcak Türkçe tamlamalar
  const REGION_PHRASES = {
    bas: {
      locative: "başında",
      label: "Baş & Zihin",
      short: "Baş",
      whisper: "Aklından geçen düşünceler burada toplanır."
    },
    bogaz: {
      locative: "boğazında",
      label: "Boğaz & Ses",
      short: "Boğaz",
      whisper: "Söylemek istediğin ya da içinde tuttuğun sözler burada saklanır."
    },
    gogus: {
      locative: "kalbinde ve göğsünde",
      label: "Göğüs & Kalp",
      short: "Kalp",
      whisper: "En büyük hislerin ve kalp atışların burada yankılanır."
    },
    mide: {
      locative: "karnında",
      label: "Karın & Mide",
      short: "Karın",
      whisper: "Heyecan kelebekleri ve kaygı düğümleri en çok burada hissedilir."
    },
    eller: {
      locative: "kollarında ve ellerinde",
      label: "Kollar & Eller",
      short: "Eller",
      whisper: "Bir şeye dokunma, sarılma ya da enerjiyi dışa vurma isteği buradadır."
    },
    bacaklar: {
      locative: "bacaklarında",
      label: "Bacaklar & Ayaklar",
      short: "Bacaklar",
      whisper: "Koşmak, zıplamak ya da biraz durup dinlenmek istediğini anlatır."
    }
  };

  // Etkileşimli 30-40 saniyelik rahatlama ve farkındalık oyunları
  const ACTIVITIES = {
    balonNefesi: {
      id: "balonNefesi",
      title: "Balon Nefesi Oyunu",
      type: "breathing",
      durationSeconds: 30,
      summary: "Karnını dev bir balon gibi şişirip yavaşça gökyüzüne bırakalım.",
      phases: [
        { label: "Burnundan derin nefes al, balonu şişir!", seconds: 4, scale: 1.32 },
        { label: "Şimdi minik bir an tut...", seconds: 2, scale: 1.32 },
        { label: "Ağzından yavaşça üfle, balon uçsun!", seconds: 4, scale: 0.85 }
      ]
    },
    yildizSilkeleme: {
      id: "yildizSilkeleme",
      title: "Yıldız Tozu Silkeleme",
      type: "movement",
      durationSeconds: 24,
      summary: "Ellerindeki ve kollarındaki fazla enerjiyi su damlası gibi silkeleyelim!",
      phases: [
        { label: "Ellerini havaya kaldır ve 4 saniye hızlıca salla!", seconds: 4, scale: 1.25 },
        { label: "Şimdi omuzlarını kulaklarına çek ve kocaman bırak!", seconds: 4, scale: 0.9 }
      ]
    },
    sicakSarilma: {
      id: "sicakSarilma",
      title: "Kelebek Sarılması",
      type: "hug",
      durationSeconds: 24,
      summary: "Kollarını çapraz yapıp kendi omuzlarına koy; kendini yumuşacık bir battaniye gibi sar.",
      phases: [
        { label: "Kendine sımsıkı sarıl ve derin bir nefes al...", seconds: 4, scale: 1.2 },
        { label: "Omuzlarına minik kelebek kanadı gibi pıt pıt dokun.", seconds: 4, scale: 0.95 }
      ]
    },
    mutlulukKavanozu: {
      id: "mutlulukKavanozu",
      title: "Güneş Kavanozu Anısı",
      type: "gratitude",
      durationSeconds: 24,
      summary: "Bu harika hissi hayali bir kavanoza saklayalım ki ihtiyacın olduğunda açabilesin!",
      phases: [
        { label: "Gözlerini kapat ve bugün seni gülümseten bir anı düşün...", seconds: 4, scale: 1.25 },
        { label: "Kocaman gülümse ve o ışığı kalbine sakla!", seconds: 4, scale: 1.0 }
      ]
    },
    bulutIzleme: {
      id: "bulutIzleme",
      title: "Bulutları Uğurlama Nefesi",
      type: "breathing",
      durationSeconds: 30,
      summary: "Ağır hisleri bir pamuk buluta koyup yavaşça rüzgârla uğurlayalım.",
      phases: [
        { label: "Yavaşça nefes al, bulutun yanına gelsin...", seconds: 4, scale: 1.28 },
        { label: "Aklındaki ağırlığı buluta fısılda...", seconds: 2, scale: 1.28 },
        { label: "Uzun uzun üfle, bulut uzaklaşsın...", seconds: 4, scale: 0.85 }
      ]
    }
  };

  /**
   * Bir RGB pikselini paletteki en yakın renge eşleştirir.
   */
  function matchPaletteColor(r, g, b) {
    let best = PALETTE[0];
    let bestDist = Infinity;
    for (let i = 0; i < PALETTE.length; i++) {
      const c = PALETTE[i];
      const dr = r - c.rgb[0];
      const dg = g - c.rgb[1];
      const db = b - c.rgb[2];
      const dist = dr * dr + dg * dg + db * db;
      if (dist < bestDist) {
        bestDist = dist;
        best = c;
      }
    }
    return best;
  }

  /**
   * Boyanmış tuval ile bölge hit-map'ini piksel piksel karşılaştırarak
   * hangi bölgelerin hangi renklerle ve ne yoğunlukta boyandığını hesaplar.
   */
  function extractDrawingMetrics(paintImageData, hitMapObj, strokeStats) {
    const paint = paintImageData.data;
    const hit = hitMapObj.imageData.data;
    const totalByRegion = hitMapObj.totalPixelsByRegion;
    const matchRegionRgb = window.HisIzi.Character.matchRegionRgb;

    const regionColorCounts = {};
    const regionPainted = {};
    const overallColorCounts = {};

    Object.keys(REGION_PHRASES).forEach((r) => {
      regionColorCounts[r] = {};
      regionPainted[r] = 0;
    });
    PALETTE.forEach((c) => (overallColorCounts[c.id] = 0));

    let totalPainted = 0;
    let totalBodyPixels = 0;
    Object.values(totalByRegion).forEach((v) => (totalBodyPixels += v));

    // Hız için 2 piksellik adımla örnekleme (360x500 -> çok hızlı ve yüksek doğruluk)
    const width = paintImageData.width;
    const height = paintImageData.height;

    for (let y = 0; y < height; y += 2) {
      for (let x = 0; x < width; x += 2) {
        const idx = (y * width + x) * 4;
        const paintAlpha = paint[idx + 3];
        if (paintAlpha < 45) continue;

        const hitAlpha = hit[idx + 3];
        if (hitAlpha < 128) continue;

        const regionId = matchRegionRgb(hit[idx], hit[idx + 1], hit[idx + 2]);
        if (!regionId) continue;

        const matchedColor = matchPaletteColor(paint[idx], paint[idx + 1], paint[idx + 2]);

        totalPainted++;
        regionPainted[regionId]++;
        regionColorCounts[regionId][matchedColor.id] =
          (regionColorCounts[regionId][matchedColor.id] || 0) + 1;
        overallColorCounts[matchedColor.id]++;
      }
    }

    // 2x2 örnekleme faktörünü (4) oran hesabına yansıt
    const sampledBodyTotal = Math.max(1, totalBodyPixels / 4);
    const overallCoverage = Math.min(100, Math.round((totalPainted / sampledBodyTotal) * 100));

    // Aktif bölgeleri sırala
    const activeRegions = Object.keys(REGION_PHRASES)
      .map((regionId) => {
        const painted = regionPainted[regionId];
        const sampledRegionTotal = Math.max(1, (totalByRegion[regionId] || 1) / 4);
        const coverage = Math.min(100, Math.round((painted / sampledRegionTotal) * 100));
        const shareOfPaint = totalPainted > 0 ? Math.round((painted / totalPainted) * 100) : 0;

        const colorsInRegion = Object.entries(regionColorCounts[regionId])
          .map(([cId, count]) => ({
            color: COLOR_MAP[cId],
            count,
            share: painted > 0 ? Math.round((count / painted) * 100) : 0
          }))
          .sort((a, b) => b.count - a.count);

        return {
          id: regionId,
          info: REGION_PHRASES[regionId],
          painted,
          coverage,
          shareOfPaint,
          dominantColor: colorsInRegion[0] ? colorsInRegion[0].color : null,
          colors: colorsInRegion
        };
      })
      .filter((r) => r.painted >= 18 && (r.coverage >= 2 || r.shareOfPaint >= 8))
      .sort((a, b) => b.painted - a.painted);

    // Genel renk dağılımını sırala
    const colorShares = Object.entries(overallColorCounts)
      .map(([cId, count]) => ({
        color: COLOR_MAP[cId],
        count,
        share: totalPainted > 0 ? Math.round((count / totalPainted) * 100) : 0
      }))
      .filter((c) => c.count > 0)
      .sort((a, b) => b.count - a.count);

    const significantColors = colorShares.filter((c) => c.share >= 12);

    // Yoğunluk derecesi
    let intensity = "hafif";
    if (overallCoverage >= 34 || (strokeStats && strokeStats.avgSpeed > 1.35)) {
      intensity = "yogun";
    } else if (overallCoverage >= 14) {
      intensity = "orta";
    }

    return {
      totalPainted,
      overallCoverage,
      activeRegions,
      colorShares,
      significantColors,
      intensity
    };
  }

  /**
   * Bölge + Renk + Yoğunluk metriklerinden çocuğa özel sıcak duygu yansıtması üretir.
   */
  function analyzeMetrics(metrics) {
    if (!metrics || metrics.totalPainted < 20 || metrics.activeRegions.length === 0) {
      return null;
    }

    const primaryRegion = metrics.activeRegions[0];
    const secondaryRegion = metrics.activeRegions[1] || null;
    const dominantColor = metrics.colorShares[0].color;
    const secondaryColor = metrics.colorShares[1] && metrics.colorShares[1].share >= 18
      ? metrics.colorShares[1].color
      : null;

    const isRainbow =
      metrics.significantColors.length >= 3 && metrics.colorShares[0].share <= 52;

    const regionText = secondaryRegion
      ? `${primaryRegion.info.locative} ve ${secondaryRegion.info.locative}`
      : primaryRegion.info.locative;

    let profile;

    if (isRainbow) {
      profile = buildRainbowProfile(metrics, regionText);
    } else {
      profile = buildColorRegionProfile(
        dominantColor.id,
        secondaryColor ? secondaryColor.id : null,
        primaryRegion.id,
        regionText,
        metrics.intensity
      );
    }

    // Her boyalı bölge için kısa, anlaşılır renk-bölge kartları
    const regionNotes = metrics.activeRegions.slice(0, 4).map((r) => {
      const c = r.dominantColor;
      return {
        regionId: r.id,
        regionLabel: r.info.label,
        colorName: c.shortName,
        colorHex: c.hex,
        coverage: r.coverage,
        note: getRegionColorNote(r.id, c.id)
      };
    });

    // Yoğunluk nüansı
    const intensityBadge =
      metrics.intensity === "yogun"
        ? "Bu his şu an oldukça güçlü ve belirgin görünüyor."
        : metrics.intensity === "orta"
        ? "Bu his bedeninde net bir iz bırakmış."
        : "Bu his şimdilik hafif bir fısıltı gibi hissediliyor.";

    return {
      ...profile,
      dominantColor,
      secondaryColor,
      primaryRegion,
      activeRegions: metrics.activeRegions,
      colorShares: metrics.colorShares,
      overallCoverage: metrics.overallCoverage,
      intensity: metrics.intensity,
      intensityBadge,
      regionNotes
    };
  }

  function buildRainbowProfile(metrics, regionText) {
    const colorNames = metrics.significantColors
      .slice(0, 3)
      .map((c) => c.color.shortName.toLowerCase())
      .join(", ");

    return {
      emotionTitle: "İçinde Rengârenk Bir Gökkuşağı Var!",
      emotionTag: "Karışık ve Canlı Hisler",
      metaphor: "Aynı anda birden fazla duygu yan yana dans ediyor gibi...",
      weatherIcon: "rainbow",
      characterMood: "curious",
      accentColor: "#8B5CF6",
      softBg: "#F5F3FF",
      empathyMessage: `Özellikle ${regionText} ${colorNames} gibi pek çok rengi bir arada kullanmışsın. Bu, aynı anda hem meraklı, hem heyecanlı, belki de biraz düşünceli hissettiğini anlatıyor olabilir. Bir insanın aynı gün içinde birden çok duygu taşıması çok doğaldır!`,
      beautifulQuote:
        "“Tıpkı bir gökkuşağı gibi, kalbimiz de tek bir renkten değil; bir sürü güzel histen oluşur.”",
      microActivity: ACTIVITIES.balonNefesi,
      adultTip:
        "Çocuğunuz birden fazla rengi bir arada kullandı; bu karmaşık ya da hareketli bir gün geçirdiğini gösterebilir. 'Bu renklerden hangisi bugün en çok konuşmak istiyor?' diye sohbet başlatabilirsiniz."
    };
  }

  function buildColorRegionProfile(colorId, secondColorId, regionId, regionText, intensity) {
    // 1. KIRMIZI
    if (colorId === "kirmizi") {
      if (regionId === "bas" || regionId === "gogus" || regionId === "bogaz") {
        return {
          emotionTitle: "İçinde Sıcak Bir Öfke Kıvılcımı Var",
          emotionTag: "Öfke / Sabırsızlık",
          metaphor: "Sanki içinde küçük bir volkan fokurduyor ya da şimşek çakıyor gibi...",
          weatherIcon: "spark",
          characterMood: "intense",
          accentColor: "#EF4444",
          softBg: "#FEF2F2",
          empathyMessage: `${capitalize(regionText)} yoğun kırmızı renk seçmişsin. Bir şey seni kızdırmış, haksızlığa uğramış gibi hissettirmiş ya da sabrını taşırmış olabilir. Kızgın hissetmek seni kötü biri yapmaz; sadece senin için önemli bir şey olduğunu gösterir.`,
          beautifulQuote:
            "“En fırtınalı bulutlar bile derin bir nefesle dağılır; fırtınanın arkasında gökyüzü hep masmavidir.”",
          microActivity: ACTIVITIES.balonNefesi,
          adultTip:
            "Çocuğunuzda kızgınlık, hayal kırıklığı veya sınır zorlanması hissi olabilir. Önce duygusunu yargılamadan kabul edin: 'Şu an çok kızgın hissettiğini görüyorum, neler olduğunu anlatmak ister misin?'"
        };
      }
      if (regionId === "eller" || regionId === "bacaklar") {
        return {
          emotionTitle: "Taşmak İsteyen Güçlü Bir Enerji!",
          emotionTag: "Gerginlik / Hareket İsteği",
          metaphor: "Ellerinde ve ayaklarında hızla koşmak isteyen kırmızı bir kıvılcım var!",
          weatherIcon: "spark",
          characterMood: "intense",
          accentColor: "#DC2626",
          softBg: "#FEF2F2",
          empathyMessage: `${capitalize(regionText)} kırmızıyı seçmen, bedeninde birikmiş çok güçlü bir enerji ya da gerginlik olduğunu anlatıyor olabilir. Bazen içimizdeki bu enerjiyi güvenli bir hareketle dışarı atmak bizi çok rahatlatır.`,
          beautifulQuote:
            "“Güçlü enerjin senin süper gücündür; onu nazikçe yönlendirdiğinde harikalar yaratabilirsin.”",
          microActivity: ACTIVITIES.yildizSilkeleme,
          adultTip:
            "Kollar ve bacaklardaki kırmızı boyama, fiziksel gerginlik veya harekete geçme ihtiyacını gösterebilir. Kısa bir esneme oyunu ya da açık havada hareket etmek çok iyi gelecektir."
        };
      }
      // Kırmızı + Mide
      return {
        emotionTitle: "Karnında Sıcak Bir Sıkışma Hissi",
        emotionTag: "Gerginlik / Kaygı",
        metaphor: "Karnında kıpırdayan sıcak bir düğüm var gibi...",
        weatherIcon: "spark",
        characterMood: "intense",
        accentColor: "#EF4444",
        softBg: "#FEF2F2",
        empathyMessage: `${capitalize(regionText)} kırmızı boyaman, içinde seni biraz zorlayan ya da geren bir durum olduğunu fısıldıyor. Merak etme, bedenimiz bizi korumak istediğinde böyle sinyaller gönderir.`,
        beautifulQuote:
          "“Zor hisler misafir gibidir; onlara nazikçe nefes açtığında yavaşça yumuşarlar.”",
        microActivity: ACTIVITIES.balonNefesi,
        adultTip:
          "Karın bölgesindeki yoğun kırmızı, stres veya bastırılmış kızgınlığa işaret edebilir. Çocuğunuzu zorlamadan gün içinde onu rahatsız eden bir an olup olmadığını sorabilirsiniz."
      };
    }

    // 2. TURUNCU
    if (colorId === "turuncu") {
      if (regionId === "mide" || regionId === "gogus") {
        return {
          emotionTitle: "Karnında Kıpır Kıpır Kelebekler!",
          emotionTag: "Heyecan & Telaş",
          metaphor: "İçinde kanat çırpan minik turuncu kelebekler uçuşuyor!",
          weatherIcon: "butterfly",
          characterMood: "excited",
          accentColor: "#F97316",
          softBg: "#FFF7ED",
          empathyMessage: `${capitalize(regionText)} parlak turuncu renk kullanmışsın. Beklediğin güzel bir şey, yeni bir macera ya da seni biraz telaşlandıran bir an olabilir! Kalbinin hızlı atması çok normal.`,
          beautifulQuote:
            "“Heyecan, yeni maceralara açılan en neşeli kapıdır; derin bir nefesle kanatlarını dengeleyebilirsin.”",
          microActivity: ACTIVITIES.balonNefesi,
          adultTip:
            "Turuncu tonları genellikle heyecan, sabırsızlık veya tatlı bir telaşı gösterir. Çocuğunuzla bugün onu en çok neyin heyecanlandırdığını konuşabilirsiniz."
        };
      }
      return {
        emotionTitle: "Yerinde Duramayan Coşkulu Enerji!",
        emotionTag: "Coşku & Hareket",
        metaphor: "İçinde zıplamak, oynamak ve keşfetmek isteyen bir kıvılcım var!",
        weatherIcon: "sun",
        characterMood: "excited",
        accentColor: "#F97316",
        softBg: "#FFF7ED",
        empathyMessage: `${capitalize(regionText)} turuncuyu seçmen, bugün enerjinin yüksek olduğunu ve harekete geçmek istediğini gösteriyor. Oyun oynamak, zıplamak ya da yeni bir şeyler üretmek için harika bir an!`,
        beautifulQuote:
          "“İçindeki neşeli kıvılcım, dünyayı daha renkli bir oyun alanına çevirir!”",
        microActivity: ACTIVITIES.yildizSilkeleme,
        adultTip:
          "Çocuğunuzun enerjisi yüksek ve dışa dönük görünüyor. Enerjisini yaratıcı bir oyun veya kısa fiziksel aktiviteyle paylaşması onu çok mutlu edecektir."
      };
    }

    // 3. SARI
    if (colorId === "sari") {
      if (regionId === "mide") {
        return {
          emotionTitle: "Işıltılı Merak ve Tatlı Kıpırtı!",
          emotionTag: "Merak & Heyecan",
          metaphor: "Karnında güneş ışığı gibi dans eden minik kıpırtılar var!",
          weatherIcon: "butterfly",
          characterMood: "happy",
          accentColor: "#D97706",
          softBg: "#FEFCE8",
          empathyMessage: `${capitalize(regionText)} güneş sarısı boyaman, içinde hem neşeli hem de meraklı bir kıpırtı olduğunu anlatıyor. Yeni bir şey öğrenmeye ya da güzel bir sürprizi beklemeye hazır gibisin!`,
          beautifulQuote:
            "“Merak eden bir kalp, her gün yeni bir yıldız keşfeder.”",
          microActivity: ACTIVITIES.mutlulukKavanozu,
          adultTip:
            "Çocuğunuzda olumlu bir merak ve canlılık var. Bugün ilgisini çeken şeyleri dinlemek özgüvenini besleyecektir."
        };
      }
      return {
        emotionTitle: "Güneş Gibi Parlayan Mutluluk!",
        emotionTag: "Neşe & Gurur",
        metaphor: "İçinde kocaman, sıcacık bir güneş açmış!",
        weatherIcon: "sun",
        characterMood: "happy",
        accentColor: "#CA8A04",
        softBg: "#FEFCE8",
        empathyMessage: `${capitalize(regionText)} güneş sarısını seçmişsin. Kendini neşeli, aydınlık, gururlu ya da çok mutlu hissediyor olabilirsin! Bu güzel ışığı hissetmek ve paylaşmak harika bir şey.`,
        beautifulQuote:
          "“Kalbindeki gülümseme, güneş gibi etrafındaki herkesi ısıtır!”",
        microActivity: ACTIVITIES.mutlulukKavanozu,
        adultTip:
          "Çocuğunuz kendini oldukça pozitif ve neşeli hissediyor. 'Bugün yüzünü en çok ne güldürdü?' diye sorarak bu güzel anı pekiştirebilirsiniz."
      };
    }

    // 4. YEŞİL
    if (colorId === "yesil") {
      return {
        emotionTitle: "Huzurlu Orman Esintisi",
        emotionTag: "Huzur & Güven",
        metaphor: "İçin sakin bir parkta ağaçların altında dinlenmek gibi ferah...",
        weatherIcon: "leaf",
        characterMood: "calm",
        accentColor: "#16A34A",
        softBg: "#F0FDF4",
        empathyMessage: `${capitalize(regionText)} doğa yeşilini seçmen, şu an kendini güvende, dengede ve sakin hissettiğini gösteriyor. Bedenin ve zihnin tatlı bir uyum içinde dinleniyor gibi!`,
        beautifulQuote:
          "“Sakin bir kalp, sessiz bir bahçe gibidir; orada en güzel düşünceler çiçek açar.”",
        microActivity: ACTIVITIES.mutlulukKavanozu,
        adultTip:
          "Çocuğunuz sakin, dengeli ve güvende hissediyor görünüyor. Bu huzurlu an, birlikte sakin bir kitap okumak veya sohbet etmek için çok güzel bir fırsattır."
      };
    }

    // 5. MAVİ
    if (colorId === "mavi") {
      if (regionId === "gogus" || regionId === "bas" || regionId === "bogaz" || secondColorId === "gri") {
        return {
          emotionTitle: "Yumuşak Bir Yağmur Bulutu",
          emotionTag: "Hüzün / Özlem / Sessizlik",
          metaphor: "İçinde hafifçe yağan bir yağmur ve biraz da durgunluk var gibi...",
          weatherIcon: "raincloud",
          characterMood: "tender",
          accentColor: "#2563EB",
          softBg: "#EFF6FF",
          empathyMessage: `${capitalize(regionText)} okyanus mavisini seçmişsin. Bugün biraz üzgün, birini özlemiş, kırılmış ya da sessiz kalmak istiyor olabilirsin. Üzülmek de tıpkı gülmek gibi çok doğal bir duygudur ve yalnız değilsin.`,
          beautifulQuote:
            "“Yağmur yağdığında çiçekler büyür; üzgün olduğun anlarda bile kalbin güçlenmeye devam eder.”",
          microActivity: ACTIVITIES.sicakSarilma,
          adultTip:
            "Mavi tonlarının kalp, boğaz veya baş bölgesinde yoğunlaşması hüzün, kırgınlık ya da söylenmemiş duygulara işaret edebilir. Aceleyle neşelendirmeye çalışmak yerine yanında olup dinlemek en iyi destektir."
        };
      }
      return {
        emotionTitle: "Sakin Deniz Dalgaları",
        emotionTag: "Sakinlik & Derin Düşünce",
        metaphor: "Deniz kenarında dalgaları izlemek gibi durgun ve düşünceli...",
        weatherIcon: "raincloud",
        characterMood: "calm",
        accentColor: "#2563EB",
        softBg: "#EFF6FF",
        empathyMessage: `${capitalize(regionText)} mavi rengi seçmen, şu an biraz yavaşlamak, düşünmek ya da kendi köşende sakinleşmek istediğini anlatıyor olabilir. Bazen durup dinlenmek bize çok iyi gelir.`,
        beautifulQuote:
          "“Sakin sular en derin gökyüzünü yansıtır; yavaşlamak da güzel bir yolculuktur.”",
        microActivity: ACTIVITIES.sicakSarilma,
        adultTip:
          "Çocuğunuz sakin ama biraz içine kapanık ya da düşünceli olabilir. Sessizce yanında bulunmak ve hazır olduğunda konuşabileceğini hissettirmek güven verir."
      };
    }

    // 6. MOR
    if (colorId === "mor") {
      if (regionId === "bogaz" || regionId === "mide") {
        return {
          emotionTitle: "Sır Gibi Saklanan Hisler",
          emotionTag: "Çekingenlik / Şaşkınlık",
          metaphor: "İçinde henüz kelimelere dökülmemiş gizemli bir bulut dolaşıyor...",
          weatherIcon: "moon",
          characterMood: "curious",
          accentColor: "#9333EA",
          softBg: "#FAF5FF",
          empathyMessage: `${capitalize(regionText)} hayal morunu seçmişsin. Belki söylemekte biraz zorlandığın, seni şaşırtan ya da utandıran bir şey olmuştur. Hazır olduğunda güvendiğin bir büyüğüne fısıldaman her şeyi kolaylaştırır.`,
          beautifulQuote:
            "“Her duygunun hemen bir adı olması gerekmez; senin kalbin kendi hikâyesini yavaşça anlatabilir.”",
          microActivity: ACTIVITIES.balonNefesi,
          adultTip:
            "Boğaz veya karındaki mor renk, çekingenlik, şaşkınlık ya da ifade etmekte zorlanılan bir konuyu yansıtabilir. Baskı yapmadan 'Bunu resimle ya da bir masal gibi anlatmak ister misin?' diye sorabilirsiniz."
        };
      }
      return {
        emotionTitle: "Yıldızlı Hayal Gücü Dünyası!",
        emotionTag: "Hayal Gücü & Merak",
        metaphor: "Aklında masallar, yıldızlar ve rengârenk sorular uçuşuyor!",
        weatherIcon: "moon",
        characterMood: "curious",
        accentColor: "#9333EA",
        softBg: "#FAF5FF",
        empathyMessage: `${capitalize(regionText)} mor rengi seçmen, aklının harika hayallerle, ilginç sorularla ya da biraz şaşkınlıkla dolu olduğunu gösteriyor. Hayal kurmak kalbimizin en sihirli oyunudur!`,
        beautifulQuote:
          "“Hayal gücü, görünmez kanatlarla istediğin her yıldıza uçabilmektir.”",
        microActivity: ACTIVITIES.mutlulukKavanozu,
        adultTip:
          "Çocuğunuz hayal dünyasına dalmış, yaratıcı veya meraklı bir ruh halinde görünüyor. Aklındaki hikâyeyi veya soruları dinlemek harika bir bağ kurar."
      };
    }

    // 7. PEMBE
    if (colorId === "pembe") {
      return {
        emotionTitle: "Sevgi ve Şefkat Dolu Kalp!",
        emotionTag: "Sevgi & Sarılma İsteği",
        metaphor: "İçinde yumuşacık bir pamuk bulutu ve kocaman bir sevgi var!",
        weatherIcon: "heart",
        characterMood: "happy",
        accentColor: "#DB2777",
        softBg: "#FDF2F8",
        empathyMessage: `${capitalize(regionText)} pamuk pembeyi seçmişsin. İçinde birine duyduğun kocaman bir sevgi, teşekkür hissi ya da sıcacık bir sarılma isteği olabilir. Kalbin bugün çok nazik ve sevgi dolu!`,
        beautifulQuote:
          "“Paylaşılan bir sevgi ve içten bir sarılma, dünyanın en güzel büyüsüdür.”",
        microActivity: ACTIVITIES.sicakSarilma,
        adultTip:
          "Çocuğunuz sevgi, yakınlık veya şefkat duygusu içinde görünüyor. Bugün sıcak bir sarılma ve birlikte kısa bir kaliteli zaman ona çok iyi gelecektir."
      };
    }

    // 8. GRİ (Bulut Grisi)
    return {
      emotionTitle: intensity === "yogun" ? "Ağırlaşan Bulutlar & Yorgunluk" : "Hafif Bir Endişe Bulutu",
      emotionTag: "Yorgunluk / Endişe / Ağırlık",
      metaphor: "Sanki sırtında görünmez ama biraz ağır bir çanta taşıyorsun...",
      weatherIcon: "cloud",
      characterMood: "tender",
      accentColor: "#475569",
      softBg: "#F1F5F9",
      empathyMessage: `${capitalize(regionText)} bulut grisini seçmişsin. Bugün çok yorulmuş, biraz bunalmış, korkmuş ya da aklında seni endişelendiren bir şey taşıyor olabilirsin. Bu ağırlığı tek başına taşımak zorunda değilsin; güvendiğin bir büyüğünle paylaşabilirsin.`,
      beautifulQuote:
        "“En koyu gri bulutlar bile gökyüzünde sonsuza dek kalmaz; biraz dinlenince güneş yeniden yüzünü gösterir.”",
      microActivity: ACTIVITIES.bulutIzleme,
      adultTip:
        "Gri tonlarının özellikle göğüs, karın veya tüm bedende yoğunlaşması yorgunluk, kaygı ya da bunalmışlık hissine işaret edebilir. Bu desen sık tekrarlanıyorsa okul PDR uzmanından destek almak faydalı olabilir."
    };
  }

  function getRegionColorNote(regionId, colorId) {
    const color = COLOR_MAP[colorId];
    const specific = {
      "bas:kirmizi": "Aklında çok yoğun, sıcak veya kızgın düşünceler dönüyor olabilir.",
      "bas:sari": "Zihnin parlak fikirler, neşe ve merakla ışıldıyor!",
      "bas:mavi": "Sessizce düşündüğün ya da biraz hüzünlendiğin şeyler olabilir.",
      "bas:mor": "Kafanda masalsı hayaller veya cevap arayan sorular var.",
      "bas:gri": "Zihnin biraz yorulmuş veya aklında bir endişe bulutu olabilir.",
      "bas:yesil": "Düşüncelerin sakin ve huzurlu görünüyor.",
      "bas:pembe": "Sevdiğin insanları ve güzel anıları düşünüyor olabilirsin.",
      "bas:turuncu": "Aklın yeni maceralar için kıpır kıpır!",

      "bogaz:kirmizi": "İçinde yüksek sesle söylemek istediğin güçlü bir his olabilir.",
      "bogaz:mavi": "Boğazında düğümlenen ya da anlatmakta zorlandığın bir üzüntü olabilir.",
      "bogaz:gri": "Söylemek isteyip sustuğun, seni biraz sıkan bir konu olabilir.",
      "bogaz:mor": "Henüz kelimelere dökmediğin şaşkınlık veya çekingenlik olabilir.",

      "gogus:kirmizi": "Kalbin çok hızlı atıyor, biraz öfke ya da sabırsızlık hissediyor olabilirsin.",
      "gogus:pembe": "Kalbin sevgi, nezaket ve sarılma isteğiyle dolu!",
      "gogus:sari": "Göğsünde kocaman bir gurur ve mutluluk güneşi parlıyor.",
      "gogus:yesil": "Kalbin güvende, sakin ve huzurlu hissediyor.",
      "gogus:mavi": "Kalbinde biraz özlem, kırgınlık ya da sessiz bir yağmur var gibi.",
      "gogus:gri": "Göğsünde ağır bir bulut ya da bunalmışlık hissediyor olabilirsin.",

      "mide:turuncu": "Karnında heyecan ve telaş kelebekleri kanat çırpıyor!",
      "mide:sari": "İçinde tatlı bir heyecan ve merak kıpırtısı var.",
      "mide:kirmizi": "Karnında seni zorlayan bir gerginlik düğümü olabilir.",
      "mide:gri": "İçinde biraz kaygı, korku veya huzursuzluk bulutu dolaşıyor olabilir.",
      "mide:yesil": "Karnın rahat ve dengede hissediyor.",

      "eller:kirmizi": "Ellerinde güçlü bir enerji ya da sıkmak istediğin bir gerginlik var.",
      "eller:turuncu": "Bir şeyler yapmak, oynamak ve dokunmak için enerjin yüksek!",
      "eller:pembe": "Birine sarılmak ya da elini tutmak istiyor olabilirsin.",
      "eller:gri": "Kolların ve ellerin bugün biraz yorgun düşmüş gibi.",

      "bacaklar:turuncu": "Yerinde duramayan koşma ve zıplama enerjin var!",
      "bacaklar:kirmizi": "Bacaklarında dışarı atmak istediğin hızlı bir enerji birikmiş.",
      "bacaklar:gri": "Bacakların ağırlaşmış, biraz oturup dinlenmeye ihtiyacın var gibi.",
      "bacaklar:yesil": "Adımların dengeli, sakin ve sağlam hissediyor."
    };

    const key = `${regionId}:${colorId}`;
    if (specific[key]) return specific[key];
    return `${REGION_PHRASES[regionId].label} bölgende ${color.shortName.toLowerCase()} renk (${color.vibe}) öne çıkmış.`;
  }

  function capitalize(str) {
    if (!str) return "";
    return str.charAt(0).toLocaleUpperCase("tr-TR") + str.slice(1);
  }

  /**
   * Duygu metaforuna özel sevimli SVG hava/doğa rozeti döndürür.
   */
  function getWeatherBadgeSvg(iconKey) {
    const icons = {
      sun: `<svg viewBox="0 0 64 64" width="56" height="56"><circle cx="32" cy="32" r="14" fill="#FACC15" stroke="#CA8A04" stroke-width="2.5"/><g stroke="#F59E0B" stroke-width="3.2" stroke-linecap="round"><line x1="32" y1="6" x2="32" y2="13"/><line x1="32" y1="51" x2="32" y2="58"/><line x1="6" y1="32" x2="13" y2="32"/><line x1="51" y1="32" x2="58" y2="32"/><line x1="13" y1="13" x2="18" y2="18"/><line x1="46" y1="46" x2="51" y2="51"/><line x1="51" y1="13" x2="46" y2="18"/><line x1="18" y1="46" x2="13" y2="51"/></g></svg>`,
      rainbow: `<svg viewBox="0 0 64 64" width="56" height="56"><path d="M10 44 A22 22 0 0 1 54 44" fill="none" stroke="#EF4444" stroke-width="5" stroke-linecap="round"/><path d="M15 44 A17 17 0 0 1 49 44" fill="none" stroke="#FACC15" stroke-width="5" stroke-linecap="round"/><path d="M20 44 A12 12 0 0 1 44 44" fill="none" stroke="#22C55E" stroke-width="5" stroke-linecap="round"/><path d="M25 44 A7 7 0 0 1 39 44" fill="none" stroke="#3B82F6" stroke-width="5" stroke-linecap="round"/></svg>`,
      raincloud: `<svg viewBox="0 0 64 64" width="56" height="56"><path d="M18 38 H46 A10 10 0 0 0 46 18 A14 14 0 0 0 20 20 A9 9 0 0 0 18 38 Z" fill="#93C5FD" stroke="#2563EB" stroke-width="2.5"/><line x1="23" y1="44" x2="20" y2="53" stroke="#3B82F6" stroke-width="3" stroke-linecap="round"/><line x1="33" y1="44" x2="30" y2="55" stroke="#3B82F6" stroke-width="3" stroke-linecap="round"/><line x1="43" y1="44" x2="40" y2="53" stroke="#3B82F6" stroke-width="3" stroke-linecap="round"/></svg>`,
      spark: `<svg viewBox="0 0 64 64" width="56" height="56"><polygon points="35,6 16,35 30,35 26,58 48,28 34,28" fill="#FDE047" stroke="#EF4444" stroke-width="2.8" stroke-linejoin="round"/></svg>`,
      butterfly: `<svg viewBox="0 0 64 64" width="56" height="56"><ellipse cx="21" cy="27" rx="12" ry="10" fill="#FB923C" stroke="#C2410C" stroke-width="2.2"/><ellipse cx="43" cy="27" rx="12" ry="10" fill="#FB923C" stroke="#C2410C" stroke-width="2.2"/><ellipse cx="23" cy="40" rx="8" ry="7" fill="#FDBA74" stroke="#C2410C" stroke-width="2.2"/><ellipse cx="41" cy="40" rx="8" ry="7" fill="#FDBA74" stroke="#C2410C" stroke-width="2.2"/><rect x="30" y="20" width="4" height="26" rx="2" fill="#431407"/></svg>`,
      leaf: `<svg viewBox="0 0 64 64" width="56" height="56"><path d="M14 48 C14 22, 34 12, 52 12 C52 32, 42 50, 14 48 Z" fill="#4ADE80" stroke="#15803D" stroke-width="2.6" stroke-linejoin="round"/><path d="M14 48 Q32 32 48 16" fill="none" stroke="#15803D" stroke-width="2.5" stroke-linecap="round"/></svg>`,
      heart: `<svg viewBox="0 0 64 64" width="56" height="56"><path d="M32 54 C14 40, 8 30, 11 20 C14 11, 25 10, 32 19 C39 10, 50 11, 53 20 C56 30, 50 40, 32 54 Z" fill="#F472B6" stroke="#BE185D" stroke-width="2.6" stroke-linejoin="round"/></svg>`,
      moon: `<svg viewBox="0 0 64 64" width="56" height="56"><path d="M40 12 A20 20 0 1 0 52 44 A15 15 0 1 1 40 12 Z" fill="#C084FC" stroke="#7E22CE" stroke-width="2.6" stroke-linejoin="round"/><circle cx="46" cy="20" r="3" fill="#FACC15"/><circle cx="53" cy="29" r="2" fill="#FACC15"/></svg>`,
      cloud: `<svg viewBox="0 0 64 64" width="56" height="56"><path d="M16 44 H48 A11 11 0 0 0 48 22 A15 15 0 0 0 20 24 A10 10 0 0 0 16 44 Z" fill="#CBD5E1" stroke="#475569" stroke-width="2.6" stroke-linejoin="round"/></svg>`
    };
    return icons[iconKey] || icons.sun;
  }

  window.HisIzi.EmotionEngine = {
    PALETTE,
    COLOR_MAP,
    REGION_PHRASES,
    extractDrawingMetrics,
    analyzeMetrics,
    getWeatherBadgeSvg
  };
})();

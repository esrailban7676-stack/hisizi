/**
 * Hisİzi — Etkileşimli Boyama Tuvali ve Uygulama Kontrolcüsü
 */
(function () {
  const { Character, EmotionEngine } = window.HisIzi;
  const JOURNAL_KEY = "hisizi_emotion_journal_v1";
  const MAX_HISTORY = 25;

  // Uygulama Durumu
  const state = {
    selectedColor: EmotionEngine.PALETTE[0],
    brushSize: 26,
    isEraser: false,
    avatarStyle: "bulut",
    characterMood: "neutral",
    showGuides: false,
    isDrawing: false,
    lastPoint: null,
    lastTimestamp: 0,
    strokeSpeeds: [],
    undoStack: [],
    hasPaint: false,
    currentAnalysis: null,
    activityTimerId: null,
    activityRunning: false,
    isSpeaking: false
  };

  // DOM Elemanları
  const dom = {
    baseLayer: document.getElementById("char-base-layer"),
    outlineLayer: document.getElementById("char-outline-layer"),
    canvas: document.getElementById("paint-canvas"),
    colorPalette: document.getElementById("color-palette"),
    selectedColorName: document.getElementById("selected-color-name"),
    statusDot: document.getElementById("status-dot"),
    statusText: document.getElementById("status-text"),
    penBtn: document.getElementById("pen-btn"),
    eraserBtn: document.getElementById("eraser-btn"),
    undoBtn: document.getElementById("undo-btn"),
    clearBtn: document.getElementById("clear-btn"),
    toggleGuidesBtn: document.getElementById("toggle-guides-btn"),
    analyzeBtn: document.getElementById("analyze-btn"),
    analyzeHint: document.getElementById("analyze-hint"),
    welcomeCard: document.getElementById("welcome-card"),
    resultCard: document.getElementById("result-card"),
    resultHero: document.getElementById("result-hero"),
    resultWeather: document.getElementById("result-weather"),
    resultTag: document.getElementById("result-tag"),
    resultTitle: document.getElementById("result-title"),
    resultMetaphor: document.getElementById("result-metaphor"),
    resultQuote: document.getElementById("result-quote"),
    resultMessage: document.getElementById("result-message"),
    resultIntensity: document.getElementById("result-intensity"),
    regionNotesList: document.getElementById("region-notes-list"),
    activityTitle: document.getElementById("activity-title"),
    activitySummary: document.getElementById("activity-summary"),
    activityToggleBtn: document.getElementById("activity-toggle-btn"),
    breathingStage: document.getElementById("breathing-stage"),
    breathingOrb: document.getElementById("breathing-orb"),
    breathingCountdown: document.getElementById("breathing-countdown"),
    breathingCue: document.getElementById("breathing-cue"),
    speakBtn: document.getElementById("speak-btn"),
    saveJournalBtn: document.getElementById("save-journal-btn"),
    newDrawingBtn: document.getElementById("new-drawing-btn"),
    adultTipText: document.getElementById("adult-tip-text"),
    openJournalBtn: document.getElementById("open-journal-btn"),
    closeJournalBtn: document.getElementById("close-journal-btn"),
    journalModal: document.getElementById("journal-modal"),
    journalList: document.getElementById("journal-list"),
    journalCount: document.getElementById("journal-count"),
    clearJournalBtn: document.getElementById("clear-journal-btn"),
    installAppBtn: document.getElementById("install-app-btn"),
    installModal: document.getElementById("install-modal"),
    closeInstallBtn: document.getElementById("close-install-btn")
  };

  let deferredInstallPrompt = null;

  const ctx = dom.canvas.getContext("2d", { willReadFrequently: true });
  let hitMap = null;

  function init() {
    hitMap = Character.createRegionHitMap();
    dom.baseLayer.innerHTML = Character.renderBaseLayerSvg();
    renderOutline();

    // Çizim tuvaline kalıcı karakter silüeti maskesi uygula
    ctx.save();
    Character.applyBodyClipPath(ctx);

    renderPalette();
    bindEvents();
    initPwa();
    updateColorUI();
    updateJournalBadge();

    if (!("speechSynthesis" in window)) {
      dom.speakBtn.hidden = true;
    }
  }

  function renderOutline() {
    dom.outlineLayer.innerHTML = Character.renderOutlineLayerSvg(
      state.avatarStyle,
      state.characterMood,
      state.showGuides
    );
  }

  function renderPalette() {
    dom.colorPalette.innerHTML = "";
    EmotionEngine.PALETTE.forEach((color) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "color-swatch";
      btn.dataset.colorId = color.id;
      btn.setAttribute("role", "radio");
      btn.setAttribute("aria-checked", color.id === state.selectedColor.id ? "true" : "false");
      btn.setAttribute("aria-label", color.name);

      btn.innerHTML = `
        <span class="crayon-circle" style="background:${color.hex};"></span>
        <span class="crayon-label">${color.shortName}</span>
      `;

      btn.addEventListener("click", () => {
        state.selectedColor = color;
        state.isEraser = false;
        updateColorUI();
      });

      dom.colorPalette.appendChild(btn);
    });
  }

  function updateColorUI() {
    const swatches = dom.colorPalette.querySelectorAll(".color-swatch");
    swatches.forEach((sw) => {
      const isSelected = !state.isEraser && sw.dataset.colorId === state.selectedColor.id;
      sw.classList.toggle("active", isSelected);
      sw.setAttribute("aria-checked", isSelected ? "true" : "false");
    });

    dom.penBtn.setAttribute("aria-pressed", !state.isEraser ? "true" : "false");
    dom.eraserBtn.setAttribute("aria-pressed", state.isEraser ? "true" : "false");

    updateCanvasCursor();

    if (state.isEraser) {
      dom.selectedColorName.textContent = "Silgi Aktif";
      dom.statusDot.style.background = "#CBD5E1";
      dom.statusText.textContent = "Silmek istediğin yerin üstünden geç";
    } else {
      dom.selectedColorName.textContent = state.selectedColor.name;
      dom.statusDot.style.background = state.selectedColor.hex;
      dom.statusText.textContent = `${state.selectedColor.shortName} kalem seçili — karakteri karala!`;
    }
  }

  /**
   * Seçili renge göre tuval üzerinde canlı boya kalemi / silgi imleci oluşturur.
   */
  function updateCanvasCursor() {
    if (state.isEraser) {
      const eraserSvg = encodeURIComponent(
        `<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><rect x="4" y="10" width="20" height="14" rx="4" transform="rotate(-25 14 17)" fill="#FDE68A" stroke="#334155" stroke-width="2.2"/><rect x="14" y="10" width="10" height="14" rx="2" transform="rotate(-25 14 17)" fill="#FCA5A5" stroke="#334155" stroke-width="2.2"/></svg>`
      );
      dom.canvas.style.cursor = `url("data:image/svg+xml,${eraserSvg}") 6 24, cell`;
      return;
    }

    const colorHex = state.selectedColor.hex;
    const crayonSvg = encodeURIComponent(
      `<svg xmlns="http://www.w3.org/2000/svg" width="34" height="34" viewBox="0 0 34 34"><path d="M4 30 L7 20 L23 4 L30 11 L14 27 Z" fill="${colorHex}" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"/><path d="M4 30 L7 20 L14 27 Z" fill="#FEF3C7" stroke="#1E293B" stroke-width="1.8" stroke-linejoin="round"/><path d="M4 30 L5.8 24.4 L9.6 28.2 Z" fill="${colorHex}"/><line x1="18" y1="9" x2="25" y2="16" stroke="#FFFFFF" stroke-width="2.4" opacity="0.75"/></svg>`
    );
    dom.canvas.style.cursor = `url("data:image/svg+xml,${crayonSvg}") 4 30, crosshair`;
  }

  function bindEvents() {
    // Karakter saç/bere seçimi
    document.querySelectorAll(".style-chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        state.avatarStyle = chip.dataset.style;
        document.querySelectorAll(".style-chip").forEach((c) =>
          c.classList.toggle("active", c === chip)
        );
        renderOutline();
      });
    });

    // Kalem boyutları
    document.querySelectorAll(".size-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.brushSize = Number(btn.dataset.size);
        document.querySelectorAll(".size-btn").forEach((b) =>
          b.classList.toggle("active", b === btn)
        );
      });
    });

    // Kalem ve Silgi
    dom.penBtn.addEventListener("click", () => {
      state.isEraser = false;
      updateColorUI();
    });

    dom.eraserBtn.addEventListener("click", () => {
      state.isEraser = !state.isEraser;
      updateColorUI();
    });

    // Geri Al
    dom.undoBtn.addEventListener("click", handleUndo);

    // Temizle
    dom.clearBtn.addEventListener("click", clearCanvas);

    // Bölge rehberi göster/gizle
    dom.toggleGuidesBtn.addEventListener("click", () => {
      state.showGuides = !state.showGuides;
      dom.toggleGuidesBtn.setAttribute("aria-pressed", state.showGuides ? "true" : "false");
      renderOutline();
    });

    // Pointer Events ile dokunmatik + fare uyumlu akıcı çizim
    dom.canvas.addEventListener("pointerdown", onPointerDown);
    dom.canvas.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", onPointerUp);
    window.addEventListener("pointercancel", onPointerUp);

    // Duygu Analizi
    dom.analyzeBtn.addEventListener("click", runAnalysis);

    // Sesli Okuma
    dom.speakBtn.addEventListener("click", toggleSpeak);

    // Etkileşimli Rahatlama Oyunu
    dom.activityToggleBtn.addEventListener("click", toggleActivity);

    // Günlüğe Kaydet & Yeni Boyama
    dom.saveJournalBtn.addEventListener("click", saveToJournal);
    dom.newDrawingBtn.addEventListener("click", () => {
      clearCanvas();
      dom.canvas.scrollIntoView({ behavior: "smooth", block: "center" });
    });

    // Günlük Modalı
    dom.openJournalBtn.addEventListener("click", openJournalModal);
    dom.closeJournalBtn.addEventListener("click", closeJournalModal);
    dom.journalModal.addEventListener("click", (e) => {
      if (e.target === dom.journalModal) closeJournalModal();
    });
    dom.clearJournalBtn.addEventListener("click", () => {
      localStorage.removeItem(JOURNAL_KEY);
      renderJournalItems();
      updateJournalBadge();
    });
  }

  // ---------- Çizim Motoru ----------

  function getCanvasCoords(e) {
    const rect = dom.canvas.getBoundingClientRect();
    const scaleX = Character.CANVAS_WIDTH / rect.width;
    const scaleY = Character.CANVAS_HEIGHT / rect.height;
    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY
    };
  }

  function getRegionAtPoint(x, y) {
    const ix = Math.floor(x);
    const iy = Math.floor(y);
    if (ix < 0 || iy < 0 || ix >= Character.CANVAS_WIDTH || iy >= Character.CANVAS_HEIGHT) {
      return null;
    }
    const idx = (iy * Character.CANVAS_WIDTH + ix) * 4;
    const data = hitMap.imageData.data;
    if (data[idx + 3] < 128) return null;
    return Character.matchRegionRgb(data[idx], data[idx + 1], data[idx + 2]);
  }

  function pushUndoSnapshot() {
    const snapshot = ctx.getImageData(0, 0, Character.CANVAS_WIDTH, Character.CANVAS_HEIGHT);
    state.undoStack.push(snapshot);
    if (state.undoStack.length > MAX_HISTORY) {
      state.undoStack.shift();
    }
    dom.undoBtn.disabled = false;
  }

  function onPointerDown(e) {
    e.preventDefault();
    try {
      dom.canvas.setPointerCapture(e.pointerId);
    } catch {
      // Bazı tarayıcılarda sentetik olaylarda capture desteklenmeyebilir
    }
    pushUndoSnapshot();

    const pt = getCanvasCoords(e);
    state.isDrawing = true;
    state.lastPoint = pt;
    state.lastTimestamp = performance.now();

    drawCrayonSegment(pt, pt);
    updateLiveRegionLabel(pt);
    markPainted();
  }

  function onPointerMove(e) {
    const pt = getCanvasCoords(e);
    if (!state.isDrawing) {
      updateLiveRegionLabel(pt);
      return;
    }
    e.preventDefault();

    const now = performance.now();
    const dt = Math.max(1, now - state.lastTimestamp);
    const dx = pt.x - state.lastPoint.x;
    const dy = pt.y - state.lastPoint.y;
    const dist = Math.hypot(dx, dy);
    state.strokeSpeeds.push(dist / dt);
    if (state.strokeSpeeds.length > 180) state.strokeSpeeds.shift();

    drawCrayonSegment(state.lastPoint, pt);
    updateLiveRegionLabel(pt);

    state.lastPoint = pt;
    state.lastTimestamp = now;
  }

  function onPointerUp() {
    if (!state.isDrawing) return;
    state.isDrawing = false;
    state.lastPoint = null;
    refreshHasPaintState();
  }

  /**
   * Pastel boya / mum boya dokusu veren akıcı fırça çizimi
   */
  function drawCrayonSegment(from, to) {
    const radius = state.brushSize / 2;
    const dist = Math.hypot(to.x - from.x, to.y - from.y);
    const step = Math.max(2, radius * 0.28);
    const steps = Math.max(1, Math.ceil(dist / step));

    if (state.isEraser) {
      ctx.save();
      ctx.globalCompositeOperation = "destination-out";
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.lineWidth = state.brushSize * 1.2;
      ctx.beginPath();
      ctx.moveTo(from.x, from.y);
      ctx.lineTo(to.x, to.y);
      ctx.stroke();
      ctx.restore();
      return;
    }

    const [r, g, b] = state.selectedColor.rgb;
    ctx.save();
    ctx.globalCompositeOperation = "source-over";

    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const x = from.x + (to.x - from.x) * t;
      const y = from.y + (to.y - from.y) * t;

      // Yumuşak ana pastel katmanı
      ctx.fillStyle = `rgba(${r}, ${g}, ${b}, 0.48)`;
      ctx.beginPath();
      ctx.arc(x, y, radius, 0, Math.PI * 2);
      ctx.fill();

      // Organik pastel boya tanecikleri
      const grainCount = 6;
      ctx.fillStyle = `rgba(${r}, ${g}, ${b}, 0.68)`;
      for (let gIdx = 0; gIdx < grainCount; gIdx++) {
        const angle = Math.random() * Math.PI * 2;
        const spread = Math.random() * radius * 0.88;
        const gx = x + Math.cos(angle) * spread;
        const gy = y + Math.sin(angle) * spread;
        const dotR = Math.max(1.6, radius * (0.14 + Math.random() * 0.16));
        ctx.beginPath();
        ctx.arc(gx, gy, dotR, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.restore();
  }

  function updateLiveRegionLabel(pt) {
    const regionId = getRegionAtPoint(pt.x, pt.y);
    if (!regionId) return;
    const region = Character.REGIONS[regionId];
    if (state.isEraser) {
      dom.statusText.textContent = `Silgi • ${region.label}`;
    } else if (state.isDrawing) {
      dom.statusText.textContent = `${region.label} boyanıyor • ${state.selectedColor.shortName}`;
    } else {
      dom.statusText.textContent = `Bölge: ${region.label}`;
    }
  }

  function markPainted() {
    if (!state.isEraser) {
      state.hasPaint = true;
      dom.analyzeBtn.disabled = false;
      dom.analyzeHint.textContent = "Hazır olduğunda 'Duygumu Keşfet' butonuna bas!";
    }
  }

  function refreshHasPaintState() {
    const img = ctx.getImageData(0, 0, Character.CANVAS_WIDTH, Character.CANVAS_HEIGHT).data;
    let paintedPixels = 0;
    for (let i = 3; i < img.length; i += 16) {
      if (img[i] > 45) {
        paintedPixels++;
        if (paintedPixels >= 12) break;
      }
    }
    state.hasPaint = paintedPixels >= 12;
    dom.analyzeBtn.disabled = !state.hasPaint;
    if (!state.hasPaint) {
      dom.analyzeHint.textContent = "Karakterin üzerinde istediğin bölgeyi istediğin renkle karala.";
    }
  }

  function handleUndo() {
    if (state.undoStack.length === 0) return;
    const previous = state.undoStack.pop();
    ctx.putImageData(previous, 0, 0);
    dom.undoBtn.disabled = state.undoStack.length === 0;
    refreshHasPaintState();
  }

  function clearCanvas() {
    stopSpeaking();
    stopActivity();
    if (state.hasPaint) {
      pushUndoSnapshot();
    }
    ctx.clearRect(0, 0, Character.CANVAS_WIDTH, Character.CANVAS_HEIGHT);
    state.strokeSpeeds = [];
    state.hasPaint = false;
    state.currentAnalysis = null;
    state.characterMood = "neutral";
    renderOutline();

    dom.analyzeBtn.disabled = true;
    dom.analyzeHint.textContent = "Karakterin üzerinde istediğin bölgeyi istediğin renkle karala.";
    dom.resultCard.hidden = true;
    dom.welcomeCard.hidden = false;
    updateColorUI();
  }

  // ---------- Duygu Analizi & Sonuç Gösterimi ----------

  function runAnalysis() {
    stopSpeaking();
    stopActivity();

    const paintImageData = ctx.getImageData(0, 0, Character.CANVAS_WIDTH, Character.CANVAS_HEIGHT);
    const avgSpeed =
      state.strokeSpeeds.length > 0
        ? state.strokeSpeeds.reduce((a, b) => a + b, 0) / state.strokeSpeeds.length
        : 0.4;

    const metrics = EmotionEngine.extractDrawingMetrics(paintImageData, hitMap, { avgSpeed });
    const result = EmotionEngine.analyzeMetrics(metrics);

    if (!result) {
      dom.analyzeHint.textContent = "Karakterin üstünü biraz daha boyayıp tekrar dene!";
      return;
    }

    state.currentAnalysis = result;
    state.characterMood = result.characterMood || "neutral";
    renderOutline();

    // Sonuç kartını doldur
    dom.resultHero.style.background = result.softBg;
    dom.resultWeather.innerHTML = EmotionEngine.getWeatherBadgeSvg(result.weatherIcon);
    dom.resultTag.textContent = result.emotionTag;
    dom.resultTag.style.color = result.accentColor;
    dom.resultTitle.textContent = result.emotionTitle;
    dom.resultMetaphor.textContent = result.metaphor;

    dom.resultQuote.textContent = result.beautifulQuote;
    dom.resultMessage.textContent = result.empathyMessage;
    dom.resultIntensity.textContent = result.intensityBadge;

    // Bölge-Renk fısıltıları (XSS korumalı güvenli DOM üretimi)
    dom.regionNotesList.innerHTML = "";
    result.regionNotes.forEach((item) => {
      const li = document.createElement("li");
      li.className = "region-note-item";

      const dot = document.createElement("span");
      dot.className = "region-color-dot";
      dot.style.background = item.colorHex;

      const content = document.createElement("div");
      content.className = "region-note-content";

      const head = document.createElement("div");
      head.className = "region-note-head";
      head.textContent = `${item.regionLabel} • ${item.colorName}`;

      const noteDiv = document.createElement("div");
      noteDiv.textContent = item.note;

      content.appendChild(head);
      content.appendChild(noteDiv);
      li.appendChild(dot);
      li.appendChild(content);
      dom.regionNotesList.appendChild(li);
    });

    // Mini Rahatlama / Farkındalık Oyunu
    dom.activityTitle.textContent = result.microActivity.title;
    dom.activitySummary.textContent = result.microActivity.summary;
    dom.activityToggleBtn.textContent = "Başla ▶";
    dom.breathingStage.hidden = true;

    // Veli / Öğretmen ipucu
    dom.adultTipText.textContent = result.adultTip;

    // Kaydet butonunu sıfırla
    dom.saveJournalBtn.disabled = false;
    dom.saveJournalBtn.textContent = "💾 Günlüğüme Kaydet";

    // Kartları geçişli göster
    dom.welcomeCard.hidden = true;
    dom.resultCard.hidden = false;

    if (window.innerWidth < 860) {
      dom.resultCard.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  // ---------- Sesli Okuma (Web Speech API - tr-TR) ----------

  function toggleSpeak() {
    if (!("speechSynthesis" in window) || !state.currentAnalysis) return;

    if (state.isSpeaking) {
      stopSpeaking();
      return;
    }

    const r = state.currentAnalysis;
    const textToRead = `${r.emotionTitle}. ${r.beautifulQuote}. ${r.empathyMessage}`;
    const utterance = new SpeechSynthesisUtterance(textToRead);
    utterance.lang = "tr-TR";
    utterance.rate = 0.94;
    utterance.pitch = 1.08;

    utterance.onend = () => {
      state.isSpeaking = false;
      dom.speakBtn.textContent = "🔊 Dinle";
    };
    utterance.onerror = () => {
      state.isSpeaking = false;
      dom.speakBtn.textContent = "🔊 Dinle";
    };

    window.speechSynthesis.cancel();
    state.isSpeaking = true;
    dom.speakBtn.textContent = "⏹ Durdur";
    window.speechSynthesis.speak(utterance);
  }

  function stopSpeaking() {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    state.isSpeaking = false;
    dom.speakBtn.textContent = "🔊 Dinle";
  }

  // ---------- Etkileşimli Nefes / Rahatlama Zamanlayıcısı ----------

  function toggleActivity() {
    if (state.activityRunning) {
      stopActivity();
      return;
    }
    if (!state.currentAnalysis) return;

    const activity = state.currentAnalysis.microActivity;
    const phases = activity.phases;
    let totalRemaining = activity.durationSeconds;
    let phaseIndex = 0;
    let phaseRemaining = phases[0].seconds;

    state.activityRunning = true;
    dom.activityToggleBtn.textContent = "Durdur ⏹";
    dom.breathingStage.hidden = false;

    const renderTick = () => {
      const currentPhase = phases[phaseIndex];
      dom.breathingCountdown.textContent = phaseRemaining;
      dom.breathingCue.textContent = currentPhase.label;
      dom.breathingOrb.style.transform = `scale(${currentPhase.scale})`;
    };

    renderTick();

    state.activityTimerId = window.setInterval(() => {
      totalRemaining--;
      phaseRemaining--;

      if (totalRemaining <= 0) {
        stopActivity(true);
        return;
      }

      if (phaseRemaining <= 0) {
        phaseIndex = (phaseIndex + 1) % phases.length;
        phaseRemaining = phases[phaseIndex].seconds;
      }

      renderTick();
    }, 1000);
  }

  function stopActivity(completed = false) {
    if (state.activityTimerId) {
      clearInterval(state.activityTimerId);
      state.activityTimerId = null;
    }
    state.activityRunning = false;
    dom.activityToggleBtn.textContent = completed ? "Tekrar Oyna ↻" : "Başla ▶";
    dom.breathingOrb.style.transform = "scale(1)";

    if (completed) {
      dom.breathingCountdown.textContent = "🌟";
      dom.breathingCue.textContent = "Harikasın! Bedenine ve kalbine çok güzel zaman ayırdın.";
    } else {
      dom.breathingStage.hidden = true;
    }
  }

  // ---------- Yerel His Günlüğü (KVKK Uyumlu — Kişisel Veri Yok) ----------

  function createThumbnailDataUrl() {
    const thumb = document.createElement("canvas");
    thumb.width = 120;
    thumb.height = 166;
    const tCtx = thumb.getContext("2d");

    tCtx.fillStyle = "#FFFFFF";
    tCtx.fillRect(0, 0, thumb.width, thumb.height);

    tCtx.save();
    tCtx.scale(thumb.width / Character.CANVAS_WIDTH, thumb.height / Character.CANVAS_HEIGHT);
    tCtx.drawImage(dom.canvas, 0, 0);
    Character.drawSimpleOutline(tCtx);
    tCtx.restore();

    return thumb.toDataURL("image/png");
  }

  function loadJournal() {
    try {
      const raw = localStorage.getItem(JOURNAL_KEY);
      return raw ? JSON.parse(raw) : [];
    } catch {
      return [];
    }
  }

  function saveToJournal() {
    if (!state.currentAnalysis) return;
    const r = state.currentAnalysis;
    const entries = loadJournal();

    const now = new Date();
    const dateLabel = now.toLocaleString("tr-TR", {
      day: "numeric",
      month: "long",
      hour: "2-digit",
      minute: "2-digit"
    });

    entries.unshift({
      id: Date.now(),
      dateLabel,
      emotionTitle: r.emotionTitle,
      emotionTag: r.emotionTag,
      quote: r.beautifulQuote,
      dominantColorHex: r.dominantColor.hex,
      regions: r.activeRegions.slice(0, 3).map((x) => x.info.short).join(", "),
      thumb: createThumbnailDataUrl()
    });

    // En fazla 24 yerel kayıt tut
    localStorage.setItem(JOURNAL_KEY, JSON.stringify(entries.slice(0, 24)));
    dom.saveJournalBtn.disabled = true;
    dom.saveJournalBtn.textContent = "✅ Günlüğe Kaydedildi!";
    updateJournalBadge();
  }

  function updateJournalBadge() {
    const count = loadJournal().length;
    dom.journalCount.textContent = count;
    dom.journalCount.hidden = count === 0;
  }

  function renderJournalItems() {
    const entries = loadJournal();
    dom.clearJournalBtn.hidden = entries.length === 0;

    if (entries.length === 0) {
      dom.journalList.innerHTML = `
        <div class="journal-empty">
          Henüz kaydedilmiş bir duygu boyaman yok.<br/>
          Karakterini boyayıp keşfettikten sonra buraya kaydedebilirsin! 🎨
        </div>
      `;
      return;
    }

    dom.journalList.innerHTML = "";
    entries.forEach((entry) => {
      const card = document.createElement("div");
      card.className = "journal-item";

      const img = document.createElement("img");
      img.className = "journal-thumb";
      img.src = entry.thumb;
      img.alt = "Kaydedilen duygu boyaması";

      const info = document.createElement("div");
      info.className = "journal-info";

      const h4 = document.createElement("h4");
      h4.textContent = entry.emotionTitle;

      const q = document.createElement("p");
      q.className = "journal-quote";
      q.textContent = entry.quote;

      const meta = document.createElement("div");
      meta.className = "journal-meta";

      const dot = document.createElement("span");
      dot.style.color = entry.dominantColorHex;
      dot.textContent = "● ";

      const metaText = document.createTextNode(
        `${entry.emotionTag} • ${entry.regions} • ${entry.dateLabel}`
      );

      meta.appendChild(dot);
      meta.appendChild(metaText);
      info.appendChild(h4);
      info.appendChild(q);
      info.appendChild(meta);
      card.appendChild(img);
      card.appendChild(info);
      dom.journalList.appendChild(card);
    });
  }

  function openJournalModal() {
    renderJournalItems();
    dom.journalModal.hidden = false;
  }

  function closeJournalModal() {
    dom.journalModal.hidden = true;
  }

  // ---------- Mobil Uygulama (PWA) Kurulum & Service Worker ----------

  function initPwa() {
    // Zaten telefona kurulmuş (tam ekran) moddaysa İndir butonunu gizle
    const isStandalone =
      window.matchMedia("(display-mode: standalone)").matches ||
      window.navigator.standalone === true;
    if (isStandalone && dom.installAppBtn) {
      dom.installAppBtn.hidden = true;
    }

    // HTTPS veya localhost üzerinde Service Worker kaydet (çevrimdışı çalışma için)
    if (
      "serviceWorker" in navigator &&
      (window.location.protocol === "https:" ||
        window.location.hostname === "localhost" ||
        window.location.hostname === "127.0.0.1")
    ) {
      navigator.serviceWorker.register("./sw.js").catch(() => {
        // Yerel dosya (file://) açılışında sessizce atla
      });
    }

    // Android Chrome / Edge yerel kurulum penceresini yakala
    window.addEventListener("beforeinstallprompt", (e) => {
      e.preventDefault();
      deferredInstallPrompt = e;
      if (dom.installAppBtn) {
        dom.installAppBtn.hidden = false;
      }
    });

    window.addEventListener("appinstalled", () => {
      deferredInstallPrompt = null;
      if (dom.installAppBtn) {
        dom.installAppBtn.hidden = true;
      }
      if (dom.installModal) {
        dom.installModal.hidden = true;
      }
    });

    if (dom.installAppBtn) {
      dom.installAppBtn.addEventListener("click", async () => {
        if (deferredInstallPrompt) {
          deferredInstallPrompt.prompt();
          await deferredInstallPrompt.userChoice;
          deferredInstallPrompt = null;
          return;
        }
        if (dom.installModal) {
          dom.installModal.hidden = false;
        }
      });
    }

    if (dom.closeInstallBtn && dom.installModal) {
      dom.closeInstallBtn.addEventListener("click", () => {
        dom.installModal.hidden = true;
      });
      dom.installModal.addEventListener("click", (e) => {
        if (e.target === dom.installModal) {
          dom.installModal.hidden = true;
        }
      });
    }
  }

  // Başlat
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();

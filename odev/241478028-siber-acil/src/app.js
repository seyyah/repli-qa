(function () {
  'use strict';

  const STORAGE_KEYS = {
    apiKey: 'siber_acil_openrouter_key',
    model: 'siber_acil_openrouter_model',
    timeout: 'siber_acil_timeout_ms',
    preferLlm: 'siber_acil_prefer_llm',
  };

  const LAYER_LABELS = {
    deterministic_guard: { text: 'Katman 1 · Güvenlik Ön-Filtresi', cls: 'badge-danger' },
    deterministic_rule: { text: 'Katman 1 · Deterministik Kural', cls: 'badge-ok' },
    llm_router: { text: 'Katman 2 · OpenRouter LLM', cls: 'badge' },
    timeout_fallback: { text: 'Katman 2/3 · Timeout Fallback', cls: 'badge-warn' },
    error_fallback: { text: 'Katman 2/3 · Ağ Hata Fallback', cls: 'badge-warn' },
    schema_fallback: { text: 'Katman 3 · Şema/Halüsinasyon Koruması', cls: 'badge-danger' },
    manual_select: { text: 'Katalogdan Manuel Seçim', cls: 'badge' },
    wait_loop: { text: 'Bekleme Döngüsü Aktif', cls: 'badge-ok' },
  };

  const catalog = JSON.parse(document.getElementById('catalog-data').textContent);
  const categoriesById = new Map(catalog.categories.map(c => [c.id, c]));
  const clipsById = new Map(catalog.clips.map(c => [c.clip_id, c]));
  const waitClip = clipsById.get(catalog.waitClipId);
  const router = new window.SiberAcilRouter(catalog);

  const el = id => document.getElementById(id);
  const els = {
    modePill: el('mode-pill'),
    playWaitBtn: el('play-wait-btn'),
    settingsToggle: el('settings-toggle'),
    settingsDrawer: el('settings-drawer'),
    apiKeyInput: el('api-key-input'),
    modelInput: el('model-input'),
    timeoutInput: el('timeout-input'),
    preferLlmCheck: el('prefer-llm-check'),
    saveSettingsBtn: el('save-settings-btn'),
    clearSettingsBtn: el('clear-settings-btn'),
    settingsStatus: el('settings-status'),
    askForm: el('ask-form'),
    askInput: el('ask-input'),
    askBtn: el('ask-btn'),
    quickChips: el('quick-chips'),
    categoryList: el('category-list'),
    canvas: el('clip-canvas'),
    canvasFrame: el('canvas-frame'),
    playOverlay: el('play-overlay'),
    playPauseBtn: el('play-pause-btn'),
    restartBtn: el('restart-btn'),
    loopBtn: el('loop-btn'),
    soundBtn: el('sound-btn'),
    ttsBtn: el('tts-btn'),
    timeReadout: el('time-readout'),
    detailCategory: el('detail-category'),
    detailLayer: el('detail-layer'),
    detailTitle: el('detail-title'),
    metricConfidence: el('metric-confidence'),
    confFill: el('conf-fill'),
    metricLatency: el('metric-latency'),
    reasonText: el('reason-text'),
    transcriptBox: el('transcript-box'),
    jsonOutput: el('json-output'),
    catalogTitle: el('catalog-title'),
    resultCount: el('result-count'),
    catalogSearch: el('catalog-search'),
    cardsGrid: el('cards-grid'),
    emptyState: el('empty-state'),
  };

  let activeCategory = 'all';
  let selectedClipId = null;
  let routeToken = 0;

  // Arama anahtarı ön-hesaplama
  for (const clip of catalog.clips) {
    const catName = categoriesById.get(clip.category)?.name || clip.category;
    clip._searchKey = window.SiberAcilNormalize(
      [clip.clip_id, clip.title, catName, clip.summary, clip.transcript, ...(clip.commands || [])].join(' ')
    );
    clip._poster = window.SiberAcilCreatePoster(clip, catName);
  }

  // Oynatıcı kurulumu
  const player = new window.SiberAcilPlayer(els.canvas, {
    onStateChange: ({ playing, loop }) => {
      els.playOverlay.hidden = playing;
      els.playPauseBtn.textContent = playing ? '⏸ Duraklat' : '▶ Oynat';
      els.loopBtn.setAttribute('aria-pressed', String(loop));
    },
    onTimeUpdate: (cur, dur) => {
      els.timeReadout.textContent =
        window.SiberAcilFormatClock(cur) + ' / ' + window.SiberAcilFormatClock(dur);
    },
  });

  // Ayarlar (yalnızca tarayıcı localStorage)
  function getSettings() {
    return {
      apiKey: localStorage.getItem(STORAGE_KEYS.apiKey) || '',
      model: localStorage.getItem(STORAGE_KEYS.model) || 'qwen/qwen-2.5-7b-instruct',
      timeoutMs: Number(localStorage.getItem(STORAGE_KEYS.timeout)) || 2500,
      preferLlm: localStorage.getItem(STORAGE_KEYS.preferLlm) === 'true',
    };
  }

  function refreshModePill() {
    const cfg = getSettings();
    const hasKey = Boolean(cfg.apiKey.trim());
    els.modePill.textContent = hasKey
      ? `Hibrit Mod · ${cfg.model}`
      : 'Offline Deterministik Mod (API Key Yok)';
    els.modePill.classList.toggle('is-hybrid', hasKey);
  }

  function loadSettingsToForm() {
    const cfg = getSettings();
    els.apiKeyInput.value = cfg.apiKey;
    els.modelInput.value = cfg.model;
    els.timeoutInput.value = String(cfg.timeoutMs);
    els.preferLlmCheck.checked = cfg.preferLlm;
    refreshModePill();
  }

  function updateLayerBadge(routeSource) {
    const info = LAYER_LABELS[routeSource] || { text: routeSource || 'Bilinmiyor', cls: 'badge' };
    els.detailLayer.className = 'badge ' + info.cls;
    els.detailLayer.textContent = info.text;
  }

  function renderTelemetry(decision) {
    const pct = Math.round((decision.confidence || 0) * 100);
    els.metricConfidence.textContent = `%${pct} (${Number(decision.confidence || 0).toFixed(2)})`;
    els.confFill.style.width = `${pct}%`;
    els.metricLatency.textContent = `${Number(decision.latency_ms || 0).toFixed(2)} ms`;
    els.reasonText.textContent = decision.reason || '—';
    updateLayerBadge(decision.route_source);
    els.jsonOutput.textContent = JSON.stringify(decision, null, 2);
  }

  function openClip(clip, { autoplay = false, loop = null, decision = null } = {}) {
    selectedClipId = clip.clip_id;
    const cat = categoriesById.get(clip.category);
    const catName = cat ? cat.name : clip.category;

    els.detailCategory.textContent = `${clip.clip_id} · ${catName}`;
    els.detailTitle.textContent = clip.title;
    els.transcriptBox.textContent = clip.transcript;

    if (decision) {
      renderTelemetry(decision);
    } else if (clip.clip_id === catalog.waitClipId) {
      renderTelemetry({
        clip_id: 'WAIT_LOOP',
        category: 'loop',
        confidence: 1.0,
        reason: 'Soru analiz edilirken veya bekleme modunda oynayan kesintisiz SOC döngüsü.',
        fallback: false,
        latency_ms: 0,
        route_source: 'wait_loop',
      });
    } else {
      renderTelemetry({
        clip_id: clip.clip_id,
        category: clip.category,
        confidence: 1.0,
        reason: 'Katalog kartından doğrudan seçilerek oynatıldı.',
        fallback: clip.clip_id === catalog.fallbackClipId,
        latency_ms: 0,
        route_source: 'manual_select',
      });
    }

    for (const card of els.cardsGrid.children) {
      card.setAttribute('aria-pressed', String(card.dataset.clipId === clip.clip_id));
    }

    player.loadClip(clip, catName, { autoplay, loop });
  }

  async function handleQuestion(queryText) {
    const myToken = ++routeToken;
    els.askBtn.disabled = true;

    // 1. Kesintisiz bekleme döngüsünü ANINDA başlat
    openClip(waitClip, { autoplay: true, loop: true });
    els.reasonText.textContent = 'Soru Katman 1 güvenlik ön-filtresinden ve yönlendiriciden geçiriliyor...';

    const cfg = getSettings();
    const waitStartedAt = performance.now();

    // 2. Hibrit yönlendiriciyi çalıştır
    const decision = await router.route(queryText, cfg);
    if (myToken !== routeToken) return;

    // Hızlı (<300ms) deterministik yanıtlarda kullanıcının bekleme döngüsü geçişini fark edebilmesi için
    // kısa görsel geçiş (gerçek router latency_ms değeri ASLA değiştirilmez, şeffaf raporlanır)
    const elapsedVisual = performance.now() - waitStartedAt;
    const minVisualMs = 450;
    if (elapsedVisual < minVisualMs) {
      await new Promise(resolve => setTimeout(resolve, minVisualMs - elapsedVisual));
    }
    if (myToken !== routeToken) return;

    // 3. Seçilen klibe kesintisiz geç
    const targetClip = clipsById.get(decision.clip_id) || clipsById.get(catalog.fallbackClipId);
    openClip(targetClip, { autoplay: true, loop: false, decision });
    els.askBtn.disabled = false;
  }

  // Kategori listesini oluştur
  function buildCategories() {
    const counts = new Map();
    for (const clip of catalog.clips) {
      counts.set(clip.category, (counts.get(clip.category) || 0) + 1);
    }
    const items = [
      { id: 'all', name: 'Tüm Klipler', count: catalog.clips.length },
      ...catalog.categories.map(c => ({ id: c.id, name: c.name, count: counts.get(c.id) || 0 })),
    ];

    els.categoryList.replaceChildren();
    for (const item of items) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'category-button';
      btn.dataset.category = item.id;
      btn.setAttribute('aria-pressed', String(item.id === activeCategory));
      btn.innerHTML = `<span>${item.name}</span><span class="category-count">${item.count}</span>`;
      btn.addEventListener('click', () => {
        activeCategory = item.id;
        for (const child of els.categoryList.children) {
          child.setAttribute('aria-pressed', String(child.dataset.category === activeCategory));
        }
        renderCards();
      });
      els.categoryList.append(btn);
    }
  }

  function renderCards() {
    const q = window.SiberAcilNormalize(els.catalogSearch.value.trim());
    const list = catalog.clips.filter(
      clip =>
        (activeCategory === 'all' || clip.category === activeCategory) &&
        (!q || clip._searchKey.includes(q))
    );

    const cat = categoriesById.get(activeCategory);
    els.catalogTitle.textContent = cat ? cat.name : 'Tüm Klipler (12 Senaryo + 1 Loop + 1 Fallback)';
    els.resultCount.textContent = `${list.length} klip gösteriliyor`;
    els.emptyState.hidden = list.length > 0;

    const fragment = document.createDocumentFragment();
    for (const clip of list) {
      const catName = categoriesById.get(clip.category)?.name || clip.category;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'clip-card';
      btn.dataset.clipId = clip.clip_id;
      btn.setAttribute('aria-pressed', String(clip.clip_id === selectedClipId));

      btn.innerHTML = `
        <span class="card-thumb">
          <img src="${clip._poster}" alt="" loading="lazy">
          <span class="card-duration">${window.SiberAcilFormatClock(clip.duration_sec)}</span>
        </span>
        <span class="card-body">
          <span class="card-title">${clip.title}</span>
          <span class="card-meta">${clip.clip_id} · ${catName}</span>
        </span>
      `;
      btn.addEventListener('click', () => {
        openClip(clip, { autoplay: true, loop: Boolean(clip.repeat) });
        document.getElementById('stage').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      });
      fragment.append(btn);
    }
    els.cardsGrid.replaceChildren(fragment);
  }

  // Olay dinleyicileri
  els.askForm.addEventListener('submit', e => {
    e.preventDefault();
    handleQuestion(els.askInput.value);
  });

  els.quickChips.addEventListener('click', e => {
    const chip = e.target.closest('button[data-prompt]');
    if (!chip) return;
    els.askInput.value = chip.dataset.prompt;
    handleQuestion(chip.dataset.prompt);
  });

  els.playWaitBtn.addEventListener('click', () => {
    openClip(waitClip, { autoplay: true, loop: true });
  });

  els.canvasFrame.addEventListener('click', e => {
    const rect = els.canvas.getBoundingClientRect();
    const clickY = (e.clientY - rect.top) / rect.height;
    // Alt ilerleme çubuğuna tıklandıysa sar, aksi halde oynat/duraklat
    if (clickY >= 0.91 && player.clip) {
      const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
      player.seek(ratio * player.clip.duration_sec);
    } else {
      player.togglePlay();
    }
  });

  els.playPauseBtn.addEventListener('click', () => player.togglePlay());
  els.restartBtn.addEventListener('click', () => player.restart());
  els.loopBtn.addEventListener('click', () => player.setLoop(!player.loop));

  els.soundBtn.addEventListener('click', () => {
    const next = !player.soundEnabled;
    player.setSoundEnabled(next);
    els.soundBtn.setAttribute('aria-pressed', String(next));
    els.soundBtn.textContent = next ? '🔊 Ses FX: Açık' : '🔇 Ses FX: Kapalı';
  });

  els.ttsBtn.addEventListener('click', () => {
    const next = !player.ttsEnabled;
    player.setTtsEnabled(next);
    els.ttsBtn.setAttribute('aria-pressed', String(next));
    els.ttsBtn.textContent = next ? '🗣️ Sesli Anlatım: Açık' : '🗣️ Sesli Anlatım: Kapalı';
  });

  els.settingsToggle.addEventListener('click', () => {
    const isHidden = els.settingsDrawer.hidden;
    els.settingsDrawer.hidden = !isHidden;
    els.settingsToggle.setAttribute('aria-expanded', String(isHidden));
  });

  els.saveSettingsBtn.addEventListener('click', () => {
    localStorage.setItem(STORAGE_KEYS.apiKey, els.apiKeyInput.value.trim());
    localStorage.setItem(STORAGE_KEYS.model, els.modelInput.value.trim() || 'qwen/qwen-2.5-7b-instruct');
    localStorage.setItem(STORAGE_KEYS.timeout, String(Math.max(500, Number(els.timeoutInput.value) || 2500)));
    localStorage.setItem(STORAGE_KEYS.preferLlm, String(els.preferLlmCheck.checked));
    refreshModePill();
    els.settingsStatus.textContent = 'Ayarlar yalnızca bu tarayıcının localStorage alanına kaydedildi.';
  });

  els.clearSettingsBtn.addEventListener('click', () => {
    Object.values(STORAGE_KEYS).forEach(k => localStorage.removeItem(k));
    loadSettingsToForm();
    els.settingsStatus.textContent = 'API anahtarı temizlendi; offline deterministik moda geçildi.';
  });

  els.catalogSearch.addEventListener('input', renderCards);

  // İlk açılış
  loadSettingsToForm();
  buildCategories();
  renderCards();
  openClip(waitClip, { autoplay: false, loop: true });
})();

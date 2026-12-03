(function (global) {
  'use strict';

  function formatClock(sec) {
    const total = Math.max(0, Math.floor(sec));
    return String(Math.floor(total / 60)).padStart(2, '0') + ':' + String(total % 60).padStart(2, '0');
  }

  function escapeXml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function createPosterDataUrl(clip, categoryName) {
    const accent = clip.accent || '#38bdf8';
    const cmd = (clip.commands && clip.commands[0]) ? clip.commands[0].slice(0, 42) : '$ siber-acil --ready';
    const title = clip.title.length > 34 ? clip.title.slice(0, 33) + '…' : clip.title;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 384 216">
      <defs>
        <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#0b111c"/>
          <stop offset="100%" stop-color="#131c2e"/>
        </linearGradient>
      </defs>
      <rect width="384" height="216" fill="url(#bg)"/>
      <rect x="14" y="14" width="356" height="188" rx="10" fill="#090e17" stroke="${accent}" stroke-opacity="0.45"/>
      <circle cx="32" cy="32" r="4.5" fill="#ef4444"/>
      <circle cx="47" cy="32" r="4.5" fill="#f59e0b"/>
      <circle cx="62" cy="32" r="4.5" fill="#22c55e"/>
      <text x="354" y="36" text-anchor="end" font-family="monospace" font-size="11" fill="${accent}">${escapeXml(clip.clip_id)}</text>
      <text x="28" y="72" font-family="monospace" font-size="11" fill="#94a3b8">${escapeXml(categoryName.toUpperCase())}</text>
      <text x="28" y="102" font-family="sans-serif" font-weight="700" font-size="16" fill="#f8fafc">${escapeXml(title)}</text>
      <rect x="28" y="122" width="328" height="36" rx="6" fill="#0f172a" stroke="#1e293b"/>
      <text x="38" y="144" font-family="monospace" font-size="11" fill="${accent}">$ ${escapeXml(cmd)}</text>
      <rect x="28" y="176" width="90" height="4" rx="2" fill="${accent}"/>
      <rect x="124" y="176" width="232" height="4" rx="2" fill="#1e293b"/>
    </svg>`;
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  }

  class SiberAcilPlayer {
    constructor(canvas, options = {}) {
      this.canvas = canvas;
      this.ctx = canvas.getContext('2d');
      this.onStateChange = options.onStateChange || function () {};
      this.onTimeUpdate = options.onTimeUpdate || function () {};
      this.clip = null;
      this.categoryName = '';
      this.playing = false;
      this.loop = false;
      this.soundEnabled = true;
      this.ttsEnabled = false;
      this.currentTime = 0;
      this.lastFrameTs = 0;
      this.rafId = null;
      this.audioCtx = null;
      this.pingTimer = null;
      this.pingStep = 0;
    }

    ensureAudioContext() {
      if (!this.soundEnabled) return null;
      const AudioCtx = global.AudioContext || global.webkitAudioContext;
      if (!AudioCtx) return null;
      if (!this.audioCtx) {
        this.audioCtx = new AudioCtx();
      }
      if (this.audioCtx.state === 'suspended') {
        this.audioCtx.resume().catch(() => {});
      }
      return this.audioCtx;
    }

    playTone(freq, duration = 0.09, type = 'sine', gainPeak = 0.045) {
      const ctx = this.ensureAudioContext();
      if (!ctx) return;
      try {
        const now = ctx.currentTime;
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = type;
        osc.frequency.setValueAtTime(freq, now);
        gain.gain.setValueAtTime(0.0001, now);
        gain.gain.exponentialRampToValueAtTime(gainPeak, now + 0.015);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now);
        osc.stop(now + duration + 0.02);
      } catch (_) {
        // Tarayıcı ses politikası engellerse sessizce devam et
      }
    }

    playClipIntroChime(clip) {
      if (!this.soundEnabled || !clip) return;
      const pattern = clip.audio_profile?.pattern || [480, 640];
      const wave = clip.clip_id === 'FALLBACK_01' ? 'triangle' : 'sine';
      pattern.forEach((hz, idx) => {
        setTimeout(() => {
          if (this.playing && this.clip && this.clip.clip_id === clip.clip_id) {
            this.playTone(hz, 0.11, wave, 0.04);
          }
        }, idx * 95);
      });
    }

    startWaitAudioLoop() {
      this.stopWaitAudioLoop();
      if (!this.soundEnabled) return;
      const notes = [330, 440, 392, 523];
      const tick = () => {
        if (!this.playing || !this.clip || this.clip.clip_id !== 'WAIT_LOOP' || !this.soundEnabled) {
          this.stopWaitAudioLoop();
          return;
        }
        const hz = notes[this.pingStep % notes.length];
        this.pingStep += 1;
        this.playTone(hz, 0.08, 'sine', 0.032);
      };
      tick();
      this.pingTimer = setInterval(tick, 520);
    }

    stopWaitAudioLoop() {
      if (this.pingTimer) {
        clearInterval(this.pingTimer);
        this.pingTimer = null;
      }
    }

    stopSpeech() {
      if (global.speechSynthesis) {
        try {
          global.speechSynthesis.cancel();
        } catch (_) {}
      }
    }

    speakClip(clip) {
      this.stopSpeech();
      if (!this.ttsEnabled || !this.soundEnabled || !global.speechSynthesis || !clip) return;
      if (clip.clip_id === 'WAIT_LOOP') return;
      try {
        const utter = new SpeechSynthesisUtterance(clip.transcript);
        utter.lang = 'tr-TR';
        utter.rate = 1.04;
        const voices = global.speechSynthesis.getVoices();
        const trVoice = voices.find(v => (v.lang || '').toLowerCase().startsWith('tr'));
        if (trVoice) utter.voice = trVoice;
        global.speechSynthesis.speak(utter);
      } catch (_) {}
    }

    loadClip(clip, categoryName, { autoplay = false, loop = null } = {}) {
      this.stopWaitAudioLoop();
      this.stopSpeech();
      this.clip = clip;
      this.categoryName = categoryName || clip.category;
      this.currentTime = 0;
      this.loop = loop !== null ? Boolean(loop) : Boolean(clip.repeat);
      this.playing = false;
      this.render();
      this.onTimeUpdate(this.currentTime, clip.duration_sec);
      this.onStateChange({ playing: false, loop: this.loop, clip });

      if (autoplay) {
        this.play();
      }
    }

    play() {
      if (!this.clip) return;
      if (this.currentTime >= this.clip.duration_sec) {
        this.currentTime = 0;
      }
      this.playing = true;
      this.lastFrameTs = performance.now();
      this.ensureAudioContext();

      if (this.clip.clip_id === 'WAIT_LOOP') {
        this.startWaitAudioLoop();
      } else {
        this.playClipIntroChime(this.clip);
        this.speakClip(this.clip);
      }

      this.onStateChange({ playing: true, loop: this.loop, clip: this.clip });
      this.tick();
    }

    pause() {
      this.playing = false;
      this.stopWaitAudioLoop();
      this.stopSpeech();
      if (this.rafId) {
        cancelAnimationFrame(this.rafId);
        this.rafId = null;
      }
      this.render();
      this.onStateChange({ playing: false, loop: this.loop, clip: this.clip });
    }

    togglePlay() {
      if (this.playing) this.pause();
      else this.play();
    }

    restart() {
      if (!this.clip) return;
      this.currentTime = 0;
      this.play();
    }

    seek(seconds) {
      if (!this.clip) return;
      this.currentTime = Math.max(0, Math.min(this.clip.duration_sec, seconds));
      this.render();
      this.onTimeUpdate(this.currentTime, this.clip.duration_sec);
    }

    setLoop(enabled) {
      this.loop = Boolean(enabled);
      this.onStateChange({ playing: this.playing, loop: this.loop, clip: this.clip });
    }

    setSoundEnabled(enabled) {
      this.soundEnabled = Boolean(enabled);
      if (!this.soundEnabled) {
        this.stopWaitAudioLoop();
        this.stopSpeech();
      } else if (this.playing && this.clip && this.clip.clip_id === 'WAIT_LOOP') {
        this.startWaitAudioLoop();
      }
    }

    setTtsEnabled(enabled) {
      this.ttsEnabled = Boolean(enabled);
      if (!this.ttsEnabled) {
        this.stopSpeech();
      } else if (this.playing && this.clip && this.clip.clip_id !== 'WAIT_LOOP') {
        this.speakClip(this.clip);
      }
    }

    tick() {
      if (!this.playing || !this.clip) return;
      const now = performance.now();
      const dt = Math.min(0.1, (now - this.lastFrameTs) / 1000);
      this.lastFrameTs = now;
      this.currentTime += dt;

      if (this.currentTime >= this.clip.duration_sec) {
        if (this.loop) {
          this.currentTime = 0;
          if (this.clip.clip_id !== 'WAIT_LOOP') {
            this.playClipIntroChime(this.clip);
          }
        } else {
          this.currentTime = this.clip.duration_sec;
          this.render();
          this.onTimeUpdate(this.currentTime, this.clip.duration_sec);
          this.pause();
          return;
        }
      }

      this.render();
      this.onTimeUpdate(this.currentTime, this.clip.duration_sec);
      this.rafId = requestAnimationFrame(() => this.tick());
    }

    activeCueText() {
      if (!this.clip || !this.clip.cues || !this.clip.cues.length) return '';
      let active = this.clip.cues[0].text;
      for (const cue of this.clip.cues) {
        if (this.currentTime >= cue.t) active = cue.text;
      }
      return active;
    }

    drawWrappedText(ctx, text, x, y, maxWidth, lineHeight, maxLines = 2) {
      const words = String(text || '').split(' ');
      let line = '';
      let lineCount = 0;
      for (let i = 0; i < words.length; i += 1) {
        const test = line ? line + ' ' + words[i] : words[i];
        if (ctx.measureText(test).width > maxWidth && line) {
          lineCount += 1;
          if (lineCount >= maxLines) {
            ctx.fillText(line + '…', x, y);
            return;
          }
          ctx.fillText(line, x, y);
          line = words[i];
          y += lineHeight;
        } else {
          line = test;
        }
      }
      if (line) ctx.fillText(line, x, y);
    }

    render() {
      const ctx = this.ctx;
      const w = this.canvas.width;
      const h = this.canvas.height;
      const clip = this.clip;
      if (!clip) return;

      const accent = clip.accent || '#38bdf8';
      const isWait = clip.clip_id === 'WAIT_LOOP';
      const isFallback = clip.clip_id === 'FALLBACK_01';
      const progress = clip.duration_sec > 0 ? this.currentTime / clip.duration_sec : 0;

      // Arka plan gradyan + siber ızgara
      const bg = ctx.createLinearGradient(0, 0, w, h);
      bg.addColorStop(0, '#070b14');
      bg.addColorStop(1, '#101828');
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, w, h);

      ctx.strokeStyle = 'rgba(148, 163, 184, 0.06)';
      ctx.lineWidth = 1;
      for (let x = 0; x < w; x += 48) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, h);
        ctx.stroke();
      }
      for (let y = 0; y < h; y += 48) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(w, y);
        ctx.stroke();
      }

      // Üst SOC durum çubuğu
      ctx.fillStyle = 'rgba(15, 23, 42, 0.88)';
      ctx.fillRect(28, 24, w - 56, 44);
      ctx.strokeStyle = accent;
      ctx.globalAlpha = 0.45;
      ctx.strokeRect(28, 24, w - 56, 44);
      ctx.globalAlpha = 1;

      // Canlı durum noktası
      const pulse = this.playing ? 0.55 + 0.45 * Math.sin(this.currentTime * 6) : 0.4;
      ctx.fillStyle = isWait ? '#22c55e' : isFallback ? '#f43f5e' : accent;
      ctx.globalAlpha = pulse;
      ctx.beginPath();
      ctx.arc(52, 46, 6, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = 1;

      ctx.font = '600 14px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
      ctx.fillStyle = '#e2e8f0';
      const modeLabel = isWait
        ? 'BEKLEME DÖNGÜSÜ · SYSTEM-1 TARAMA'
        : isFallback
          ? 'GÜVENLİK KAPISI · FALLBACK_01'
          : `ACİL KLİP · ${clip.clip_id} · ${this.categoryName.toUpperCase()}`;
      ctx.fillText(modeLabel, 70, 51);

      ctx.textAlign = 'right';
      ctx.fillStyle = accent;
      ctx.fillText(
        `${formatClock(this.currentTime)} / ${formatClock(clip.duration_sec)}`,
        w - 46,
        51
      );
      ctx.textAlign = 'left';

      if (isWait) {
        this.renderWaitStage(ctx, w, h, accent);
      } else {
        this.renderClipStage(ctx, w, h, clip, accent, progress);
      }

      // Alt senkronize altyazı bandı
      ctx.fillStyle = 'rgba(2, 6, 23, 0.88)';
      ctx.fillRect(28, h - 92, w - 56, 60);
      ctx.fillStyle = accent;
      ctx.fillRect(28, h - 92, 5, 60);

      ctx.font = '600 17px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
      ctx.fillStyle = '#f8fafc';
      this.drawWrappedText(ctx, this.activeCueText(), 48, h - 64, w - 96, 23, 2);

      // İlerleme çubuğu
      ctx.fillStyle = '#1e293b';
      ctx.fillRect(28, h - 22, w - 56, 6);
      ctx.fillStyle = accent;
      ctx.fillRect(28, h - 22, (w - 56) * Math.min(1, progress), 6);
    }

    renderWaitStage(ctx, w, h, accent) {
      const cx = 230;
      const cy = 250;
      const r = 110;

      // Radar halkaları
      ctx.strokeStyle = 'rgba(34, 197, 94, 0.25)';
      ctx.lineWidth = 1.5;
      [35, 70, 108].forEach(rad => {
        ctx.beginPath();
        ctx.arc(cx, cy, rad, 0, Math.PI * 2);
        ctx.stroke();
      });

      // Dönen radar kolu
      const angle = this.currentTime * 2.8;
      const grad = ctx.createRadialGradient(cx, cy, 4, cx, cy, r);
      grad.addColorStop(0, 'rgba(34, 197, 94, 0.35)');
      grad.addColorStop(1, 'rgba(34, 197, 94, 0.02)');
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.arc(cx, cy, r, angle - 0.65, angle);
      ctx.closePath();
      ctx.fill();

      ctx.strokeStyle = accent;
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + Math.cos(angle) * r, cy + Math.sin(angle) * r);
      ctx.stroke();

      // Sağda canlı bekleme terminali
      const tx = 390;
      const ty = 115;
      const tw = w - tx - 34;
      const th = 270;
      ctx.fillStyle = 'rgba(9, 14, 24, 0.92)';
      ctx.fillRect(tx, ty, tw, th);
      ctx.strokeStyle = 'rgba(34, 197, 94, 0.35)';
      ctx.strokeRect(tx, ty, tw, th);

      ctx.font = '700 22px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
      ctx.fillStyle = '#f8fafc';
      ctx.fillText('SOC Yönlendirme Hattı Aktif', tx + 22, ty + 42);

      ctx.font = '500 14px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
      const lines = this.clip.commands || [];
      lines.forEach((line, idx) => {
        const active = Math.floor(this.currentTime * 1.4) % lines.length === idx;
        ctx.fillStyle = active ? '#4ade80' : '#94a3b8';
        ctx.fillText((active ? '▶ ' : '  ') + line, tx + 22, ty + 92 + idx * 38);
      });

      // Ses/paket dalga çubukları
      for (let i = 0; i < 24; i += 1) {
        const barH = 12 + Math.abs(Math.sin(this.currentTime * 5 + i * 0.45)) * 42;
        ctx.fillStyle = i % 3 === 0 ? '#4ade80' : '#166534';
        ctx.fillRect(tx + 22 + i * 20, ty + th - 26 - barH, 10, barH);
      }
    }

    renderClipStage(ctx, w, h, clip, accent, progress) {
      // Başlık ve özet kartı
      ctx.font = '700 28px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
      ctx.fillStyle = '#f8fafc';
      ctx.fillText(clip.title, 34, 114);

      ctx.font = '400 15px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
      ctx.fillStyle = '#cbd5e1';
      this.drawWrappedText(ctx, clip.summary, 34, 144, w - 68, 22, 2);

      // Terminal penceresi
      const tx = 34;
      const ty = 188;
      const tw = w - 68;
      const th = 226;
      ctx.fillStyle = '#050912';
      ctx.fillRect(tx, ty, tw, th);
      ctx.strokeStyle = 'rgba(148, 163, 184, 0.25)';
      ctx.lineWidth = 1;
      ctx.strokeRect(tx, ty, tw, th);

      // Pencere başlık çubuğu
      ctx.fillStyle = '#0f172a';
      ctx.fillRect(tx, ty, tw, 30);
      ['#ef4444', '#f59e0b', '#22c55e'].forEach((col, i) => {
        ctx.fillStyle = col;
        ctx.beginPath();
        ctx.arc(tx + 18 + i * 16, ty + 15, 4.5, 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.font = '500 12px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
      ctx.fillStyle = '#94a3b8';
      ctx.fillText(`root@siber-acil:~/${clip.category}/${clip.clip_id.toLowerCase()}`, tx + 74, ty + 19);

      // Komut satırları (oynatma zamanına göre kademeli belirir)
      const cmds = clip.commands || [];
      const revealCount = this.playing
        ? Math.max(1, Math.min(cmds.length, Math.floor(progress * (cmds.length + 0.8)) + 1))
        : cmds.length;

      ctx.font = '500 15px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
      cmds.slice(0, revealCount).forEach((cmd, idx) => {
        const y = ty + 68 + idx * 48;
        ctx.fillStyle = accent;
        ctx.fillText('$', tx + 20, y);
        ctx.fillStyle = '#e2e8f0';
        const isTypingLine = this.playing && idx === revealCount - 1;
        let shown = cmd;
        if (isTypingLine) {
          const sliceDur = clip.duration_sec / Math.max(1, cmds.length);
          const localProgress = Math.min(1, ((this.currentTime - idx * sliceDur * 0.7) / Math.max(1, sliceDur * 0.45)));
          if (localProgress > 0 && localProgress < 1) {
            shown = cmd.slice(0, Math.max(4, Math.floor(cmd.length * localProgress)));
          }
        }
        ctx.fillText(shown, tx + 38, y);
        if (isTypingLine && Math.floor(this.currentTime * 3) % 2 === 0) {
          const cursorX = tx + 42 + ctx.measureText(shown).width;
          ctx.fillStyle = accent;
          ctx.fillRect(cursorX, y - 13, 8, 16);
        }
      });

      // Mini ses spektrum göstergesi (sağ alt terminal köşesi)
      for (let i = 0; i < 14; i += 1) {
        const amp = this.playing ? 6 + Math.abs(Math.sin(this.currentTime * 7 + i * 0.6)) * 22 : 6;
        ctx.fillStyle = accent;
        ctx.globalAlpha = this.playing ? 0.75 : 0.25;
        ctx.fillRect(tx + tw - 160 + i * 10, ty + th - 14 - amp, 6, amp);
      }
      ctx.globalAlpha = 1;
    }
  }

  global.SiberAcilPlayer = SiberAcilPlayer;
  global.SiberAcilCreatePoster = createPosterDataUrl;
  global.SiberAcilFormatClock = formatClock;
})(window);

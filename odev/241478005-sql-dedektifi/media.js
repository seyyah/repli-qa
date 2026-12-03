(() => {
  const audio = document.getElementById('audio');
  const ask = document.getElementById('ask');
  const playButton = document.getElementById('play');
  const question = document.getElementById('question');
  const status = document.getElementById('status');
  const progress = document.querySelector('.progress span');
  const latency = document.getElementById('latency');
  const waitingClip = 'media/sql_waiting.wav';
  let responseTimer;
  let responseClip = 'media/sql_fallback.wav';

  function setSource(path) {
    audio.pause();
    audio.currentTime = 0;
    audio.src = path;
    audio.load();
  }

  async function playSource(path, label) {
    setSource(path);
    try {
      await audio.play();
      status.textContent = label;
      playButton.textContent = 'Ⅱ';
    } catch (error) {
      status.textContent = 'PLAY TUŞUNA BAS';
      playButton.textContent = '▶';
      console.info('Tarayıcı autoplay izni istedi:', error.name);
    }
  }

  function selectedClip() { return localRoute(question.value)[0]; }

  function showResponse() {
    const id = selectedClip();
    responseClip = `media/${id}.wav`;
    show();
    playSource(responseClip, id === 'sql_fallback' ? 'FALLBACK OYNUYOR' : 'YANIT KLİBİ OYNUYOR');
  }

  function investigate(event) {
    if (event) event.preventDefault();
    window.clearTimeout(responseTimer);
    show();
    const started = performance.now();
    responseClip = `media/${selectedClip()}.wav`;
    playSource(waitingClip, 'BEKLEME KLİBİ OYNUYOR');
    responseTimer = window.setTimeout(() => {
      latency.textContent = `${(performance.now() - started).toFixed(0)} ms`;
      showResponse();
    }, 650);
  }

  ask.onclick = investigate;
  question.onkeydown = event => { if (event.key === 'Enter') investigate(event); };
  document.querySelectorAll('.examples button').forEach(button => {
    button.onclick = () => { question.value = button.textContent; investigate(); };
  });
  playButton.onclick = async () => {
    if (audio.paused) {
      try {
        if (audio.ended) audio.currentTime = 0;
        await audio.play();
        status.textContent = responseClip.includes('waiting') ? 'BEKLEME KLİBİ OYNUYOR' : 'YANIT KLİBİ OYNUYOR';
        playButton.textContent = 'Ⅱ';
      } catch (error) {
        status.textContent = 'PLAY TUŞUNA BAS';
        console.info('Ses oynatma kullanıcı etkileşimi bekliyor:', error.name);
      }
    } else {
      audio.pause();
      status.textContent = 'DURAKLATILDI';
      playButton.textContent = '▶';
    }
  };
  audio.onplay = () => { playButton.textContent = 'Ⅱ'; };
  audio.onpause = () => { if (!audio.ended) playButton.textContent = '▶'; };
  audio.onended = () => { status.textContent = 'TEKRAR OYNATILABİLİR'; playButton.textContent = '↻'; };
  audio.ontimeupdate = () => { progress.style.width = audio.duration ? `${audio.currentTime / audio.duration * 100}%` : '0%'; };
  audio.onerror = () => { status.textContent = 'KLİP YÜKLENEMEDİ'; console.error('Klip yüklenemedi:', audio.currentSrc, audio.error?.code); };
})();

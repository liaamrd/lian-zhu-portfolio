(() => {
  function loading(el, percent = '') {
    el.dataset.percent = percent;
    el.textContent = (document.documentElement.lang.startsWith('zh') ? '加载中' : 'Loading') + percent;
  }
  async function download(src, signal, progress) {
    const response = await fetch(src, { signal });
    if (response.status !== 200) throw new Error('Expected a complete MP4');
    const total = Number(response.headers.get('Content-Length'));
    // Content-Length for encoded responses counts compressed bytes.
    if (!response.body || !total || response.headers.has('Content-Encoding')) {
      return new Blob([await response.blob()], { type: 'video/mp4' });
    }

    const reader = response.body.getReader();
    const chunks = [];
    let received = 0;
    let last = -1;
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      chunks.push(value);
      received += value.byteLength;
      const percent = Math.floor(received * 100 / total);
      if (percent !== last) {
        loading(progress, '  ' + percent + '%');
        progress.style.setProperty('--progress', percent + '%');
        last = percent;
      }
    }
    if (received !== total) throw new Error('Incomplete MP4');
    return new Blob(chunks, { type: 'video/mp4' });
  }

  document.querySelectorAll('.video-player').forEach(player => {
    const video = player.querySelector('video');
    const button = player.querySelector('.video-play');
    const error = player.parentElement.querySelector('.video-error');
    const progress = document.createElement('div');
    progress.className = 'video-progress';
    progress.hidden = true;
    player.append(progress);
    document.addEventListener('languagechange', () => loading(progress, progress.dataset.percent));
    button.hidden = false;

    let request;
    let url;
    let scene;

    function release() {
      request?.abort();
      request = null;
      if (url) URL.revokeObjectURL(url);
      url = null;
    }

    function failed() {
      release();
      video.removeAttribute('src');
      video.controls = false;
      progress.hidden = true;
      error.hidden = button.hidden = false;
    }

    function seekScene() {
      if (scene === undefined || !video.readyState) return;
      video.currentTime = scene;
      scene = undefined;
    }

    async function start(time) {
      if (time !== undefined) scene = time;
      if (request) return;
      button.hidden = error.hidden = true;
      if (!url) {
        const controller = new AbortController();
        request = controller;
        loading(progress);
        progress.style.removeProperty('--progress');
        progress.hidden = false;
        try {
          const blob = await download(video.dataset.src, controller.signal, progress);
          if (controller.signal.aborted) return;
          url = URL.createObjectURL(blob);
          video.src = url;
        } catch {
          if (!controller.signal.aborted) failed();
          return;
        }
        request = null;
        progress.hidden = true;
      }

      video.controls = true;
      video.focus({ preventScroll: true });
      seekScene();
      if (!video.paused) return;
      try {
        await video.play();
      } catch (reason) {
        // A delayed play may need another user gesture, especially on iOS.
        if (url && video.paused && reason.name !== 'AbortError') button.hidden = false;
      }
    }

    button.addEventListener('click', () => start());
    video.addEventListener('loadedmetadata', seekScene);
    video.addEventListener('play', () => { button.hidden = true; });
    video.addEventListener('error', () => { if (url) failed(); });
    if (video.id) {
      document.querySelectorAll('button[data-time][aria-controls="' + video.id + '"]').forEach(link => {
        link.addEventListener('click', () => {
          video.scrollIntoView({ block: 'center' });
          start(Number(link.dataset.time));
        });
      });
    }

    // Keep the URL alive for history restores and native seeking.
    window.addEventListener('pagehide', event => {
      if (!event.persisted) release();
    });
    new MutationObserver(() => {
      if (url && video.src !== url) release();
    }).observe(video, { attributes: true, attributeFilter: ['src'] });
  });
})();

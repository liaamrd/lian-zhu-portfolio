(() => {
  const video = document.getElementById('traversal-video');
  const player = video.parentElement;
  const src = video.querySelector('source')?.src || video.src;
  const needsBlob = location.hostname === 'lian-zhu-portfolio.pages.dev';
  let pendingTime;
  let objectUrl;
  let loading;

  // This Pages origin returns 200 for Range requests. Use one complete response
  // so Chrome can seek locally, even when the server ignores the byte offset.
  function prepare() {
    if (!loading) {
      video.setAttribute('aria-busy', 'true');
      player.style.cursor = 'progress';
      loading = fetch(src).then(response => {
        if (!response.ok) throw new Error('MP4 HTTP ' + response.status);
        return response.blob();
      }).then(blob => {
        objectUrl = URL.createObjectURL(blob);
        video.src = objectUrl;
      }).catch(() => {
        // Keep ordinary linear playback available if the download fails.
        video.src = src;
      }).finally(() => {
        video.removeAttribute('aria-busy');
        player.style.removeProperty('cursor');
        video.style.removeProperty('pointer-events');
      });
    }
    return loading;
  }

  function play() {
    video.play().catch(error => {
      if (error.name !== 'AbortError') console.warn('Traversal playback:', error);
    });
  }
  function jump(time) {
    pendingTime = time;
    if (video.readyState) {
      video.currentTime = pendingTime;
      pendingTime = undefined;
    }
    play();
  }
  video.addEventListener('loadedmetadata', () => {
    if (pendingTime !== undefined) video.currentTime = pendingTime;
    pendingTime = undefined;
  });

  if (needsBlob) {
    if ('IntersectionObserver' in window) {
      const observer = new IntersectionObserver(entries => {
        if (!entries.some(entry => entry.isIntersecting)) return;
        observer.disconnect();
        prepare();
      }, {rootMargin: '1000px 0px'});
      observer.observe(video);
    } else {
      prepare();
    }
    // While the native play button is disabled, remember a click on the poster.
    video.style.pointerEvents = 'none';
    player.addEventListener('click', event => {
      if (event.target === player && !video.src) prepare().then(play);
    });
    video.addEventListener('keydown', event => {
      if (!video.src && (event.key === ' ' || event.key === 'Enter')) {
        event.preventDefault();
        prepare().then(play);
      }
    });
    window.addEventListener('pagehide', event => {
      if (!event.persisted && objectUrl) URL.revokeObjectURL(objectUrl);
    });
  } else {
    video.src = src;
  }

  document.querySelectorAll('#traversal-test [data-time]').forEach(button => {
    button.addEventListener('click', async () => {
      if (!video.src) await prepare();
      jump(Number(button.dataset.time));
    });
  });
})();

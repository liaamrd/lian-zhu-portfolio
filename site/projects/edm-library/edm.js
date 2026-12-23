(() => {
  const article = document.querySelector('.edm');
  const dialog = article?.querySelector('.demo');
  if (!dialog?.showModal) return;

  const video = dialog.querySelector('video');
  const status = dialog.querySelector('[role="status"]');
  const source = video.src;
  let trigger;
  let start = 0;
  let request;
  let blobURL;
  let ready = false;
  // Keep the poster visible without a second native request during the fetch.
  if (location.protocol !== 'file:') video.removeAttribute('src');

  function showError() {
    status.textContent = document.documentElement.lang === 'en' ? status.dataset.en : status.dataset.zh;
    status.hidden = false;
  }

  // Some Pages responses ignore Range. Reuse that full response as a seekable
  // local source instead of downloading it again through the video element.
  async function prepare(signal) {
    if (ready || location.protocol === 'file:') return;
    const response = await fetch(source, { headers: { Range: 'bytes=0-1' }, signal });
    if (response.status === 200) {
      status.textContent = document.documentElement.lang === 'en' ? 'Loading video…' : '正在加载视频…';
      status.hidden = false;
      const blob = await response.blob();
      if (signal.aborted) return;
      blobURL = URL.createObjectURL(blob);
      video.src = blobURL;
    } else if (response.status === 206) {
      video.src = source;
    } else {
      throw new Error('Video unavailable');
    }
    ready = true;
  }

  video.addEventListener('loadedmetadata', () => {
    if (dialog.open) video.currentTime = start;
  });
  video.addEventListener('error', showError);
  video.addEventListener('playing', () => { status.hidden = true; });

  article.querySelectorAll('[data-start]').forEach(link => {
    link.addEventListener('click', async event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      trigger = link;
      start = Number(link.dataset.start);
      status.hidden = true;
      dialog.showModal();
      request = new AbortController();
      const { signal } = request;
      try {
        await prepare(signal);
        if (signal.aborted || !dialog.open) return;
        status.hidden = true;
        if (video.error) video.load();
        if (video.readyState >= 1) video.currentTime = start;
        await video.play();
      } catch (error) {
        if (signal.aborted || !dialog.open) return;
        if (error.name === 'NotAllowedError') {
          // A delayed play may need another tap on the native controls.
          status.textContent = document.documentElement.lang === 'en' ? 'Press play to start.' : '请点击播放按钮继续。';
          status.hidden = false;
        } else {
          showError();
        }
      }
    });
  });

  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
  dialog.addEventListener('close', () => {
    request?.abort();
    video.pause();
    trigger.focus({preventScroll: true});
  });
  window.addEventListener('pagehide', event => {
    request?.abort();
    video.pause();
    if (dialog.open) dialog.close();
    if (!event.persisted && blobURL) URL.revokeObjectURL(blobURL);
  });
})();

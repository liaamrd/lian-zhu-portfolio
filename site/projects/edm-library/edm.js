(() => {
  const article = document.querySelector('.edm');
  const dialog = article?.querySelector('.demo');
  if (!dialog?.showModal) return;

  const video = dialog.querySelector('video');
  const status = dialog.querySelector('[role="status"]');
  let trigger;
  let start = 0;

  // Keep play() in the original tap, even when the first tap selects a late chapter.
  video.addEventListener('loadedmetadata', () => {
    if (dialog.open) video.currentTime = start;
  });
  video.addEventListener('error', () => { status.hidden = false; });
  video.addEventListener('playing', () => { status.hidden = true; });

  article.querySelectorAll('[data-start]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      trigger = link;
      start = Number(link.dataset.start);
      status.hidden = true;
      dialog.showModal();
      if (video.error) video.load();
      if (video.readyState >= 1) video.currentTime = start;
      video.play().catch(error => {
        if (dialog.open && error.name !== 'AbortError') status.hidden = false;
      });
    });
  });

  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
  dialog.addEventListener('close', () => {
    video.pause();
    trigger.focus({preventScroll: true});
  });
  window.addEventListener('pagehide', () => {
    video.pause();
    if (dialog.open) dialog.close();
  });
})();

(() => {
  const video = document.getElementById('traversal-video');
  document.querySelectorAll('#traversal-test [data-time]').forEach(button => {
    button.addEventListener('click', () => {
      video.currentTime = Number(button.dataset.time);
      video.play().catch(error => {
        // A manual pause or another seek can interrupt pending playback.
        if (error.name !== 'AbortError') console.warn('Traversal playback:', error);
      });
    });
  });
})();

(() => {
  const links = document.querySelectorAll('.echo-section-nav a');

  function updateCurrentLink() {
    links.forEach(link => {
      if (link.hash === location.hash) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }

  updateCurrentLink();
  window.addEventListener('hashchange', updateCurrentLink);

  const video = document.querySelector('.gameplay-player video');
  const playButton = document.querySelector('.gameplay-play');
  const errorMessage = document.querySelector('.gameplay-error');

  function showPlaybackError() {
    playButton.hidden = true;
    video.controls = true;
    errorMessage.hidden = false;
  }

  video.addEventListener('error', showPlaybackError);
  video.addEventListener('playing', () => { errorMessage.hidden = true; });
  playButton.addEventListener('click', async () => {
    playButton.hidden = true;
    video.controls = true;
    video.focus({ preventScroll: true });
    try {
      await video.play();
    } catch (error) {
      if (error.name !== 'AbortError') showPlaybackError();
    }
  });

  if (video.error) showPlaybackError();
  else {
    video.controls = false;
    playButton.hidden = false;
  }

  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const observer = new IntersectionObserver(entries => {
    for (const { target, isIntersecting } of entries) {
      if (!isIntersecting) continue;
      target.classList.add('echo-entered');
      observer.unobserve(target);
    }
  }, { threshold: 0.08 });

  document.querySelectorAll('[data-echo-reveal]').forEach(target => observer.observe(target));
})();

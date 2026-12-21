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

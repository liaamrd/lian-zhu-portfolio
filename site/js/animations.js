(() => {
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const observer = new IntersectionObserver(entries => entries.forEach(({target, isIntersecting}) => {
    if (!isIntersecting) return;
    target.classList.remove('reveal-pending'); target.classList.add('reveal-visible'); observer.unobserve(target);
    if(target.dataset.count){ const end=Number(target.dataset.count); const start=performance.now(); const tick=now=>{const p=Math.min((now-start)/800,1);target.textContent=Math.round(end*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(tick)};requestAnimationFrame(tick); }
  }), { threshold: .08 });
  document.querySelectorAll('[data-reveal], [data-count]').forEach(el => { if(el.getBoundingClientRect().top > innerHeight * .92) el.classList.add('reveal-pending'); observer.observe(el); });
})();

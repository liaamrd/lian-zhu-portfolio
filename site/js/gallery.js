(() => {
  const dialog = document.querySelector('.lightbox');
  const image = dialog.querySelector('img'), caption = dialog.querySelector('p');
  let trigger, current;
  const slides = [...document.querySelectorAll('[data-gallery] [data-lightbox]')];
  function show(link) {
    current = link;
    image.src = link.href;
    image.alt = link.querySelector('img').alt;
    caption.textContent = image.alt;
  }
  if (slides.length > 1) {
    const controls = document.createElement('div');
    controls.className = 'gallery-controls';
    caption.setAttribute('aria-live', 'polite');
    const step = delta => show(slides[(slides.indexOf(current) + delta + slides.length) % slides.length]);
    for (const [delta, label, zh, icon] of [[-1, 'Previous image', '上一张', '←'], [1, 'Next image', '下一张', '→']]) {
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset.labelEn = label;
      button.dataset.labelZh = zh;
      button.setAttribute('aria-label', document.documentElement.lang.startsWith('zh') ? zh : label);
      button.textContent = icon;
      button.addEventListener('click', () => step(delta));
      controls.append(button);
    }
    dialog.append(controls);
    dialog.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft') step(-1);
      if (e.key === 'ArrowRight') step(1);
    });
  }
  document.querySelectorAll('[data-lightbox]').forEach(link => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || !dialog.showModal) return;
    event.preventDefault(); trigger = link;
    show(link);
    dialog.showModal(); document.body.style.overflow='hidden'; dialog.querySelector('button').focus();
  }));
  dialog.querySelector('button').addEventListener('click', () => dialog.close());
  if (slides.length < 2) dialog.addEventListener('keydown', e => { if(e.key === 'Tab') { e.preventDefault(); dialog.querySelector('button').focus(); } });
  dialog.addEventListener('click', e => { if(e.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => { document.body.style.overflow=''; trigger?.focus(); image.removeAttribute('src'); });
  document.querySelectorAll('[data-switcher]').forEach(group => {
    const figures = [...group.querySelectorAll('[data-panel]')]; const buttons = [...group.querySelectorAll('[data-select]')];
    const select = index => { figures.forEach((f,i)=>f.hidden=i!==index); buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index))); };
    buttons.forEach((button,index)=>button.addEventListener('click',()=>select(index))); select(0);
  });
})();

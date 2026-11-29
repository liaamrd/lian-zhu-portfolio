(() => {
  const dialog = document.querySelector('.lightbox');
  const image = dialog.querySelector('img'), caption = dialog.querySelector('p');
  let trigger;
  document.querySelectorAll('[data-lightbox]').forEach(link => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || !dialog.showModal) return;
    event.preventDefault(); trigger = link;
    const source = link.querySelector('img'); image.src = link.href; image.alt = source.alt; caption.textContent = source.alt;
    dialog.showModal(); document.body.style.overflow='hidden'; dialog.querySelector('button').focus();
  }));
  dialog.querySelector('button').addEventListener('click', () => dialog.close());
  dialog.addEventListener('keydown', e => { if(e.key === 'Tab') { e.preventDefault(); dialog.querySelector('button').focus(); } });
  dialog.addEventListener('click', e => { if(e.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => { document.body.style.overflow=''; trigger?.focus(); image.removeAttribute('src'); });
  document.querySelectorAll('[data-switcher]').forEach(group => {
    const figures = [...group.querySelectorAll('[data-panel]')]; const buttons = [...group.querySelectorAll('[data-select]')];
    const select = index => { figures.forEach((f,i)=>f.hidden=i!==index); buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index))); };
    buttons.forEach((button,index)=>button.addEventListener('click',()=>select(index))); select(0);
  });
})();

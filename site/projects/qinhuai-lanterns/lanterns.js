(() => {
  const film = document.querySelector('#film');
  const nav = document.querySelectorAll('.lanterns nav a');
  function markSection() {
    nav.forEach(link => {
      if (link.hash === location.hash) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }
  window.addEventListener('hashchange', markSection);
  markSection();

  film.addEventListener('play', () => document.querySelectorAll('audio').forEach(audio => audio.pause()));
  document.querySelectorAll('.shots button').forEach(button => {
    button.addEventListener('click', () => {
      film.focus({preventScroll:true});
      film.scrollIntoView({block:'center'});
      film.currentTime = Number(button.dataset.time);
      film.play().catch(() => film.focus());
    });
  });

  const dialog = document.querySelector('.lightbox');
  if (!dialog.showModal) return;
  dialog.classList.add('lantern-view');
  const image = dialog.querySelector('img');
  const caption = dialog.querySelector('p');
  caption.setAttribute('aria-live', 'polite');
  const close = dialog.querySelector('.close');
  const links = [...document.querySelectorAll('.lanterns figure a')];
  dialog.insertAdjacentHTML('afterbegin', '<div class="tools"><button aria-label="Previous / 上一张">←</button><button aria-label="Next / 下一张">→</button></div>');
  image.insertAdjacentHTML('beforebegin','<div class="viewport"><button class="zoom" aria-label="Zoom / 缩放"></button></div>');
  const zoom = dialog.querySelector('.zoom');
  zoom.append(image);
  let index, opener;
  function show(n) {
    index = (n + links.length) % links.length;
    const link = links[index];
    zoom.setAttribute('aria-pressed', 'false');
    zoom.parentElement.scrollTo(0,0);
    image.src = link.href;
    image.alt = link.querySelector('img').alt;
    caption.textContent = link.nextElementSibling.textContent;
  }
  links.forEach((link,i) => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    film.pause();
    opener = link;
    show(i);
    dialog.showModal();
    document.body.style.overflow = 'hidden';
    close.focus();
  }));
  zoom.onclick = () => zoom.setAttribute('aria-pressed', String(zoom.getAttribute('aria-pressed') !== 'true'));
  dialog.querySelectorAll('.tools button').forEach((button,i) => button.onclick = () => show(index + (i ? 1 : -1)));
  dialog.onkeydown = event => {
    if (event.key === 'ArrowLeft') show(index - 1);
    if (event.key === 'ArrowRight') show(index + 1);
  };
  close.onclick = () => dialog.close();
  dialog.onclick = event => { if (event.target === dialog) dialog.close(); };
  dialog.onclose = () => {
    document.body.style.overflow = '';
    opener.focus({preventScroll:true});
    image.removeAttribute('src');
  };
})();

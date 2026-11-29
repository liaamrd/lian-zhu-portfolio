(() => {
  'use strict';
  const root = document.documentElement;
  document.body.classList.add('js');
  const read = key => { try { return localStorage.getItem(key); } catch { return null; } };
  const save = (key, value) => { try { localStorage.setItem(key, value); } catch { /* Preferences remain usable in private contexts. */ } };
  let lang = read('portfolio-language') === 'zh' ? 'zh' : 'en';
  const themeButton = document.querySelector('[data-theme-toggle]');
  function translate() {
    root.lang = lang === 'zh' ? 'zh-CN' : 'en';
    document.querySelectorAll('[data-en][data-zh]').forEach(el => { el.textContent = el.dataset[lang]; });
    document.querySelectorAll('[data-alt-en]').forEach(el => { el.alt = el.dataset[`alt${lang === 'zh' ? 'Zh' : 'En'}`]; });
    document.querySelectorAll('[data-label-en]').forEach(el => { el.setAttribute('aria-label', el.dataset[`label${lang === 'zh' ? 'Zh' : 'En'}`]); });
    document.querySelector('[data-language-toggle]').textContent = lang === 'en' ? '中文' : 'EN';
    document.querySelector('[data-language-toggle]').setAttribute('aria-label',lang === 'en' ? '中文 / Switch to Chinese' : 'EN / 切换为英文');
    updateThemeLabel();
    document.dispatchEvent(new CustomEvent('languagechange', { detail: lang }));
  }
  function updateThemeLabel() {
    themeButton.setAttribute('aria-label', lang === 'zh' ? `切换至${root.dataset.theme === 'dark' ? '浅' : '深'}色` : `Switch to ${root.dataset.theme === 'dark' ? 'light' : 'dark'} theme`);
    themeButton.title = themeButton.getAttribute('aria-label');
  }
  document.querySelector('[data-language-toggle]').addEventListener('click', () => { lang = lang === 'en' ? 'zh' : 'en'; save('portfolio-language', lang); translate(); });
  themeButton.addEventListener('click', () => { root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark'; save('portfolio-theme', root.dataset.theme); updateThemeLabel(); });
  const menu = document.querySelector('[data-menu]'), nav = document.querySelector('.navlinks');
  menu.addEventListener('click', () => { const open = nav.classList.toggle('open'); menu.setAttribute('aria-expanded', String(open)); });
  nav.addEventListener('click', e => { if (e.target.closest('a')) { nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); } });
  document.addEventListener('keydown', e => { if(e.key === 'Escape') { nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); } });
  translate();
})();

(() => {
  'use strict';
  const root = document.documentElement;
  document.body.classList.add('js');
  const save = (key, value) => { try { localStorage.setItem(key, value); } catch { /* Preferences remain usable in private contexts. */ } };
  let lang = new URLSearchParams(location.search).get('lang') === 'en' ? 'en' : 'zh';
  const themeButton = document.querySelector('[data-theme-toggle]');
  function setLanguageParam(url) {
    if (lang === 'en') url.searchParams.set('lang', 'en');
    else url.searchParams.delete('lang');
  }
  function translate() {
    root.lang = lang === 'zh' ? 'zh-CN' : 'en';
    document.querySelectorAll('[data-en][data-zh]').forEach(el => { el.textContent = el.dataset[lang]; });
    document.querySelectorAll('[data-alt-en]').forEach(el => { el.alt = el.dataset[`alt${lang === 'zh' ? 'Zh' : 'En'}`]; });
    document.querySelectorAll('[data-label-en]').forEach(el => { el.setAttribute('aria-label', el.dataset[`label${lang === 'zh' ? 'Zh' : 'En'}`]); });
    document.querySelector('[data-language-toggle]').textContent = lang === 'en' ? '中文' : 'EN';
    document.querySelector('[data-language-toggle]').setAttribute('aria-label',lang === 'en' ? '中文 / Switch to Chinese' : 'EN / 切换为英文');
    document.querySelectorAll('[data-content-en]').forEach(el => {
      el.content = lang === 'zh' ? el.dataset.contentZh : el.dataset.contentEn;
    });
    // Carry explicit English selection only on internal page links.
    document.querySelectorAll('a[href]').forEach(link => {
      if (link.getAttribute('href').startsWith('#')) return;
      const url = new URL(link.href);
      if (url.origin !== location.origin || !/\/(?:[^/]+\.html)?$/.test(url.pathname)) return;
      if (lang === 'zh' && !url.searchParams.has('lang')) return;
      setLanguageParam(url);
      link.href = url.href;
    });
    updateThemeLabel();
    document.dispatchEvent(new CustomEvent('languagechange', { detail: lang }));
  }
  function updateThemeLabel() {
    themeButton.setAttribute('aria-label', lang === 'zh' ? `切换至${root.dataset.theme === 'dark' ? '浅' : '深'}色` : `Switch to ${root.dataset.theme === 'dark' ? 'light' : 'dark'} theme`);
    themeButton.title = themeButton.getAttribute('aria-label');
  }
  document.querySelector('[data-language-toggle]').addEventListener('click', () => {
    lang = lang === 'en' ? 'zh' : 'en';
    const url = new URL(location.href);
    setLanguageParam(url);
    if (location.protocol !== 'file:') history.replaceState(history.state, '', url);
    translate();
  });
  themeButton.addEventListener('click', () => { root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark'; save('portfolio-theme', root.dataset.theme); updateThemeLabel(); });
  const menu = document.querySelector('[data-menu]'), nav = document.querySelector('.navlinks');
  menu.addEventListener('click', () => { const open = nav.classList.toggle('open'); menu.setAttribute('aria-expanded', String(open)); });
  nav.addEventListener('click', e => { if (e.target.closest('a')) { nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); } });
  document.addEventListener('keydown', e => { if(e.key === 'Escape') { nav.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); } });
  translate();
})();

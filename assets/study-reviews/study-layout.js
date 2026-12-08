(() => {
  'use strict';
  const script = document.currentScript;
  if (!script || window.top !== window) return;
  const hub = new URL('../../', script.src);
  const style = document.createElement('link');
  style.rel = 'stylesheet';
  style.href = new URL('study-layout.css?v=1', script.src);
  document.head.append(style);

  const root = document.documentElement;
  const pref = (name, value) => {
    try {
      const key = 'absn-reading-' + name;
      if (value !== undefined) localStorage.setItem(key, value ? '1' : '0');
      return localStorage.getItem(key) === '1';
    } catch {
      return Boolean(value);
    }
  };
  if (pref('calm')) root.classList.add('study-layout-calm');

  function init() {
    const name = location.pathname.split('/').pop() || 'index.html';
    if (/^(?:game-|.*quiz\.html$)|^(?:pharmacology-new|lectures|lecture-library)\.html$/i.test(name)) return;
    const heading = document.querySelector('main h1, .wrap h1, h1');
    if (!heading || document.querySelector('.study-layout-bar')) return;
    const main = heading.closest('main, .wrap, article') || document.querySelector('main') || document.body;
    const top = heading.closest('header') || heading;
    if (!main.contains(top)) return;
    root.classList.add('study-layout-ready');

    const create = (tag, className, label) => {
      const el = document.createElement(tag);
      if (className) el.className = className;
      if (label) el.textContent = label;
      return el;
    };
    const anchorFor = element => {
      if (element.id) return element.id;
      const parent = element.parentElement;
      if (parent.id && parent.matches('section, article')) return parent.id;
      const slug = 'reading-' + element.textContent.trim().toLowerCase()
        .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 68);
      let id = slug, i = 2;
      while (document.getElementById(id)) id = slug + '-' + i++;
      element.id = id;
      return id;
    };
    const listen = (label, css, name) => {
      const button = create('button', '', label);
      button.type = 'button';
      const apply = value => {
        root.classList.toggle(css, value);
        button.setAttribute('aria-pressed', String(value));
      };
      apply(pref(name));
      button.addEventListener('click', () => {
        const value = button.getAttribute('aria-pressed') !== 'true';
        pref(name, value);
        apply(value);
      });
      return button;
    };
    const skip = create('a', 'study-layout-skip', 'Skip to study content');
    skip.href = '#' + anchorFor(heading);
    heading.tabIndex = -1;
    document.body.prepend(skip);

    const bar = create('div', 'study-layout-bar');
    const options = create('details', 'study-layout-disclosure');
    options.append(create('summary', '', 'Reading options'));
    const controls = create('div', 'study-layout-controls');
    controls.append(listen('Calm view', 'study-layout-calm', 'calm'));
    const legacy = document.getElementById('adhdStudyTools');
    if (legacy) {
      legacy.classList.add('study-layout-legacy');
      controls.append(legacy);
    } else {
      controls.append(listen('Larger text', 'study-layout-large', 'large'));
    }
    options.append(controls);

    const sections = [...main.querySelectorAll('h2')].filter(section =>
      section.textContent.trim() && !section.closest('nav, aside, footer, details, [hidden], [aria-hidden="true"], [data-adhd-ui]'));
    if (sections.length > 1) {
      const contents = create('details', 'study-layout-disclosure');
      contents.append(create('summary', '', 'On this page'));
      const nav = create('nav', 'study-layout-contents');
      nav.setAttribute('aria-label', 'On this page');
      const list = create('ul');
      for (const section of sections) {
        const item = create('li');
        const label = section.querySelector('.n') ? [...section.childNodes]
          .filter(node => !node.matches?.('.n')).map(node => node.textContent).join('').trim() : section.textContent.trim();
        const link = create('a', '', label.replace(/\s+/g, ' '));
        link.href = '#' + encodeURIComponent(anchorFor(section));
        item.append(link);
        list.append(item);
      }
      nav.append(list);
      contents.append(nav);
      bar.append(contents);
    }
    bar.append(options);
    top.after(bar);

    const sibling = !location.pathname.startsWith(hub.pathname);
    if (sibling) {
      const links = create('nav', 'study-layout-sibling');
      links.setAttribute('aria-label', 'Study Hub navigation');
      const home = create('a', '', 'Study Hub');
      home.href = new URL('index.html', hub).href;
      const visual = create('a', '', 'Visual library');
      visual.href = new URL('infographics.html', hub).href;
      links.append(home, visual);
      bar.prepend(links);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once:true});
  else init();
})();

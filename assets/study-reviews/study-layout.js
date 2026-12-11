(() => {
  'use strict';
  const script = document.currentScript;
  if (!script || window.top !== window) return;
  const hub = new URL('../../', script.src);
  const style = document.createElement('link');
  style.rel = 'stylesheet';
  style.href = new URL('study-layout.css?v=3', script.src);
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
  if (root.classList.contains('hub-landing') && pref('hide-home-art')) {
    root.classList.add('study-layout-hide-artwork');
  }

  function applyBackground() {
    if (document.body.matches('.medical-klimt, .absn-background-art')) return;
    root.classList.add('medical-mosaic');
    if (!document.querySelector('link[href*="medical-mosaic.css"]')) {
      const artwork = document.createElement('link');
      artwork.rel = 'stylesheet';
      artwork.href = new URL('medical-mosaic.css?v=3', script.src);
      document.head.append(artwork);
    }
  }

  function navigation(container, heading) {
    if (document.querySelector('.study-layout-navigation')) return;
    const path = decodeURIComponent(location.pathname).toLowerCase();
    const withinHub = path.startsWith(hub.pathname.toLowerCase());
    const homeURL = new URL('index.html', hub);
    const allQuiz = new URL('super-mega-quiz.html', hub);
    const courses = {
      125: ['../NUR-125-Fundamentals/index.html', '../NUR-125-Fundamentals/NUR125 ATI Fundamentals Quiz.html'],
      175: ['../NUR-175-Study-Guide/index.html', '../NUR-175-Study-Guide/NUR175 Mega Quiz.html'],
      198: ['../NUR-198-Study-Guide/NUR198 Study Hub.html', '../NUR-198-Study-Guide/NUR198 Mega Quiz.html'],
      234: ['nur234.html', 'nur234-quiz.html'],
      235: ['nur235.html', 'nur235-quiz.html'],
      258: ['nur258.html', 'nur258-quiz.html'],
    };
    const relativePath = withinHub ? path.slice(hub.pathname.length) : path;
    const matches = new Set([...relativePath.matchAll(/(?:^|[/_-])nur[- ]?(125|175|198|234|235|258)(?!\d)/g)].map(match => match[1]));
    const course = matches.size === 1 ? [...matches][0] : '';
    const reference = path.match(/\/(laboratory-and-diagnostic-tests-for-nursing|drug-guide)(?:\/|$)/i);
    const markK = withinHub && relativePath.startsWith('mark-k/') && !/^mark-k\/(?:index\.html)?$/.test(relativePath);
    const referenceHome = markK ? 'mark-k/index.html' : reference && (reference[1] === 'drug-guide' ?
      '../drug-guide/index.html' : '../Laboratory-and-Diagnostic-Tests-for-Nursing/index.html');
    const siteHome = course ? new URL(courses[course][0], hub) :
      referenceHome ? new URL(referenceHome, hub) : homeURL;
    const quiz = course ? new URL(courses[course][1], hub) : allQuiz;
    const onQuiz = quiz.origin === location.origin &&
      decodeURIComponent(quiz.pathname).toLowerCase() === path;
    const nav = document.createElement('nav');
    nav.className = 'study-layout-navigation';
    nav.setAttribute('aria-label', 'Study Hub shortcuts');
    nav.setAttribute('data-absn-keep', '');

    const link = (label, destination, description) => {
      const anchor = document.createElement('a');
      anchor.href = destination.href;
      anchor.textContent = label;
      if (description) anchor.setAttribute('aria-label', description);
      nav.append(anchor);
      return anchor;
    };
    const home = link('Home', homeURL, 'Home · ABSN Study Hub');
    const house = document.createElement('span');
    house.textContent = '⌂';
    house.className = 'study-layout-house';
    house.setAttribute('aria-hidden', 'true');
    home.prepend(house);
    if (siteHome.href !== homeURL.href) {
      link('Site home', siteHome, course ? 'Site home · NUR ' + course :
        'Site home · ' + (markK ? 'Mark K lectures' : reference[1] === 'drug-guide' ? 'Drug Guide' : 'Labs and Diagnostics'));
    }

    const settings = onQuiz && document.getElementById('customCount');
    if (settings) {
      const section = settings.closest('#filters, .filters') || settings;
      if (!section.id) section.id = 'mega-quiz-settings';
      quiz.hash = section.id;
      quiz.search = location.search;
    }
    const quizLink = link('Mega Quiz', quiz, onQuiz ? 'Mega Quiz settings' : course ? 'NUR ' + course + ' Mega Quiz' : 'All-course Mega Quiz');
    if (settings) {
      quizLink.addEventListener('click', event => {
        const drawer = document.getElementById('fdrawer');
        const toggle = document.getElementById('fdrawerBtn');
        if (!drawer || !toggle || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        if (!drawer.classList.contains('open')) toggle.click();
      });
    }
    if (!withinHub && container) link('Visual library', new URL('infographics.html', hub));

    const sticky = onQuiz && document.querySelector('.topbar');
    if (sticky) {
      sticky.classList.add('study-layout-quiz-topbar');
      sticky.append(nav);
    } else if (heading) {
      const header = heading.closest('header, .topbar, .hero');
      (header || heading).before(nav);
    } else document.body.prepend(nav);

    for (const old of document.querySelectorAll('#absnNav a.hub, .absn-back a.hub, #navBtns a')) {
      const destination = new URL(old.href);
      if (destination.origin === homeURL.origin &&
          (destination.pathname === homeURL.pathname || destination.pathname === hub.pathname)) {
        old.classList.add('study-layout-replaced-home');
      }
    }
  }

  function init() {
    applyBackground();
    const name = location.pathname.split('/').pop() || 'index.html';
    const heading = document.querySelector('main h1, .wrap h1, h1');
    if (document.querySelector('.study-layout-bar')) return;
    if (!heading || /^(?:game-|.*quiz\.html$)|^(?:pharmacology-new|lectures|lecture-library)\.html$/i.test(name)) {
      navigation(null, heading);
      return;
    }
    const main = heading.closest('main, .wrap, article') || document.querySelector('main') || document.body;
    const top = heading.closest('header, .topbar') || heading;
    if (!main.contains(top)) { navigation(null, heading); return; }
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
    if (root.classList.contains('hub-landing')) {
      controls.append(listen('Hide homepage artwork', 'study-layout-hide-artwork', 'hide-home-art'));
    }
    const legacy = document.getElementById('adhdStudyTools');
    if (legacy) {
      legacy.classList.add('study-layout-legacy');
      controls.append(legacy);
    } else {
      controls.append(listen('Larger text', 'study-layout-large', 'large'));
    }
    options.append(controls);

    const readingOptionsMount = main.querySelector('[data-study-reading-options]');
    if (readingOptionsMount) {
      bar.append(options);
      readingOptionsMount.append(bar);
      return;
    }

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

    navigation(bar, heading);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once:true});
  else init();
})();

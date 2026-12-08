(() => {
  'use strict';

  if (window.top !== window) return;
  const key = 'absn-study-resume-v1';
  const script = document.currentScript;
  const hub = new URL('../../', script.src);
  const path = location.pathname.slice(hub.pathname.length);
  const lesson = /^(?:nur(?:234|235|258)(?:-m\d+|-module-\d+(?:-[\w-]+)?)?\.html|mark-k\/lecture-\d{2}\.html|study-reviews\/nur\d{3}-[\w-]+\.html|adult-med-surg(?:-content-mastery)?\.html)$/;
  const resumeLink = document.querySelector('[data-study-resume]');

  function savedLesson() {
    try {
      const saved = JSON.parse(localStorage.getItem(key));
      if (saved && lesson.test(saved.path) && typeof saved.anchor === 'string'
          && typeof saved.title === 'string') return saved;
    } catch {
      // Private browsing and disabled storage leave the dashboard unchanged.
    }
    return null;
  }

  if (resumeLink) {
    const showResume = () => {
      const saved = savedLesson();
      resumeLink.hidden = !saved;
      if (!saved) return;
      const destination = new URL(saved.path, hub);
      destination.hash = saved.anchor;
      resumeLink.href = destination.href;
      resumeLink.querySelector('span').textContent = saved.section
        ? saved.title + ' · ' + saved.section
        : saved.title;
    };
    showResume();
    window.addEventListener('pageshow', showResume);
    window.addEventListener('storage', event => {
      if (event.key === key || event.key === null) showResume();
    });
    return;
  }

  if (!location.pathname.startsWith(hub.pathname) || !lesson.test(path)) return;
  const pageTitle = document.querySelector('h1')?.textContent.trim() || document.title;
  const sectionSelector = 'section[id],article[id],details[id],h2[id],h3[id],h4[id]';
  let timer, ready = false;

  function readingLocation() {
    const nearTop = Math.min(145, window.innerHeight / 4);
    let best = null;
    let closestTop = -Infinity;
    for (const section of document.querySelectorAll(sectionSelector)) {
      if (section.closest('nav,aside,[hidden]')) continue;
      const rect = section.getBoundingClientRect();
      if (!rect.height || rect.top > nearTop || rect.top < closestTop) continue;
      if (rect.bottom < nearTop && section.matches('section,article,details')) continue;
      best = section;
      closestTop = rect.top;
    }
    if (best) return best;
    try {
      return document.getElementById(decodeURIComponent(location.hash.slice(1)));
    } catch {
      return null;
    }
  }

  function save() {
    if (!ready) return;
    const point = readingLocation();
    const heading = point?.matches('h2,h3,h4') ? point :
      point?.querySelector('h2,h3,h4,summary');
    const section = heading?.textContent.trim().replace(/\s+/g, ' ').slice(0, 95) || '';
    try {
      localStorage.setItem(key, JSON.stringify({
        path, title: pageTitle.replace(/\s+/g, ' ').slice(0, 100), anchor: point?.id || '', section
      }));
    } catch {
      // Reading remains available when storage is disabled.
    }
  }

  function queueSave() {
    if (document.visibilityState !== 'visible') return;
    ready = true;
    clearTimeout(timer);
    timer = setTimeout(save, 250);
  }

  window.addEventListener('scroll', queueSave, {passive: true});
  window.addEventListener('hashchange', queueSave);
  window.addEventListener('pagehide', save);
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') save();
  });
  if (document.readyState === 'complete') queueSave();
  else window.addEventListener('load', queueSave, {once: true});
})();

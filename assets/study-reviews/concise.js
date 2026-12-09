/* Remember the last topic on this device so readers can resume it. */
(() => {
  'use strict';
  const reader = document.querySelector('.sg-reader');
  if (!reader) return;
  const cards = [...reader.querySelectorAll('.sg-topic')];
  const modules = [...reader.querySelectorAll('.sg-module')];
  const disclosure = new Map(cards.map(card => [card, card.querySelector('.sg-card')]));
  const search = reader.querySelector('[data-search]');
  const moduleFilter = reader.querySelector('[data-module-filter]');
  const focusButton = reader.querySelector('[data-focus]');
  const resume = reader.querySelector('[data-resume]');
  const expand = reader.querySelector('[data-expand]');
  const status = reader.querySelector('.sg-status');
  const storageKey = 'absn-short-topics-v1-' + reader.dataset.course;
  let saved = { last: '' };
  let focus = false;
  let position = 0;
  let matches = cards;
  let printState;
  try {
    const raw = JSON.parse(localStorage.getItem(storageKey) || '{}');
    if (raw && typeof raw === 'object') {
      saved = raw;
      saved.last = typeof raw.last === 'string' ? raw.last : '';
    }
  } catch (_) {}
  const normalize = s => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const index = new Map(cards.map(card => [card, normalize(card.querySelector('h3').textContent + ' ' + (card.querySelector('.sg-facts, .postpartum-study')?.textContent || '') + ' ' + (card.querySelector('.sg-covers')?.textContent || ''))]));
  function remember(card) {
    if (!card) return;
    saved.last = card.id;
    try { localStorage.setItem(storageKey, JSON.stringify(saved)); } catch (_) {}
    resume.hidden = false;
  }
  cards.forEach(card => {
    card.addEventListener('focusin', () => remember(card));
    disclosure.get(card)?.addEventListener('toggle', event => {
      if (event.target.open) remember(card);
    });
  });
  resume.hidden = !cards.some(card => card.id === saved.last);
  function updateStatus() {
    status.textContent = `${matches.length} matching topics`;
    reader.querySelector('[data-position]').textContent = matches.length ? `${position + 1} of ${matches.length}` : 'No matching topics';
    reader.querySelectorAll('[data-prev]').forEach(b => { b.disabled = position <= 0 || !matches.length; });
    reader.querySelectorAll('[data-next]').forEach(b => { b.disabled = position >= matches.length - 1 || !matches.length; });
  }
  function show(moveFocus = false) {
    const words = normalize(search.value.trim()).split(/\s+/).filter(Boolean);
    matches = cards.filter(card => (moduleFilter.value === 'all' || card.dataset.module === moduleFilter.value) && words.every(word => index.get(card).includes(word)));
    position = Math.max(0, Math.min(position, matches.length - 1));
    const visible = new Set(focus ? matches.slice(position, position + 1) : matches);
    cards.forEach(card => { card.hidden = !visible.has(card); });
    modules.forEach(module => {
      module.hidden = ![...module.querySelectorAll('.sg-topic')].some(card => visible.has(card));
      if (!module.hidden && (focus || words.length || moduleFilter.value !== 'all')) module.open = true;
    });
    reader.classList.toggle('sg-focus', focus);
    focusButton.setAttribute('aria-pressed', String(focus));
    focusButton.textContent = focus ? 'Show module view' : 'One topic at a time';
    reader.querySelector('.sg-pager').hidden = !focus;
    reader.querySelector('.sg-bottom').hidden = !focus || !matches.length;
    reader.querySelector('.sg-empty').hidden = !!matches.length;
    expand.hidden = focus;
    updateStatus();
    if (focus && matches[position]) {
      const current = disclosure.get(matches[position]);
      if (current) current.open = true;
      remember(matches[position]);
      if (moveFocus) matches[position].focus({ preventScroll: true });
    }
  }
  function goTo(id, moveFocus = true) {
    const card = cards.find(c => c.id === id);
    if (!card) return false;
    search.value = ''; moduleFilter.value = 'all';
    position = cards.indexOf(card);
    show(false);
    card.closest('.sg-module').open = true;
    const details = disclosure.get(card);
    if (details) details.open = true;
    remember(card);
    if (moveFocus) { card.focus({ preventScroll: true }); card.scrollIntoView({ block: 'start' }); }
    return true;
  }
  focusButton.addEventListener('click', () => {
    focus = !focus;
    position = 0;
    show();
  });
  for (const field of [search, moduleFilter]) field.addEventListener(field === search ? 'input' : 'change', () => { position = 0; show(); });
  reader.querySelectorAll('[data-next],[data-prev]').forEach(button => button.addEventListener('click', () => {
    position += button.hasAttribute('data-next') ? 1 : -1;
    show(true);
    matches[position]?.scrollIntoView({ block: 'start' });
  }));
  resume.addEventListener('click', () => goTo(saved.last));
  expand.addEventListener('click', () => {
    const visible = modules.filter(m => !m.hidden);
    const open = !visible.every(m => m.open);
    visible.forEach(m => { m.open = open; });
    expand.textContent = open ? 'Collapse all modules' : 'Expand all modules';
  });
  function revealHash() {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { return; }
    if (goTo(id)) return;
    const target = document.getElementById(id);
    if (!target) return;
    let parent = target.parentElement;
    while (parent) { if (parent.tagName === 'DETAILS') parent.open = true; parent = parent.parentElement; }
    target.scrollIntoView({ block: 'start' });
  }
  reader.querySelector('.sg-index').addEventListener('click', event => {
    const anchor = event.target.closest('a[href^="#"]');
    if (!anchor) return;
    event.preventDefault();
    history.replaceState(null, '', anchor.getAttribute('href'));
    goTo(anchor.hash.slice(1));
    reader.querySelector('.sg-index').open = false;
  });
  window.addEventListener('hashchange', revealHash);
  // Print all essentials even when one-topic mode or a search is active.
  window.addEventListener('beforeprint', () => {
    printState = [...modules, ...reader.querySelectorAll('.sg-card, .sg-visuals')].map(details => [details, details.open]);
    printState.forEach(([details]) => { details.open = true; });
  });
  window.addEventListener('afterprint', () => {
    printState?.forEach(([details, open]) => { details.open = open; });
  });
  reader.querySelector('.sg-tools').hidden = false;
  show();
  if (location.hash) revealHash();
})();

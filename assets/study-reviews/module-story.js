(() => {
  function revealHash() {
    if (!location.hash) return;
    let target;
    try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); }
    catch { return; }
    if (!target || !target.closest('.module-story')) return;
    let parent = target;
    let changed = false;
    while (parent && parent.closest('.module-story')) {
      if (parent.tagName === 'DETAILS' && !parent.open) {
        parent.open = true;
        changed = true;
      }
      parent = parent.parentElement;
    }
    if (changed) requestAnimationFrame(() => target.scrollIntoView({block:'start'}));
  }
  window.addEventListener('hashchange', revealHash);
  revealHash();
})();

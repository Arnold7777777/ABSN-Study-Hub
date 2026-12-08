(() => {
  'use strict';

  if (window.top !== window) return;
  const root = document.documentElement;
  const viewport = window.visualViewport;
  const desktop = window.matchMedia('(hover: hover) and (pointer: fine)');
  let frame = 0;

  function update() {
    frame = 0;
    const pinch = Math.max(1, viewport?.scale || 1);
    const widthRatio = window.outerWidth / window.innerWidth;
    const heightRatio = window.outerHeight / window.innerHeight;
    // Desktop browser zoom contracts both axes of the page. Using both axes
    // avoids treating a side panel or a normally narrow browser as zoom.
    const pageZoom = desktop.matches && widthRatio >= 1.12 && heightRatio >= widthRatio * .9
      ? widthRatio : 1;
    root.style.setProperty('--absn-control-scale', String(1 / (pageZoom * pinch)));

    const left = pinch > 1 ? viewport.offsetLeft : 0;
    const right = pinch > 1 ? Math.max(0, root.clientWidth - viewport.width - left) : 0;
    const bottom = pinch > 1 ? Math.max(0, window.innerHeight - viewport.height - viewport.offsetTop) : 0;
    root.style.setProperty('--absn-control-left', left + 'px');
    root.style.setProperty('--absn-control-right', right + 'px');
    root.style.setProperty('--absn-control-bottom', bottom + 'px');
  }

  function queue() {
    if (!frame) frame = requestAnimationFrame(update);
  }

  window.addEventListener('resize', queue, {passive: true});
  viewport?.addEventListener('resize', queue, {passive: true});
  viewport?.addEventListener('scroll', queue, {passive: true});
  update();
})();

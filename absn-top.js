/* Keep floating controls sized for the visible viewport at high zoom. */
(function(){
  var current=document.currentScript;
  if(!current||document.querySelector('script[data-absn-floating]'))return;
  var controls=document.createElement('script');
  controls.src=new URL('absn-floating-controls.js',current.src).href;
  controls.setAttribute('data-absn-floating','');
  document.head.appendChild(controls);
})();

/* Record the last study section locally, and expose it on the dashboard. */
(function(){
  var source=document.currentScript;
  if(!source||document.querySelector('script[data-absn-resume]'))return;
  var resume=document.createElement('script');
  resume.src=new URL('assets/study-reviews/study-resume.js',source.src).href;
  resume.setAttribute('data-absn-resume','');
  document.head.appendChild(resume);
})();

/* Load shared navigation and reading options once. */
(function(){
  var source=document.currentScript;
  if(!source||document.querySelector('script[data-absn-layout]'))return;
  var layout=document.createElement('script');
  layout.src=new URL('assets/study-reviews/study-layout.js?v=3',source.src).href;
  layout.setAttribute('data-absn-layout','');
  document.head.appendChild(layout);
})();

/* The shared study-content stylesheet also covers legacy layouts. */
(function(){
  var source=document.currentScript;
  if(!source||document.querySelector('link[data-absn-reading]'))return;
  var sheet=document.createElement('link');
  sheet.rel='stylesheet';
  sheet.href=new URL('assets/study-reviews/reading-rhythm.css',source.src).href;
  sheet.setAttribute('data-absn-reading','');
  document.head.appendChild(sheet);
})();

/* absn-top.js - the back-to-top arrow on its own, for the few pages that
   do not load absn-hidebar.js (Codex's jewel pages, the games, Recognize Cues).
   A copy of topArrow() from absn-hidebar.js; whichever runs first wins,
   because both check for #absnTopBtn. */
(function () {
  /* ---- back-to-top arrow -------------------------------------------------
     Caroline asked for an arrow at the lower right of every page that jumps
     back to the top. It sits above the study-tools launcher when that is on
     the page, appears once she has scrolled a screen down, and is 48px so a
     magnified thumb finds it. */
  function topArrow() {
    if (document.getElementById('absnTopBtn')) return;
    var st = document.createElement('style');
    st.textContent =
      '#absnTopBtn{position:fixed;right:calc(var(--absn-control-right,0px) + 12px * var(--absn-control-scale,1));bottom:calc(var(--absn-control-bottom,0px) + 12px * var(--absn-control-scale,1));z-index:2147482099;' +
      ' width:calc(52px * var(--absn-control-scale,1));height:calc(52px * var(--absn-control-scale,1));padding:0;display:inline-flex;align-items:center;justify-content:center;' +
      ' border-radius:999px;font:900 calc(24px * var(--absn-control-scale,1))/1 "Segoe UI",system-ui,sans-serif;color:#fff;cursor:pointer;' +
      ' border:1px solid rgba(255,255,255,.45);box-shadow:0 5px 18px rgba(0,0,0,.6);' +
      ' background:linear-gradient(135deg,#3b2a86,#7c4dff);' +
      ' opacity:0;transform:translateY(14px);pointer-events:none;transition:opacity .25s,transform .25s}' +
      '#absnTopBtn.absn-show{opacity:1;transform:none;pointer-events:auto}' +
      '#absnTopBtn.absn-lift{bottom:calc(var(--absn-control-bottom,0px) + 74px * var(--absn-control-scale,1))}' +
      '#absnTopBtn:hover{filter:brightness(1.15)}' +
      '#absnTopBtn:focus-visible{outline:3px solid #ffd76a;outline-offset:3px}' +
      '@media (prefers-reduced-motion:reduce){#absnTopBtn{transition:none}}' +
      '@media print{#absnTopBtn{display:none}}';
    document.head.appendChild(st);
    var b = document.createElement('button');
    b.type = 'button'; b.id = 'absnTopBtn';
    b.setAttribute('aria-label', 'Back to top'); b.title = 'Back to top';
    b.innerHTML = '&#8679;';
    b.addEventListener('click', function () {
      var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      try { window.scrollTo({ top: 0, left: 0, behavior: reduce ? 'auto' : 'smooth' }); }
      catch (e) { window.scrollTo(0, 0); }
      var h = document.querySelector('h1'); if (h && h.focus) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); }
    });
    document.body.appendChild(b);
    function paint() {
      var y = window.pageYOffset || document.documentElement.scrollTop || 0;
      var visible = y > 96;
      b.classList.toggle('absn-show', visible);
      b.tabIndex = visible ? 0 : -1;
      b.classList.toggle('absn-lift', !!document.getElementById('absnTuckBtn') || !!document.querySelector('.homebtn'));
    }
    window.addEventListener('scroll', paint, { passive: true });
    window.addEventListener('resize', paint);
    paint();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', topArrow);
  else topArrow();
})();

/* Quiz "Where this is taught" links land on an #id on a guide page. Pictures and other helpers that load
   after the first jump push the target down, so settle on it again once the page has loaded - unless she
   has already started scrolling herself (3 Dec). A target inside a closed <details> is opened first. */
(function(){
  if (window.__absnHashSettle) return; window.__absnHashSettle = true;
  var moved = false;
  ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function(ev){
    window.addEventListener(ev, function(){ moved = true; }, { once: true, passive: true });
  });
  function settle(){
    if (moved || !location.hash) return;
    var t = null;
    try { t = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) {}
    if (!t) return;
    for (var e = t; e; e = e.parentElement) if (e.tagName === 'DETAILS' && !e.open) e.open = true;
    t.scrollIntoView({ block: 'start', behavior: 'instant' });
  }
  window.addEventListener('load', function(){ settle(); setTimeout(settle, 700); setTimeout(settle, 1600); });
})();

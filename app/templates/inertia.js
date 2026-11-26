/* Inertia for the mouse wheel. Every kit inlines this file into its landing page (DESIGN.md, rule 5).
   The page still scrolls for real, so sticky stages, snap rails, anchor links and CSS scroll animations keep working.
   ponytail: hand-rolled wheel easing in place of a library. If odd cases turn up (nested scrollers inside
   transformed parents, exotic wheels), swap in a pinned, inlined copy of Lenis behind the same gates. */
(() => {
  const root = document.documentElement;
  // Not under reduced motion, and not on touch screens, which already have their own momentum.
  if (root.classList.contains('rm') || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  let target = scrollY, pos = scrollY, wrote = scrollY, last = 0, raf = 0;
  const stop = () => { cancelAnimationFrame(raf); raf = 0; };
  // Leave the wheel alone over anything that scrolls up and down by itself, or that opts out.
  const scrollsItself = el => {
    for (; el && el !== document.body && el !== root; el = el.parentElement) {
      if (el.hasAttribute('data-native-scroll')) return true;
      if (/auto|scroll/.test(getComputedStyle(el).overflowY) && el.scrollHeight > el.clientHeight) return true;
    }
    return false;
  };
  function step(now) {
    if (Math.abs(scrollY - wrote) > 2) return stop();  // something else moved the page (a link, the scrollbar): let it
    pos += (target - pos) * (1 - Math.pow(0.9, (now - last) / 16.7));  // the same glide at any frame rate
    last = now;
    if (Math.abs(target - pos) < 0.5) pos = target;
    scrollTo({ top: pos, behavior: 'instant' });  // instant, or CSS smooth scrolling would ease it a second time
    wrote = scrollY;
    raf = pos === target ? 0 : requestAnimationFrame(step);
  }
  addEventListener('wheel', e => {
    // ctrl+wheel is zoom; a sideways wheel belongs to a row; a handler that already took the event keeps it
    if (e.ctrlKey || e.defaultPrevented || Math.abs(e.deltaX) > Math.abs(e.deltaY) || scrollsItself(e.target)) return;
    e.preventDefault();
    if (!raf) { pos = target = wrote = scrollY; last = performance.now(); }
    const lines = e.deltaMode === 1 ? 40 : e.deltaMode === 2 ? innerHeight : 1;
    target = Math.max(0, Math.min(root.scrollHeight - innerHeight, target + e.deltaY * lines));
    raf ||= requestAnimationFrame(step);
  }, { passive: false });
  // Keys and clicks scroll natively (arrows, space, anchor links): get out of their way at once.
  addEventListener('keydown', stop);
  addEventListener('pointerdown', stop);
})();

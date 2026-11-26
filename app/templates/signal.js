/* Signal landing page. The page is complete without this file; it adds two things:
   reveals as you scroll, and the lines section walking sideways in steps while it is pinned. */
(() => {
  const all = (s, el = document) => [...el.querySelectorAll(s)];
  const rm = document.documentElement.classList.contains('rm');

  // Things settle into place the first time they come into view.
  const io = new IntersectionObserver(seen => seen.forEach(x => {
    if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); }
  }), { rootMargin: '0px 0px -8% 0px' });
  all('[data-r]').forEach(el => io.observe(el));

  // The lines. Pinned (a desktop, see the media query in signal.css) the section is a tall block with a sticky
  // stage, and how far the page has scrolled through it picks a step. Otherwise it is a row you swipe.
  const sec = document.querySelector('.lines');
  if (!sec) return;
  const pin = sec.querySelector('.pin'), rail = sec.querySelector('.rail'), stops = all('.stop', sec), dots = all('.pager a', sec);
  const pinned = () => getComputedStyle(pin).position === 'sticky';
  const room = () => sec.offsetHeight - innerHeight;  // how far the page scrolls while the section is pinned
  const stride = () => stops[1].offsetLeft - stops[0].offsetLeft;
  let at = -1;
  function show(i) {
    if (i === at) return;
    at = i;
    sec.style.setProperty('--i', i);  // one short eased move per step: the transition is on .track
    dots.forEach((dot, k) => k === i ? dot.setAttribute('aria-current', 'true') : dot.removeAttribute('aria-current'));
  }
  function read() {
    if (!pinned()) return show(Math.round(rail.scrollLeft / stride()));
    const p = Math.min(1, Math.max(0, -sec.getBoundingClientRect().top / room()));
    sec.style.setProperty('--p', p.toFixed(4));  // the thin rail answers every bit of scroll
    show(Math.min(stops.length - 1, Math.floor(p * stops.length)));
  }
  function go(i) {
    i = Math.max(0, Math.min(stops.length - 1, i));
    const behavior = rm ? 'auto' : 'smooth';
    if (pinned()) scrollTo({ top: scrollY + sec.getBoundingClientRect().top + room() * (i + .5) / stops.length, behavior });
    else rail.scrollTo({ left: i * stride(), behavior });
  }
  addEventListener('scroll', read, { passive: true });
  addEventListener('resize', read);
  rail.addEventListener('scroll', read, { passive: true });
  read();
  // A link to a line. Pinned, there is no row to scroll, so scroll the page to that step instead.
  addEventListener('click', e => {
    const a = e.target.closest('a[href^="#line-"]');
    if (a && pinned()) { e.preventDefault(); go(a.hash.slice(6) - 1); }
  });
  rail.addEventListener('keydown', e => {
    const dir = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (dir) { e.preventDefault(); go(at + dir); }
  });
})();

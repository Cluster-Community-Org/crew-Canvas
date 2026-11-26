// Enhancements only, shared by the kits built on kit_base.py. With no scripts (stage thumbnails) the page is already complete.
// A page needs: .up pieces, a .feat section holding .rail, .pager buttons and .feat-bar i, .rv-t .w words, #menu, .nav-l links, .join-f and .join-ok.
// A .follow object inside a .st is optional.
(() => {
  const rm = document.documentElement.classList.contains('rm');
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];

  // Scroll reveals: a piece settles into place the first time it comes into view.
  const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px' });
  $$('.up').forEach(el => seen.observe(el));

  // The sideways row. Wide screens pin it and walk one pane per step of scrolling; phones and reduced motion swipe it.
  const feat = $('.feat'), rail = $('.rail'), cards = [...rail.children], dots = $$('.pager button'), bar = $('.feat-bar i'), words = $$('.rv-t .w');
  const wide = matchMedia('(min-width: 900px) and (min-height: 720px)');
  const pinned = () => !rm && wide.matches;
  const stride = () => cards[1].offsetLeft - cards[0].offsetLeft;
  let at = -1, queued = false;
  const show = i => {
    if (pinned()) { // the last pane stops flush with the right margin instead of leaving a gap
      const last = cards[cards.length - 1];
      rail.style.setProperty('--x', -Math.min(i * stride(), last.offsetLeft + last.offsetWidth + cards[0].offsetLeft - rail.clientWidth) + 'px');
    }
    if (i === at) return;
    at = i;
    cards.forEach((c, n) => c.classList.toggle('on', n === i));
    dots.forEach((b, n) => b.setAttribute('aria-current', n === i));
  };
  const step = i => { // a dot or an arrow key asks for pane i
    i = Math.max(0, Math.min(cards.length - 1, i));
    if (pinned()) scrollTo({ top: scrollY + feat.getBoundingClientRect().top + (i + .5) / cards.length * (feat.offsetHeight - innerHeight), behavior: 'smooth' });
    else rail.scrollTo({ left: i * stride(), behavior: rm ? 'auto' : 'smooth' });
  };
  const tick = () => {
    queued = false;
    const line = innerHeight * .72; // the tagline lights up word by word as it crosses this line
    words.forEach(w => w.classList.toggle('on', w.getBoundingClientRect().top < line));
    if (!pinned()) return;
    const p = Math.max(0, Math.min(1, -feat.getBoundingClientRect().top / (feat.offsetHeight - innerHeight)));
    bar.style.transform = `scaleX(${p})`;
    show(Math.min(cards.length - 1, Math.floor(p * cards.length)));
  };
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(tick); } };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', ask);
  wide.addEventListener('change', () => { rail.scrollLeft = 0; at = -1; show(0); ask(); });
  rail.addEventListener('scroll', () => {
    if (pinned()) return;
    const max = rail.scrollWidth - rail.clientWidth;
    bar.style.transform = `scaleX(${max ? rail.scrollLeft / max : 0})`;
    show(Math.round(rail.scrollLeft / stride()));
  }, { passive: true });
  rail.addEventListener('keydown', e => { const k = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (k) { e.preventDefault(); step(at + k); } });
  dots.forEach((b, i) => b.addEventListener('click', () => step(i)));
  show(0);
  tick();

  // The follower: the brand's object on a stage (Glass's lens, Minimal's mark) goes after the pointer across its section,
  // and home again when the pointer leaves. A tap moves it too. The script only sets --dx and --dy; the stylesheet does the moving.
  if (!rm) $$('.follow').forEach(obj => {
    const st = obj.parentElement, zone = obj.closest('section');
    const follow = e => {
      const box = st.getBoundingClientRect(), rx = obj.offsetWidth / 2, ry = obj.offsetHeight / 2;
      const x = Math.max(rx * .5, Math.min(box.width - rx * .5, e.clientX - box.left)), y = Math.max(ry * .5, Math.min(box.height - ry * .5, e.clientY - box.top));
      st.style.setProperty('--dx', x - obj.offsetLeft - rx + 'px');
      st.style.setProperty('--dy', y - obj.offsetTop - ry + 'px');
    };
    zone.addEventListener('pointermove', follow);
    zone.addEventListener('pointerdown', follow);
    zone.addEventListener('pointerleave', () => { st.style.removeProperty('--dx'); st.style.removeProperty('--dy'); });
  });

  $$('.nav-l a').forEach(a => a.addEventListener('click', () => { $('#menu').checked = false; }));
  $('.join-f').addEventListener('submit', e => {
    e.preventDefault();
    $('.join-ok').textContent = 'You are on the list. This demo page stored nothing.';
  });
})();

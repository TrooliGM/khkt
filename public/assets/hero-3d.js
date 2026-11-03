/* Pointer/keyboard enhancements for the existing homepage only; no service requests. */
(() => {
  const art = document.querySelector('.bee-hero-3d');
  if (!art) return;
  const hero = art.closest('.hero');
  const compass = art.querySelector('.bee-compass');
  const needle = art.querySelector('.bee-compass-needle > span');
  const toggle = art.querySelector('.bee-motion-toggle');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const fine = matchMedia('(hover: hover) and (pointer: fine)');
  let paused = false, frame = 0, bounds;
  function resetTilt() {
    cancelAnimationFrame(frame); frame = 0;
    art.style.setProperty('--bee-tilt-x', '0deg');
    art.style.setProperty('--bee-tilt-y', '0deg');
  }
  function syncMotion() {
    art.toggleAttribute('data-motion-paused', paused);
    toggle.disabled = reduced.matches;
    toggle.setAttribute('aria-pressed', String(paused));
    toggle.textContent = reduced.matches ? 'Đã giảm chuyển động' : paused ? 'Tiếp tục chuyển động' : 'Tạm dừng chuyển động';
    if (reduced.matches || paused) {
      resetTilt(); compass.removeAttribute('data-spinning');
    }
  }
  hero.addEventListener('pointerenter', () => { bounds = hero.getBoundingClientRect(); });
  hero.addEventListener('pointermove', event => {
    if (event.pointerType !== 'mouse' || !fine.matches || reduced.matches || paused) return;
    bounds ||= hero.getBoundingClientRect();
    const x = Math.max(-1, Math.min(1, (event.clientX - bounds.left) / bounds.width * 2 - 1));
    const y = Math.max(-1, Math.min(1, (event.clientY - bounds.top) / bounds.height * 2 - 1));
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      art.style.setProperty('--bee-tilt-x', `${(-y * 10).toFixed(2)}deg`);
      art.style.setProperty('--bee-tilt-y', `${(x * 13).toFixed(2)}deg`);
      frame = 0;
    });
  }, {passive: true});
  hero.addEventListener('pointerleave', resetTilt);
  hero.addEventListener('pointercancel', resetTilt);
  addEventListener('blur', resetTilt);
  addEventListener('resize', () => { bounds = null; resetTilt(); }, {passive: true});
  addEventListener('scroll', () => { bounds = null; }, {passive: true});
  // A native button provides Enter/Space activation; rapid clicks do not restart a turn.
  compass.addEventListener('click', () => {
    if (reduced.matches || paused || compass.hasAttribute('data-spinning')) return;
    compass.setAttribute('data-spinning', '');
  });
  for (const event of ['animationend', 'animationcancel']) needle.addEventListener(event, () => compass.removeAttribute('data-spinning'));
  toggle.addEventListener('click', () => { paused = !paused; syncMotion(); });
  reduced.addEventListener('change', syncMotion);
  fine.addEventListener('change', resetTilt);
  syncMotion();
})();

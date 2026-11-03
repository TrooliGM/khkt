/* Adapted from the approved bee-3d-reference.html: one tilted world, native compass
 * activation, original 1.6s needle keyframes. Demo navigation/modal are excluded. */
(() => {
  const root = document.querySelector('.bee-reference-hero');
  if (!root) return;
  const stage = root.querySelector('.bee-reference-scene');
  const world = root.querySelector('.bee-ref-world');
  const compass = root.querySelector('.bee-ref-compass');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let frame = 0, bounds;
  const reset = () => {
    cancelAnimationFrame(frame);
    world.style.setProperty('--rx', '0deg');
    world.style.setProperty('--ry', '0deg');
  };
  function sync() {
    if (reduced.matches) { reset(); compass.classList.remove('spinning'); }
  }
  stage.addEventListener('pointerenter', () => { bounds = stage.getBoundingClientRect(); });
  stage.addEventListener('pointermove', event => {
    if (event.pointerType === 'touch' || reduced.matches) return;
    bounds ||= stage.getBoundingClientRect();
    const x = (event.clientX - bounds.left) / bounds.width - .5;
    const y = (event.clientY - bounds.top) / bounds.height - .5;
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      world.style.setProperty('--rx', (-y * 20).toFixed(2) + 'deg');
      world.style.setProperty('--ry', (x * 26).toFixed(2) + 'deg');
    });
  }, {passive:true});
  for (const name of ['pointerleave', 'pointercancel']) stage.addEventListener(name, reset);
  addEventListener('blur', reset);
  addEventListener('resize', () => { bounds = null; reset(); }, {passive:true});
  addEventListener('scroll', () => { bounds = null; }, {passive:true});
  compass.addEventListener('click', () => {
    if (reduced.matches) return;
    compass.classList.remove('spinning');
    void compass.offsetWidth;
    compass.classList.add('spinning');
  });
  compass.addEventListener('animationend', event => {
    if (event.animationName === 'beeCompassSpin') compass.classList.remove('spinning');
  });
  reduced.addEventListener('change', sync);
  sync();
})();

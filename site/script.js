// Hero video: pick the crop that suits the screen; skip it for reduced motion or data saver.
const hero = document.getElementById('hero-video');
const toggle = document.getElementById('hero-toggle');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches || navigator.connection?.saveData;
const label = () => { toggle.textContent = hero.paused ? 'Play video' : 'Pause video'; };
let userPaused = calm;
const load = () => {
  hero.src = matchMedia('(max-aspect-ratio: 1/1)').matches ? 'video/hero-tall.mp4' : 'video/hero-wide.mp4';
};
hero.addEventListener('playing', () => hero.classList.add('on'));
hero.addEventListener('play', label);
hero.addEventListener('pause', label);
toggle.hidden = false;
if (calm) label();
else { load(); hero.play().catch(label); }
toggle.addEventListener('click', () => {
  if (!hero.src) load();
  userPaused = !hero.paused;
  if (hero.paused) hero.play().catch(label); else hero.pause();
});
new IntersectionObserver(([e]) => {
  if (!hero.src || userPaused) return;
  if (e.isIntersecting) hero.play().catch(() => {}); else hero.pause();
}).observe(hero);

// Panorama: drag with a mouse; touch, wheel and arrow keys use native scrolling.
const pano = document.getElementById('pano');
let from = null;
pano.addEventListener('pointerdown', e => {
  if (e.pointerType !== 'mouse' || e.button) return;
  from = { x: e.clientX, left: pano.scrollLeft };
  pano.setPointerCapture(e.pointerId);
});
pano.addEventListener('pointermove', e => { if (from) pano.scrollLeft = from.left - (e.clientX - from.x); });
for (const t of ['pointerup', 'pointercancel']) pano.addEventListener(t, () => { from = null; });

// Pinned panorama: the stage sticks while scrolling down moves the view sideways.
// It always takes at least 1.3 screens of scrolling, so wide screens do not rush past it.
// If the visitor drags or swipes it instead, the page scroll follows so the two never disagree.
const track = document.getElementById('pano-track');
const stage = track.firstElementChild;
const still = matchMedia('(prefers-reduced-motion: reduce)');
const travel = () => pano.scrollWidth - pano.clientWidth;
const distance = () => Math.max(travel(), innerHeight * 1.3);
const start = () => track.getBoundingClientRect().top + scrollY;
let expected = 0;
const follow = () => {
  if (!track.classList.contains('pinned') || from) return;
  const left = Math.min(Math.max((scrollY - start()) / distance(), 0), 1) * travel();
  if (Math.abs(left - pano.scrollLeft) < 1) return;
  pano.scrollLeft = left;
  expected = pano.scrollLeft;
};
const measure = () => {
  track.classList.toggle('pinned', !still.matches);
  document.getElementById('pano-hint').textContent = still.matches
    ? 'Drag or scroll sideways to look around' : 'Keep scrolling to cross the valley, or drag it';
  track.style.height = still.matches ? '' : `${stage.offsetHeight + distance()}px`;
  follow();
};
pano.addEventListener('scroll', () => {
  if (!track.classList.contains('pinned') || Math.abs(pano.scrollLeft - expected) < 2) return;
  expected = pano.scrollLeft;
  scrollTo({ top: start() + pano.scrollLeft / travel() * distance(), behavior: 'instant' });
}, { passive: true });
addEventListener('scroll', follow, { passive: true });
addEventListener('resize', measure);
still.addEventListener('change', measure);
measure();

// Photo viewer
const viewer = document.getElementById('viewer');
const big = viewer.querySelector('img');
const shots = [...document.querySelectorAll('.shot')];
let at = 0;
const show = i => {
  at = (i + shots.length) % shots.length;
  big.src = shots[at].href;
  big.alt = shots[at].querySelector('img').alt;
};
shots.forEach((a, i) => a.addEventListener('click', e => {
  if (e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault(); show(i); viewer.showModal();
}));
viewer.addEventListener('click', e => {
  if (e.target.dataset.step) show(at + Number(e.target.dataset.step));
  else if ('close' in e.target.dataset || e.target === viewer) viewer.close();
});
viewer.addEventListener('keydown', e => {
  if (e.key === 'ArrowLeft') show(at - 1);
  if (e.key === 'ArrowRight') show(at + 1);
});

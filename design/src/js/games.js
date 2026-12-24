/* The games stage: one game at a time, its picture, its words and its links. Pick with its bead on the hero's strand (the
   page moves down to it), its dot under the words, a swipe, or the arrow keys on the dots. Each picture is built from the
   last one's dots by morph.js, or simply fades in where there is no morph. */
(() => {
  const L = window.LAB, box = document.querySelector(".games");
  if (!box) return;
  const SWIPE = 40; // px of sideways travel that counts as a swipe, if it is also more than the travel up or down
  const SEEN = 0.5; // how much of the stage is on screen when the first picture forms and the strand's big name steps aside
  const KEYS = { ArrowRight: 1, ArrowLeft: -1 };
  const stage = box.querySelector(".games__stage"), dots = [...box.querySelectorAll(".games__dots button")];
  const arts = [...box.querySelectorAll(".games__art")], cards = [...box.querySelectorAll(".games__card")];
  const names = [...document.querySelectorAll('.helix__names a[href="#games"]')];
  let on = 0, shown = -1; // the game picked; the one whose picture is up or on its way

  const only = (list, k) => list.forEach((el, i) => el.classList.toggle("is-on", i === k));
  const mark = () => { only(cards, on); dots.forEach((b, i) => b.setAttribute("aria-pressed", i === on)); };
  function pick(k) {
    on = (k + dots.length) % dots.length;
    mark();
    if (on === shown) return;
    const mine = shown = on, show = () => { if (shown === mine) only(arts, mine); };
    if (!L.morph) { show(); return; }
    only(arts, -1);
    L.morph.play(arts[mine].querySelector("img"), arts[mine], show, L.hue(names[mine].dataset.bead));
  }

  names.forEach((a, i) => a.addEventListener("click", (e) => {
    e.preventDefault(); pick(i); box.scrollIntoView();
    cards[i].focus({ preventScroll: true }); // so Tab goes on to Play, not to the next bead back up the page
  }));
  dots.forEach((b, i) => {
    b.addEventListener("click", () => pick(i));
    b.addEventListener("keydown", (e) => { if (KEYS[e.key]) { e.preventDefault(); pick(on + KEYS[e.key]); dots[on].focus(); } });
  });
  let from = null; // where one finger went down; null while there are two, as in a pinch
  stage.addEventListener("touchstart", (e) => { from = e.touches.length === 1 ? e.touches[0] : null; }, { passive: true });
  stage.addEventListener("touchend", (e) => {
    if (!from) return;
    const to = e.changedTouches[0], dx = to.clientX - from.clientX, dy = to.clientY - from.clientY;
    from = null;
    if (Math.abs(dx) > Math.max(SWIPE, Math.abs(dy))) pick(on + (dx < 0 ? 1 : -1));
  }, { passive: true });
  mark();
  // scrolling down without picking: the strand pours into the first game's picture as the stage comes into view
  new IntersectionObserver(([e]) => {
    document.body.classList.toggle("is-playing", e.isIntersecting); // hero.css: over the picture, the strand's name would read as this game's
    if (e.isIntersecting && shown < 0) pick(on);
  }, { threshold: SEEN }).observe(stage);
})();

/* The games stage: one game at a time, its picture, its words and its links. Pick with its bead on the hero's strand (the
   page moves down to it), its small picture in the row under the words, a swipe, or the arrow keys on the row. Each picture is built from the
   last one's dots by morph.js, or simply fades in where there is no morph. Scrolling away takes it
   apart again: its dots go on to the next section, or back up to the strand. */
(() => {
  const L = window.LAB, box = document.querySelector(".games");
  if (!box) return;
  const SWIPE = 40; // px of sideways travel that counts as a swipe, if it is also more than the travel up or down
  const SEEN = 0.5; // how much of the stage is on screen when the first picture forms and the strand's big name steps aside
  // screens the page has moved from where the stage holds still: where the picture starts to come apart, and where it has gone.
  // Below, it starts a little before the stage lets go, so the dots set off while the picture is still in full view
  const LEAVE = { up: [0.15, 0.7], down: [-0.12, 0.5] };
  const KEYS = { ArrowRight: 1, ArrowLeft: -1 };
  const stage = box.querySelector(".games__stage"), dots = [...box.querySelectorAll(".games__dots button")];
  const arts = [...box.querySelectorAll(".games__art")], cards = [...box.querySelectorAll(".games__card")];
  const names = [...document.querySelectorAll('.helix__names a[href="#games"]')];
  let on = 0, shown = -1; // the game picked; the one whose picture is up or on its way

  const only = (list, k) => list.forEach((el, i) => el.classList.toggle("is-on", i === k));
  const mark = () => { only(cards, on); dots.forEach((b, i) => b.setAttribute("aria-pressed", i === on)); };
  function pick(k) {
    const was = on;
    on = (k + dots.length) % dots.length;
    mark();
    if (on !== was && L.hush) L.hush(); // share.js: what it said was about the game before
    if (on === shown) return;
    const mine = shown = on, show = (up = true) => { if (shown === mine) only(arts, up ? mine : -1); };
    if (!L.morph) { show(true); return; }
    only(arts, -1);
    L.morph.play(arts[mine].querySelector("img"), arts[mine], show, L.hue(names[mine].dataset.bead), dots[mine].querySelector("img"));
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

  const next = document.querySelector(".chapter"), motif = next && next.querySelector(".chapter__motif");
  function leave() {
    const r = box.getBoundingClientRect(), pin = parseFloat(getComputedStyle(stage).top), below = pin + stage.offsetHeight - r.bottom; // px past the hold
    const side = r.top > pin ? "up" : "down", [start, end] = LEAVE[side], far = (side === "up" ? r.top - pin : below) / innerHeight;
    // the next tool's shape, where it will be once the stage has let go
    const place = () => { const m = motif.getBoundingClientRect(); return { left: m.left, top: m.top + Math.min(0, below), width: m.width, height: m.height, cls: L.hue(next.dataset.stop) }; };
    L.morph.leave(side, Math.min(1, Math.max(0, (far - start) / (end - start))), side === "down" && motif ? place : null);
  }
  if (L.morph) { addEventListener("scroll", leave, { passive: true }); addEventListener("resize", leave); leave(); }
})();

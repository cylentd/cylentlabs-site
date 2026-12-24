/* The strand as a way to pick. Each name in the hero's list becomes a small bead that turns with its strand (helix.js);
   the open one swells into its picture and has its name written large. Pointing at a bead opens it and stops the strand,
   and a press on a bead that travels is a flick of the strand under it, not a pick, so a flick runs through them like a
   wheel. beads.js draws them; the links stay links, for the keyboard and screen readers. Until the beads' pictures have
   loaded, and if they never do, the names stay as plain text under the strand. */
(() => {
  const L = window.LAB, hero = document.querySelector(".hero"), box = document.querySelector(".helix");
  const nav = document.querySelector(".helix__names"), big = document.querySelector(".hero__now");
  if (!nav || !big || !L.helix || !L.beads) return;
  const SPRING = 210, DRAG = 21; // the opening bead's swell: about a third of a second, just past full size and back
  const BORN = 0.45; // s for a bead to appear on load, once the strand has drawn itself down to it
  const FAR = 0.7, NEAR = 1.1; // a resting bead's size at the back and at the front, of --bead-rest
  const ROOM = 1.3; // of the helix's own size: what the canvases cover, so no bead is cut off
  const SLIP = 8; // px of travel that turns a press into a drag
  const FAST = 0.8; // rad/s above which names change without a fade
  const RISE = { frames: [{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }], timing: { duration: 320, easing: "ease-out" } };
  const css = getComputedStyle(document.documentElement), token = (n) => css.getPropertyValue(n).trim();
  const calm = L.helix.calm, start = performance.now();
  const beads = L.helix.places.map((p) => ({ a: nav.querySelector(`[data-bead="${p.id}"]`), at: p.at, hue: token(`--hue-${p.id}`), open: 0, rush: 0, ball: null }));
  let x0 = 0, y0 = 0, end = 0, laid = false, rest = 0, wide = 0; // the box's place on the page, and its foot; a bead's two sizes, px

  // moves every bead to its place on the turning strand; returns the ones at the back, which hide the dots behind them
  function place(dt) {
    const age = (performance.now() - start) / 1000; // magic-ok: ms in a second
    beads.forEach((b, k) => {
      const s = L.helix.spot(k), to = k === L.helix.on() ? 1 : 0, near = (s.near + 1) / 2;
      if (calm) b.open = to;
      else { b.rush += ((to - b.open) * SPRING - b.rush * DRAG) * dt; b.open += b.rush * dt; }
      const born = calm ? 1 : Math.max(0, Math.min(1, (age - b.at * L.field.POUR) / BORN)), grown = 1 - (1 - born) ** 3; // magic-ok: ease-out, cubic
      const across = rest * (FAR + (NEAR - FAR) * near) * (1 - b.open) + wide * b.open;
      b.ball = { x: s.x, y: s.y, deep: s.deep, near, open: b.open, r: Math.max(0, (grown * across) / 2) };
      if (L.beads.ready) b.a.style.transform = `translate(${(s.x - x0).toFixed(1)}px, ${(s.y - y0).toFixed(1)}px) translate(-50%, -50%)`;
    });
    const balls = beads.map((b) => b.ball);
    if (calm || scrollY < end) L.beads.draw(balls); // scrolled away, they cost nothing; a still strand is drawn once, wherever the page is
    return L.beads.ready ? balls.filter(L.beads.behind) : [];
  }
  function layout() {
    const r = box.getBoundingClientRect(), { x, y, radius, length } = L.helix.size();
    x0 = r.left; y0 = r.top + scrollY; end = y0 + r.height;
    rest = parseFloat(token("--bead-rest")); wide = parseFloat(token("--bead-open"));
    const w = Math.ceil(radius * 2 * ROOM + wide), h = Math.ceil(length * ROOM + wide);
    L.beads.layout({ x: Math.floor(x - w / 2), y: Math.floor(y - h / 2), w, h }, { x: x0, y: y0 });
    laid = true; place(0);
  }
  function opened(k) {
    const { a } = beads[k];
    beads.forEach((b) => b.a.classList.toggle("is-reading", b.a === a));
    big.replaceChildren(...[...a.childNodes].map((n) => n.cloneNode(true)));
    big.href = a.getAttribute("href"); big.style.setProperty("--hue", `var(--hue-${L.helix.places[k].id})`);
    if (calm) { if (laid) place(0); return; }
    if (Math.abs(L.helixState().spin) < FAST) big.animate(RISE.frames, RISE.timing);
  }
  L.helix.wheel = { layout, place, opened };
  opened(L.helix.on());

  document.body.insertBefore(L.beads.back, document.getElementById("field")); box.insertBefore(L.beads.fore, nav);
  L.beads.setup(beads.map(({ a, hue }) => ({ sign: a.dataset.sign, pic: a.dataset.pic, hue })), token("--bg")).then(
    () => { box.classList.add("is-placed"); if (laid) place(0); },
    (e) => console.error("beads:", e),
  ).finally(() => box.classList.remove("js-wait"));

  beads.forEach(({ a }, k) => {
    for (const n of ["pointerenter", "focus"]) a.addEventListener(n, () => L.helix.pin(k));
    for (const n of ["pointerleave", "blur"]) a.addEventListener(n, L.helix.letGo);
  });
  big.addEventListener("pointerenter", () => L.helix.pin());
  big.addEventListener("pointerleave", L.helix.letGo);
  big.addEventListener("click", (e) => { e.preventDefault(); beads[L.helix.on()].a.click(); });

  if (calm) return;
  // The rest of a press is heard on the window: a quick drag has left the bead before its first move arrives.
  let from = null; // the press that began on a bead: where, on what, whose, and whether it has become a drag
  nav.addEventListener("dragstart", (e) => e.preventDefault());
  nav.addEventListener("pointerdown", (e) => { from = e.button ? null : { x: e.clientX, el: e.target, id: e.pointerId, slid: false }; });
  addEventListener("pointermove", (e) => {
    if (!from || e.pointerId !== from.id) return;
    if (!e.buttons && !from.slid) { from = null; return; } // it was let go where the page could not hear it
    if (!from.slid && Math.abs(e.clientX - from.x) > SLIP) { from.slid = true; L.helix.grab(e, from.el); }
    else if (from.slid) L.helix.drag(e);
  }, { passive: true });
  for (const n of ["pointerup", "pointercancel"]) addEventListener(n, (e) => {
    if (!from || e.pointerId !== from.id) return;
    if (!from.slid) { from = null; return; }
    L.helix.release(e);
    const was = from; // the browser may send a click straight after this; once it has had its turn, clicks are picks again
    setTimeout(() => { if (from === was) from = null; });
  });
  nav.addEventListener("click", (e) => { if (from && from.slid) { e.preventDefault(); e.stopPropagation(); } from = null; }, true);
})();

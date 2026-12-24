/* The ending: the stardust falls into a black hole. A thin disc turns around it, the inside faster than the edge; light from
   the disc's far side bends up over the hole, and a fainter copy under it. It answers the scroll: seen from above as it
   comes up the screen and edge on once it is level with your eye, turned on or back by the scrolling itself, and the
   background dust bends round it as it passes. Lengths are in the hole's own radii unless they say px. */
window.LAB = window.LAB || {};
(() => {
  const L = window.LAB, sky = document.querySelector(".foot__sky");
  if (!sky || !L.shapes) return;
  const TAU = Math.PI * 2, SEED = 29, DUST = 0.16; // DUST: of the page's own dots, the share left as background dust, as in the hero
  const WIDE = 0.1, WIDE_PHONE = 0.155, TALL = 0.217, MIDDLE = 0.52; // the hole's radius, of its box's width, and at most of its height; its middle, down the box
  const INNER = 1.4, OUTER = 5.2, CROWD = 2.1; // the disc's edges, and how strongly its grains crowd to the inner one
  const RING = 1.03, RING_WIDE = 0.035, THICK = 0.012; // the thin ring of light at the hole's edge, its spread, and the disc's
  // what each grain is: the disc; the ring; the copy underneath; or extra light on the arch, kept close in
  const DISC = 0, EDGE = 1, UNDER = 2, ARCH = 3;
  const EDGES = 0.07, UNDERS = 0.14, ARCHES = 0.42, CLOSE = 0.34; // running shares of the grains, in that order; how far out the arch's reach
  const BEND = 0.72, BEND_DUST = 1.25; // how hard light from behind is bent; the ring the background dust is pushed out to
  const LEVEL = 0.1, ABOVE = 0.5, EYE = 0.5; // how open the disc looks edge on and from above; where on the screen it is edge on
  const LEAN = -0.14, LEAN_MORE = -0.16; // rad: the disc's lean, and what being seen from above adds
  const SPEED = 0.95, STIR = 0.0012, STIR_MAX = 60; // rad a field second at the inner edge; rad a px scrolled, and the most px one frame counts
  const LIGHT = 4.7, FRONT = 0.8; // radii a field second the light spreads out on arrival; how soft its front is
  const AWAY = 0.5, STEP_MAX = 0.05; // s without a step means the page was elsewhere, so it lights up afresh; the longest step in s
  const GRAIN = 0.62, GRAIN_PHONE = 0.5, VARY = [0.65, 0.5], SHRINK = 0.35; // dot scales: a grain, how they vary, how much finer at the outer edge
  const BEAM = 0.5, BEAM_RING = 0.2, HOT = 1.25, COOLS = 0.62; // the side turning toward you is brighter; brightness at the inner edge, and what it loses by the outer
  const SIZE = [0.45, 0.6, 1.35], LEVELS = [0.62, 1.05]; // a grain's size by brightness: least, gain, most; where it steps up a level
  const HIDE = 0.25, FADE = 2.5, FAINT = 0.7; // bent light is hidden this near the disc's ends, and how fast it fades in from there; the copy's strength
  const WHITE = 0.16, GOLD = 0.5, MIX = 0.12, SOME = 0.55, MOST = 0.7; // of the way out: white-hot, then gold, then ember, blended
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  let kind, rad, ang, rate, lift, size, homeX, homeY, dust = [0, 0], r = 0, x = 0, y = 0; // the hole on the page, px
  let turn = 0, born = 0, last = -Infinity, seen = 0, lean = LEAN;
  L.hole = { at: () => ({ x, y, r, lean }) }; // read-only, for tests and the browser checks

  function lay(P, c, rnd, i) {
    const bell = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(rnd() * TAU);
    const share = rnd(), out = Math.pow(rnd(), CROWD), heat = out + bell() * MIX;
    L.claim(P, i);
    kind[i] = share < EDGES ? EDGE : share < UNDERS ? UNDER : share < ARCHES ? ARCH : DISC;
    rad[i] = kind[i] === EDGE ? RING + Math.abs(bell()) * RING_WIDE : INNER + (OUTER - INNER) * out * (kind[i] === ARCH ? CLOSE : 1);
    rate[i] = Math.pow(INNER / rad[i], 3 / 2); // magic-ok: Kepler: the further out, the slower round
    ang[i] = rnd() * TAU; lift[i] = bell() * THICK * (1 + out * 2);
    const gold = L.hue("tcg");
    P.cls[i] = kind[i] === EDGE || heat < WHITE ? 0 : heat < GOLD ? (rnd() < SOME ? gold : 0) : rnd() < MOST ? L.hue("gridblaze") : gold;
    size[i] = (c.small ? GRAIN_PHONE : GRAIN) * (VARY[0] + VARY[1] * rnd()) * (1 - SHRINK * out);
    P.ord[i] = rnd(); P.fast[i] = kind[i] >= UNDER ? 1 : 0; // quick, so a jump back is over before it shows
  }

  // grain i, in radii from the hole's middle before the disc leans, and how strongly it shows
  const spot = { u: 0, v: 0, show: 1, side: 0 };
  function place(i, open) {
    const far = rad[i], bent = kind[i] >= UNDER, round = ang[i] + turn * rate[i];
    // the arch and the copy stay behind the hole: at one end of the half turn they jump back, unseen, to the other
    const th = bent ? Math.PI + round - Math.floor(round / Math.PI) * Math.PI : round, u = far * Math.cos(th), deep = far * Math.sin(th); // deep: toward you
    spot.side = Math.cos(th); spot.show = 1; spot.u = u;
    if (kind[i] === EDGE) { spot.v = deep; return; }
    spot.v = deep * open + lift[i] * far;
    if (deep >= 0) return;
    // behind the hole: a lens shows it twice, pushed outward above, and small and turned over below
    const from = Math.hypot(u, spot.v) || 1, reach = Math.sqrt(from * from - 4 * BEND * deep); // magic-ok: the lens equation
    const push = (kind[i] === UNDER ? from - reach : from + reach) / 2 / from;
    spot.u *= push; spot.v *= push;
    if (bent) spot.show = clamp((-deep / far - HIDE) * FADE, 0, 1) * (kind[i] === UNDER ? FAINT : 1);
    if (kind[i] === UNDER && Math.hypot(spot.u, spot.v) < RING) spot.show = 0;
  }

  // the background dust, each dot pushed out from its own place by the same lens, wherever the hole is on screen
  function bend(P, i) {
    const dx = homeX[i] * P.w - x, dy = homeY[i] * P.h - (y - scrollY), from = Math.hypot(dx, dy) || 1, ring = 2 * BEND_DUST * r;
    const push = (from + Math.sqrt(from * from + ring * ring)) / 2 / from;
    P.tx[i] = x + dx * push; P.ty[i] = y - scrollY + dy * push;
  }

  L.shapes.foot = {
    fine: true, // it takes the helix's extra grains
    init(P, c) {
      const rnd = L.rng(SEED), base = P.base || P.n, n = c.sw ? Math.floor(base * DUST) : P.n, list = () => new Float32Array(P.n);
      dust = [n === P.n ? 0 : base - n, n === P.n ? n : base];
      kind = new Uint8Array(P.n); [rad, ang, rate, lift, size, homeX, homeY] = Array.from({ length: 7 }, list); // magic-ok: one list each
      r = Math.min(c.sw * (c.small ? WIDE_PHONE : WIDE), c.sh * TALL); x = c.sx + c.sw / 2; y = c.sy + c.sh * MIDDLE;
      sky.style.setProperty("--hole", `${r}px`); // chapters.css: the glow round it
      for (let i = 0; i < P.n; i++) {
        if (i < dust[0] || i >= dust[1]) { lay(P, c, rnd, i); continue; }
        L.ambient(P, rnd, i); homeX[i] = P.tx[i] / P.w; homeY[i] = P.ty[i] / P.h;
      }
      seen = scrollY;
    },
    step(P, c, t) {
      if (dust[1] - dust[0] === P.n) return;
      if (t - last > AWAY) born = t;
      if (!calm) turn += SPEED * clamp(t - last, 0, STEP_MAX) + STIR * clamp(scrollY - seen, -STIR_MAX, STIR_MAX);
      last = t; seen = scrollY;
      const high = calm ? 0 : clamp(((y - scrollY) / innerHeight - EYE) / (1 - EYE), 0, 1); // 0 level with your eye, 1 at the foot of the screen
      const open = LEVEL + (ABOVE - LEVEL) * high, lit = calm ? Infinity : INNER + (t - born) * LIGHT;
      lean = LEAN + LEAN_MORE * high;
      const cos = Math.cos(lean), sin = Math.sin(lean);
      for (let i = 0; i < P.n; i++) {
        if (P.amb[i]) { if (!calm) bend(P, i); continue; }
        place(i, open);
        const bright = (1 - (kind[i] === EDGE ? BEAM_RING : BEAM) * spot.side) * spot.show * (HOT - COOLS * (rad[i] - INNER) / (OUTER - INNER));
        P.tx[i] = x + (spot.u * cos - spot.v * sin) * r; P.ty[i] = y + (spot.u * sin + spot.v * cos) * r;
        P.sz[i] = spot.show ? size[i] * Math.min(SIZE[2], SIZE[0] + SIZE[1] * bright) * clamp((lit - rad[i]) / FRONT, 0, 1) : 0;
        P.lvl[i] = bright < LEVELS[0] ? 0 : bright < LEVELS[1] ? 1 : 2;
      }
    },
  };
})();

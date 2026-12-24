/* Hero: a turning double helix in 3D, standing upright. Games ride one of its strands and tools the other, one bead
   each, and every rung wears the colours of the two beads nearest its ends. One bead is open at a time: the one at the
   front, or the one a visitor points at, and the strands part and glow beside it. A sideways drag or flick, by mouse or
   finger, spins it all. This file owns the helix's turn, its dots and which bead is open; wheel.js shows the beads. */
window.LAB = window.LAB || {};
(() => {
  const L = window.LAB, TAU = Math.PI * 2;
  const LEN = 1000, RADIUS = 160, SPREAD = 0.2; // model units; the fit scales them to the stage. SPREAD: how far the strands part
  const TURNS = 2.86; // with eight beads in this order they reach the front at the most even intervals, 25 to 52 degrees apart
  const YAW = 0.18, TIP = 0.12; // rad: the axis turned from the viewer, and tipped back only a little, so an open bead clears its neighbours
  const LENS = 1.9; // the viewer's distance, in helix lengths
  const WIDE = 0.62, TALL = 0.97; // the most of the stage's width and height it may take
  const BESIDE = 0.36, WIDE_SCREEN = 900; // on a wide screen it stands left of centre, beside the words; px, as in hero.css
  const REST = 0.3; // rad/s before --field-pace: a new bead at the front every 4 to 5 s
  const RESUME = 1500; // ms after a visitor lets go before the front bead takes over again
  const LEAD = 0.04; // how much nearer a bead must be to take the front, so two level ones don't swap back and forth
  const GLIDE = 0.3, STOP = 0.25; // s, time constants: the glow's move between beads, the strand's stop and start
  const FORK = 0.09, SWELL = 0.7; // the glow's half-length along the strand, and how far the strands part there
  const SEED = 11, SHARE = 0.84; // of the field's dots; the rest stay dust
  const OF = 10, BACKBONE = 6; // of every ten dots, six draw the strands and four the rungs
  const RUNGS = 10, GAP = 0.1; // rungs per turn; the gap between a rung's two halves, of its width
  const NEVER = 0.01, STEP_MAX = 0.05; // rad/s below which a spin has ended; the longest step in s, after a stalled frame
  const POINTS = 32; // of a drag's path kept
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // pure rules, kept apart from the DOM so tests can run them
  L.helixRules = {
    rest: REST,
    // the pointer's sideways speed in px/s over its last `win` ms, up to `now`: a pointer that stopped reads 0
    velocity(pts, now, win) {
      const recent = pts.filter((p) => p.t >= now - win);
      if (recent.length < 2) return 0;
      const a = recent[0], b = recent[recent.length - 1], ms = Math.max(now - a.t, 8); // magic-ok: ms, half a frame, so one late event can't divide by nothing
      return ((b.x - a.x) / ms) * 1000; // magic-ok: ms in a second
    },
    // px/s to rad/s: a swipe across the whole stage in one second turns it `sens` radians, on any screen size,
    // capped so the dots' springs never lag into a cloud
    spinRate: (pxPerS, width, sens, cap) => (width > 0 ? Math.max(-cap, Math.min(cap, (pxPerS / width) * sens)) : 0),
    // a released spin decays exponentially with time constant `tau` seconds
    coast: (w, dt, tau) => w * Math.exp(-dt / tau),
    // the beads from the top down: a game, a tool, a game, until the shorter list runs out. `at` is the place along the
    // axis, 0 to 1, and `turn` the angle around it; the tools' strand is half a turn from the games'
    places(games, tools) {
      const lists = [games.slice(), tools.slice()], n = games.length + tools.length;
      return Array.from({ length: n }, (_, k) => {
        const tool = !lists[0].length || (k % 2 === 1 && lists[1].length > 0), at = (k + 0.5) / n; // magic-ok: the middle of its share
        return { id: lists[+tool].shift(), tool, at, turn: at * TAU * TURNS + (tool ? Math.PI : 0) };
      });
    },
    // which place is at the front; `on`, the one there now, keeps it until another is clearly nearer
    front(places, phase, on) {
      const near = (k) => Math.cos(places[k].turn + phase) + (k === on ? LEAD : 0);
      return places.reduce((best, _, k) => (near(k) > near(best) ? k : best), on);
    },
  };

  const places = L.helixRules.places(L.GAMES, L.TOOLS), hues = places.map((p) => L.hue(p.id));
  let m = 0, u, strand, frac, jx, view = null; // the helix's dots: how many, and each one's place on it
  let phase = -places[0].turn, spin = 0, pace = 1, last = 0, wall = 0; // spin: extra turn in rad per wall-clock second, positive to the right
  let on = 0, glow = places[0].at, pinned = false, free = 0; // the open bead; pinned: a visitor chose it; free: when the front takes over again
  let held = null, FLICK = null; // the press spinning it now; the flick tokens
  const rate = (h, now) => L.helixRules.spinRate(L.helixRules.velocity(h.pts, now, FLICK.win), h.w, FLICK.sens, FLICK.cap);
  const ease = (v, to, dt, tau) => v + (to - v) * (1 - Math.exp(-dt / tau));

  // `along` the axis (top to bottom), `across` it, `deep` toward the viewer, to a page position; k is the perspective
  function project(v, along, across, deep) {
    const x = across * v.cy + deep * v.sy, z1 = -across * v.sy + deep * v.cy;
    const y = along * v.cp - z1 * v.sp, z = along * v.sp + z1 * v.cp;
    const k = v.eye / (v.eye - z);
    return { x: v.ox + x * k * v.s, y: v.oy + y * k * v.s, k };
  }
  // the largest helix whose turning outline, strands parted, stays inside the stage
  const RIM = 24; // points sampled around it
  function fit(c) {
    const v = { eye: LEN * LENS, s: 1, ox: 0, oy: 0, cy: Math.cos(YAW), sy: Math.sin(YAW), cp: Math.cos(TIP), sp: Math.sin(TIP) };
    let l = Infinity, r = -Infinity, t = Infinity, b = -Infinity;
    for (const along of [-LEN / 2, 0, LEN / 2]) for (let k = 0; k < RIM; k++) {
      const th = (k / RIM) * TAU, q = project(v, along, RADIUS * (1 + SPREAD) * Math.sin(th), RADIUS * Math.cos(th));
      l = Math.min(l, q.x); r = Math.max(r, q.x); t = Math.min(t, q.y); b = Math.max(b, q.y);
    }
    v.s = Math.min((c.sw * WIDE) / (r - l), (c.sh * TALL) / (b - t));
    v.ox = c.sx + (innerWidth < WIDE_SCREEN ? c.sw / 2 : c.sw * BESIDE) - ((l + r) / 2) * v.s;
    v.oy = c.sy + c.sh / 2 - ((t + b) / 2) * v.s;
    return v;
  }

  function open(k) {
    if (k === on) return;
    on = k;
    if (L.helix.wheel) L.helix.wheel.opened(k);
  }
  L.helix = {
    places, turns: TURNS,
    wheel: null, // wheel.js: { layout(), place(dt) -> the beads that hide dots, opened(k) }
    size: () => ({ x: view.ox, y: view.oy, radius: RADIUS * view.s, length: LEN * view.s }), // on the page, in px
    // where bead k is now: on the page, how deep in model units, and near, 1 at the front to -1 at the back
    spot(k) {
      const p = places[k], th = p.turn + phase, deep = RADIUS * Math.cos(th), q = project(view, (p.at - 0.5) * LEN, RADIUS * Math.sin(th), deep); // magic-ok: from the middle
      return { x: q.x, y: q.y, deep, near: Math.cos(th) };
    },
    on: () => on,
    // a visitor points at bead k, or (with no k) at the big name: the strand stops, so a bead never slides from under them
    pin(k) { if (held) return; pinned = true; if (k !== undefined) open(k); },
    letGo() { if (pinned) { pinned = false; free = performance.now() + RESUME; } },
    calm, grab: null, drag: null, release: null, // the spin's three handlers, set below unless motion is reduced
  };

  // one dot's place on the helix: a strand's dot has strand 0 or 1; a rung's has -1 and how far across it sits
  function lay(P, r, i) {
    L.claim(P, i);
    jx[i] = (r() - 0.5) * 2; u[i] = r(); // magic-ok: -1 to 1, a fixed offset, so the strands have thickness without shimmering
    if (i % OF < BACKBONE) strand[i] = (i >> 1) & 1;
    else {
      const n = Math.round(TURNS * RUNGS), f = r() * (1 - GAP);
      strand[i] = -1; u[i] = (1 + Math.floor(r() * (n - 1))) / n; frac[i] = f < (1 - GAP) / 2 ? f : f + GAP;
      P.cls[i] = nearest(u[i], frac[i] >= 1 / 2); P.lit[i] = 1;
    }
    P.ord[i] = (1 - u[i]) * 0.9 + r() * 0.1; // magic-ok: leaving, the bottom lets go first, a tenth of it at random
    P.enter[i] = u[i]; // arriving: it fills from the top down
  }
  // the hue of a place on one strand: its nearest bead there
  function nearest(at, tool) {
    let best = -1;
    places.forEach((p, k) => { if (p.tool === tool && (best < 0 || Math.abs(p.at - at) < Math.abs(places[best].at - at))) best = k; });
    return hues[best];
  }

  // nearer is larger and brighter; q.k runs from about 0.88 (far) to 1.15 (near)
  const SMALL = 0.6, LARGE = 1.6, DEPTH = 4, LIT_MIN = 0.9; // dot scales: the limits, how fast it grows with q.k, a lit dot's smallest
  const DIM_BELOW = 0.96, BRIGHT_FROM = 1.04; // q.k
  const GLOWS = 0.35; // how close to the open bead, 0 to 1, a strand's dot takes its hue
  const SHELL = 0.3; // of the radius: how far in front of a bead a strand must pass to be seen over it
  function move(P, i, solid) {
    const th = u[i] * TAU * TURNS + phase, d = (u[i] - glow) / FORK, near = Math.exp(-d * d), part = near * SWELL;
    let across, deep;
    if (strand[i] >= 0) {
      const s = th + strand[i] * Math.PI, lit = near > GLOWS;
      across = RADIUS * Math.sin(s) + jx[i] + (strand[i] ? -1 : 1) * part * RADIUS * SPREAD; deep = RADIUS * Math.cos(s);
      P.lit[i] = lit ? 1 : 0; P.cls[i] = lit ? hues[on] : 0;
    } else { // each half-rung pulls back toward its own strand as they part
      const f = frac[i] < 1 / 2 ? frac[i] * (1 - part) : 1 - (1 - frac[i]) * (1 - part), w = 1 - 2 * f;
      across = RADIUS * Math.sin(th) * w + (f < 1 / 2 ? 1 : -1) * part * RADIUS * SPREAD; deep = RADIUS * Math.cos(th) * w;
    }
    const q = project(view, (u[i] - 0.5) * LEN, across, deep), size = Math.max(SMALL, Math.min(LARGE, 1 + (q.k - 1) * DEPTH)); // magic-ok: from the middle
    P.tx[i] = q.x; P.ty[i] = q.y;
    P.sz[i] = hidden(q, deep, solid) ? 0 : P.lit[i] ? Math.max(LIT_MIN, size) : size;
    if (!P.lit[i]) P.lvl[i] = q.k < DIM_BELOW ? 0 : q.k < BRIGHT_FROM ? 1 : 2;
  }
  // a bead at the back is solid: it hides the dots beside and behind it, and the near strand still passes in front
  function hidden(q, deep, solid) {
    for (const b of solid) {
      const x = q.x - b.x, y = q.y - b.y;
      if (x * x + y * y < b.r * b.r && deep < b.deep + RADIUS * SHELL) return true;
    }
    return false;
  }

  L.shapes.hero = {
    init(P, c) {
      const r = L.rng(SEED);
      m = c.sw ? Math.floor(P.n * SHARE) : 0; // no stage measured yet: dust only
      u = new Float32Array(P.n); strand = new Int8Array(P.n); frac = new Float32Array(P.n); jx = new Float32Array(P.n);
      for (let i = 0; i < P.n; i++) { if (i < m) lay(P, r, i); else L.ambient(P, r, i); }
      if (!m) return;
      view = fit(c);
      if (L.helix.wheel) L.helix.wheel.layout();
    },
    step(P, c, t) {
      if (!m) return;
      const limit = (s) => Math.min(STEP_MAX, Math.max(0, s)), now = performance.now();
      const dt = limit(t - last), dw = limit((now - wall) / 1000); last = t; wall = now; // magic-ok: ms in a second
      if (held) spin = rate(held, now); // held: it follows the pointer
      else if (spin) spin = Math.abs(spin) < NEVER ? 0 : L.helixRules.coast(spin, dw, FLICK.tau);
      pace = ease(pace, pinned ? 0 : 1, dw, STOP);
      if (!calm) phase += REST * dt * pace + spin * dw;
      const solid = L.helix.wheel ? L.helix.wheel.place(dw) : [];
      if (!calm && !pinned && now > free) open(L.helixRules.front(places, phase, on));
      glow = ease(glow, places[on].at, dw, GLIDE);
      for (let i = 0; i < m; i++) move(P, i, solid);
    },
  };

  // Flick to spin. While held, the helix turns at the pointer's sideways speed (its last FLICK.win ms), so it feels
  // attached; on release it keeps that speed and coasts down like a fidget spinner. On a touch screen the stage is
  // pan-y, so an up-or-down swipe goes to the browser to scroll (pointercancel) and only a sideways swipe spins it.
  // wheel.js hands over a press that starts on a bead and then travels.
  L.helixState = () => ({ spin, phase, held: !!held }); // read-only, for wheel.js, tests and the browser checks
  const stage = document.querySelector(".helix__stage");
  if (!stage || calm) return;
  const root = document.documentElement, css = getComputedStyle(root), num = (n) => parseFloat(css.getPropertyValue(n));
  FLICK = { sens: num("--spin-sens"), cap: num("--spin-cap"), tau: num("--spin-coast") / 1000, win: num("--spin-window") }; // magic-ok: ms in a second
  const noSelect = (e) => e.preventDefault();
  Object.assign(L.helix, {
    grab(e, el) {
      held = { id: e.pointerId, w: stage.clientWidth, pts: [{ t: e.timeStamp, x: e.clientX }] };
      pinned = false; free = 0;
      if (e.pointerType !== "mouse") return;
      e.preventDefault(); el.setPointerCapture(e.pointerId); // a mouse drag must not select text or start a native drag
      root.classList.add("is-spinning"); addEventListener("selectstart", noSelect);
    },
    drag(e) {
      if (!held || e.pointerId !== held.id) return;
      held.pts.push({ t: e.timeStamp, x: e.clientX });
      if (held.pts.length > POINTS) held.pts.shift();
    },
    release(e) {
      if (!held || e.pointerId !== held.id) return;
      // a flick keeps the speed it was released at; a held-still release, none; a cancel (the page scrolled), none
      if (e.type === "pointerup") held.pts.push({ t: e.timeStamp, x: e.clientX });
      spin = e.type === "pointerup" ? rate(held, e.timeStamp) : 0;
      held = null;
      root.classList.remove("is-spinning"); removeEventListener("selectstart", noSelect);
    },
  });
  stage.addEventListener("pointerdown", (e) => { if (!e.button) L.helix.grab(e, stage); }); // the main button or a finger only
  stage.addEventListener("pointermove", L.helix.drag, { passive: true });
  stage.addEventListener("pointerup", L.helix.release);
  stage.addEventListener("pointercancel", L.helix.release);
})();

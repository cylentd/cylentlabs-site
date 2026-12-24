/* Shapes: where the particles go. Each shape fills a stage box c = {sx, sy, sw, sh} (page coordinates; the field
   scrolls it with the page) and has init() (once per switch) and an optional step(t) that moves targets or lights dots.
   Classes: 0 ink, 1 signal, then one per hue in L.HUES order. P.lvl is brightness 0-2; lit dots draw largest.
   P.ord is when a dot lets go on the way to the next shape, in fractions of the hand-off (0 = first). */
window.LAB = window.LAB || {};
(() => {
  const TAU = Math.PI * 2;
  const L = window.LAB;
  // in the page's order; every one has a hue and a bead on the hero's strand, and each tool a motif below
  L.GAMES = ["gridblaze", "rumble", "valley", "dozer", "blackice"];
  L.TOOLS = ["teamwatch", "flowstate", "tcg", "seat"];
  L.HUES = L.GAMES.concat(L.TOOLS);
  L.hue = (id) => 2 + L.HUES.indexOf(id);

  // seeded so a shape looks the same every visit
  L.rng = (seed) => () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  // dots a shape does not claim drift across the screen as faint dust
  L.ambient = (P, r, i) => {
    P.tx[i] = r() * P.w; P.ty[i] = r() * P.h;
    P.cls[i] = r() < 0.85 ? 0 : 1; P.lit[i] = 0; P.amb[i] = 1; P.fast[i] = 0; P.lvl[i] = r() < 0.5 ? 0 : 1; P.ord[i] = 0; P.sz[i] = 1; P.enter[i] = r();
  };
  // reset everything, colour included: a dot otherwise keeps the class of the last shape that used it
  L.claim = (P, i) => { P.amb[i] = 0; P.cls[i] = 0; P.lit[i] = 0; P.fast[i] = 0; P.lvl[i] = 1 + (i & 1); P.ord[i] = 0; P.sz[i] = 1; P.enter[i] = 0; };
  const motifCount = (P) => Math.floor(P.n * 0.3);
  const put = (P, i, c, fx, fy, j) => { P.tx[i] = c.sx + fx * c.sw + (j ? (Math.random() - 0.5) * j : 0); P.ty[i] = c.sy + fy * c.sh + (j ? (Math.random() - 0.5) * j : 0); };

  // Crisp shapes: a fixed list of slots {x, y (box fractions), cls, lvl, ...}; claimed dots share them round-robin
  // with a pixel of jitter. More slots than dots: keep an even sample, so the outline never has holes in one place.
  const fill = (P, c, m, list, r) => {
    const step = Math.max(1, list.length / m), out = new Array(m);
    for (let i = 0; i < m; i++) {
      const s = list[Math.floor((i * step) % list.length)];
      out[i] = s; L.claim(P, i);
      put(P, i, c, s.x, s.y, 0);
      P.cls[i] = s.cls; P.lvl[i] = s.lvl;
    }
    return out;
  };

  L.shapes = {};

  // Restock Watch: a shelf of sealed boxes. One at a time a box comes back in stock: its outline lights in the
  // watcher's hue and the alert's ping ripples out above it.
  L.shapes.tcg = (() => {
    const XS = [0.18, 0.34, 0.5, 0.66, 0.82], BASE = 0.9, BW = 0.1, BH = 0.42, EVERY = 2;
    let m, slot;
    return {
      init(P, c) {
        const r = L.rng(51), H = L.hue("tcg"), list = []; m = motifCount(P);
        const sp = Math.max(4, c.sh / 26), dx = sp / c.sw, dy = sp / c.sh;
        for (let x = 0.06; x < 0.94; x += dx * 1.5) list.push({ x, y: BASE + dy * 0.8, cls: 0, lvl: 0 }); // the shelf
        XS.forEach((cx, j) => { // each box: an outline, plus a line across its lid
          for (let x = cx - BW / 2; x <= cx + BW / 2; x += dx) for (const y of [BASE, BASE - BH, BASE - BH + dy * 1.6]) list.push({ x, y, box: j, cls: 0, lvl: 1 });
          for (let y = BASE - BH; y <= BASE; y += dy) for (const x of [cx - BW / 2, cx + BW / 2]) list.push({ x, y, box: j, cls: 0, lvl: 1 });
        });
        for (let k = 0; k < 28; k++) list.push({ ring: (k / 28) * TAU, cls: H, lvl: 2 });
        for (let i = m; i < P.n; i++) L.ambient(P, r, i);
        slot = fill(P, c, m, list, r);
        for (let i = 0; i < m; i++) if (slot[i].ring !== undefined) P.fast[i] = 1;
      },
      step(P, c, t) {
        const H = L.hue("tcg"), on = Math.floor(t / EVERY) % XS.length, k = (t % EVERY) / EVERY;
        const rad = (0.04 + 0.14 * k) * c.sh, cx = c.sx + XS[on] * c.sw, cy = c.sy + (BASE - BH - 0.14) * c.sh;
        for (let i = 0; i < m; i++) {
          const s = slot[i];
          if (s.box !== undefined) { const lit = s.box === on; P.cls[i] = lit ? H : 0; P.lit[i] = lit ? 1 : 0; continue; }
          if (s.ring === undefined) continue;
          P.tx[i] = cx + Math.cos(s.ring) * rad; P.ty[i] = cy + Math.sin(s.ring) * rad;
          P.lvl[i] = k < 0.4 ? 2 : k < 0.75 ? 1 : 0; P.lit[i] = k < 0.2 ? 1 : 0;
        }
      },
    };
  })();

  // Seat Scout: the cinema around the phone, which is its screen. Rows of seats curve round it and grow toward you. Each
  // seat is a cushion in a U of arms and back, open to the screen, the way a seat map draws one; a taken seat is dim. A
  // scan runs from the front row to the back every few seconds, and as it passes the best open seats they light up.
  L.shapes.seat = (() => {
    const SEED = 37, SCAN = 5, SWEEP = 0.4, BAND = 0.7; // seconds between scans; the share of one spent sweeping; rows it lights each way
    const SHARE = 0.66, TAKEN = 0.4; // the most of the field that sits down, the rest stay dust; how many seats are sold
    // a phone's house and a desktop's: rows, px between the nearest seats, seats from the middle to the aisle, dot scale
    const SIZES = { phone: { rows: 8, pitch: 33, aisle: 3, dot: 0.5 }, wide: { rows: 9, pitch: 50, aisle: 5, dot: 0.75 } };
    const FAR = 0.62, NEARER = 0.5, DOT_GROWS = 0.45; // the back of the room's scale, what the nearest row adds, and what that adds to a dot
    const TOP = 0.14, DEEP = 0.8, SPREAD = 1.15, CURVE = 0.1; // of the box: the first row, first to last, how rows space out, how far the ends rise
    const HALF = 520, EDGE = 2, REACH = 30; // px from the middle to the side walls, clear of the chapter list; px kept at a phone's edge; most seats a side
    const AISLE = 0.8, WIDTH = 0.36, CLEAR = 8; // an aisle, in seats; half a seat, of its pitch; px between a seat and the phone
    // the seats a scan can find: rows from the back, first seat from the middle, how many together
    const FINDS = [[2, -1, 3], [1, 1, 2], [3, -2, 2], [1, -3, 3]]; // magic-ok: a table of seats
    // one seat, in halves of its width: arms down, the back across, then the cushion between them
    const SEAT = [[-1, -0.5], [-1, 0.05], [-0.85, 0.55], [-0.3, 0.72], [0.3, 0.72], [0.85, 0.55], [1, 0.05], [1, -0.5], [-0.36, -0.1], [0.36, -0.1]]; // magic-ok: a drawing
    let slot = [], m = 0, H, rows = 0;

    // every seat the box has room for, front row first: its middle on the page, half its width, and who sits there
    function plan(c, z) {
      const list = [], r = L.rng(SEED), mid = c.sw / 2, wall = Math.min(mid - EDGE, HALF), h = c.hole;
      const behind = (x, y, w) => h && x + w > h.sx - CLEAR && x - w < h.sx + h.sw + CLEAR && y - w < h.sy + h.sh + CLEAR;
      for (let row = 0; row < z.rows; row++) {
        const k = row / (z.rows - 1), size = FAR + NEARER * k, gap = z.pitch * size, w = gap * WIDTH; // k = 1 is nearest you
        for (let n = -REACH; n <= REACH; n++) {
          const dx = (n + (Math.abs(n) > z.aisle ? Math.sign(n) * AISLE : 0)) * gap;
          if (Math.abs(dx) + w > wall) continue;
          const x = c.sx + mid + dx, y = c.sy + c.sh * (TOP + DEEP * Math.pow(k, SPREAD) - CURVE * Math.pow(dx / wall, 2));
          const find = FINDS.findIndex(([back, from, len]) => back === z.rows - 1 - row && n >= from && n < from + len);
          const taken = r() < TAKEN && find < 0;
          if (!behind(x, y, w)) list.push({ x, y, w, row, find, taken, size });
        }
      }
      return list;
    }
    return {
      init(P, c) {
        const r = L.rng(SEED), z = c.small ? SIZES.phone : SIZES.wide, all = c.sw ? plan(c, z) : [];
        H = L.hue("seat"); rows = z.rows;
        const room = Math.floor((P.n * SHARE) / SEAT.length); // whole seats only
        slot = all.slice(Math.max(0, all.length - room)); // too few dots: the far row goes first
        m = slot.length * SEAT.length;
        for (let i = 0; i < P.n; i++) {
          if (i >= m) { L.ambient(P, r, i); P.lvl[i] = 0; continue; } // the dust dims with the house lights
          const s = slot[Math.floor(i / SEAT.length)], [ax, ay] = SEAT[i % SEAT.length];
          L.claim(P, i);
          P.tx[i] = s.x + ax * s.w; P.ty[i] = s.y + ay * s.w; P.sz[i] = z.dot + DOT_GROWS * s.size;
        }
      },
      step(P, c, t) {
        const n = Math.floor(t / SCAN), at = ((t % SCAN) / SCAN / SWEEP) * (rows + 1) - 1; // the row the scan is on
        const next = n % FINDS.length, before = (n + FINDS.length - 1) % FINDS.length;
        const best = at >= rows - 1 - FINDS[next][0] ? next : before; // the last find stays lit until the scan reaches the next
        for (let i = 0; i < m; i++) {
          const s = slot[Math.floor(i / SEAT.length)], found = s.find === best;
          P.cls[i] = found ? H : 0; P.lvl[i] = s.taken ? 0 : 2;
          P.lit[i] = found || (!s.taken && Math.abs(at - s.row) < BAND) ? 1 : 0;
        }
      },
    };
  })();

  // Flowstate: one line of dots is what you asked for. It splits into a lane for each agent, their lights run at their
  // own pace and leave the lane lit behind them, and when the last one is in, the lanes join and the finished work lands.
  L.shapes.flowstate = (() => {
    const SEED = 83, EVERY = 6; // seconds for one piece of work
    const LEFT = 0.05, SPLIT = 0.24, JOIN = 0.76, RIGHT = 0.95, BEND = 0.14; // across the box: the ends, where the lanes leave and meet, how long a bend is
    const APART = 0.19, MID = 0.5; // of the box's height: between two lanes, and the middle one's place
    const PACE = [0.42, 0.3, 0.5, 0.36, 0.46]; // each lane's run, as a share of EVERY
    const DESK = [0.5, 0.42, 0.58, 0.44, 0.54]; // where each agent sits on its lane
    const ASKED = 0.14, IN = 0.68, LANDED = 0.84; // shares of EVERY: the ask is at the split, the last lane is in, the work has landed
    const RING = 0.037, RING_DOTS = 14, END_RING = 2, GAP = 1 / 95; // a desk's radius and the ends' next to it, dots round it, space between dots on a line
    const TAIL = 0.09; // how much of the line glows behind a running light
    let m = 0, slot = [], H;

    const ease = (k) => { const e = Math.max(0, Math.min(1, k)); return e * e * (3 - 2 * e); }; // magic-ok: smoothstep
    const lane = (j, x) => MID + (j - (PACE.length - 1) / 2) * APART * ease((x - SPLIT) / BEND) * ease((JOIN - x) / BEND);
    // how far the light has come on a part of the line, k through one piece of work
    const head = (part, k) => part < 0 ? LEFT + (SPLIT - LEFT) * ease(k / ASKED)
      : part < PACE.length ? SPLIT + (JOIN - SPLIT) * ease((k - ASKED) / PACE[part])
        : JOIN + (RIGHT - JOIN) * ease((k - IN) / (LANDED - IN));
    return {
      init(P, c) {
        const r = L.rng(SEED), list = [], after = PACE.length, unit = Math.min(c.sw, c.sh * 2); // a ring stays round and small in a flat box
        H = L.hue("flowstate"); m = motifCount(P);
        const ring = (part, x, y, size) => {
          for (let k = 0; k < RING_DOTS; k++) {
            const a = (k / RING_DOTS) * TAU, rad = RING * size * unit;
            list.push({ part, at: x - rad / c.sw, ring: true, // lit as the light touches its near side
              x: x + (Math.cos(a) * rad) / c.sw, y: y + (Math.sin(a) * rad) / c.sh, cls: 0, lvl: 1 });
          }
        };
        const line = (part, from, to, y, holes) => {
          for (let x = from; x <= to; x += GAP) {
            if (!holes.some(([at, size]) => Math.abs(x - at) < (RING * size * unit) / c.sw + GAP / 2)) list.push({ part, at: x, x, y: y(x), cls: 0, lvl: 1 });
          }
        };
        line(-1, LEFT, SPLIT, () => MID, [[LEFT, END_RING]]);
        PACE.forEach((_, j) => { line(j, SPLIT + GAP, JOIN - GAP, (x) => lane(j, x), [[DESK[j], 1]]); ring(j, DESK[j], lane(j, DESK[j]), 1); });
        line(after, JOIN, RIGHT, () => MID, [[RIGHT, END_RING]]);
        ring(-1, LEFT, MID, END_RING); ring(after, RIGHT, MID, END_RING);
        slot = fill(P, c, m, list, r);
        for (let i = m; i < P.n; i++) L.ambient(P, r, i);
      },
      step(P, c, t) {
        const k = (t % EVERY) / EVERY, begun = (part) => part < 0 || k >= (part < PACE.length ? ASKED : IN);
        for (let i = 0; i < m; i++) {
          const s = slot[i], h = head(s.part, k), passed = begun(s.part) && s.at <= h;
          const lit = passed && (s.ring || h - s.at < TAIL) && !(s.part < 0 && k > IN); // your end goes quiet once the work is in
          P.cls[i] = passed ? H : 0; P.lit[i] = lit ? 1 : 0; P.lvl[i] = passed ? 2 : 1;
        }
      },
    };
  })();

  // Team Watch: its two signature screens. Left, this week's roster as a fanned pack of cards, the lit card cycling
  // like the rip. Right, a player's stat sphere unfolded into its radar: a six-spoke web with the player's season
  // ranks as a shape in the paper's hue, morphing between two players.
  L.shapes.teamwatch = (() => {
    // spoke lengths, 1 = ranked first: workload, red zone, share, big runs, routes, yards over expected
    const PLAYERS = [[1, 1, 0.85, 0.7, 0.6, 0.35], [0.5, 0.35, 0.9, 0.95, 0.45, 0.85]];
    const ang = (k) => -Math.PI / 2 + (k * TAU) / 6;
    let slot, m, H, R;
    const spot = (c, rad, a) => ({ x: 0.7 + (rad * Math.cos(a)) / c.sw, y: 0.5 + (rad * Math.sin(a)) / c.sh });
    return {
      init(P, c) {
        const r = L.rng(71), list = []; m = motifCount(P); H = L.hue("teamwatch");
        const unit = Math.min(c.sh, c.sw * 0.4); R = unit * 0.45; // sized to the box's short side, so a narrow box still fits
        // the web: three hexagon rings and six spokes, dim
        for (const f of [1 / 3, 2 / 3, 1]) for (let k = 0; k < 6; k++) for (let t = 0; t < 1; t += 0.125) {
          const p0 = spot(c, R * f, ang(k)), p1 = spot(c, R * f, ang(k + 1));
          list.push({ x: p0.x + (p1.x - p0.x) * t, y: p0.y + (p1.y - p0.y) * t, cls: 0, lvl: 0 });
        }
        for (let k = 0; k < 6; k++) for (let t = 0.1; t <= 1; t += 0.15) list.push(Object.assign(spot(c, R * t, ang(k)), { cls: 0, lvl: 0 }));
        // the player's shape: slots along its six edges, placed each frame in step()
        for (let k = 0; k < 6; k++) for (let t = 0; t < 1; t += 1 / 12) list.push({ poly: true, k, t, cls: H, lvl: 2 });
        // the pack: three card outlines fanned around a point left of centre
        const cw = unit * 0.42, ch = unit * 0.64, px = c.sw * 0.26, py = c.sh * 0.55;
        for (let j = 0; j < 3; j++) {
          const rot = (j - 1) * 0.24, ox = px + (j - 1) * cw * 0.38, oy = py + Math.abs(j - 1) * unit * 0.04;
          const per = 2 * (cw + ch);
          for (let d = 0; d < per; d += 4) {
            let x, y;
            if (d < cw) { x = d; y = 0; } else if (d < cw + ch) { x = cw; y = d - cw; }
            else if (d < 2 * cw + ch) { x = 2 * cw + ch - d; y = ch; } else { x = 0; y = per - d; }
            x -= cw / 2; y -= ch / 2;
            const cr = Math.cos(rot), sr = Math.sin(rot);
            list.push({ x: (ox + x * cr - y * sr) / c.sw, y: (oy + x * sr + y * cr) / c.sh, cls: 0, lvl: 1, card: j });
          }
        }
        for (let i = m; i < P.n; i++) L.ambient(P, r, i);
        slot = fill(P, c, m, list, r);
      },
      step(P, c, t) {
        const e = 0.5 - 0.5 * Math.cos(((t % 6) / 6) * TAU); // 0 to 1 and back over six seconds
        const val = (k) => PLAYERS[0][k % 6] * (1 - e) + PLAYERS[1][k % 6] * e;
        const lit = Math.floor(t / 1.5) % 3;
        for (let i = 0; i < m; i++) {
          const s = slot[i];
          if (s.poly) {
            const a = spot(c, R * val(s.k), ang(s.k)), b = spot(c, R * val(s.k + 1), ang(s.k + 1));
            P.tx[i] = c.sx + (a.x + (b.x - a.x) * s.t) * c.sw; P.ty[i] = c.sy + (a.y + (b.y - a.y) * s.t) * c.sh;
          } else if (s.card !== undefined) {
            const on = s.card === lit; P.cls[i] = on ? H : 0; P.lit[i] = on ? 1 : 0;
          }
        }
      },
    };
  })();
})();

/* Pictures made of the strand's dots. L.morph.play(img, frame, done, cls, small) flies a grid of dots into `img` as it sits in
   `frame`: from the last picture if the stage is on screen, with some pouring out of `small`, the picked game's picture in the row;
   else from the strand. It then calls done(true) so the page can fade the sharp picture in over them. As the page scrolls away,
   L.morph.leave() takes the picture apart again, done(false), and the dots travel to the next section or back to the strand. Where that picture breaks up into grains at its edges (grain.js), the dots there stay and drift for as
   long as it is on screen; otherwise it draws only while dots are flying. Without WebGL2, or with reduced motion, there is no L.morph
   and games.js cross-fades. */
(() => {
  const L = window.LAB, cv = document.getElementById("morph");
  const gl = cv && !matchMedia("(prefers-reduced-motion: reduce)").matches && cv.getContext("webgl2", { alpha: true, antialias: false });
  if (!gl) return;
  const SECONDS = 1.7, HANDOVER = 0.86; // the flight; the share of it after which the sharp picture starts to fade in
  const PHONE = 700, COUNT = innerWidth < PHONE ? 36000 : 110000; // px, as in field.js; dots, 120 fps on a 3060 Ti at 1440x900 (2026-12-23)
  const MAX_DPR = 2;
  const EDGE = { top: 0.09, bottom: 0.6 }; // where the picture's soft edges end, as in games.css's mask
  const RUNGS = 0.6; // of the dots that leave the strand, those from the picked game's own rungs: the picture pours out of its bead
  const POUR = 4; // one dot in this many leaves from the picked game's small picture; the rest from the last big one
  const BIG = 1.3, DOT = 2, DOT_PHONE = 1.7; // a landed dot, in grid gaps, so they just touch; a flying one, px
  const LUMA = [54, 183, 19]; // Rec. 709 weights, of 256
  const OPAQUE = 255, FAINT = 230; // alpha of a landed dot and of one leaving the strand
  const HOLD = 250, FADE = 500, GONE = `opacity ${FADE}ms ${HOLD}ms`; // ms: the dots fade once the sharp picture is over them

  const PART = 0.03; // of the way out, by which the sharp picture has given way to its dots
  const LAG = 90, FRAME = 50, NEAR = 0.001; // ms the dots trail the scroll by; the longest step in ms; close enough to have caught up
  const DRIFT = 9, GRAIN = 3.4; // px: how far the outermost grain wanders; the width of the largest

  // the inputs below, in order: from, to (px from the frame's top, so they hold still when the games screen does), their
  // colours, two random numbers per dot, and how loose it is at each end: 0 in the picture, 1 out on its last grains
  const VS = `#version 300 es
  layout(location=0) in vec2 from; layout(location=1) in vec2 to; layout(location=2) in vec4 was; layout(location=3) in vec4 is; layout(location=4) in vec2 seed; layout(location=5) in vec2 loose;
  uniform float t, scroll, dpr, big, small, clock, rest, drift, grain, fade; uniform vec2 screen; out vec4 col; out float square;
  void main() {
    // each dot starts within the first third, then eases in and out (quintic)
    float p = clamp((t - seed.x * 0.34) / 0.66, 0.0, 1.0); p = p * p * p * (p * (p * 6.0 - 15.0) + 10.0);
    vec2 q = mix(from, to, p); float air = sin(p * 3.14159);
    vec2 f = q * 0.0052 + t * 1.6; // a cheap curling flow: neighbours drift together, so it reads as smoke, not noise
    vec2 flow = vec2(sin(f.y * 1.9 + cos(f.x * 1.3)) + 0.5 * sin(f.y * 4.7 + f.x), cos(f.x * 1.7 + sin(f.y * 1.1)) + 0.5 * cos(f.x * 4.1 - f.y));
    q += flow * air * (0.07 + 0.1 * seed.y) * min(screen.x, screen.y);
    float edge = mix(loose.x, loose.y, p), k = smoothstep(0.0, 0.15, edge); // k: a grain, not part of the picture
    vec2 b = q * 0.012; float c = clock * 0.45; // a slow breeze that passes along the edge, and each grain's own small circle
    q += (vec2(sin(b.y * 1.9 + c + sin(b.x * 1.3 + c * 0.6)), cos(b.x * 1.7 - c * 0.8 + sin(b.y * 1.1 - c * 0.5)))
      + 0.4 * vec2(cos(clock * (0.3 + 0.6 * seed.x) + seed.y * 6.283), sin(clock * (0.3 + 0.6 * seed.x) + seed.y * 6.283))) * edge * drift;
    q.y -= scroll;
    gl_Position = vec4(q / screen * 2.0 - 1.0, 0.0, 1.0); gl_Position.y *= -1.0;
    gl_PointSize = dpr * mix(mix(small, mix(big, grain * (1.0 - 0.55 * edge), k), p), small * (0.7 + 1.1 * seed.y), air);
    col = mix(was, is, p); col.rgb *= 1.0 + 0.5 * air; // brightest in mid-air
    col.rgb *= 1.0 - 0.45 * k * (0.5 + 0.5 * sin(clock * (0.7 + 1.5 * seed.x) + seed.y * 40.0)); // the grains twinkle
    col.a *= mix(1.0, k, rest); // at rest only the grains are left; the sharp picture has taken over from the others
    float leaves = 0.04 + 0.6 * sqrt(fract(seed.y * 7.13 + seed.x)); // on the way out they go one by one, most of them early, so fine dust arrives and not a heap
    col.a *= mix(1.0, smoothstep(leaves, leaves + 0.14, t), fade);
    square = smoothstep(0.9, 1.0, p) * (1.0 - k); // round in flight, square once landed, so the picture has no holes
  }`;
  const FS = `#version 300 es
  precision mediump float; in vec4 col; in float square; out vec4 o;
  void main() { float r = length(gl_PointCoord - 0.5); float k = max(square, smoothstep(0.5, 0.36, r)); if (k < 0.02) discard; o = vec4(col.rgb, 1.0) * col.a * k; }`;
  const prog = gl.createProgram();
  for (const [type, text] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) {
    const s = gl.createShader(type);
    gl.shaderSource(s, text); gl.compileShader(s); gl.attachShader(prog, s);
  }
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { console.error("morph:", gl.getProgramInfoLog(prog)); return; }
  gl.useProgram(prog); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  const at = Object.fromEntries(["t", "scroll", "dpr", "big", "small", "screen", "clock", "rest", "drift", "grain", "fade"].map((n) => [n, gl.getUniformLocation(prog, n)]));
  const buffers = [];
  function put(loc, data) {
    const bytes = data instanceof Uint8Array, size = bytes ? 4 : 2; // magic-ok: rgba, or x and y
    gl.bindBuffer(gl.ARRAY_BUFFER, buffers[loc] = buffers[loc] || gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW);
    gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, size, bytes ? gl.UNSIGNED_BYTE : gl.FLOAT, bytes, 0, 0);
  }

  // the picture's pixels at one per dot, cropped as object-fit: cover does
  const scratch = document.createElement("canvas"), pen = scratch.getContext("2d", { willReadFrequently: true });
  function pixels(img, W, H) {
    const [fx, fy] = getComputedStyle(img).objectPosition.split(" ").map((v) => parseFloat(v) / 100); // magic-ok: percent
    const k = Math.max(W / img.naturalWidth, H / img.naturalHeight), w = img.naturalWidth * k, h = img.naturalHeight * k;
    scratch.width = W; scratch.height = H; pen.drawImage(img, (W - w) * fx, (H - h) * fy, w, h);
    return new Uint32Array(pen.getImageData(0, 0, W, H).data.buffer);
  }
  // the picture as dots, ordered dark to bright (a counting sort), so each dot flies to a place about as bright as the one it leaves
  const SHADES = 256;
  function sample(img, box) {
    const gap = Math.sqrt((box.width * box.height) / COUNT), W = Math.floor(box.width / gap), H = Math.floor(box.height / gap), n = W * H;
    const px = pixels(img, W, H), rgba = new Uint8Array(px.buffer), shade = new Uint8Array(n), next = new Uint32Array(SHADES + 1);
    for (let i = 0, b = 0; i < n; i++, b += Uint32Array.BYTES_PER_ELEMENT) {
      shade[i] = (rgba[b] * LUMA[0] + rgba[b + 1] * LUMA[1] + rgba[b + 2] * LUMA[2]) / SHADES;
      next[shade[i] + 1]++;
    }
    for (let s = 0; s < SHADES; s++) next[s + 1] += next[s];
    const live = Boolean(L.grain && L.grain.on()), loose = new Float32Array(n), grains = [];
    const pos = new Float32Array(n * 2), col = new Uint8Array(px.byteLength), pack = new Uint32Array(col.buffer);
    for (let i = 0; i < n; i++) {
      const j = next[shade[i]]++, y = Math.floor(i / W), v = y / H;
      pos[j * 2] = box.left + ((i % W) + 1 / 2) * gap; pos[j * 2 + 1] = (y + 1 / 2) * gap;
      pack[j] = px[i];
      if (!live) { alpha(col, j, OPAQUE * Math.min(1, v / EDGE.top, (1 - v) / (1 - EDGE.bottom))); continue; }
      const d = L.grain.density(pos[j * 2] - box.left, pos[j * 2 + 1], box.width, box.height), kept = Math.random() < d;
      alpha(col, j, kept ? OPAQUE : 0);
      if (d === 1) continue;
      loose[j] = 1 - d;
      pos[j * 2] += (Math.random() - 1 / 2) * gap; pos[j * 2 + 1] += (Math.random() - 1 / 2) * gap; // off the grid
      if (kept) grains.push(j);
    }
    return { n, pos, col, gap, live, loose, grains };
  }
  const alpha = (col, i, a) => { col[(i + 1) * Uint32Array.BYTES_PER_ELEMENT - 1] = a; };
  // the strand as a source: every dot leaves from a dot the field is drawing now, most of them from the picked game's rungs
  const OFF = -999; // field.js parks dots it has not drawn yet far off the screen
  function strand(n, cls, box, still) { // still: where its dots belong, not where they are, as they may be flying themselves
    const top = box.top + scrollY; // of the frame, on the page: the field's dots are in page px
    const d = L.field.dots(), X = still ? d.tx : d.x, Y = still ? d.ty : d.y, pos = new Float32Array(n * 2), col = new Uint8Array(n * Uint32Array.BYTES_PER_ELEMENT), all = [], own = [];
    for (let i = 0; i < d.x.length; i++) if (!d.amb[i] && X[i] > OFF) { all.push(i); if (d.cls[i] === cls) own.push(i); }
    for (let i = 0; i < n; i++) {
      const from = own.length && Math.random() < RUNGS ? own : all, k = from[Math.floor(Math.random() * from.length)];
      // no strand on screen (a reload part-way down the page): they fall in from the top, in ink
      pos[i * 2] = k === undefined ? Math.random() * innerWidth : X[k]; pos[i * 2 + 1] = (k === undefined ? scrollY : Y[k]) - top;
      col.set(d.rgb[k === undefined ? 0 : d.cls[k]], i * Uint32Array.BYTES_PER_ELEMENT); alpha(col, i, FAINT);
    }
    return { n, pos, col };
  }

  // the next section's shape as a place to go: anywhere in its box, most of them near the middle, in its colour
  function cloud(n, to, box) {
    const pos = new Float32Array(n * 2), col = new Uint8Array(n * Uint32Array.BYTES_PER_ELEMENT), rgb = L.field.dots().rgb[to.cls];
    const spot = (start, size) => start + size * (Math.random() + Math.random()) / 2;
    for (let i = 0; i < n; i++) {
      pos[i * 2] = spot(to.left, to.width); pos[i * 2 + 1] = spot(to.top, to.height) - box.top;
      col.set(rgb, i * Uint32Array.BYTES_PER_ELEMENT); alpha(col, i, FAINT);
    }
    return { n, pos, col };
  }

  // every POUR-th dot of `from` moves to a random place in the small picture, in that place's own colour
  function pour(from, small, box) {
    if (!small || !small.complete || !small.naturalWidth) return;
    const b = small.getBoundingClientRect(), W = Math.ceil(b.width), H = Math.ceil(b.height), rgba = new Uint8Array(pixels(small, W, H).buffer);
    for (let i = 0; i < from.n; i += POUR) {
      if (from.loose) from.loose[i] = 0;
      const x = Math.floor(Math.random() * W), y = Math.floor(Math.random() * H), at = (y * W + x) * Uint32Array.BYTES_PER_ELEMENT;
      from.pos[i * 2] = b.left + x; from.pos[i * 2 + 1] = b.top - box.top + y;
      from.col.set(rgba.subarray(at, at + Uint32Array.BYTES_PER_ELEMENT), i * Uint32Array.BYTES_PER_ELEMENT);
    }
  }

  let now = null, seeds = null, loop = 0, flight = 0;
  function load(from, to) {
    const loose = new Float32Array(to.n * 2);
    for (let i = 0; i < to.n; i++) { loose[i * 2] = from.loose ? from.loose[i] : 0; loose[i * 2 + 1] = to.loose[i]; }
    [from.pos, to.pos, from.col, to.col, seeds, loose].forEach((data, loc) => put(loc, data));
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, buffers.grains = buffers.grains || gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, Uint32Array.from(to.grains), gl.DYNAMIC_DRAW);
  }
  function draw(t, rest, away, clock) {
    const dpr = Math.min(MAX_DPR, devicePixelRatio || 1), w = Math.round(innerWidth * dpr), h = Math.round(innerHeight * dpr);
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform1f(at.t, t); gl.uniform1f(at.scroll, -now.frame.getBoundingClientRect().top); gl.uniform1f(at.dpr, dpr); gl.uniform2f(at.screen, innerWidth, innerHeight);
    gl.uniform1f(at.big, now.gap * BIG); gl.uniform1f(at.small, innerWidth < PHONE ? DOT_PHONE : DOT);
    gl.uniform1f(at.clock, clock); gl.uniform1f(at.rest, rest); gl.uniform1f(at.drift, DRIFT); gl.uniform1f(at.grain, GRAIN);
    gl.uniform1f(at.fade, Math.min(1, away / PART));
    if (away === 1) return; // all of them have gone
    if (rest < 1) gl.drawArrays(gl.POINTS, 0, now.n); else gl.drawElements(gl.POINTS, now.grains.length, gl.UNSIGNED_INT, 0);
  }

  // the page tells the picture to show or to hide: show(true) once the dots have formed it, show(false) when they leave with it
  let show = () => {}, up = false;
  const tell = (want) => { if (want !== up) { up = want; show(want); } };
  /* Scrolling away runs the landing backwards. leave() says how far the page has gone and to which side, 0 to 1; `gone` follows
     it a little behind. A picture picked while the page is on its way to it forms whole: only what the page moves away beyond
     the nearest it has been counts. */
  let wish = { side: "", far: 0, place: null }, nearest = 0, gone = 0, aimed = "";
  const want = () => (nearest < 1 ? (wish.far - nearest) / (1 - nearest) : 0);
  /* The strand, or the next section's shape, is made of the same dust: it empties as the dots leave it for the picture. From one
     picture to the next (`carried`) it stays empty. */
  const EMPTY = [0.05, 0.5]; // of the flight: when it starts to empty, and when it has
  let carried = false;
  const taken = (t) => { const v = Math.min(1, Math.max(0, (t - EMPTY[0]) / (EMPTY[1] - EMPTY[0]))); return v * v * (3 - 2 * v); }; // magic-ok: smoothstep
  const empty = (flown) => L.field.veil(1 - Math.min(taken(1 - gone), carried ? 1 : taken(flown)));
  function aim() { // where the dots come from is where they go back to
    const box = now.frame.getBoundingClientRect();
    aimed = wish.side;
    load(wish.place ? cloud(now.n, wish.place(), box) : strand(now.n, now.cls, box, true), now);
  }
  const inView = () => { const b = now.frame.getBoundingClientRect(); return b.bottom > 0 && b.top < innerHeight; };
  const drifting = () => now.live && gone < 1 && inView();
  let resume = () => {}; // draws again when the page moves: the picture is back on the screen, or on its way off it
  addEventListener("scroll", () => resume(), { passive: true });
  /* `there`: skip the flight and start with the dots in place */
  function fly(there = false) {
    cancelAnimationFrame(loop); cv.style.transition = "none"; cv.style.opacity = 1;
    let t0 = 0, last = 0, landed = false;
    const live = now.live;
    const step = (ms) => {
      t0 = t0 || (there ? ms - SECONDS * 1000 - HOLD - FADE : ms); // magic-ok: ms in a second
      const past = ms - t0 - SECONDS * 1000, flown = Math.min(1, 1 + past / 1000 / SECONDS); // magic-ok: ms in a second; past is ms since the landing
      if (nearest === 1 && (flown === 1 || wish.side === "down")) nearest = 0; // the page never came, or ran straight past
      const far = want();
      if (flown === 1 && far && wish.side !== aimed && (gone === 0 || gone === 1)) aim();
      gone += (far - gone) * (1 - Math.exp(-Math.min(FRAME, ms - (last || ms)) / LAG)); last = ms;
      if (Math.abs(far - gone) < NEAR) gone = far;
      const t = Math.min(flown, 1 - gone), over = live ? Math.min(1, Math.max(0, (past - HOLD) / FADE)) : Number(past >= HOLD + FADE);
      draw(t, Math.min(over, Math.max(0, 1 - gone / PART)), gone, ms / 1000); // magic-ok: ms in a second
      empty(flown);
      tell(t >= (gone ? 1 - PART : HANDOVER));
      if (!live && gone) { cv.style.transition = "none"; cv.style.opacity = 1; }
      else if (t >= 1 && !landed && !live) { landed = true; cv.style.transition = GONE; cv.style.opacity = 0; }
      // until they have gone; grains go on until the picture is off the screen
      loop = past < HOLD + FADE || gone !== want() || drifting() ? requestAnimationFrame(step) : 0;
    };
    resume = () => { if (!loop && (gone !== want() || (gone > 0 && gone < 1) || drifting())) { last = 0; loop = requestAnimationFrame(step); } };
    loop = requestAnimationFrame(step);
  }
  L.morph = {
    async play(img, frame, done, cls, small) {
      const mine = ++flight, near = frame.getBoundingClientRect().top < innerHeight / 2; // the visitor is at the stage, not up at the strand
      img.loading = "eager"; // it may still be waiting to come near the screen
      try { await img.decode(); } catch { done(true); return; }
      if (mine !== flight) return; // another game was picked while this picture loaded
      const box = frame.getBoundingClientRect(), to = Object.assign(sample(img, box), { frame, img, cls });
      const last = near && now && now.n === to.n, from = last ? now : strand(to.n, cls, box);
      if (last) pour(from, small, box);
      if (!seeds || seeds.length !== to.pos.length) seeds = Float32Array.from(to.pos, Math.random);
      now = to;
      load(from, to);
      show = done; up = false; nearest = wish.far; gone = 0; aimed = last ? "" : "up"; carried = Boolean(last);
      fly();
    },
    /* the page has gone `far`, 0 to 1, from the games to a `side`, "up" or "down"; place() gives the box the dots head for, or none for the strand */
    leave(side, far, place) {
      wish = { side, far, place }; nearest = Math.min(nearest, far);
      if (now) resume();
    },
    /* the picture has a new size or a new kind of edge: its grains are laid out again, already landed */
    refit() {
      if (!now) return;
      now = Object.assign(sample(now.img, now.frame.getBoundingClientRect()), { frame: now.frame, img: now.img, cls: now.cls });
      seeds = Float32Array.from(now.pos, Math.random);
      load(now, now);
      gone = 0; aimed = "";
      fly(true);
      if (!now.live) cv.style.opacity = 0;
    },
  };
})();

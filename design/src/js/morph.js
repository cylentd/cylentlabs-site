/* Pictures made of the strand's dots. L.morph.play(img, frame, done, cls) flies a grid of dots into `img` as it sits in
   `frame`: from the last picture if the stage is on screen, else from the strand. It then calls done() so the page can fade the sharp
   picture in over them. It draws only while dots are flying. Without WebGL2, or with reduced motion, there is no L.morph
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
  const BIG = 1.3, DOT = 2, DOT_PHONE = 1.7; // a landed dot, in grid gaps, so they just touch; a flying one, px
  const LUMA = [54, 183, 19]; // Rec. 709 weights, of 256
  const OPAQUE = 255, FAINT = 230; // alpha of a landed dot and of one leaving the strand
  const HOLD = 250, FADE = 500, GONE = `opacity ${FADE}ms ${HOLD}ms`; // ms: the dots fade once the sharp picture is over them

  // sizes of the inputs below, in order: from, to (page px), their colours, and two random numbers per dot
  const VS = `#version 300 es
  layout(location=0) in vec2 from; layout(location=1) in vec2 to; layout(location=2) in vec4 was; layout(location=3) in vec4 is; layout(location=4) in vec2 seed;
  uniform float t, scroll, dpr, big, small; uniform vec2 screen; out vec4 col; out float square;
  void main() {
    // each dot starts within the first third, then eases in and out (quintic)
    float p = clamp((t - seed.x * 0.34) / 0.66, 0.0, 1.0); p = p * p * p * (p * (p * 6.0 - 15.0) + 10.0);
    vec2 q = mix(from, to, p); float air = sin(p * 3.14159);
    vec2 f = q * 0.0052 + t * 1.6; // a cheap curling flow: neighbours drift together, so it reads as smoke, not noise
    vec2 flow = vec2(sin(f.y * 1.9 + cos(f.x * 1.3)) + 0.5 * sin(f.y * 4.7 + f.x), cos(f.x * 1.7 + sin(f.y * 1.1)) + 0.5 * cos(f.x * 4.1 - f.y));
    q += flow * air * (0.07 + 0.1 * seed.y) * min(screen.x, screen.y);
    q.y -= scroll;
    gl_Position = vec4(q / screen * 2.0 - 1.0, 0.0, 1.0); gl_Position.y *= -1.0;
    gl_PointSize = dpr * mix(mix(small, big, p), small * (0.7 + 1.1 * seed.y), air);
    col = mix(was, is, p); col.rgb *= 1.0 + 0.5 * air; // brightest in mid-air
    square = smoothstep(0.9, 1.0, p); // round in flight, square once landed, so the picture has no holes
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
  const at = Object.fromEntries(["t", "scroll", "dpr", "big", "small", "screen"].map((n) => [n, gl.getUniformLocation(prog, n)]));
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
    const pos = new Float32Array(n * 2), col = new Uint8Array(px.byteLength), pack = new Uint32Array(col.buffer), top = box.top + scrollY;
    for (let i = 0; i < n; i++) {
      const j = next[shade[i]]++, y = Math.floor(i / W), v = y / H;
      pos[j * 2] = box.left + ((i % W) + 1 / 2) * gap; pos[j * 2 + 1] = top + (y + 1 / 2) * gap;
      pack[j] = px[i];
      alpha(col, j, OPAQUE * Math.min(1, v / EDGE.top, (1 - v) / (1 - EDGE.bottom)));
    }
    return { n, pos, col, gap };
  }
  const alpha = (col, i, a) => { col[(i + 1) * Uint32Array.BYTES_PER_ELEMENT - 1] = a; };
  // the strand as a source: every dot leaves from a dot the field is drawing now, most of them from the picked game's rungs
  const OFF = -999; // field.js parks dots it has not drawn yet far off the screen
  function strand(n, cls) {
    const d = L.field.dots(), pos = new Float32Array(n * 2), col = new Uint8Array(n * Uint32Array.BYTES_PER_ELEMENT), all = [], own = [];
    for (let i = 0; i < d.x.length; i++) if (!d.amb[i] && d.x[i] > OFF) { all.push(i); if (d.cls[i] === cls) own.push(i); }
    for (let i = 0; i < n; i++) {
      const from = own.length && Math.random() < RUNGS ? own : all, k = from[Math.floor(Math.random() * from.length)];
      // no strand on screen (a reload part-way down the page): they fall in from the top, in ink
      pos[i * 2] = k === undefined ? Math.random() * innerWidth : d.x[k]; pos[i * 2 + 1] = k === undefined ? scrollY : d.y[k];
      col.set(d.rgb[k === undefined ? 0 : d.cls[k]], i * Uint32Array.BYTES_PER_ELEMENT); alpha(col, i, FAINT);
    }
    return { n, pos, col };
  }

  let now = null, seeds = null, loop = 0, flight = 0;
  function draw(t) {
    const dpr = Math.min(MAX_DPR, devicePixelRatio || 1), w = Math.round(innerWidth * dpr), h = Math.round(innerHeight * dpr);
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform1f(at.t, t); gl.uniform1f(at.scroll, scrollY); gl.uniform1f(at.dpr, dpr); gl.uniform2f(at.screen, innerWidth, innerHeight);
    gl.uniform1f(at.big, now.gap * BIG); gl.uniform1f(at.small, innerWidth < PHONE ? DOT_PHONE : DOT);
    gl.drawArrays(gl.POINTS, 0, now.n);
  }
  function fly(done) {
    cancelAnimationFrame(loop); cv.style.transition = "none"; cv.style.opacity = 1;
    let t0 = 0, told = false, landed = false;
    const step = (ms) => {
      t0 = t0 || ms;
      const past = ms - t0 - SECONDS * 1000, t = Math.min(1, 1 + past / 1000 / SECONDS); // magic-ok: ms in a second; past is ms since the landing
      draw(t);
      if (t >= HANDOVER && !told) { told = true; done(); }
      if (t >= 1 && !landed) { landed = true; cv.style.transition = GONE; cv.style.opacity = 0; }
      if (past < HOLD + FADE) loop = requestAnimationFrame(step); // until they have gone, or a scroll leaves them behind
    };
    loop = requestAnimationFrame(step);
  }
  L.morph = {
    async play(img, frame, done, cls) {
      const mine = ++flight, near = frame.getBoundingClientRect().top < innerHeight / 2; // the visitor is at the stage, not up at the strand
      img.loading = "eager"; // it may still be waiting to come near the screen
      try { await img.decode(); } catch { done(); return; }
      if (mine !== flight) return; // another game was picked while this picture loaded
      const to = sample(img, frame.getBoundingClientRect()), from = near && now && now.n === to.n ? now : strand(to.n, cls);
      if (!seeds || seeds.length !== to.pos.length) seeds = Float32Array.from(to.pos, Math.random);
      now = to;
      [from.pos, to.pos, from.col, to.col, seeds].forEach((data, loc) => put(loc, data));
      fly(done);
    },
  };
})();

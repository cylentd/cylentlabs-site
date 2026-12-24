/* A game's picture on a wide screen has no edge: it breaks up into grains, like the dust around it. This holds that shape and
   draws it once per size, as a mask that games.css lays over every picture. The grains themselves drift, so morph.js draws
   them; where there is no morph (reduced motion, no WebGL) they are drawn into the mask and hold still. Until the mask is
   ready the picture keeps the plain soft edge. Only where games.css says --games-grain: 1. */
(() => {
  const L = window.LAB, box = document.querySelector(".games");
  const BAND = { x: 0.17, y: 0.23 }; // how far in from the frame, of its width and height, the picture is whole
  const WISP = 0.9; // how much the edge wanders in and out; 0 is an even border
  const GRAIN = 2.6, SMALL = 0.3, LARGE = 0.62; // px between grains; a grain's radius, of that
  const SOLID = 0.6; // of the way in, where the picture itself starts to show under its grains
  const COARSE = 6; // px: the picture under the grains fades smoothly, so it is worked out on a coarse grid and stretched
  const MAX_DPR = 2, SETTLE = 200; // ms without a resize before it is drawn again

  const smooth = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); }; // magic-ok: smoothstep
  // a repeatable random number for a cell, so the grains are the same on every visit
  const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); }; // magic-ok: the usual one-line hash
  function drift(x, y) { // -1 to 1: slow noise, two sizes of it
    const at = (x, y) => {
      const i = Math.floor(x), j = Math.floor(y), u = smooth(0, 1, x - i), v = smooth(0, 1, y - j);
      return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v;
    };
    return (at(x, y) * 2 + at(x * 2 + 9, y * 2 + 9)) / 1.5 - 1; // magic-ok: the finer noise weighs half; 9 only moves it elsewhere
  }
  /* how much of the picture is left at a place in a w by h frame: 0 on the frame, 1 well inside it */
  function density(x, y, w, h) {
    const gone = Math.hypot(Math.max(0, 1 - Math.min(x, w - x) / (w * BAND.x)), Math.max(0, 1 - Math.min(y, h - y) / (h * BAND.y)));
    if (gone >= 1) return 0;
    if (!gone) return 1;
    const lump = h / 5; // magic-ok: about five wisps down the picture's side
    return smooth(0, 1, 1 - gone + WISP * drift(x / lump, y / lump) * gone * (1 - gone) * 2);
  }
  /* does the picture break up into grains at this size of window? */
  const on = () => Boolean(box) && getComputedStyle(box).getPropertyValue("--games-grain").trim() === "1";
  L.grain = { density, on };
  if (!box) return;

  const canvas = () => document.createElement("canvas");
  let size = "", url = "", timer = 0;
  function draw(w, h) {
    const under = canvas(), W = under.width = Math.ceil(w / COARSE), H = under.height = Math.ceil(h / COARSE), pen = under.getContext("2d"), px = pen.createImageData(W, H);
    for (let i = 0; i < W * H; i++) px.data[i * 4 + 3] = 255 * smooth(SOLID, 1, density((i % W + 1 / 2) * COARSE, (Math.floor(i / W) + 1 / 2) * COARSE, w, h)); // magic-ok: rgba's alpha
    pen.putImageData(px, 0, 0);
    const cv = canvas(), dpr = Math.min(MAX_DPR, devicePixelRatio || 1), c = cv.getContext("2d");
    cv.width = w * dpr; cv.height = h * dpr; c.scale(dpr, dpr);
    c.drawImage(under, 0, 0, W * COARSE, H * COARSE);
    if (L.morph) return cv;
    for (let j = 0; j * GRAIN < h; j++) {
      c.beginPath(); // a row at a time: one path of every grain takes far longer to fill
      for (let i = 0; i * GRAIN < w; i++) {
        const x = (i + hash(i, j)) * GRAIN, y = (j + hash(j, i + 1)) * GRAIN, d = density(x, y, w, h);
        if (d >= 1 || hash(i + 1, j + 2) > d) continue;
        const r = GRAIN * (SMALL + (LARGE - SMALL) * d);
        c.moveTo(x + r, y); c.arc(x, y, r, 0, Math.PI * 2);
      }
      c.fill();
    }
    return cv;
  }
  function fit() {
    const art = box.querySelector(".games__art"), w = art.offsetWidth, h = art.offsetHeight;
    const mine = on() ? `${w}x${h}` : "plain", first = !size;
    if (mine === size) return;
    size = mine;
    if (L.morph && !first) L.morph.refit();
    if (mine !== "plain") draw(w, h).toBlob((blob) => {
      if (mine !== size) return;
      URL.revokeObjectURL(url);
      box.style.setProperty("--grain", `url(${url = URL.createObjectURL(blob)})`);
    });
  }
  (window.requestIdleCallback || setTimeout)(fit); // not while the strand is making its entrance
  addEventListener("resize", () => { clearTimeout(timer); timer = setTimeout(fit, SETTLE); });
})();

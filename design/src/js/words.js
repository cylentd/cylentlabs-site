/* The ending: the stardust gathers and writes the goodbye. The words stay on the page as real text, for screen readers
   and for selecting, but clear: the grains sit exactly on their letters, wherever the browser wraps them. A swipe or the
   mouse scatters them and they come back, as everywhere in the field. */
window.LAB = window.LAB || {};
(() => {
  const L = window.LAB, el = document.querySelector(".foot__bye");
  if (!el || !L.shapes || !document.getElementById("field")) return;
  const SEED = 29, DUST = 0.16; // of the page's own dots, the share left as background dust, as in the hero
  const FINE = 2, INKED = 128; // samples to a px of the letters; the alpha that counts as ink
  const LOOSE = 0.05, DRIFT = 26; // the share of grains that hang off the letters, and how far, px
  const GRAIN = [0.5, 0.8]; // dot scales, smallest and largest
  const BLEND = 0.09; // of the width: how far two neighbouring colours mix
  const WRITE = 1.1, NIB = 0.05; // in the field's seconds: the time to write the line; how much of it a grain takes to appear
  const AWAY = 0.5; // s without a step means the page was elsewhere, so it is written afresh
  const SHINE = 6, BEAM = 0.05; // s between two glints crossing the words; a glint's half-width, of the line
  const TAU = Math.PI * 2;
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let along = null, size = null, dust = [0, 0], born = 0, last = -Infinity; // along: each grain's place on its line, 0 to 1

  // where the letters have ink: [x, y] in px from the words' own corner, and how far along its line each one is
  L.ink = () => {
    const css = getComputedStyle(el), box = el.getBoundingClientRect(), text = el.firstChild, range = document.createRange();
    const cv = document.createElement("canvas"), pen = cv.getContext("2d", { willReadFrequently: true });
    const PAD = DRIFT; // an italic leans out of its box
    cv.width = Math.ceil((box.width + PAD * 2) * FINE); cv.height = Math.ceil((box.height + PAD * 2) * FINE);
    pen.scale(FINE, FINE); pen.font = `${css.fontStyle} ${css.fontWeight} ${css.fontSize} ${css.fontFamily}`; pen.textBaseline = "alphabetic";
    const up = pen.measureText("x"), rise = up.fontBoundingBoxAscent, high = rise + up.fontBoundingBoxDescent;
    let left = Infinity, right = -Infinity;
    for (const m of text.data.matchAll(/\S+/g)) {
      range.setStart(text, m.index); range.setEnd(text, m.index + m[0].length);
      const r = range.getBoundingClientRect(), x = r.left - box.left;
      pen.fillText(m[0], x + PAD, r.top - box.top + PAD + (r.height - high) / 2 + rise);
      left = Math.min(left, x); right = Math.max(right, x + r.width);
    }
    const px = pen.getImageData(0, 0, cv.width, cv.height).data, out = [];
    for (let i = 3, k = 0; i < px.length; i += 4, k++) { // magic-ok: rgba, alpha last
      if (px[i] < INKED) continue;
      const x = (k % cv.width) / FINE - PAD;
      out.push({ x, y: Math.floor(k / cv.width) / FINE - PAD, at: Math.max(0, Math.min(1, (x - left) / (right - left))) });
    }
    return out;
  };

  L.shapes.foot = {
    fine: true, // it takes the helix's extra grains
    init(P, c) {
      const r = L.rng(SEED), base = P.base || P.n, ink = c.sw ? L.ink() : [], n = ink.length ? Math.floor(base * DUST) : P.n;
      dust = ink.length ? [base - n, base] : [0, P.n]; along = new Float32Array(P.n); size = new Float32Array(P.n);
      for (let i = 0; i < P.n; i++) {
        if (i >= dust[0] && i < dust[1]) { L.ambient(P, r, i); continue; }
        const s = ink[Math.floor(r() * ink.length)], a = r() * TAU, off = r() < LOOSE ? DRIFT * r() : 0;
        L.claim(P, i);
        P.tx[i] = c.sx + s.x + Math.cos(a) * off; P.ty[i] = c.sy + s.y + Math.sin(a) * off;
        const hue = Math.floor((s.at + (r() - 1 / 2) * BLEND) * L.HUES.length);
        P.cls[i] = L.hue(L.HUES[Math.max(0, Math.min(L.HUES.length - 1, hue))]);
        P.lvl[i] = r() < 1 / 2 ? 1 : 2; P.ord[i] = 1 - s.at; along[i] = s.at;
        P.sz[i] = size[i] = GRAIN[0] + (GRAIN[1] - GRAIN[0]) * r();
      }
    },
    step(P, c, t) {
      if (dust[1] - dust[0] === P.n) return;
      if (t - last > AWAY) born = t;
      last = t;
      const nib = calm ? 2 : (t - born) / WRITE, glint = calm ? -1 : ((t - born) % SHINE) / WRITE; // 2: long since written
      for (let i = 0; i < P.n; i++) {
        if (P.amb[i]) continue;
        // the page's own dots fly in from the last shape; the extra grains follow the nib
        P.sz[i] = i < dust[0] ? size[i] : size[i] * Math.max(0, Math.min(1, (nib - along[i]) / NIB));
        P.lit[i] = t - born > SHINE && Math.abs(along[i] - glint) < BEAM ? 1 : 0;
      }
    },
  };
  document.documentElement.classList.add("has-ink"); // chapters.css: the text itself goes clear
})();

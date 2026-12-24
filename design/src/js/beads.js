/* Beads: draws the strand's beads as flat discs, each one a larger dot of the strand with its sign cut out. No shading:
   like the strand's own dots they show depth by size, by dimming toward the back and by passing behind the near strand.
   The open one swells and shows its picture. (Glossy and dotted 3D balls were tried 2026-12-23 and dropped: they fought
   the helix's own pixels.) Two canvases, one behind the field's dots and one in front. wheel.js says where the beads are. */
window.LAB = window.LAB || {};
(() => {
  const SIDE = 256; // px each sign is kept at, about twice the largest it is drawn
  const RING = 2; // CSS px of the open picture's edge, in its bead's colour
  const DIM = 0.5; // how much of its colour a bead keeps at the very back
  const MAX_DPR = 3;
  const OPENING = 0.05; // how far open a bead is when it comes to the front layer, wherever it is
  const FADE = [0.15, 0.6]; // how far open it is while its sign turns into its picture
  const TAU = Math.PI * 2;
  const layer = (cls) => {
    const cv = document.createElement("canvas");
    cv.className = `beads ${cls}`; cv.setAttribute("aria-hidden", "true");
    return cv;
  };
  const back = layer("beads--back"), fore = layer("beads--fore"), pens = [back, fore].map((cv) => cv.getContext("2d"));
  let dpr = 1, x0 = 0, y0 = 0, art = [], night = "";

  const smooth = (v, [a, b]) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); }; // magic-ok: smoothstep
  const load = async (url) => { const im = new Image(); im.src = url; await im.decode(); return im; };
  // the sign file is a black disc with holes: fill what is there with the bead's colour
  function tint(im, hue) {
    const cv = document.createElement("canvas"), pen = cv.getContext("2d");
    cv.width = cv.height = SIDE; pen.drawImage(im, 0, 0, SIDE, SIDE);
    pen.globalCompositeOperation = "source-in"; pen.fillStyle = hue; pen.fillRect(0, 0, SIDE, SIDE);
    return cv;
  }
  const disc = (pen, x, y, r) => { pen.beginPath(); pen.arc(x, y, r, 0, TAU); };
  const square = (pen, im, { x, y, r }) => pen.drawImage(im, x - r, y - r, r * 2, r * 2);
  function bead(pen, b, { sign, pic, hue }) {
    const open = smooth(b.open, FADE), { x, y, r } = b;
    pen.globalAlpha = 1; pen.fillStyle = night; disc(pen, x, y, r - 0.5); pen.fill(); // magic-ok: px inside the sign's edge. Solid, so nothing shows through it
    if (open < 1) { pen.globalAlpha = (DIM + (1 - DIM) * b.near) * (1 - open); square(pen, sign, b); }
    if (open <= 0) return;
    pen.globalAlpha = open; pen.fillStyle = hue; disc(pen, x, y, r); pen.fill();
    pen.save(); disc(pen, x, y, r - RING); pen.clip(); square(pen, pic, b); pen.restore();
  }

  window.LAB.beads = {
    back, fore, ready: false,
    behind: (b) => b.near < 1 / 2 && b.open <= OPENING, // the far half of the turn, unless it is opening
    // faces: [{ sign, pic, hue }], file paths and a colour per bead, in the order draw() gets them
    async setup(faces, dark) {
      art = await Promise.all(faces.map(async (f) => {
        const [sign, pic] = await Promise.all([load(f.sign), load(f.pic)]);
        return { sign: tint(sign, f.hue), pic, hue: f.hue };
      }));
      night = dark; this.ready = true;
    },
    // the page area the beads move in, in CSS px; `box` is the page position of the element holding the front canvas
    layout(area, box) {
      dpr = Math.min(MAX_DPR, devicePixelRatio || 1); x0 = area.x; y0 = area.y;
      for (const [cv, x, y] of [[back, x0, y0], [fore, x0 - box.x, y0 - box.y]]) {
        cv.width = Math.round(area.w * dpr); cv.height = Math.round(area.h * dpr);
        Object.assign(cv.style, { width: `${area.w}px`, height: `${area.h}px`, left: `${x}px`, top: `${y}px` });
      }
    },
    // balls: [{ x, y, r, open, near }] in page px; near runs from 0 at the back to 1 at the front
    draw(balls) {
      if (!this.ready) return;
      const all = balls.map((b, i) => ({ b, face: art[i], front: this.behind(b) ? 0 : 1 })).filter((o) => o.b.r > RING);
      all.sort((p, q) => p.b.open - q.b.open || p.b.near - q.b.near); // the open one last, on top
      pens.forEach((pen, front) => {
        pen.setTransform(1, 0, 0, 1, 0, 0); pen.clearRect(0, 0, pen.canvas.width, pen.canvas.height);
        pen.setTransform(dpr, 0, 0, dpr, -x0 * dpr, -y0 * dpr); pen.imageSmoothingQuality = "high";
        for (const o of all) if (o.front === front) bead(pen, o.b, o.face);
      });
    },
  };
})();

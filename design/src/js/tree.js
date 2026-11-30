/* The tree widget on a lab note: grows one Plush Valley oak, seen from the side, with the game's own rules. The game
   puts the leaf puffs down first, in a ring with one on top, then grows a bowed branch from the trunk top into some of
   them (loftio tree-facets.mjs: LAYOUTS.canopy, trunkPath, pickAnchors, branchPath). lab.py renders the controls hidden
   beside a fallback image; this swaps them in. Without this script the reader keeps the picture. */
(function () {
  "use strict";
  // the oak's recipe, in world units: tree-clay-data.mjs RECIPES.canopy, world.js (height 10.5, leaf 2.6, girth 0.8)
  var HEIGHT = 10.5, LEAF = 2.6, GIRTH = 0.8;
  var RING = 1.2, RING_Y = 0.7, PUFF_R = 0.72, SQUASH = 0.85, TOP_Y = 0.86, TOP_R = 0.85, STAGGER = 0.07, INSET = 0.3;
  var TRUNK_TOP = 0.55, BEND = 0.07;
  // shared tree constants: tree-facets-data.mjs FACET, tree-facets.mjs, tree-clay-data.mjs (CLAY_CLUMP, PUFF_SHRINK)
  var SEGMENTS = 3, TIP_DEPTH = 0.3, BRANCH_START_RADIUS = 0.8, BRANCH_TAPER = 0.3, BRANCH_WOBBLE = 0.12, BRANCH_BOW = 0.1;
  var TRUNK_FLARE = 1.5, TRUNK_TAPER = 0.55, BEND_REACH = 0.9, TURN = 6;
  var AZ_WOBBLE = 0.35, Y_WOBBLE = 0.06, TOP_OFFSET = 0.3, SIZE_WOBBLE = 0.3, SIZE_VARIETY = 0.2, PUFF_SHRINK = 0.9;
  var SWIRL_STEP = 2.1, SWIRL_PULL = 0.3;
  // the drawing: lab.py's 600 x 400 box, ground line near the bottom; 34 px to a world unit fits the tallest crown
  var CX = 300, GROUND = 388, SCALE = 34, TIP_DOT = 5;
  var MAX_SEED = 999; // New seed picks 1 to 999: short enough to read, plenty of trees
  var HALF = 0.5;

  /* Deterministic numbers in [0, 1) from an integer seed: the game's seeded(), mulberry32. */
  function seeded(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) | 0; // magic-ok: mulberry32's constants, copied from the game
      var t = Math.imul(a ^ (a >>> 15), 1 | a); // magic-ok: mulberry32
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; // magic-ok: mulberry32
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296; // magic-ok: mulberry32, 2^32
    };
  }

  function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function mul(a, k) { return [a[0] * k, a[1] * k, a[2] * k]; }
  function len(a) { return Math.hypot(a[0], a[1], a[2]); }
  function norm(a) { return mul(a, 1 / (len(a) || 1)); }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function lerp(a, b, t) { return add(mul(a, 1 - t), mul(b, t)); }
  function wobble(R, share) { return 1 - share / 2 + R() * share; }

  /* The crown first: `count - 1` puffs around a ring, every other one a little higher and further in, one on top. */
  function puffs(R, count) {
    var ring = count - 1, out = [];
    for (var i = 0; i < ring; i++) {
      var a = ((i + (R() - HALF) * AZ_WOBBLE) / ring) * Math.PI * 2;
      var rho = LEAF * RING * wobble(R, SIZE_WOBBLE), r = LEAF * PUFF_R * wobble(R, SIZE_WOBBLE);
      var odd = i % 2, pull = 1 - odd * INSET;
      var y = HEIGHT * (RING_Y + odd * STAGGER + (R() - HALF) * 2 * Y_WOBBLE);
      out.push({ c: [Math.cos(a) * rho * pull, y, Math.sin(a) * rho * pull], r: [r, r * SQUASH, r] });
    }
    var top = LEAF * TOP_R;
    out.push({ c: [(R() - HALF) * LEAF * TOP_OFFSET, HEIGHT * TOP_Y, (R() - HALF) * LEAF * TOP_OFFSET], r: [top, top * SQUASH, top] });
    return out.map(function (p) {
      var k = (1 + (R() - HALF) * 2 * SIZE_VARIETY) * PUFF_SHRINK;
      return { c: p.c, r: mul(p.r, k) };
    });
  }

  /* The trunk: a gently leaning path from the ground to TRUNK_TOP of the height. */
  function trunk(R) {
    var phase = R() * TURN, endY = HEIGHT * TRUNK_TOP, pts = [], rads = [], base = GIRTH * TRUNK_FLARE;
    for (var i = 0; i <= SEGMENTS + 1; i++) {
      var f = i / (SEGMENTS + 1), lean = BEND * HEIGHT * Math.sin(f * Math.PI * BEND_REACH) * f;
      pts.push([Math.cos(phase) * lean, f * endY, Math.sin(phase) * lean]);
      rads.push(base * (1 - (1 - TRUNK_TAPER) * f));
    }
    return { pts: pts, rads: rads };
  }

  /* Which puffs get a branch: spread evenly around the tree by direction. */
  function anchors(list, n) {
    var order = list.map(function (_, i) { return i; }).sort(function (a, b) {
      return Math.atan2(list[a].c[2], list[a].c[0]) - Math.atan2(list[b].c[2], list[b].c[0]);
    });
    var out = [];
    for (var k = 0; k < n; k++) out.push(order[Math.floor(((k + HALF) * order.length) / n)]);
    return out;
  }

  /* One branch: from the trunk top to a point just inside its puff, bowed up and a little sideways. */
  function branch(R, from, puff, k) {
    var swirl = (k + 1) * SWIRL_STEP, inward = norm(sub(from, puff.c));
    var depth = TIP_DEPTH * Math.min(puff.r[0], puff.r[1], puff.r[2]);
    var tip = add(puff.c, mul(norm(add(inward, [Math.cos(swirl) * SWIRL_PULL, 0, Math.sin(swirl) * SWIRL_PULL])), depth));
    var span = sub(tip, from), side = norm(cross(span, [0, 1, 0])), pts = [from.slice()];
    for (var i = 1; i < SEGMENTS; i++) {
      var f = i / SEGMENTS, bow = Math.sin(f * Math.PI) * len(span);
      pts.push(add(add(lerp(from, tip, f), mul(side, bow * BRANCH_WOBBLE * (R() - HALF) * 2)), [0, bow * BRANCH_BOW, 0]));
    }
    pts.push(tip);
    return pts;
  }

  /* The whole tree for one seed: puffs, trunk, then `branchCount` branches. Pure: same arguments, same tree. */
  function grow(seed, branchCount, puffCount) {
    var R = seeded(seed), crown = puffs(R, puffCount), t = trunk(R), from = t.pts[t.pts.length - 1];
    var r0 = t.rads[t.rads.length - 1] * BRANCH_START_RADIUS;
    var branches = anchors(crown, branchCount).map(function (ci, k) {
      return { pts: branch(R, from, crown[ci], k), r0: r0, puff: ci };
    });
    return { puffs: crown, trunk: t, branches: branches };
  }

  function px(p) { return [(CX + p[0] * SCALE).toFixed(1), (GROUND - p[1] * SCALE).toFixed(1)]; }

  /* A limb as one tapered outline: each point pushed out both ways, square to the limb, by its radius. */
  function limb(pts, radiusAt) {
    var flat = pts.map(function (p) { return [CX + p[0] * SCALE, GROUND - p[1] * SCALE]; }), left = [], right = [];
    flat.forEach(function (p, i) {
      var a = flat[Math.max(i - 1, 0)], b = flat[Math.min(i + 1, flat.length - 1)];
      var dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, r = radiusAt(i) * SCALE;
      left.push((p[0] - (dy / d) * r).toFixed(1) + " " + (p[1] + (dx / d) * r).toFixed(1));
      right.unshift((p[0] + (dy / d) * r).toFixed(1) + " " + (p[1] - (dx / d) * r).toFixed(1));
    });
    return '<path class="tree__wood" d="M' + left.concat(right).join(" L ") + ' Z"/>';
  }

  function ellipse(p, fed) {
    var c = px(p.c);
    return '<ellipse class="tree__puff' + (fed ? " tree__puff--fed" : "") + '" cx="' + c[0] + '" cy="' + c[1] +
      '" rx="' + (p.r[0] * SCALE).toFixed(1) + '" ry="' + (p.r[1] * SCALE).toFixed(1) + '"/>';
  }

  /* SVG markup for a grown tree, side view, x-ray: the puffs far side first, then the wood over all of them so every
     branch shows, then a dot at each branch tip. */
  function draw(t) {
    var fed = {}, crown = "", wood = "", tips = "";
    t.branches.forEach(function (b) { fed[b.puff] = true; });
    t.puffs.map(function (p, i) { return i; }).sort(function (a, b) { return t.puffs[a].c[2] - t.puffs[b].c[2]; })
      .forEach(function (i) { crown += ellipse(t.puffs[i], fed[i]); });
    wood += limb(t.trunk.pts, function (i) { return t.trunk.rads[i]; });
    t.branches.forEach(function (b) {
      var last = b.pts.length - 1;
      wood += limb(b.pts, function (i) { return b.r0 * (1 - (1 - BRANCH_TAPER) * (i / last)); });
      var d = px(b.pts[last]);
      tips += '<circle class="tree__tip" cx="' + d[0] + '" cy="' + d[1] + '" r="' + TIP_DOT + '"/>';
    });
    return crown + wood + tips;
  }

  function mount(fig) {
    var box = fig.querySelector(".widget"), g = box.querySelector(".tree__g"), button = box.querySelector("[data-seed]");
    var branches = box.querySelector('[data-in="branches"]'), crown = box.querySelector('[data-in="puffs"]');
    var seed = +button.getAttribute("data-seed");
    function show(key, text) {
      box.querySelectorAll('[data-out="' + key + '"]').forEach(function (el) { el.textContent = text; });
    }
    function render() {
      g.innerHTML = draw(grow(seed, +branches.value, +crown.value));
      show("branches", branches.value);
      show("puffs", crown.value);
      show("seed", seed);
    }
    branches.addEventListener("input", render);
    crown.addEventListener("input", render);
    button.addEventListener("click", function () {
      seed = 1 + Math.floor(Math.random() * MAX_SEED);
      render();
    });
    render();
    fig.querySelector("img").hidden = true;
    box.hidden = false;
  }

  window.LAB_TREE = { grow: grow, draw: draw };
  document.querySelectorAll('[data-widget="tree"]').forEach(mount);
})();

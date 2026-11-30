/* The bow widget: one branch, from the trunk to a puff. A straight line would look like a coat rack, so each point
   along it is lifted by lift = sin(pi x f) x length x 0.1, where f runs 0 at the trunk to 1 at the puff
   (loftio tree-facets.mjs branchPath, BRANCH_BOW 0.1, BRANCH_SEGMENTS 3). The game adds a small seeded sideways kink. */
(function () {
  "use strict";
  // the drawing: the trunk low left, the puff up right, in lab.py's 600 x 400 box
  const FROM = [90, 330]; // magic-ok: px in lab.py's 600 x 400 box, the branch's start low left
  const TO = [500, 180]; // magic-ok: px, the branch's end up right, room above for a lift of 0.5
  const PUFF_R = 56;
  const DOT = 6;
  const BOX_BOTTOM = 400;
  const TRUNK_W = 30; // half-width at the ground, px
  const TRUNK_TOP_W = 18; // half-width where the branch leaves, px

  /* Points along a straight branch `length` long: x along it, y the lift at that point. */
  function points(lift, segments, length) {
    var out = [];
    for (var i = 0; i <= segments; i++) {
      var f = i / segments;
      out.push({ x: f * length, y: Math.sin(f * Math.PI) * length * lift, f: f });
    }
    return out;
  }

  function xy(a) { return a[0].toFixed(1) + " " + a[1].toFixed(1); }

  /* The trunk: wide at the box's bottom edge, narrowing to the branch's start. */
  function trunk() {
    var x = FROM[0], top = FROM[1] - TRUNK_TOP_W;
    return '<path class="bow__trunk" d="M' + (x - TRUNK_W) + " " + BOX_BOTTOM + " L " + (x - TRUNK_TOP_W) + " " + top +
      " L " + (x + TRUNK_TOP_W) + " " + top + " L " + (x + TRUNK_W) + " " + BOX_BOTTOM + ' Z"/>';
  }

  /* SVG markup: trunk stub, puff, the straight line dashed, a tick from it up to each lifted point, the branch, dots. */
  function draw(lift, segments) {
    var dx = TO[0] - FROM[0], dy = TO[1] - FROM[1], length = Math.hypot(dx, dy);
    var straight = [], bowed = [], ticks = "", dots = "";
    points(lift, segments, length).forEach(function (p) {
      var s = [FROM[0] + dx * p.f, FROM[1] + dy * p.f], b = [s[0], s[1] - p.y];
      straight.push(s);
      bowed.push(b);
      if (p.y > 0) ticks += '<line class="bow__tick" x1="' + s[0].toFixed(1) + '" y1="' + s[1].toFixed(1) + '" x2="' + b[0].toFixed(1) + '" y2="' + b[1].toFixed(1) + '"/>';
      dots += '<circle class="bow__point" cx="' + b[0].toFixed(1) + '" cy="' + b[1].toFixed(1) + '" r="' + DOT + '"/>';
    });
    return trunk() +
      '<circle class="bow__puff" cx="' + TO[0] + '" cy="' + TO[1] + '" r="' + PUFF_R + '"/>' +
      '<path class="bow__straight" d="M' + xy(straight[0]) + " L " + xy(straight[straight.length - 1]) + '"/>' + ticks +
      '<path class="bow__branch" d="M' + bowed.map(xy).join(" L ") + '"/>' + dots;
  }

  window.LAB_BOW = { points: points, draw: draw };
  window.LAB_WIDGET("bow", function (v) { return draw(v.lift, v.segments); });
})();

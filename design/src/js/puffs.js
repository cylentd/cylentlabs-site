/* The puffs widget: the oak's crown seen from above. Each puff gets an angle around the trunk and a distance out:
   angle = i / count x 2pi, distance = 1.2 x leaf, and every odd puff comes `pull` of the way closer in
   (loftio tree-facets.mjs LAYOUTS.canopy). The game adds a seeded wobble to each; this shows the clean rule. */
(function () {
  "use strict";
  const O = window.LAB_OAK;
  // the drawing: centre of lab.py's 600 x 400 box; 34 px to a world unit fits the ring plus a full puff
  const CX = 300, CY = 200, SCALE = 34;
  const TRUNK_R = O.GIRTH * O.TRUNK_FLARE * O.TRUNK_TAPER; // the trunk's radius at its top, where it meets the crown

  /* Puffs around the ring, in world units seen from above: x east, y south. */
  function place(count, pull) {
    var out = [];
    for (var i = 0; i < count; i++) {
      var angle = (i / count) * Math.PI * 2, odd = i % 2 === 1;
      var distance = O.LEAF * O.RING * (odd ? 1 - pull : 1);
      out.push({ x: Math.cos(angle) * distance, y: Math.sin(angle) * distance, r: O.LEAF * O.PUFF_R, odd: odd });
    }
    return out;
  }

  function at(v) { return (v * SCALE).toFixed(1); }

  /* SVG markup: the ring, the puffs, a spoke from the trunk to each, the trunk, and each puff's i. */
  function draw(puffs) {
    var ring = '<circle class="puffs__ring" cx="' + CX + '" cy="' + CY + '" r="' + at(O.LEAF * O.RING) + '"/>';
    var shapes = "", spokes = "", labels = "";
    puffs.forEach(function (p, i) {
      var x = (CX + p.x * SCALE).toFixed(1), y = (CY + p.y * SCALE).toFixed(1);
      shapes += '<circle class="puffs__puff' + (p.odd ? " puffs__puff--odd" : "") + '" cx="' + x + '" cy="' + y + '" r="' + at(p.r) + '"/>';
      spokes += '<line class="puffs__spoke" x1="' + CX + '" y1="' + CY + '" x2="' + x + '" y2="' + y + '"/>';
      labels += '<text class="puffs__i" x="' + x + '" y="' + y + '">' + i + "</text>";
    });
    var trunk = '<circle class="puffs__trunk" cx="' + CX + '" cy="' + CY + '" r="' + at(TRUNK_R) + '"/>';
    return ring + shapes + spokes + trunk + labels;
  }

  window.LAB_PUFFS = { place: place, draw: draw };
  window.LAB_WIDGET("puffs", function (v) { return draw(place(v.count, v.pull)); });
})();

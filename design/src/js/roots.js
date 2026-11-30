/* The roots widget on a lab note: two sliders reshape a trunk's base live, using the line Plush Valley grows its
   roots with, radius * (1 + bulge * sin(angle * lobes)). lab.py renders the controls hidden beside a fallback image;
   this swaps them in. Without this script the reader keeps the animated picture. */
(function () {
  "use strict";
  // points around the outline: at 9 roots and 0.5 bulge, 180 still draws each lobe as a smooth curve
  var POINTS = 180; // magic-ok: outline resolution, named here; the comment above says where it came from
  var BULGE_DIGITS = 2; // the slider steps by 0.01

  function path(lobes, bulge, ring) {
    var parts = [];
    for (var i = 0; i < POINTS; i++) {
      var angle = (i / POINTS) * Math.PI * 2;
      var radius = ring.r * (1 + bulge * Math.sin(angle * lobes));
      parts.push((ring.cx + radius * Math.cos(angle)).toFixed(1) + " " + (ring.cy + radius * Math.sin(angle)).toFixed(1));
    }
    return "M" + parts.join(" L ") + " Z";
  }

  function format(bulge) {
    return Number(bulge).toFixed(BULGE_DIGITS);
  }

  function mount(fig) {
    var box = fig.querySelector(".roots");
    var circle = box.querySelector(".roots__ring");
    var shape = box.querySelector(".roots__shape");
    var ring = { cx: +circle.getAttribute("cx"), cy: +circle.getAttribute("cy"), r: +circle.getAttribute("r") };
    var lobes = box.querySelector('[data-in="lobes"]');
    var bulge = box.querySelector('[data-in="bulge"]');
    function show(key, text) {
      box.querySelectorAll('[data-out="' + key + '"]').forEach(function (el) { el.textContent = text; });
    }
    function draw() {
      shape.setAttribute("d", path(+lobes.value, +bulge.value, ring));
      show("lobes", lobes.value);
      show("bulge", format(bulge.value));
    }
    lobes.addEventListener("input", draw);
    bulge.addEventListener("input", draw);
    draw();
    fig.querySelector("img").hidden = true;
    box.hidden = false;
  }

  window.LAB_ROOTS = { POINTS: POINTS, path: path, format: format };
  document.querySelectorAll('[data-widget="roots"]').forEach(mount);
})();

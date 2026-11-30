/* The light widget: one of the oak's puffs on the ground, lit by Plush Valley's sun, moon and sky at the slider's
   hour. The lighting is the core of loftio glsl.js shade(): sky fill blended by how far the surface faces up, the moon
   as a soft wrap light, and sun = sunCol x smoothstep(-0.1, 0.9, n . sun), plus the low-sun wash and the rim glow.
   The game also adds shadows, drifting cloud light and lamps; those are left out. The tone curve is the common fit
   of the ACES curve three.js uses (Narkowicz 2015), so colours are close to the game's, not exact. */
(function () {
  "use strict";
  // the drawing, in lab.py's 600 x 400 box: a puff resting on the horizon, the sun and moon on an arc around it
  const CX = 300, CY = 220, PUFF_R = 110, HORIZON = 330, BOX_W = 600, BOX_H = 400; // magic-ok: px in the 600 x 400 box
  const CELL = 6; // px per shaded cell: about 1,200 cells with the rim's, small enough to hide steps, cheap to redraw
  const ORBIT = 170; // px from the puff's centre to the sun and moon
  const DISC_R = 22; // px, the sun's and moon's radius
  const DISC_PEAK = 1.2; // a disc is its light's colour scaled so the brightest channel is this: bright, but still tinted
  const CLIP_ID = "lab-light-clip", SKY_ID = "lab-light-sky"; // one light widget per page, so fixed ids are unique
  const SHOW_MIN = 0.05; // a disc fainter than this is not drawn (sunDisc, moonDisc fade it in and out)
  // tree-clay-data.mjs GREEN_PALETTES.canopy, as sRGB bytes: the oak's mid green (74c873) for the puff, its dark green
  // (2a7a4e) for the ground. Game data, not site colours, so they live here and not in tokens.css
  const LEAF = [116, 200, 115]; // magic-ok: tree-clay-data.mjs canopy mid green
  const GROUND = [42, 122, 78]; // magic-ok: tree-clay-data.mjs canopy dark green
  // glsl.js shade(): the moon's wrap (dot x .6 + .4, to the power 1.3), the sun's smoothstep edges, the rim's
  // power and edges, the rim's albedo share and floor, and the luminance weights of the low-sun wash
  const MOON_WRAP = 0.6, MOON_FLOOR = 0.4, MOON_POW = 1.3; // magic-ok: glsl.js shade() moon term
  const SUN_EDGE = [-0.1, 0.9]; // magic-ok: glsl.js shade() smoothstep(-.1,.9,sd)
  const RIM_POW = 2.5, RIM_EDGE = [-0.6, 0.4], RIM_ALB = 0.7, RIM_FLOOR = 0.06; // magic-ok: glsl.js shade() rim term
  const WASH_LUMA = [0.3, 0.55, 0.15]; // magic-ok: glsl.js shade() dot(alb, vec3(.3,.55,.15))
  // shade() multiplies the sun by (.45 + .85 x warm) and the moon by (.75 + .25 x warm), the rim by (.5 + .5 x warm),
  // where `warm` drifts with passing clouds; these are those factors at warm = 0.5, the drift's middle
  const SUN_DRIFT = 0.875, MOON_DRIFT = 0.875, RIM_DRIFT = 0.75; // magic-ok: shade() drift factors at warm = .5
  // ACES fit (Narkowicz 2015): x (a x + b) / (x (c x + d) + e)
  const ACES_A = 2.51, ACES_B = 0.03, ACES_C = 2.43, ACES_D = 0.59, ACES_E = 0.14; // magic-ok: Narkowicz 2015 ACES fit
  // sRGB transfer (IEC 61966-2-1): linear below the knee, else 1.055 x^(1/2.4) - 0.055
  const SRGB_KNEE = 0.0031308, SRGB_LIN = 12.92, SRGB_A = 0.055, SRGB_GAMMA = 2.4; // magic-ok: IEC 61966-2-1
  const SRGB_IN_KNEE = 0.04045; // magic-ok: IEC 61966-2-1, the decode side's knee
  const BYTE = 255;
  const MINUTES = 60, HOURS = 24;
  // the viewer looks along the world's -x: screen right is the world's -z, screen up is +y, toward the viewer is +x,
  // so the sun rises on the left (dawn's sunDir z +1) and sets on the right (dusk's z -1)
  const VIEW = [1, 0, 0];

  function linear(bytes) {
    return bytes.map(function (b) {
      var c = b / BYTE;
      return c <= SRGB_IN_KNEE ? c / SRGB_LIN : Math.pow((c + SRGB_A) / (1 + SRGB_A), SRGB_GAMMA);
    });
  }
  const LEAF_LIN = linear(LEAF), GROUND_LIN = linear(GROUND);

  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function smooth(e0, e1, x) { var t = Math.min(Math.max((x - e0) / (e1 - e0), 0), 1); return t * t * (3 - 2 * t); } // magic-ok: smoothstep's 3 - 2t

  /* How much sun a surface facing `n` gets, 0 to 1: shade()'s smoothstep(-.1, .9, n . sun). */
  function sunTerm(n, s) { return smooth(SUN_EDGE[0], SUN_EDGE[1], dot(n, s.sunDir)); }

  /* Linear colour of a surface facing `n` (unit, world axes) with albedo `alb`, lit by day state `s`. */
  function shade(n, s, alb) {
    alb = alb || LEAF_LIN;
    var up = n[1] / 2 + 1 / 2, sun = sunTerm(n, s);
    var moon = Math.pow(Math.max(dot(n, s.moonDir) * MOON_WRAP + MOON_FLOOR, 0), MOON_POW);
    var rim = Math.pow(Math.min(Math.max(1 - dot(n, VIEW), 0), 1), RIM_POW) * smooth(RIM_EDGE[0], RIM_EDGE[1], dot(n, s.sunDir));
    var luma = dot(alb, WASH_LUMA);
    return alb.map(function (a, i) {
      var amb = s.ambLo[i] + (s.ambHi[i] - s.ambLo[i]) * up;
      return a * (amb + s.moonCol[i] * moon * MOON_DRIFT + s.sunCol[i] * sun * SUN_DRIFT) +
        s.sunWash[i] * luma * sun * SUN_DRIFT + (a * RIM_ALB + RIM_FLOOR) * s.rimCol[i] * rim * RIM_DRIFT;
    });
  }

  /* One linear channel to a 0-255 screen value: exposure, the ACES fit, then sRGB. */
  function tone(v, exposure) {
    var x = v * exposure;
    x = Math.min(Math.max((x * (ACES_A * x + ACES_B)) / (x * (ACES_C * x + ACES_D) + ACES_E), 0), 1);
    x = x <= SRGB_KNEE ? x * SRGB_LIN : (1 + SRGB_A) * Math.pow(x, 1 / SRGB_GAMMA) - SRGB_A;
    return Math.round(x * BYTE);
  }

  function rgb(c, exposure) { return "rgb(" + c.map(function (v) { return tone(v, exposure); }).join(",") + ")"; }

  /* "18:00" for 18, "06:30" for 6.5; 24 is midnight again. */
  function clock(hour) {
    var m = Math.round(hour * MINUTES) % (HOURS * MINUTES);
    function pad(n) { return (n < 10 ? "0" : "") + n; } // magic-ok: two-digit padding
    return pad(Math.floor(m / MINUTES)) + ":" + pad(m % MINUTES);
  }

  /* The sky: the game's four sky colours, top to horizon, as one gradient. */
  function sky(s) {
    var stops = [s.skyZen, s.skyMid, s.skyLow, s.skyHor];
    return '<linearGradient id="' + SKY_ID + '" x1="0" y1="0" x2="0" y2="1">' + stops.map(function (c, i) {
      return '<stop offset="' + (i / (stops.length - 1)).toFixed(3) + '" stop-color="' + rgb(c, s.exposure) + '"/>';
    }).join("") + "</linearGradient>";
  }

  function disc(cls, dir, show, colour, s) {
    if (show < SHOW_MIN || dir[1] <= 0) return "";
    var sx = -dir[2], sy = dir[1], k = 1 / Math.hypot(sx, sy), peak = Math.max.apply(null, colour);
    if (peak <= 0) return "";
    var fill = colour.map(function (v) { return v / peak * DISC_PEAK / s.exposure; });
    return '<circle class="' + cls + '" cx="' + (CX + sx * k * ORBIT).toFixed(1) + '" cy="' + (CY - sy * k * ORBIT).toFixed(1) +
      '" r="' + DISC_R + '" fill="' + rgb(fill, s.exposure) + '" opacity="' + show.toFixed(2) + '"/>';
  }

  /* SVG markup for day state `s`: the sky, the sun and moon, the ground, then the puff in shaded cells clipped round. */
  function draw(s) {
    var out = "<defs>" + sky(s) + '<clipPath id="' + CLIP_ID + '"><circle cx="' + CX + '" cy="' + CY + '" r="' + PUFF_R + '"/></clipPath></defs>';
    out += '<rect class="light__sky" x="0" y="0" width="' + BOX_W + '" height="' + HORIZON + '" fill="url(#' + SKY_ID + ')"/>';
    out += disc("light__sun", s.sunDir, s.sunDisc, s.sunCol, s) + disc("light__moon", s.moonSpotDir, s.moonDisc, s.moonCol, s);
    out += '<rect class="light__ground" x="0" y="' + HORIZON + '" width="' + BOX_W + '" height="' + (BOX_H - HORIZON) +
      '" fill="' + rgb(shade([0, 1, 0], s, GROUND_LIN), s.exposure) + '"/>';
    out += '<g clip-path="url(#' + CLIP_ID + ')">';
    // a cell is drawn when any part of it can show inside the clip circle; its normal is taken at its centre, held
    // just inside the rim so an edge cell still gets a real one
    var reach = 1 + CELL / PUFF_R;
    for (var y = CY - PUFF_R; y < CY + PUFF_R; y += CELL) {
      for (var x = CX - PUFF_R; x < CX + PUFF_R; x += CELL) {
        var px = (x + CELL / 2 - CX) / PUFF_R, py = (CY - y - CELL / 2) / PUFF_R, r2 = px * px + py * py;
        if (r2 > reach * reach) continue;
        if (r2 > 1) { var k = 1 / Math.sqrt(r2); px *= k; py *= k; r2 = 1; }
        var pz = Math.sqrt(1 - r2), n = [pz, py, -px]; // screen (right, up, toward) to world (x, y, z)
        out += '<rect class="light__cell" x="' + x + '" y="' + y + '" width="' + (CELL + 1) + '" height="' + (CELL + 1) +
          '" fill="' + rgb(shade(n, s), s.exposure) + '"/>';
      }
    }
    return out + "</g>";
  }

  window.LAB_LIGHT = { sunTerm: sunTerm, shade: shade, tone: tone, clock: clock, draw: draw };
  window.LAB_WIDGET("light", function (v) { return draw(window.LAB_DAY.state(v.time)); }, null,
    function (key, value) { return clock(value); });
})();

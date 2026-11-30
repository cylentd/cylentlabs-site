/* Plush Valley's day, for the lab note's light widget. Source: loftio game/prototypes/loft-world/src
   day-data.mjs (DAY_KEYS, KEY_ORDER; exposure LOOK.exposure 1.12 from terrain-look-data.mjs) and day-model.mjs
   (dayState: an eased blend between neighbouring keyframes, wrapping at midnight; directions re-normalised).
   Only the keys the widget draws are copied. Colours are linear, before the game's exposure and tone curve. */
(function () {
  "use strict";
  const HOURS = 24;
  const KEYS = {
    night: {
      sunDir: [0, -0.6, 0.2], moonDir: [0.3, 0.8, 0.5], moonSpotDir: [-0.3, 0.42, -0.85], // magic-ok: day-data.mjs night
      sunCol: [0, 0, 0], moonCol: [0.3, 0.42, 0.8], ambLo: [0.05, 0.04, 0.1], ambHi: [0.06, 0.1, 0.3], // magic-ok: day-data.mjs night
      rimCol: [0.65, 0.6, 0.7], sunWash: [0, 0, 0], // magic-ok: day-data.mjs night
      skyZen: [0.003, 0.006, 0.025], skyMid: [0.012, 0.025, 0.075], skyLow: [0.03, 0.05, 0.11], skyHor: [0.06, 0.08, 0.16], // magic-ok: day-data.mjs night
      moonDisc: 1, sunDisc: 0, exposure: 1.12 // magic-ok: day-data.mjs night
    },
    dawn: {
      sunDir: [0.38, 0.13, 1], moonDir: [-0.3, 0.3, -0.6], moonSpotDir: [0.75, 0.2, 0.3], // magic-ok: day-data.mjs dawn
      sunCol: [1.1, 0.64, 0.44], moonCol: [0.36, 0.42, 0.74], ambLo: [0.1, 0.11, 0.2], ambHi: [0.17, 0.24, 0.46], // magic-ok: day-data.mjs dawn
      rimCol: [1.3, 0.75, 0.55], sunWash: [0.5, 0.22, 0.12], // magic-ok: day-data.mjs dawn
      skyZen: [0.035, 0.09, 0.27], skyMid: [0.13, 0.2, 0.43], skyLow: [0.82, 0.48, 0.52], skyHor: [1.0, 0.62, 0.44], // magic-ok: day-data.mjs dawn
      moonDisc: 0.3, sunDisc: 1, exposure: 1.05 // magic-ok: day-data.mjs dawn
    },
    noon: {
      sunDir: [0.25, 0.9, 0.3], moonDir: [-0.3, -0.6, 0.5], moonSpotDir: [0.3, -0.6, 0.1], // magic-ok: day-data.mjs noon
      sunCol: [0.82, 0.74, 0.58], moonCol: [0, 0, 0], ambLo: [0.16, 0.15, 0.14], ambHi: [0.2, 0.3, 0.48], // magic-ok: day-data.mjs noon
      rimCol: [0.65, 0.6, 0.7], sunWash: [0, 0, 0], // magic-ok: day-data.mjs noon
      skyZen: [0.05, 0.17, 0.5], skyMid: [0.11, 0.28, 0.62], skyLow: [0.25, 0.43, 0.72], skyHor: [0.48, 0.62, 0.8], // magic-ok: day-data.mjs noon
      moonDisc: 0, sunDisc: 1, exposure: 0.85 // magic-ok: day-data.mjs noon
    },
    gold: {
      sunDir: [-0.3, 0.3, -0.8], moonDir: [0.3, 0.2, 0.6], moonSpotDir: [-0.6, 0.3, -0.7], // magic-ok: day-data.mjs gold
      sunCol: [1.25, 0.78, 0.36], moonCol: [0.05, 0.07, 0.12], ambLo: [0.12, 0.1, 0.13], ambHi: [0.13, 0.2, 0.44], // magic-ok: day-data.mjs gold
      rimCol: [1.5, 0.9, 0.4], sunWash: [0.55, 0.26, 0.03], // magic-ok: day-data.mjs gold
      skyZen: [0.04, 0.12, 0.42], skyMid: [0.12, 0.25, 0.56], skyLow: [0.9, 0.6, 0.34], skyHor: [1.1, 0.7, 0.3], // magic-ok: day-data.mjs gold
      moonDisc: 0, sunDisc: 1, exposure: 0.95 // magic-ok: day-data.mjs gold
    },
    dusk: {
      sunDir: [-0.38, 0.13, -1], moonDir: [0.45, 0.75, 0.55], moonSpotDir: [-0.52, 0.46, -0.72], // magic-ok: day-data.mjs dusk
      sunCol: [0.65, 0.46, 0.32], moonCol: [0.38, 0.5, 0.76], ambLo: [0.085, 0.05, 0.11], ambHi: [0.085, 0.12, 0.32], // magic-ok: day-data.mjs dusk
      rimCol: [0.65, 0.6, 0.7], sunWash: [0, 0, 0], // magic-ok: day-data.mjs dusk
      skyZen: [0.004, 0.009, 0.032], skyMid: [0.018, 0.035, 0.09], skyLow: [0.065, 0.085, 0.14], skyHor: [0.24, 0.19, 0.19], // magic-ok: day-data.mjs dusk
      moonDisc: 1, sunDisc: 1, exposure: 1.12 // magic-ok: day-data.mjs dusk
    }
  };
  // KEY_ORDER, as hours: t x 24 (night 0, dawn .25, noon .5, gold .6, dusk .75)
  const ORDER = [["night", 0], ["dawn", 6], ["noon", 12], ["gold", 14.4], ["dusk", 18]]; // magic-ok: day-data.mjs KEY_ORDER x 24

  function ease(f) { return f * f * (3 - 2 * f); } // magic-ok: smoothstep's 3 - 2f, as day-model.mjs ease
  function lerp(a, b, f) { return a * (1 - f) + b * f; }
  function unit(v) { var k = 1 / Math.hypot(v[0], v[1], v[2]); return v.map(function (x) { return x * k; }); }

  /* Everything the widget draws at `hour` (any number; wraps at midnight). */
  function state(hour) {
    var h = ((hour % HOURS) + HOURS) % HOURS, i = ORDER.length - 1;
    while (ORDER[i][1] > h) i--;
    var a = ORDER[i], b = ORDER[(i + 1) % ORDER.length];
    var span = (b[1] > a[1] ? b[1] : b[1] + HOURS) - a[1], f = ease((h - a[1]) / span);
    var A = KEYS[a[0]], B = KEYS[b[0]], s = {};
    Object.keys(A).forEach(function (key) {
      var v = Array.isArray(A[key]) ? A[key].map(function (x, j) { return lerp(x, B[key][j], f); }) : lerp(A[key], B[key], f);
      s[key] = /Dir$/.test(key) ? unit(v) : v;
    });
    return s;
  }

  window.LAB_DAY = { KEYS: KEYS, ORDER: ORDER, state: state };
})();

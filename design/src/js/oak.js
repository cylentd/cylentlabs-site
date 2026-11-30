/* Plush Valley's oak recipe, shared by the lab note's tree, puffs and bow widgets. World units.
   Sources, all in loftio game/prototypes/loft-world/src: world.js (the oak's height, leaf, girth),
   tree-clay-data.mjs (RECIPES.canopy, PUFF_SHRINK, CLAY_CLUMP), tree-facets-data.mjs (FACET), tree-facets.mjs. */
(function () {
  "use strict";
  // world.js: makeTree({ archetype: 'canopy', height: 10.5, girth: 0.8, leaf: 2.6 })
  var HEIGHT = 10.5;
  var LEAF = 2.6;
  var GIRTH = 0.8;
  // tree-clay-data.mjs RECIPES.canopy: the ring of puffs
  var RING = 1.2;
  var RING_Y = 0.7;
  var PUFF_R = 0.72;
  var SQUASH = 0.85;
  var TOP_Y = 0.86;
  var TOP_R = 0.85;
  var STAGGER = 0.07;
  var INSET = 0.3;
  var TRUNK_TOP = 0.55;
  var BEND = 0.07;
  // tree-facets-data.mjs FACET: trunk and branches
  var TRUNK_FLARE = 1.5;
  var TRUNK_TAPER = 0.55;
  var SEGMENTS = 3;
  var TIP_DEPTH = 0.3;
  var BRANCH_START_RADIUS = 0.8;
  var BRANCH_TAPER = 0.3;
  var BRANCH_WOBBLE = 0.12;
  var BRANCH_BOW = 0.1;
  // tree-facets.mjs: trunkPath's lean curve and phase, layout wobbles, branchPath's swirl
  var BEND_REACH = 0.9;
  var TURN = 6;
  var AZ_WOBBLE = 0.35;
  var Y_WOBBLE = 0.06;
  var TOP_OFFSET = 0.3;
  var SIZE_WOBBLE = 0.3;
  var SWIRL_STEP = 2.1;
  var SWIRL_PULL = 0.3;
  // tree-clay-data.mjs: CLAY_CLUMP.SIZE_VARIETY, PUFF_SHRINK
  var SIZE_VARIETY = 0.2;
  var PUFF_SHRINK = 0.9;

  window.LAB_OAK = {
    HEIGHT: HEIGHT, LEAF: LEAF, GIRTH: GIRTH,
    RING: RING, RING_Y: RING_Y, PUFF_R: PUFF_R, SQUASH: SQUASH, TOP_Y: TOP_Y, TOP_R: TOP_R, STAGGER: STAGGER, INSET: INSET,
    TRUNK_TOP: TRUNK_TOP, BEND: BEND, TRUNK_FLARE: TRUNK_FLARE, TRUNK_TAPER: TRUNK_TAPER, BEND_REACH: BEND_REACH, TURN: TURN,
    SEGMENTS: SEGMENTS, TIP_DEPTH: TIP_DEPTH, BRANCH_START_RADIUS: BRANCH_START_RADIUS, BRANCH_TAPER: BRANCH_TAPER,
    BRANCH_WOBBLE: BRANCH_WOBBLE, BRANCH_BOW: BRANCH_BOW,
    AZ_WOBBLE: AZ_WOBBLE, Y_WOBBLE: Y_WOBBLE, TOP_OFFSET: TOP_OFFSET, SIZE_WOBBLE: SIZE_WOBBLE,
    SIZE_VARIETY: SIZE_VARIETY, PUFF_SHRINK: PUFF_SHRINK, SWIRL_STEP: SWIRL_STEP, SWIRL_PULL: SWIRL_PULL
  };
})();

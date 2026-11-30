/* Plush Valley's oak recipe, shared by the lab note's tree, puffs and bow widgets. World units.
   Sources, all in loftio game/prototypes/loft-world/src: world.js (the oak's height, leaf, girth),
   tree-clay-data.mjs (RECIPES.canopy, PUFF_SHRINK, CLAY_CLUMP), tree-facets-data.mjs (FACET), tree-facets.mjs. */
(function () {
  "use strict";
  // world.js: makeTree({ archetype: 'canopy', height: 10.5, girth: 0.8, leaf: 2.6 })
  const HEIGHT = 10.5;
  const LEAF = 2.6;
  const GIRTH = 0.8;
  // tree-clay-data.mjs RECIPES.canopy: the ring of puffs
  const RING = 1.2;
  const RING_Y = 0.7;
  const PUFF_R = 0.72;
  const SQUASH = 0.85;
  const TOP_Y = 0.86;
  const TOP_R = 0.85;
  const STAGGER = 0.07;
  const INSET = 0.3;
  const TRUNK_TOP = 0.55;
  const BEND = 0.07;
  // tree-facets-data.mjs FACET: trunk and branches
  const TRUNK_FLARE = 1.5;
  const TRUNK_TAPER = 0.55;
  const SEGMENTS = 3;
  const TIP_DEPTH = 0.3;
  const BRANCH_START_RADIUS = 0.8;
  const BRANCH_TAPER = 0.3;
  const BRANCH_WOBBLE = 0.12;
  const BRANCH_BOW = 0.1;
  // tree-facets.mjs: trunkPath's lean curve and phase, layout wobbles, branchPath's swirl
  const BEND_REACH = 0.9;
  const TURN = 6;
  const AZ_WOBBLE = 0.35;
  const Y_WOBBLE = 0.06;
  const TOP_OFFSET = 0.3;
  const SIZE_WOBBLE = 0.3;
  const SWIRL_STEP = 2.1;
  const SWIRL_PULL = 0.3;
  // tree-clay-data.mjs: CLAY_CLUMP.SIZE_VARIETY, PUFF_SHRINK
  const SIZE_VARIETY = 0.2;
  const PUFF_SHRINK = 0.9;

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

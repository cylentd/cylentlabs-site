---
title: Built, written, captured
date: 2026-11-29
summary: Three ways to make a 3D world: model it by hand, write it as code, or capture it from photos. Plush Valley, my current game prototype, has no 3D model files at all.
draft: true
---

A 3D object can be built by hand, written as code, or captured with a camera. Plush Valley, the game I'm prototyping, takes the second path. Its valley, trees, sky and water are made in code: about 1.5 MB for the whole game, with zero model files.

## Built: an artist shapes every triangle

A graphics card draws one thing: triangles. A traditional game asset is a shell of them, shaped by an artist in a tool like Blender, then painted with texture images and saved to a file. The file lists every corner point of every triangle. More detail means more points, and more points mean a bigger download.

## Written: ship the recipe, not the object

Code art reaches the same triangles a different way. Instead of a file full of points, the game ships the instructions for making them, and the player's device builds the object while the game loads.

```
BUILT     artist makes tree -> file holds every point -> download -> screen
WRITTEN   file holds the recipe -> download -> device builds tree -> screen
```

A knitting pattern and a sweater describe the same object. The pattern fits on one page; the sweater is thousands of stitches. Code art mails the pattern.

A tree in Plush Valley takes three steps:

- **Build.** A loop places points in a circle for the crown. `sin(angle * 5)` pushes some out and pulls others in, giving five leafy bumps. Every three neighbouring points become a triangle. The same two lines produce 30 points or 30,000.
- **Shade.** A shader, a small program on the graphics card, colours each pixel by how directly its surface faces the sun. The colour comes from that formula, not a painted image, so moving the sun relights the whole valley.
- **Animate.** Each frame, every point shifts sideways by `sin(time * 1.1 + position)`, scaled by its height. Roots stay planted and crowns sway. Each tree's position offsets its swing, so the forest never moves in lockstep.

One recipe plus a seed number per tree makes a whole forest where no two trees match. The trade: the device does the building, so download size turns into load time.

## Why this is new, though the method is not

Code art is 40 years old. Elite (1984) generated eight galaxies on a machine with about 32 KB of memory. .kkrieger (2004) fit a 3D shooter into 96 KB. Minecraft builds endless terrain from a seed.

Two things changed:

- **Phones got fast.** Today's phones run shaders well enough for soft light, wind and glow, inside a web browser. Plush Valley targets 30 fps on a Galaxy Z Fold7 and an iPhone 16.
- **AI writes the math.** The method was always rare because it needs someone who can both picture a tree and write the trigonometry for it. Now I describe the look, an AI writes the code, I check a screenshot, and we repeat.

What code can't do well still goes to Blender. Plush Valley's two painted residents, Chomper and Sprout, are images, because a specific character is hard to describe as a formula.

## Captured: a real place, rebuilt from fog

Gaussian splatting skips triangles entirely. You film something from many angles, and software fills the space with millions of soft, see-through, coloured blobs, placed so that from every camera angle they blend back into the photo. Up close it dissolves into fuzz. At normal distance it looks real. AI tools such as World Labs' Marble now generate splat worlds from a single image or a text prompt, with no camera at all.

A splat is not a 360 photo. A 360 tour wraps a flat picture around you at fixed spots: you can turn your head, and to move you jump to the next spot. A splat rebuilds the room's depth, so you can walk anywhere and watch the couch slide in front of the window as you move.

Splats have limits. The lighting in the photos is permanent, so a splat ignores a game's day and night. They barely animate yet. A player can't touch them without invisible collision shapes added in code. And the files are large, though streaming renderers now handle 100 million splats in a browser.

## Each method does a different job

```
FAR    splat       mountains, skyline, a real place     looks real, never moves
MID    code art    trees, grass, water, houses          sways, relights
NEAR   characters  painted or code-built                animated, interactive
```

Code art is small and alive but stylized. Splats look real but stay still. A world can use both: a captured horizon behind a written valley, with characters in front.

### Sources

- Plush Valley file sizes measured from the prototype folder on 2026-11-29: about 1.5 MB of JavaScript, 1 MB of character images, 7.5 MB of music, no model files.
- [Spark 2.0: streaming splat worlds on the web](https://worldlabs.ai/blog/spark-2.0), World Labs.
- [Marble launch](https://www.worldlabs.ai/blog/marble-world-model), World Labs, 2025-11-12.

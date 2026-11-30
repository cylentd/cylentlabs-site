---
title: There are no trees in my forest
date: 2026-11-29
summary: My game has a forest, a river and a sky, and not a single 3D model file. How AI turned art into code, and where Gaussian splats fit next.
tags: game-dev, 3d-art, procedural-generation, gaussian-splatting
draft: false
---

Walk into [Plush Valley](https://loftio.cylentlabs.com/play/valley/?view=play) and you'll see a forest. The trees lean in the wind, each one a little different. Some crowd the riverbank, and a few stand alone on the hills, catching the evening light.

![Plush Valley's title screen: a valley of soft, cushion-shaped trees, a pond, tents and a path, under a dusk sky.](../../assets/lab/valley.webp "Plush Valley. Every tree in this picture was grown by code.")

You won't find a single tree in the game's files. There's no model, no texture, nothing an artist sculpted. The game downloads a recipe instead, a few lines of math that describe what a tree is, and your phone grows the forest from it in the moment before you see it.

The whole 3D world, valley and forest and sky and water, is about 1.5 MB of code, roughly the size of one photo from your phone.

## How 3D art usually gets made

Every 3D game you've played is made of triangles, because triangles are all a graphics card knows how to draw. Under the paint, a character or a castle or a blade of grass is a shell of tiny flat triangles, sometimes thousands of them, sometimes millions.

Normally an artist builds those shells by hand in a tool like [Blender](https://www.blender.org/). They push and pull points until the shape looks right, paint images to wrap around it, and save the result. The saved file lists every corner of every triangle, and that file is what you download.

It works beautifully, but it's slow to make and heavy to ship. Every extra point of detail costs download size and memory.

## The knitting pattern

Think about a knitted sweater. You could mail someone the sweater, bulky and thousands of stitches deep. Or you could mail the knitting pattern: one page that says knit two, purl two, repeat for 80 rows. Both describe the same sweater, and one of them fits in an envelope.

A Blender file is the sweater. Code art is the pattern: the game ships the instructions, and your device does the knitting.

![Built: a file listing every point of the tree. Written: a few lines of code, which the phone turns into the same tree.](../../assets/lab/pattern.svg "Same tree, two very different downloads.")

The graphics card can't tell the difference. By the time it draws, it gets the same list of triangles either way. All that changes is who wrote the list: an artist months ago, or a formula on your phone a second ago.

## How the math grows a tree

Plush Valley grows every tree with the same four steps.

![An animated tree: the trunk grows upward drifting slightly, forks twice, sprouts a soft puff at every branch tip, then sways in the wind.](../../assets/lab/grow.svg "The game's tree recipe, step by step.")

Each step is a small formula. The surprise is the order: the game grows the leaves before the branches.

### Puffs first

The crown starts as a ring of soft puffs. Each puff gets an angle around the trunk and a distance out from it. Every other puff moves 30% closer in, which turns a clean ring into a lumpy crown:

::widget puffs
![Seen from above: nine puffs appear one by one around a ring, every odd one closer to the trunk.](../../assets/lab/puffs.svg "The crown from above. The odd puffs are the ones pulled in.")

### Then the branches

Each branch runs from the top of the trunk to one puff. A straight line would look like a coat rack, so the game lifts it with a sine curve. The sine is zero at both ends, so the branch stays attached to the trunk and the puff, and it peaks halfway, so the middle arches up:

::widget bow
![One branch from the trunk to a puff, lifting from a straight dashed line into a gentle arch.](../../assets/lab/bow.svg "One branch. Dashed is straight; the curve is the formula.")

Put the two together and you have a tree. The game nudges every angle, distance and branch by a small random amount, and every one of those random choices comes from one seed number. Feed it a different seed and it grows a different tree:

::widget tree
![Three different trees side by side, labeled seed 3, seed 11 and seed 27, each swaying on its own beat.](../../assets/lab/seeds.svg "One recipe, a different tree for every seed.")

A few thousand seeds give you a forest.

The color is a formula too. A shader, a tiny program on the graphics card, colors each pixel by how it faces the sun, so the valley relights itself as day turns to night.

![The same café scene split down the middle: the left half in warm daylight, the right half at night with glowing lights.](../../assets/lab/day-night.webp "The same spot in Plush Valley at two times of day. Nothing was repainted.")

If you want to see how far this goes, [The Book of Shaders](https://thebookofshaders.com/) teaches the same tricks with live examples you can edit in your browser.

## Forty years old, and suddenly practical

I'd love to claim I invented this, but game developers have drawn with math since the early 1980s.

In 1984, [Elite](https://en.wikipedia.org/wiki/Elite_%28video_game%29) generated eight galaxies of star systems on a computer with about 32 KB of memory, because there was no room to store them. Twenty years later a German demo group fit a whole 3D shooter, [.kkrieger](https://en.wikipedia.org/wiki/.kkrieger), into 96 KB. Minecraft still grows its endless worlds from a single seed number.

So why isn't every game made this way? Writing it is brutally hard. You need someone who can picture a tree and also translate it into trigonometry, and that person is rare. An artist with Blender gets there faster, so for decades code art wasn't worth the cost.

Two things changed. Phones got powerful enough to run this math smoothly, soft light and wind included, inside a web browser; Plush Valley runs on [three.js](https://threejs.org/), a free 3D library for the web. And AI learned to write the math.

On Plush Valley I describe what I want, the AI writes the code, and I look at a screenshot and say again, or yes. The trigonometry is the AI's job now.

It isn't always quick. The first close-up cherry trees, in my notes from that day, looked "like spotted egg sacs". Two rounds of tweaking the shading barely helped, so the AI threw the blobs out and grew each tree from a branching skeleton with leaf cards at the tips. I never touched the math, but I did have to know when to stop polishing and start over.

## What code can't draw

Recipes are great at things that follow rules, like hills, trees, water and clouds. They're terrible at anything specific. Try writing a formula for your grandmother's face.

I tried anyway. Plush Valley's neighbors, Puff and Slime, started as paintings, and then I asked the AI to rebuild them in code.

![Two rows. Top: a painted fluffy blue cloud creature beside its code-built version, lumpier, with bigger, wonkier eyes. Bottom: a glossy painted green slime beside its code-built version, flatter and paler.](../../assets/lab/puff-slime.webp "Left: painted. Right: written in code.")

The shapes came out close. Puff is a cloud of lumps on two feet, and Slime is a blob with a wavy skirt. That's easy math, and a few more rounds of "match the painting" would close the gap.

The surface is where code loses. The painted Puff has fur you could almost count, and the painted Slime glows where light passes through the jelly. Code can fake fur with noise and fake jelly with a cheap tint, but doing it for real costs more than a phone can spare. That's why the game's main characters are still painted by hand.

So for rich surfaces there are two old answers: paint them by hand, or describe them in code and pay for it on the graphics card. There's a newer one that does neither. It films the real thing and keeps the surface exactly as the camera saw it.

## Gaussian splats: reality, rebuilt from fog

[Gaussian splatting](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/), introduced by researchers at Inria in 2023, skips triangles entirely. You walk around a real object or room, filming it from every angle; a phone app like [Scaniverse](https://scaniverse.com/) can do the capture. Software then fills the space with millions of tiny, soft, see-through blobs of color, like puffs of spray paint hanging in the air, and nudges each puff until the cloud blends back into the footage from every camera angle.

Up close, it dissolves into fuzz. Step back, and it looks like a photograph you can walk into. The quickest way to get it is to try one: [SuperSplat](https://superspl.at/) has a gallery of captured scenes you can orbit in your browser.

You've probably seen 360° apartment tours and wondered if this is the same thing. A 360° tour is a photo wrapped around you like the inside of a snow globe. You can spin, but to move you have to jump to the next globe. A splat rebuilds the room's depth, so you can walk anywhere, crouch, and lean around the couch. Sway your head and the couch slides in front of the window, the way it does in real life.

![Left: a 360 tour, with fixed spots and dashed jumps between them. Right: a splat, with one smooth path winding through the same room.](../../assets/lab/tour-vs-splat.svg "A 360 tour jumps between spots. A splat lets you walk.")

You don't even need the camera anymore. World Labs' [Marble](https://marble.worldlabs.ai/) generates splat worlds from a single photo or a sentence of text, and their open-source renderer [Spark](https://sparkjs.dev/) streams splat worlds of 100 million blobs in a browser.

## The best worlds will use both

Splats have their own limits. Their lighting is frozen into the footage, so a splat won't notice when my valley turns to night. They barely animate, you can't bump into one without adding invisible shapes in code, and the files are big.

Code art has the opposite trade: it's tiny and alive and easy to change, but it looks stylized.

A world can layer the two, with a captured mountain range on the horizon, a written valley in front of it, and characters up close.

![A scene in three layers: a foggy splat mountain range far away, code-art trees in the middle, a round plush character up close.](../../assets/lab/layers.svg "Far: captured. Middle: written. Near: painted or code-built.")

If I try this in Plush Valley, night is the first problem I'll hit. Look at the café picture above and imagine a splat mountain behind it, still lit like noon on the right-hand side.

So here's the split I'd bet on. Anything that has to move, change or follow the sun gets written, anything that only sits on the horizon looking real gets captured, and the characters you care about get painted by a person. My forest will stay a recipe.

![Glowing paper lanterns hang from a wooden gate at dusk, with pink cherry trees and northern lights beyond.](../../assets/lab/lantern-grove.webp "The lantern grove at dusk. Also code.")

[Come see the rest of Plush Valley](https://loftio.cylentlabs.com/play/valley/?view=play).

### Sources

- Plush Valley sizes measured from the prototype on 2026-11-29: about 1.5 MB of code, 1 MB of character images, 7.5 MB of music, no model files. The tree recipe is the game's own code, drawn here in 2D.
- [3D Gaussian Splatting for Real-Time Radiance Field Rendering](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/), Kerbl et al., Inria, SIGGRAPH 2023.
- [Marble launch](https://www.worldlabs.ai/blog/marble-world-model), World Labs, 2025-11-12.
- [Spark 2.0: streaming splat worlds on the web](https://worldlabs.ai/blog/spark-2.0), World Labs, 2026.

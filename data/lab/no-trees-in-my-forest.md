---
title: There are no trees in my forest
date: 2026-11-29
summary: My game has a forest, a river and a sky, and not a single 3D model file. How AI turned art into code, and where Gaussian splats fit next.
draft: true
---

Walk into Plush Valley and you'll see a forest. The trees lean in the wind, each one a little different. Some crowd the riverbank, and a few stand alone on the hills, catching the evening light.

You won't find a single tree in the game's files. There's no model, no texture, nothing an artist sculpted. The game downloads a recipe instead, a few lines of math that describe what a tree is, and your phone grows the forest from it in the moment before you see it.

The whole game, valley and sky and water included, is about 1.5 MB of code, roughly the size of one photo from your phone.

## How 3D art usually gets made

Every 3D game you've played is made of triangles, because triangles are all a graphics card knows how to draw. Under the paint, a character or a castle or a blade of grass is a shell of tiny flat triangles, sometimes thousands of them, sometimes millions.

Normally an artist builds those shells by hand in a tool like Blender. They push and pull points until the shape looks right, paint images to wrap around it, and save the result. The saved file lists every corner of every triangle, and that file is what you download.

It works beautifully, but it's slow to make and heavy to ship. Every extra point of detail costs download size and memory.

## The knitting pattern

Think about a knitted sweater. You could mail someone the sweater, bulky and thousands of stitches deep. Or you could mail the knitting pattern: one page that says knit two, purl two, repeat for 80 rows. Both describe the same sweater, and one of them fits in an envelope.

A Blender file is the sweater. Code art is the pattern: the game ships the instructions, and your device does the knitting.

![Built: a file listing every point of the tree. Written: a few lines of code, which the phone turns into the same tree.](../../assets/lab/pattern.svg "Same tree, two very different downloads.")

The graphics card can't tell the difference. By the time it draws, it gets the same list of triangles either way. All that changes is who wrote the list: an artist months ago, or a formula on your phone a second ago.

## How a tree comes alive

Plush Valley grows each tree in three steps.

![Step 1: points joined into triangles. Step 2: triangles shaded by the sun. Step 3: the same tree swaying, tops moving most.](../../assets/lab/tree-steps.svg "One tree: place the points, paint them, sway them.")

First the code places the points. It walks around a circle and drops a point every few degrees to outline the crown, and one formula, `sin(angle * 5)`, nudges some points outward and others in. The circle gets five soft bumps and starts to look leafy. Every three neighbouring points become a triangle, and asking for 30 points or 30,000 takes the same two lines of code.

Then it paints them. A shader, a tiny program that runs on the graphics card, colours every pixel by asking how directly that surface faces the sun. Facing it gets bright green; facing away gets deep shadow. No painted image is involved, which is why the valley relights on its own as day turns to night.

Last, it moves them. Every frame, the shader shifts each point a little sideways along `sin(time)`, a wave that swings back and forth forever. Points near the roots barely move and points near the top move most, which is exactly what a tree in the wind does. Each tree's position offsets its swing, so the forest ripples instead of marching in step.

Change one number and the tree grows taller or leans. Give the recipe a different seed and you get a tree nobody has seen before, and a few thousand seeds give you a forest.

## Forty years old, and suddenly practical

I'd love to claim I invented this, but game developers have drawn with math since the early 1980s.

In 1984, Elite generated eight galaxies of star systems on a computer with about 32 KB of memory, because there was no room to store them. Twenty years later a German demo group fit a whole 3D shooter, .kkrieger, into 96 KB. Minecraft still grows its endless worlds from a single seed number.

So why isn't every game made this way? Writing it is brutally hard. You need someone who can picture a tree and also translate it into trigonometry, and that person is rare. An artist with Blender gets there faster, so for decades code art wasn't worth the cost.

Two things changed. Phones got powerful enough to run this math smoothly, soft light and wind included, inside a web browser. And AI learned to write the math.

On Plush Valley I describe what I want, the AI writes the code, and I look at a screenshot and say again, or yes. The trigonometry is the AI's job now.

## What code can't draw

Recipes are great at things that follow rules, like hills, trees, water and clouds. They're terrible at anything specific. Try writing a formula for your grandmother's face.

So Plush Valley's two main characters, Chomper and Sprout, are still painted by hand. For realism, there's a newer technique.

## Gaussian splats: reality, rebuilt from fog

Gaussian splatting skips triangles entirely. You walk around a real object or room, filming it from every angle. Software then fills the space with millions of tiny, soft, see-through blobs of colour, like puffs of spray paint hanging in the air, and nudges each puff until the cloud blends back into the footage from every camera angle.

Up close, it dissolves into fuzz. Step back, and it looks like a photograph you can walk into.

You've probably seen 360° apartment tours and wondered if this is the same thing. A 360° tour is a photo wrapped around you like the inside of a snow globe. You can spin, but to move you have to jump to the next globe. A splat rebuilds the room's depth, so you can walk anywhere, crouch, and lean around the couch. Sway your head and the couch slides in front of the window, the way it does in real life.

![Left: a 360 tour, with fixed spots and dashed jumps between them. Right: a splat, with one smooth path winding through the same room.](../../assets/lab/tour-vs-splat.svg "A 360 tour jumps between spots. A splat lets you walk.")

You don't even need the camera anymore. World Labs' Marble generates splat worlds from a single photo or a sentence of text.

## The best worlds will use both

Splats have their own limits. Their lighting is frozen into the footage, so a splat won't notice when my valley turns to night. They barely animate, you can't bump into one without adding invisible shapes in code, and the files are big.

Code art has the opposite trade: it's tiny and alive and easy to change, but it looks stylized.

A world can layer the two, with a captured mountain range on the horizon, a written valley in front of it, and characters up close.

![A scene in three layers: a foggy splat mountain range far away, low-poly code-art trees in the middle, a round plush character up close.](../../assets/lab/layers.svg "Far: captured. Middle: written. Near: painted or code-built.")

If I try this in Plush Valley, night is the first problem I'll hit. The splat horizon would still be lit like noon while the valley in front of it goes dark.

### Sources

- Plush Valley sizes measured from the prototype on 2026-11-29: about 1.5 MB of code, 1 MB of character images, 7.5 MB of music, no model files.
- [Marble launch](https://www.worldlabs.ai/blog/marble-world-model), World Labs, 2025-11-12.
- [Spark 2.0: streaming splat worlds on the web](https://worldlabs.ai/blog/spark-2.0), World Labs, 2026.

---
title: There are no trees in my forest
date: 2026-11-29
summary: My game has a forest, a river and a sky, and not a single 3D model file. How AI turned art into code, and where Gaussian splats fit next.
draft: true
---

Walk into Plush Valley and you'll see a forest. The trees lean in the wind, each one a little different. Some crowd the riverbank. A few stand alone on the hills, catching the evening light.

None of them exist.

There is no tree file anywhere in the game. No model, no texture, nothing an artist sculpted. What the game downloads is a recipe: a few lines of math that describe what a tree is. Your phone reads the recipe and grows the forest in the moment before you see it.

The whole game, valley and sky and water included, is about 1.5 MB of code. That's roughly the size of one photo from your phone.

## How 3D art usually gets made

Every 3D game you've played is made of triangles. Graphics cards draw nothing else. A character, a castle, a blade of grass: under the paint, each one is a shell of tiny flat triangles, sometimes thousands, sometimes millions.

Normally an artist builds those shells by hand in a tool like Blender. They push and pull points until the shape looks right, paint images to wrap around it, and save the result. The saved file lists every corner of every triangle. That file is what you download.

It works beautifully. It's also slow to make and heavy to ship. More detail means more points, and every point costs download size and memory.

## Mail the pattern, not the sweater

Code art plays a different trick.

Think about a knitted sweater. You could mail someone the sweater: bulky, thousands of stitches. Or you could mail them the knitting pattern, one page that says knit two, purl two, repeat for 80 rows. Both describe the same sweater. One fits in an envelope.

A Blender file is the sweater. Code art is the pattern. The game ships the instructions, and your device does the knitting.

The graphics card can't tell the difference. By the time it draws, it gets the same list of triangles either way. The only question is who wrote the list: an artist months ago, or a formula on your phone a second ago.

## How a tree comes alive

Here is what happens when Plush Valley grows one tree.

**First, it places the points.** The code walks around a circle and drops a point every few degrees to outline the crown. One formula, `sin(angle * 5)`, nudges some points outward and others in, so the circle gets five soft bumps and starts to look leafy. Every three neighbouring points become a triangle. Ask for 30 points or 30,000 and it's the same two lines of code.

**Then, it paints them.** A shader, a tiny program that runs on the graphics card, colours every pixel. It asks one question: how directly does this surface face the sun? Facing it means bright green. Facing away means deep shadow. No painted image is involved, which is why the whole valley relights on its own as day turns to night.

**Finally, it moves them.** Every frame, the shader shifts each point a little sideways, following `sin(time)`, a wave that swings smoothly back and forth forever. Points near the roots barely move. Points near the top move most. That's a tree swaying in the wind. Each tree's position offsets its swing, so the forest ripples instead of marching in step.

Change one number and you get a taller tree, a lopsided one, a bluer one. Give the recipe a different seed and you get a tree nobody has seen before. That's how one recipe becomes a forest.

## Forty years old, and suddenly practical

I'd love to claim I invented this. Game developers have been drawing with math for forty years.

In 1984, Elite generated eight galaxies of star systems on a computer with about 32 KB of memory, because storing them was impossible. In 2004, a German demo group fit an entire 3D shooter, .kkrieger, into 96 KB. Minecraft grows endless worlds from a single seed number.

So why isn't every game made this way? Because writing it is brutally hard. You need someone who can picture a tree and also translate it into trigonometry. That person is rare, and an artist with Blender is faster. For decades, code art wasn't worth the cost.

Two things changed. Phones got powerful enough to run this math smoothly, with soft light and wind, inside a web browser. And AI learned to write the math.

My workflow on Plush Valley now looks like this. I describe what I want. The AI writes the code. I look at a screenshot and say again, or yes. The rare skill stopped being the bottleneck.

## What code can't draw

Code art has a ceiling. Recipes are great at things that follow rules: hills, trees, water, clouds. They're terrible at things that are specific. Try writing a formula for your grandmother's face.

That's why Plush Valley's two main characters, Chomper and Sprout, are still painted by hand. It's also where the next technique comes in.

## Gaussian splats: reality, rebuilt from fog

Gaussian splatting skips triangles entirely.

You walk around a real object or room, filming it from every angle. Software then fills the space with millions of tiny, soft, see-through blobs of colour, like puffs of spray paint hanging in the air. It nudges each puff until, from every camera angle, the cloud blends back into the original footage.

Up close, it dissolves into fuzz. Step back, and it looks like a photograph you can walk into.

You've probably seen 360° apartment tours and wondered if this is the same thing. They work differently. A 360° tour is a photo wrapped around you like the inside of a snow globe: you can spin, but you can't step forward. To move, you jump to the next globe. A splat rebuilds the room's depth. You can walk anywhere, crouch, lean around the couch. Sway your head and the couch slides in front of the window, the way it does in real life.

You don't even need the camera anymore. AI tools like World Labs' Marble generate splat worlds from a single photo or a sentence of text.

## The best worlds will use both

Splats have their own limits. The lighting is frozen into the footage, so a splat won't notice when my valley turns to night. They barely animate. You can't bump into one without adding invisible shapes in code. And the files are big.

Code art is the mirror image: tiny, alive, endlessly changeable, but stylized.

So the most interesting worlds will layer them. A captured mountain range on the horizon, real enough to make you stop. A written valley in front of it, swaying and relighting. Painted characters up close that you can play with.

Game art used to be something you shipped. More and more, it's something you describe.

### Sources

- Plush Valley sizes measured from the prototype on 2026-11-29: about 1.5 MB of code, 1 MB of character images, 7.5 MB of music, no model files.
- [Marble launch](https://www.worldlabs.ai/blog/marble-world-model), World Labs, 2025-11-12.
- [Spark 2.0: streaming splat worlds on the web](https://worldlabs.ai/blog/spark-2.0), World Labs, 2026.

# Cylent Labs site: agent notes

Portfolio at cylentlabs.com. One static page: a particle DNA helix in the hero with a bead for each game and tool, a stage that shows one game at a time over a row of all five small pictures and holds still for half a screen of scroll (Grid Blaze, Loft Rumble, Plush Valley, Plush Dozer, Black Ice), one chapter per tool (Team Watch, Flowstate, Restock Watch, Seat Scout) with a small particle motif, its phone clips and its links, then the newest lab note, then the footer, where the dots fall into a black hole that turns and tilts with the scroll. Picking a bead flies the helix's dots into that game's picture, whose edges stay loose, drifting grains on a wide screen; scrolling on takes the picture apart and its dots go to the next chapter's motif, or back up to the helix, which is empty meanwhile: it is all one lot of dust. Scrolling hands the dots on from motif to motif. Seat Scout has a scene (`scene` in `data/projects.json`): its phone is a cinema screen and the dots are the seats around it.

Each game has a short address to share, like cylentlabs.com/gridblaze: a small page a chat app reads for its link preview, which sends a visitor on to the game by script. A redirect would skip the preview. The Share button on a game's card gives out that address.

## Commands

| Do | Run |
|---|---|
| Build | `python app/build.py` (writes `dist/`) |
| Preview | The shared dev server, never your own: `http://localhost:8000/cylentlabs/` (main's `dist/`), `http://localhost:8000/cylentlabs-wt/<worktree>/dist/` (a worktree's) |
| Land | Run the Testing gate, rebuild, commit `dist/`, then `git land`. Code lands only on David's "land it" |

David opens pages himself. Never open a browser for him.

## Testing

TDD is the default; standards live in the `testing` skill.

| Do | Run |
|---|---|
| One test | `python -m pytest tests/test_helix.py::test_a_page_scroll_spins_nothing` |
| One file | `python -m pytest tests/test_helix.py` |
| While working | `python -m pytest -x` (stops at the first failure) |
| Full suite | `python -m pytest` (365 tests; Node needed: without it some tests skip and the bead and picker tests fail) |
| Before land | `python $HOME/.agents/skills/testing/scripts/land_gate.py` |
| Mutation score | `python $HOME/.agents/skills/testing/scripts/mutate.py` |

- **Survivors:** `mutate.py` prints each as `path:line: OP old -> new`. Record them in `docs/projects/STATUS.md` "Test backlog" until a test kills them or the line is marked `nomutate: <reason>`. No `.testing.json`: the defaults fit.
- **Layers:** unit (`test_site.py` render, `test_lab.py` lab parse and markdown); contract (`contracts/checks.py` rejections, in both); build and golden skeleton (`test_site.py`, `test_lab.py` call `build.build*`); Node shape harness (`test_shapes.py`, `test_helix.py`, `test_field.py`, `test_wheel.py`, `test_picker.py`, `test_still.py`, and the demos test in `test_site.py`). The `render` marker (browser) is declared in `pytest.ini` but unused: no browser test exists.
- **Exemplars:** `tests/test_helix.py` (Node harness run once per module fixture, one behaviour per test, numbers justified in comments); `tests/test_lab.py` (pure unit tests of `core/lab`, including the negative `ValueError` cases); `tests/test_site.py` contract tests (`test_contract_rejects_*`, one broken field each).
- **Building blocks:** JS harnesses are strings inside the test files or `tests/shapes_harness.js`; `tests/harness.py` runs one in Node on top of `tests/dom_stub.js` (elements, clock, page); module fixtures `flick`, `stats`, `mouse` run Node once; `POST`, `COPY`, `DATA` constants in `test_lab.py` and `test_site.py`. No `conftest.py`.
- **Protected:** `dist/` (generated), `data/projects.json`, `data/games.json` and `design/src/content.json` (the tests read them as the oracle), `tests/shapes_harness.js`, and every existing test: change one only when its behaviour is meant to change, with the diff reviewed.

## Deploy

Vercel serves the committed `dist/` as a static site (framework Other, no build command, output `dist`). `dist/` is generated: never hand-edit it, rebuild it once at land time. cylentlabs.com's DNS is on Cloudflare, DNS only (grey cloud), because Cloudflare's proxy breaks Vercel's certificates.

## Layout (five kinds of file, never mixed)

| Kind | Where |
|---|---|
| Structure | `design/src/shell.html`, `lab.html` (notes), `short.html` (short addresses) |
| Style | `design/src/css/` (`tokens.css` holds every colour, space, type, motion value) |
| Behaviour | `design/src/js/` (one concern per file: `field.js` engine, `points.js` its drawing on the graphics chip, `helix.js` hero, `hole.js` the black hole in the footer, `beads.js` and `wheel.js` its beads, `games.js`, `morph.js` (the dots' flights) and `grain.js` (the picture's edge) the games stage, `share.js` its Share button, `short.js` the jump from a short address, `shapes.js` motifs) |
| Copy | `design/src/content.json` (every user-facing string, keyed) |
| Data | `data/projects.json` (chapters, clips, links, headline numbers), `data/games.json` (games, links; `href: null` shows Coming soon; `offstage` lists games with a short address only) |

`app/build.py` joins them. `contracts/` checks `content.json`, `projects.json` and `games.json` on the way in.

## Rules

- **Numbers are results or nothing.** A headline number must be a real, dated result from the project's own data. Builder stats go under How it's built.
- **A new game needs** a row in `data/games.json`, its id in `shapes.js` `L.GAMES` in the same order, a `--hue-<id>` token, `assets/games/<id>.webp` (the stage) and `assets/beads/<id>.svg` and `.webp` (its sign and its opened picture), and `assets/share/<id>.jpg` (its link preview, 1200x630, under 300 KB). Its id is its short address. The build or the tests fail if one is missing. Beads are flat signs: David rejected glossy and dotted balls (2026-12-23).
- Phone clips are recorded at 390x844 and must show real, current-looking content; say in the commit when a clip is edited (sped up, items hidden, snapshot data).
- **Keep touch playful** (David, 2026-10-03). He loves spinning the helix and swiping the particles on his phone. A calmer-motion change once removed touch swipe waves and helix drag-spin, and he asked for them back within minutes. Calm motion by reducing size, speed or frequency, never by deleting a gesture. Ask before removing any gesture.
- Vercel Hobby is non-commercial. Upgrade before taking client work.
- Verify at 360px first. Reduced motion gets still frames.

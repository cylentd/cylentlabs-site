# Status

One line per active thread. Update the moment you stop working on something — captured now beats remembered later. Git already answers "what changed and why" (commit messages); this answers "why does it matter" and "what's next", the two things memory drops first.

| Thread | Branch | Status | Next action | Touched |
|---|---|---|---|---|
| Test backlog (mutation score, measured 2026-10-06) | — | open | `design/src/js/helix.js` 40% (survivors at lines 10, 64, 76, 90, 104, 112); `contracts/checks.py` 67% (the `<=` limits at lines 49 and 51, line 47's 3, line 55's `and`); `core/lab.py` 92% (line 19's `True`). Also open from the pilot: Node-harness tests sit in the unit layer, thin negative cases (no malformed `projects.json` test) | 2026-10-06 |
| Short game addresses and a Share button | `game-share` | built, waiting for David's "land it" | After it lands, send /gridblaze to a real chat and look at the preview; try Share on a real phone | 2026-12-26 |
| Land-gate lint: 28 `COND_ASSERT` (assert inside if/for/try) | — | open | Split or parametrize so each test has one outcome, no assertion removed: `test_site.py` 19, `test_shapes.py` 4, `test_lab.py` 3, `test_field.py` 2. Blocks `land_gate.py`; the widget-captions land went past it on David's call | 2026-11-30 |

## Closed (last 5)

Move a row here when a thread lands. Trim past 5 — git log is the permanent record, this is a working memory aid, not an archive.

| Thread | Landed | Left over |
|---|---|---|
| Front page: games on the helix, a games stage, the newest lab note | 2026-12-23 | Not tried on a real phone, Safari or Firefox. A second finger on another bead during a spin holds the helix until the next drag (`wheel.js` `pointerdown` overwrites `from`). The mockup and `beads.py`, which makes the bead signs, are in `~/.agent-land/captures/cylentlabs-site/game-select/` |

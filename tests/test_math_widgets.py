"""The puffs and bow widgets' math, run in Node against a stub DOM. Needs Node.
Puffs: angle = i / count x 2pi, distance = 1.2 x leaf, odd puffs pulled in (loftio tree-facets.mjs LAYOUTS.canopy).
Bow: lift = sin(pi x f) x length x 0.1 along a branch (tree-facets.mjs branchPath)."""
import json
import math
import pathlib
import shutil
import subprocess

import pytest

JS = pathlib.Path(__file__).resolve().parent.parent / "design" / "src" / "js"

HARNESS = r"""
const fs = require("fs");
global.window = global;
global.document = { querySelectorAll: () => [] };
for (const f of process.argv.slice(1)) eval(fs.readFileSync(f, "utf8"));
const P = window.LAB_PUFFS, B = window.LAB_BOW, O = window.LAB_OAK, out = {};
out.ring = O.LEAF * O.RING;
const nine = P.place(9, 0.3);
out.count = nine.length;
out.dist = nine.map((p) => Math.hypot(p.x, p.y));
out.angle = nine.map((p) => Math.atan2(p.y, p.x));
out.odd = nine.map((p) => p.odd);
out.flat = P.place(9, 0).map((p) => Math.hypot(p.x, p.y));
out.puffDraw = (P.draw(nine).match(/class="puffs__puff/g) || []).length;
out.pull = window.LAB_WIDGET.label(0.3, "0.01");
out.whole = window.LAB_WIDGET.label("4", "1");
const three = B.points(0.1, 3, 10);
out.bowCount = three.length;
out.bowY = three.map((p) => p.y);
out.bowX = three.map((p) => p.x);
out.mid = B.points(0.25, 4, 10)[2].y;
out.straight = B.points(0, 6, 10).map((p) => p.y);
out.bowDraw = (B.draw(0.1, 5).match(/class="bow__point/g) || []).length;
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def run():
    files = [str(JS / f) for f in ("oak.js", "widget.js", "puffs.js", "bow.js")]
    res = subprocess.run([shutil.which("node") or "node", "-e", HARNESS, *files], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_one_puff_per_count(run):
    assert run["count"] == 9


def test_puffs_sit_at_even_angles(run):
    want = [math.atan2(math.sin(i / 9 * 2 * math.pi), math.cos(i / 9 * 2 * math.pi)) for i in range(9)]
    assert run["angle"] == pytest.approx(want, abs=1e-9)


def test_even_puffs_sit_on_the_ring(run):
    assert run["dist"][::2] == pytest.approx([run["ring"]] * 5)


def test_odd_puffs_are_pulled_in(run):
    assert run["dist"][1::2] == pytest.approx([run["ring"] * 0.7] * 4)
    assert run["odd"] == [i % 2 == 1 for i in range(9)]


def test_no_pull_is_a_clean_ring(run):
    assert run["flat"] == pytest.approx([run["ring"]] * 9)


def test_puffs_drawing_has_one_circle_per_puff(run):
    assert run["puffDraw"] == 9


def test_slider_values_read_with_their_steps_decimals(run):
    assert run["pull"] == "0.30" and run["whole"] == "4"


def test_bow_has_a_point_per_segment_end(run):
    assert run["bowCount"] == 4
    assert run["bowX"] == pytest.approx([0, 10 / 3, 20 / 3, 10])


def test_bow_ends_stay_put(run):
    assert run["bowY"][0] == pytest.approx(0, abs=1e-12) and run["bowY"][-1] == pytest.approx(0, abs=1e-12)


def test_bow_follows_the_sine(run):
    assert run["bowY"][1] == pytest.approx(math.sin(math.pi / 3) * 10 * 0.1)


def test_bow_middle_lifts_by_lift_times_length(run):
    assert run["mid"] == pytest.approx(2.5)


def test_zero_lift_is_straight(run):
    assert run["straight"] == pytest.approx([0] * 7, abs=1e-12)


def test_bow_drawing_has_a_dot_per_point(run):
    assert run["bowDraw"] == 6

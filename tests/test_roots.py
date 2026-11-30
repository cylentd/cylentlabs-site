"""The roots widget's shape, run in Node against a stub DOM. Needs Node; skipped without it.
radius = base * (1 + bulge * sin(lobes * angle)), the line Plush Valley grows its tree roots with (flora.js)."""
import json
import pathlib
import shutil
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "design" / "src" / "js" / "roots.js"

HARNESS = r"""
const fs = require("fs");
global.window = global;
global.document = { querySelectorAll: () => [] };
eval(fs.readFileSync(process.argv[1], "utf8"));
const R = window.LAB_ROOTS, out = {}, ring = { cx: 300, cy: 200, r: 105 };
const radii = (d) => d.replace(/[MZ]/g, "").trim().split(/\s*L\s*/).map((p) => {
  const [x, y] = p.split(/\s+/).map(Number); return Math.hypot(x - ring.cx, y - ring.cy);
});
out.base = ring.r;
out.points = R.POINTS;
out.flat = radii(R.path(5, 0, ring));
out.five = radii(R.path(5, 0.28, ring));
out.label = R.format(0.3);
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def run():
    if not shutil.which("node"):
        pytest.skip("node not installed")
    res = subprocess.run(["node", "-e", HARNESS, str(SRC)], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_no_bulge_is_a_circle(run):
    assert max(abs(r - run["base"]) for r in run["flat"]) < 0.1  # coordinates are written to 0.1 px


def test_one_point_per_step(run):
    assert len(run["five"]) == run["points"]


def test_bulge_sets_the_widest_root(run):
    assert max(run["five"]) == pytest.approx(run["base"] * 1.28, abs=0.2)
    assert min(run["five"]) == pytest.approx(run["base"] * 0.72, abs=0.2)


def test_bulge_reads_with_two_decimals(run):
    assert run["label"] == "0.30"

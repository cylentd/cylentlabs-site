"""The tree widget's growth, run in Node against a stub DOM. Needs Node.
Plush Valley's oak puts its leaf puffs down first, then grows a branch from the trunk top into some of them
(tree-facets.mjs LAYOUTS.canopy, pickAnchors, branchPath)."""
import json
import pathlib
import shutil
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = ROOT / "design" / "src" / "js"
SRC = JS / "tree.js"

HARNESS = r"""
const fs = require("fs");
global.window = global;
global.document = { querySelectorAll: () => [] };
for (const f of process.argv.slice(2)) eval(fs.readFileSync(f, "utf8"));
eval(fs.readFileSync(process.argv[1], "utf8"));
const T = window.LAB_TREE, out = {};
const inside = (p, c) => ((p[0] - c.c[0]) / c.r[0]) ** 2 + ((p[1] - c.c[1]) / c.r[1]) ** 2 + ((p[2] - c.c[2]) / c.r[2]) ** 2 <= 1;
const a = T.grow(19, 4, 10);
out.same = JSON.stringify(a) === JSON.stringify(T.grow(19, 4, 10));
out.differs = JSON.stringify(a) !== JSON.stringify(T.grow(20, 4, 10));
out.puffs = [3, 10, 16].map((n) => T.grow(19, 4, n).puffs.length);
out.branches = [1, 4, 8].map((n) => T.grow(19, n, 10).branches.length);
out.tipsInPuffs = a.branches.every((b) => inside(b.pts[b.pts.length - 1], a.puffs[b.puff]));
const top = a.trunk.pts[a.trunk.pts.length - 1];
out.startAtTrunkTop = a.branches.every((b) => b.pts[0].every((v, i) => v === top[i]));
out.trunkFromGround = a.trunk.pts[0][1];
out.thinner = a.branches.every((b) => b.r0 < a.trunk.rads[0]);
out.svgHasPuffs = (T.draw(a).match(/<ellipse/g) || []).length;
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def run():
    res = subprocess.run([shutil.which("node") or "node", "-e", HARNESS, str(SRC), str(JS / "oak.js"), str(JS / "widget.js")], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_same_seed_grows_the_same_tree(run):
    assert run["same"] is True


def test_another_seed_grows_another_tree(run):
    assert run["differs"] is True


def test_puff_slider_sets_the_puff_count(run):
    assert run["puffs"] == [3, 10, 16]


def test_branch_slider_sets_the_branch_count(run):
    assert run["branches"] == [1, 4, 8]


def test_every_branch_ends_inside_its_puff(run):
    assert run["tipsInPuffs"] is True


def test_branches_leave_from_the_trunk_top(run):
    assert run["startAtTrunkTop"] is True


def test_trunk_stands_on_the_ground(run):
    assert run["trunkFromGround"] == 0


def test_branches_start_thinner_than_the_trunk_base(run):
    assert run["thinner"] is True


def test_drawing_has_one_ellipse_per_puff(run):
    assert run["svgHasPuffs"] == 10

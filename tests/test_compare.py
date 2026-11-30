"""compare.js: dragging across a ::compare figure, or moving its range, sets where the after picture starts. Needs Node."""
import json
import pathlib
import shutil
import subprocess

import pytest

JS = pathlib.Path(__file__).resolve().parent.parent / "design" / "src" / "js" / "compare.js"

HARNESS = r"""
const fs = require("fs");
const on = {}, props = {};
const range = { hidden: true, value: "50", addEventListener: (t, f) => { on["range:" + t] = f; } };
const frame = {
  style: { setProperty: (k, v) => { props[k] = v; } },
  getBoundingClientRect: () => ({ left: 100, width: 400 }),
  addEventListener: (t, f) => { on[t] = f; },
  setPointerCapture: () => {}, querySelector: () => range,
};
const fig = { querySelector: () => frame };
global.window = global;
global.document = { querySelectorAll: () => [fig] };
eval(fs.readFileSync(process.argv[1], "utf8"));
const out = { unhidden: !range.hidden, math: [0, 100, 300, 500, 900].map((x) => window.LAB_COMPARE.pos(x, 100, 400)) };
const ev = (x) => ({ clientX: x, pointerId: 1, preventDefault: () => {} });
on.pointerdown(ev(200)); out.down = props["--pos"]; out.rangeAfterDown = range.value;
on.pointermove(ev(400)); out.drag = props["--pos"];
on.pointerup(ev(400)); on.pointermove(ev(150)); out.afterUp = props["--pos"];
range.value = "80"; on["range:input"](); out.keys = props["--pos"];
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def run():
    res = subprocess.run([shutil.which("node") or "node", "-e", HARNESS, str(JS)], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_range_shows_once_scripts_run(run):
    assert run["unhidden"]


def test_position_is_the_share_across_the_frame_clamped(run):
    # frame from x 100, 400 wide: 300 is the middle; outside it clamps to the edges
    assert run["math"] == [0, 0, 50, 100, 100]


def test_pressing_moves_the_split_to_the_finger(run):
    assert run["down"] == "25%" and run["rangeAfterDown"] == "25"


def test_dragging_follows_the_finger(run):
    assert run["drag"] == "75%"


def test_letting_go_stops_following(run):
    assert run["afterUp"] == "75%"


def test_the_range_moves_the_split_for_keyboards(run):
    assert run["keys"] == "80%"

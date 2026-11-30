"""widget.js swaps a live widget in for its fallback figure. Needs Node.
The widget carries its own hint, so the figure's caption hides with the picture; without scripts both stay."""
import json
import pathlib
import shutil
import subprocess

import pytest

JS = pathlib.Path(__file__).resolve().parent.parent / "design" / "src" / "js" / "widget.js"

HARNESS = r"""
const fs = require("fs");
const el = (extra) => Object.assign({ hidden: false, querySelector: () => null, querySelectorAll: () => [] }, extra);
const g = el({ innerHTML: "" });
const input = { value: "18", getAttribute: (a) => ({ "data-in": "time", step: "0.25" })[a], addEventListener: () => {} };
const outs = { time: el({ textContent: "" }) };
const box = el({ hidden: true, querySelector: () => g,
  querySelectorAll: (s) => s === "[data-in]" ? [input] : [outs[(s.match(/data-out="(\w+)"/) || [])[1]]].filter(Boolean) });
const img = el(), cap = el();
const parts = { img, figcaption: cap, ".widget": box };
const fig = el({ querySelector: (s) => parts[s] || null });
global.window = global;
global.document = { querySelectorAll: () => [fig] };
eval(fs.readFileSync(process.argv[1], "utf8"));
window.LAB_WIDGET("puffs", () => "<circle/>", null, (key, v) => key + "=" + v);
console.log(JSON.stringify({ img: img.hidden, cap: cap.hidden, box: box.hidden, drawn: g.innerHTML, out: outs.time.textContent }));
"""


@pytest.fixture(scope="module")
def swap():
    res = subprocess.run([shutil.which("node") or "node", "-e", HARNESS, str(JS)], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_live_widget_hides_the_fallback_picture(swap):
    assert swap["img"] is True and swap["box"] is False and swap["drawn"] == "<circle/>"


def test_live_widget_hides_the_figure_caption(swap):
    assert swap["cap"] is True


def test_a_format_function_writes_a_sliders_value(swap):
    # the day widget shows 18 as a clock; without a format the value reads with its step's decimals
    assert swap["out"] == "time=18"

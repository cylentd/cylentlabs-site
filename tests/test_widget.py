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
const box = el({ hidden: true, querySelector: () => g });
const img = el(), cap = el();
const parts = { img, figcaption: cap, ".widget": box };
const fig = el({ querySelector: (s) => parts[s] || null });
global.window = global;
global.document = { querySelectorAll: () => [fig] };
eval(fs.readFileSync(process.argv[1], "utf8"));
window.LAB_WIDGET("puffs", () => "<circle/>");
console.log(JSON.stringify({ img: img.hidden, cap: cap.hidden, box: box.hidden, drawn: g.innerHTML }));
"""


@pytest.fixture(scope="module")
def swap():
    res = subprocess.run([shutil.which("node") or "node", "-e", HARNESS, str(JS)], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_live_widget_hides_the_fallback_picture(swap):
    assert swap["img"] is True and swap["box"] is False and swap["drawn"] == "<circle/>"


def test_live_widget_hides_the_figure_caption(swap):
    assert swap["cap"] is True

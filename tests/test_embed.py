"""embed.js: a plain tap on an embed's poster swaps it for the live page in a frame; any other click is the browser's.
Needs Node."""
import json
import pathlib
import shutil
import subprocess

import pytest

JS = pathlib.Path(__file__).resolve().parent.parent / "design" / "src" / "js" / "embed.js"

HARNESS = r"""
const fs = require("fs");
const on = {};
let made = null, replaced = null;
const link = {
  href: "https://wlt-ai-cdn.art/demo.html?a=1",
  querySelector: (s) => (s === ".embed__label" ? { textContent: "Walk through" } : null),
  addEventListener: (t, f) => { on[t] = f; },
  replaceWith: (el) => { replaced = el; },
};
const fig = { querySelector: () => link, classList: { add: (c) => { fig.cls = c; } } };
global.window = global;
global.document = {
  querySelectorAll: () => [fig],
  createElement: (tag) => { made = { tag, attrs: {}, setAttribute(k, v) { this.attrs[k] = v; } }; return made; },
};
eval(fs.readFileSync(process.argv[1], "utf8"));
const click = (extra) => { const e = Object.assign({ button: 0, defaultPrevented: false, prevented: false,
  preventDefault() { this.prevented = true; } }, extra); on.click(e); return e.prevented; };
const out = {};
out.cmd = click({ metaKey: true }); out.middle = click({ button: 1 }); out.madeAfterModified = made !== null;
out.plain = click({});
out.frame = made && { tag: made.tag, attrs: made.attrs, src: made.src, title: made.title };
out.swapped = replaced === made; out.live = fig.cls || null;
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def run():
    res = subprocess.run([shutil.which("node") or "node", "-e", HARNESS, str(JS)], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_new_tab_clicks_are_left_to_the_browser(run):
    assert run["cmd"] is False and run["middle"] is False and run["madeAfterModified"] is False


def test_a_plain_tap_swaps_the_poster_for_the_live_page(run):
    assert run["plain"] is True and run["swapped"] is True and run["live"] == "is-live"
    assert run["frame"]["tag"] == "iframe" and run["frame"]["src"] == "https://wlt-ai-cdn.art/demo.html?a=1"


def test_the_frame_is_named_for_screen_readers_and_may_go_fullscreen(run):
    assert run["frame"]["title"] == "Walk through"
    assert "fullscreen" in run["frame"]["attrs"]["allow"]

"""portal.js: a plain click on a portal zooms into the picture, then goes; any other click is the browser's. Needs Node."""
import json
import pathlib
import shutil
import subprocess

import pytest

JS = pathlib.Path(__file__).resolve().parent.parent / "design" / "src" / "js" / "portal.js"

HARNESS = r"""
const fs = require("fs");
const reduced = process.argv[2] === "reduced";
const on = {}, win = {}, classes = new Set(), navs = [], timers = [];
const img = { addEventListener: (t, f) => { on["img:" + t] = f; } };
const link = {
  href: "https://x.dev/play/", classList: { add: (c) => classes.add(c), remove: (c) => classes.delete(c) },
  addEventListener: (t, f) => { on[t] = f; }, querySelector: () => img,
};
global.window = global;
global.addEventListener = (t, f) => { win[t] = f; };
global.matchMedia = () => ({ matches: reduced });
global.setTimeout = (f, ms) => { timers.push({ f, ms }); };
global.location = { assign: (u) => navs.push(u) };
global.document = { querySelectorAll: () => [link] };
eval(fs.readFileSync(process.argv[1], "utf8"));
const click = (extra) => { const e = Object.assign({ button: 0, defaultPrevented: false, prevented: false,
  preventDefault() { this.prevented = true; } }, extra); on.click(e); return e.prevented; };
const out = {};
out.cmd = click({ metaKey: true }); out.ctrl = click({ ctrlKey: true }); out.middle = click({ button: 1 });
out.navsAfterModified = navs.length;
out.plain = click({}); out.entering = classes.has("is-entering"); out.navsBeforeEnd = navs.length;
if (on["img:transitionend"]) on["img:transitionend"](); out.navs = navs.slice();
out.fallback = timers.length ? timers[0].ms : null;
win.pageshow({ persisted: true }); out.enteringAfterBack = classes.has("is-entering");
console.log(JSON.stringify(out));
"""


def run_with(mode):
    res = subprocess.run([shutil.which("node") or "node", "-e", HARNESS, str(JS), mode], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


@pytest.fixture(scope="module")
def run():
    return run_with("motion")


@pytest.fixture(scope="module")
def still():
    return run_with("reduced")


def test_new_tab_clicks_are_left_to_the_browser(run):
    assert run["cmd"] is False and run["ctrl"] is False and run["middle"] is False
    assert run["navsAfterModified"] == 0


def test_a_plain_click_zooms_first_instead_of_leaving(run):
    assert run["plain"] is True and run["entering"] is True and run["navsBeforeEnd"] == 0


def test_the_zoom_ending_goes_to_the_link(run):
    assert run["navs"] == ["https://x.dev/play/"]


def test_a_missed_transition_end_still_goes(run):
    # the fallback fires after the zoom would have ended, so a lost transitionend never strands the reader
    assert run["fallback"] is not None and run["fallback"] > 0


def test_coming_back_shows_the_picture_unzoomed(run):
    assert run["enteringAfterBack"] is False


def test_reduced_motion_is_a_plain_link(still):
    assert still["plain"] is False and still["entering"] is False

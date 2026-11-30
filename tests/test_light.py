"""The day/night widget, run in Node against a stub DOM. Needs Node.
The day: loftio day-data.mjs keyframes (night 0 h, dawn 6, noon 12, gold 14.4, dusk 18), blended with day-model.mjs's
ease, wrapping at midnight. The light: glsl.js shade(), sun = sunCol x smoothstep(-0.1, 0.9, n . sun)."""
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
const D = window.LAB_DAY, L = window.LAB_LIGHT, out = {};
out.keys = D.KEYS;
out.at = {};
for (const h of [0, 3, 6, 12, 14.4, 18, 21, 24, -6]) out.at[h] = D.state(h);
const noon = D.state(12), night = D.state(0);
out.facing = L.sunTerm(noon.sunDir, noon);
out.away = L.sunTerm(noon.sunDir.map((v) => -v), noon);
out.edge = L.sunTerm([0.4, Math.sqrt(1 - 0.16), 0], { sunDir: [1, 0, 0] });
out.upNoon = L.shade([0, 1, 0], noon);
out.upNight = L.shade([0, 1, 0], night);
out.tone = [0, 0.05, 0.5, 4, 1000].map((v) => L.tone(v, 1));
out.clock = [0, 6.5, 18, 23.75, 24].map(L.clock);
const draw = (h) => L.draw(D.state(h));
out.cells = (draw(18).match(/class="light__cell"/g) || []).length;
out.sunNoon = draw(12).includes('class="light__sun"');
out.sunMidnight = draw(0).includes('class="light__sun"');
out.moonMidnight = draw(0).includes('class="light__moon"');
out.moonNoon = draw(12).includes('class="light__moon"');
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def run():
    files = [str(JS / f) for f in ("widget.js", "day.js", "light.js")]
    res = subprocess.run([shutil.which("node") or "node", "-e", HARNESS, *files], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


@pytest.mark.parametrize("hour,name", [(0, "night"), (6, "dawn"), (12, "noon"), (14.4, "gold"), (18, "dusk")])
def test_each_keyframe_hour_is_that_keyframe(run, hour, name):
    key = run["keys"][name]
    got = run["at"][str(hour) if hour != int(hour) else str(int(hour))]
    assert got["sunCol"] == pytest.approx(key["sunCol"])
    assert got["exposure"] == pytest.approx(key["exposure"])


def test_halfway_between_keyframes_is_the_eased_middle(run):
    # 3 h is halfway from night (0 h) to dawn (6 h); the ease of 0.5 is 0.5, and night's sun is black
    dawn = run["keys"]["dawn"]["sunCol"]
    assert run["at"]["3"]["sunCol"] == pytest.approx([v / 2 for v in dawn])


def test_the_clock_wraps_at_midnight(run):
    assert run["at"]["24"]["sunCol"] == pytest.approx(run["at"]["0"]["sunCol"])
    assert run["at"]["-6"]["sunCol"] == pytest.approx(run["at"]["18"]["sunCol"])


def test_late_evening_blends_dusk_into_night(run):
    dusk, night = run["keys"]["dusk"]["ambHi"], run["keys"]["night"]["ambHi"]
    got = run["at"]["21"]["ambHi"]
    assert all(min(a, b) < g < max(a, b) for a, b, g in zip(dusk, night, got) if a != b)


def test_blended_directions_stay_unit_length(run):
    for s in run["at"].values():
        assert math.hypot(*s["sunDir"]) == pytest.approx(1)
        assert math.hypot(*s["moonDir"]) == pytest.approx(1)


def test_sun_term_is_full_facing_the_sun_and_zero_facing_away(run):
    assert run["facing"] == pytest.approx(1) and run["away"] == pytest.approx(0)


def test_sun_term_is_the_smoothstep_of_the_facing(run):
    # n . sun = 0.4 is the middle of smoothstep(-0.1, 0.9), which is 0.5
    assert run["edge"] == pytest.approx(0.5)


def test_noon_lights_the_ground_brighter_than_midnight(run):
    assert all(n > m for n, m in zip(run["upNoon"], run["upNight"]))


def test_tone_maps_black_to_zero_and_never_passes_white(run):
    t = run["tone"]
    assert t[0] == 0 and t == sorted(t) and t[-1] <= 255 and t[-2] > t[2] > t[1] > 0


def test_clock_reads_hours_and_minutes(run):
    assert run["clock"] == ["00:00", "06:30", "18:00", "23:45", "00:00"]


def test_puff_is_drawn_in_cells(run):
    # a 110 px puff in 6 px cells, plus one ring of rim cells under the clip: about pi x (116 / 6)^2, so roughly 1,170
    assert 1050 < run["cells"] < 1300


def test_sun_shows_at_noon_and_not_at_midnight(run):
    assert run["sunNoon"] and not run["sunMidnight"]


def test_moon_shows_at_midnight_and_not_at_noon(run):
    assert run["moonMidnight"] and not run["moonNoon"]

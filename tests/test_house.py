"""Seat Scout's scene: its phone is the cinema's screen and the dots are the seats round it (David, 2026-12-24).
One Node run draws the house on a phone and on a wide screen, then steps it through two scans; a second run scrolls the
page past the chapter."""
import copy

import pytest

from contracts import checks
from core import render
from harness import run_node
from test_site import COPY, DATA

HOUSE = r"""
global.innerWidth = 390;
load("shapes");
const L = LAB, H = L.hue("seat"), out = {};
const boxes = {
  phone: { n: 1500, small: true, sx: 0, sy: 900, sw: 390, sh: 430, hole: { sx: 53, sy: 580, sw: 284, sh: 490 } },
  wide: { n: 5200, small: false, sx: 0, sy: 900, sw: 1440, sh: 640, hole: { sx: 570, sy: 580, sw: 300, sh: 650 } },
};
for (const [name, c] of Object.entries(boxes)) {
  const n = c.n, f = () => new Float32Array(n), b = () => new Uint8Array(n);
  const P = { n, w: c.sw, h: 844, tx: f(), ty: f(), cls: b(), lit: b(), amb: b(), fast: b(), lvl: b(), ord: f(), sz: f().fill(1), enter: f() };
  const dots = () => [...P.tx.keys()].filter((i) => !P.amb[i]);
  const mean = (list) => list.reduce((s, i) => s + P.ty[i], 0) / list.length;
  L.shapes.seat.init(P, c);
  const h = c.hole, seats = dots();
  const o = { seated: seats.length, dust: n - seats.length };
  o.hidden = seats.filter((i) => P.tx[i] > h.sx && P.tx[i] < h.sx + h.sw && P.ty[i] < h.sy + h.sh).length;
  o.beside = seats.filter((i) => P.ty[i] < h.sy + h.sh).length;
  o.outside = seats.filter((i) => P.tx[i] < 0 || P.tx[i] > c.sw || P.ty[i] < c.sy || P.ty[i] > c.sy + c.sh).length;
  o.found = []; o.scanAt = [];
  for (let t = 0; t < 10; t += 0.25) {
    L.shapes.seat.step(P, c, t);
    o.found.push(dots().filter((i) => P.cls[i] === H && P.lit[i]).length);
    const scan = dots().filter((i) => P.cls[i] === 0 && P.lit[i]);
    if (t < 2 && scan.length) o.scanAt.push(Math.round(mean(scan)));
  }
  const where = (t) => { L.shapes.seat.step(P, c, t); return Math.round(mean(dots().filter((i) => P.cls[i] === H))); };
  o.first = where(4.9); o.second = where(9.9);
  out[name] = o;
}
say(out);
"""


@pytest.fixture(scope="module", params=["phone", "wide"])
def house(request):
    return run_node(HOUSE)[request.param]


def test_no_seat_is_lost_behind_the_phone(house):
    assert house["hidden"] == 0
    assert house["beside"] > 0  # the front rows still run up either side of it


def test_every_seat_is_inside_the_house(house):
    assert house["outside"] == 0


def test_seats_leave_a_third_of_the_dots_as_dust(house):
    assert house["dust"] >= house["seated"] / 2
    assert house["seated"] >= 300  # thirty seats of ten dots: fewer stops reading as a cinema


def test_good_seats_are_lit_at_every_moment(house):
    assert min(house["found"]) >= 20  # two seats of ten dots: the still frame of reduced motion shows them too


def test_the_scan_runs_from_the_screen_to_the_back(house):
    assert len(house["scanAt"]) > 3
    assert house["scanAt"] == sorted(house["scanAt"])


def test_the_next_scan_finds_other_seats(house):
    assert house["first"] != house["second"]


# chapters.js: the box starts behind the clip, so the clip's own top is the cue, and the field is told where the clip is
SCROLL = r"""
const rect = (top, left, width, height) => ({ getBoundingClientRect: () => ({ top: top - scrollY, left, width, height }) });
const box = rect(2330, 0, 390, 430), clip = rect(2000, 53, 284, 500), clips = rect(2000, 0, 390, 500);
const chapter = { dataset: { stop: "seat", scene: "house" },
  querySelector: (q) => ({ ".chapter__motif": box, ".chapter__shows": clips, ".chapter__show": clip })[q] };
page[".helix__stage"] = el("div"); page[".chapter"] = [chapter];
let stop = null;
global.LAB = { field: { setStop: (id, geo) => { stop = { id, geo }; }, setOffset() {} } };
global.requestAnimationFrame = (f) => f();
load("chapters");
const at = (y) => { global.scrollY = y; send(root, "scroll"); return stop; };
const line = 800 * 0.62; // chapters.js LINE on the stub's 800 px screen
say({ before: at(2000 - line - 1).id, after: at(2000 - line + 1).id, hole: at(1600).geo.hole });
"""


def test_the_house_fills_as_the_phone_comes_up():
    out = run_node(SCROLL)
    assert (out["before"], out["after"]) == ("hero", "seat")
    assert out["hole"] == {"sx": 53, "sy": 2000, "sw": 284, "sh": 500}


def seat_scout():
    return next(p for p in DATA["projects"] if p["id"] == "seat")


def test_the_seats_come_after_the_phone_on_the_page():
    html = render.chapter(seat_scout(), COPY["card"])
    assert 'data-scene="house"' in html
    assert html.index("chapter__shows") < html.index("chapter__motif")


def test_a_chapter_with_no_scene_keeps_its_motif_on_top():
    html = render.chapter(dict(seat_scout(), scene=None), COPY["card"])
    assert "data-scene" not in html
    assert html.index("chapter__motif") < html.index("<h2>")


def test_contract_rejects_an_unknown_scene():
    bad = copy.deepcopy(DATA)
    bad["projects"][0]["scene"] = "moon"
    with pytest.raises(ValueError, match="teamwatch.scene"):
        checks.check_projects(bad)

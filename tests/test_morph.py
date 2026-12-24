"""The dots that make a game's picture stay on the picture until they have faded out. They once froze on the screen as they
faded, so a visitor who scrolled on saw the picture twice (found 2026-12-24). The games screen also holds still for part of
the scroll, and the dots hold with it."""
import pytest

from harness import run_node

FLIGHT = r"""
const drawn = [], gl = new Proxy({}, { get: (_, k) => ({
  getUniformLocation: (_, name) => name, getProgramParameter: () => true, uniform1f: (name, v) => { if (name === "scroll") drawn.push(v); },
})[k] || (() => ({})) });
const cv = page["#morph"] = el("div", { getContext: () => gl });
const pixels = { drawImage() {}, getImageData: (x, y, w, h) => ({ data: new Uint8Array(w * h * 4) }) };
document.createElement = () => el("div", { getContext: () => pixels });
global.LAB = { field: { dots: () => ({ x: [], y: [], cls: [], amb: [], rgb: [[0, 0, 0]] }), veil() {} } };
let next = null; global.requestAnimationFrame = (f) => { next = f; return 1; }; global.cancelAnimationFrame = () => {};
load("morph");
const run = (from, to) => { for (let ms = from; ms < to && next; ms += 10) { const f = next; next = null; f(ms); } };
const img = el("img", { naturalWidth: 100, naturalHeight: 80, decode: async () => {} });
// the picture's frame moves up with the page, except for the px the games screen has been held
let held = 0; const frame = el("div", { getBoundingClientRect: () => ({ left: 0, top: held - scrollY, width: 1000, height: 800 }) });
LAB.morph.play(img, frame, () => {}, 0).then(() => {
  const out = {};
  run(10, 1800); out.fading = cv.style.opacity === 0; // landed at 1.7 s
  global.scrollY = 300; run(1800, 2100); out.follows = drawn.at(-1);
  global.scrollY = 500; held = 200; run(2100, 2400); out.holds = drawn.at(-1);
  run(2400, 4000); out.stops = next === null; // a fade ends 750 ms after the landing
  say(out);
});
"""


@pytest.fixture(scope="module")
def flight():
    return run_node(FLIGHT)


def test_the_landed_dots_scroll_with_the_page_while_they_fade(flight):
    assert flight["fading"]
    assert flight["follows"] == 300


def test_the_landed_dots_hold_still_while_the_games_screen_does(flight):
    assert flight["holds"] == flight["follows"]


def test_the_drawing_stops_once_the_dots_have_faded(flight):
    assert flight["stops"]


# the second picture is picked from its small picture in the row, which sits below the big one, at y 900 to 960
POUR = FLIGHT.split("LAB.morph.play(")[0].replace("const drawn = []", "const sent = [], drawn = []").replace(
    "uniform1f:", "bufferData: (_, data) => sent.push(data), uniform1f:") + r"""
const small = (more) => el("img", { complete: true, naturalWidth: 60, naturalHeight: 60, getBoundingClientRect: () => ({ left: 100, top: 900, width: 80, height: 60 }), ...more });
const inRow = async (thumb) => {
  sent.length = 0; await LAB.morph.play(img, frame, () => {}, 0, thumb);
  const from = sent[0]; let n = 0;
  for (let i = 0; i < from.length; i += 2) if (from[i] >= 100 && from[i] <= 180 && from[i + 1] >= 900 && from[i + 1] <= 960) n++;
  return n / (from.length / 2);
};
(async () => say({ first: await inRow(small()), picked: await inRow(small()), waiting: await inRow(small({ complete: false })), none: await inRow(null) }))();
"""


@pytest.fixture(scope="module")
def pour():
    return run_node(POUR)


def test_some_dots_pour_out_of_the_small_picture_that_was_picked(pour):
    assert 0.1 < pour["picked"] < 0.5  # enough to see, while most still come from the last game's picture


@pytest.mark.parametrize("case", ["first", "waiting", "none"])
def test_the_dots_have_another_source_when_there_is_no_small_picture_to_leave(pour, case):
    assert pour[case] == 0  # the first picture comes from the strand; a small one may not have loaded yet

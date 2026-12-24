"""The dots that make a game's picture stay on the picture until they have faded out. They once froze on the screen as they
faded, so a visitor who scrolled on saw the picture twice (found 2026-12-24)."""
import pytest

from harness import run_node

FLIGHT = r"""
const drawn = [], gl = new Proxy({}, { get: (_, k) => ({
  getUniformLocation: (_, name) => name, getProgramParameter: () => true, uniform1f: (name, v) => { if (name === "scroll") drawn.push(v); },
})[k] || (() => ({})) });
const cv = page["#morph"] = el("div", { getContext: () => gl });
const pixels = { drawImage() {}, getImageData: (x, y, w, h) => ({ data: new Uint8Array(w * h * 4) }) };
document.createElement = () => el("div", { getContext: () => pixels });
global.LAB = { field: { dots: () => ({ x: [], y: [], cls: [], amb: [], rgb: [[0, 0, 0]] }) } };
let next = null; global.requestAnimationFrame = (f) => { next = f; return 1; }; global.cancelAnimationFrame = () => {};
load("morph");
const run = (from, to) => { for (let ms = from; ms < to && next; ms += 10) { const f = next; next = null; f(ms); } };
const img = el("img", { naturalWidth: 100, naturalHeight: 80, decode: async () => {} });
LAB.morph.play(img, el("div"), () => {}, 0).then(() => {
  const out = {};
  run(10, 1800); out.fading = cv.style.opacity === 0; // landed at 1.7 s
  global.scrollY = 300; run(1800, 2400); out.follows = drawn.at(-1);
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


def test_the_drawing_stops_once_the_dots_have_faded(flight):
    assert flight["stops"]

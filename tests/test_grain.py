"""On a wide screen a game's picture breaks up into grains at its edges, like the site's dust (David, 2026-12-24: a crisp
edge did not go with the rest of the site). grain.js draws the shape; morph.js lands its dots on it."""
import pytest

from harness import run_node
from test_morph import POUR

SHAPE = r"""
global.LAB = {}; global.requestIdleCallback = (f) => f();
load("grain");
const W = 1000, H = 560, at = (x, y) => LAB.grain.density(x, y, W, H), sides = [], middle = [];
for (let k = 0; k <= 1; k += 0.05) sides.push(at(k * W, 0), at(k * W, H), at(0, k * H), at(W, k * H));
for (let x = 250; x <= 750; x += 50) for (let y = 150; y <= 410; y += 20) middle.push(at(x, y));
const edge = []; for (let x = 200; x <= 800; x += 10) edge.push(at(x, 50));
say({ sides: Math.max(...sides), middle: Math.min(...middle), thin: Math.min(...edge), thick: Math.max(...edge) });
"""


@pytest.fixture(scope="module")
def shape():
    return run_node(SHAPE)


def test_nothing_of_the_picture_is_left_on_its_frame(shape):
    assert shape["sides"] == 0


def test_the_middle_of_the_picture_is_whole(shape):
    assert shape["middle"] == 1


def test_the_edge_wanders_instead_of_running_straight(shape):
    assert shape["thick"] - shape["thin"] > 0.1


# here the picture is whole on its left half and all grains on its right, of which about a third are kept
LANDING = POUR.split("const small =")[0].replace("uniform1f: (name, v) => {", 'uniform1f: (name, v) => { if (name === "clock") clocks.push(v);').replace(
    "top: held - scrollY,", "top: held - scrollY, bottom: 800 - scrollY,") + r"""
const clocks = [], last = () => sent[3].filter((_, i) => i % 4 === 3);
const share = (right) => { const to = sent[1], a = last().filter((_, i) => right === to[i * 2] > 510 && Math.abs(to[i * 2] - 500) > 10); return a.filter((v) => v === 255).length / a.length; };
LAB.grain = { on: () => true, density: (x, y, w) => (x < w / 2 ? 1 : 1 / 3) };
(async () => {
  const out = {}; await LAB.morph.play(img, frame, () => {}, 0, null);
  out.left = share(false); out.right = share(true);
  run(10, 6000); const early = clocks.at(-1); run(6000, 7000);
  out.later = clocks.at(-1) - early; out.shown = cv.style.opacity;
  global.scrollY = 2000; run(7000, 8000); out.asleep = next === null;
  global.scrollY = 0; send(root, "scroll"); out.awake = next !== null;
  sent.length = 0; LAB.morph.refit(); out.refit = sent[0] === sent[1]; run(8000, 8100); out.stays = next !== null;
  let shown = 0; await LAB.morph.play(img, frame, () => { shown++; }, 0, null);
  run(9000, 9500); LAB.morph.refit(); run(9500, 9600); out.sharp = shown;
  LAB.grain.on = () => false; LAB.morph.refit(); out.plain = cv.style.opacity;
  say(out);
})();
"""


@pytest.fixture(scope="module")
def landing():
    return run_node(LANDING)


def test_the_dots_land_whole_in_the_picture_and_thinned_out_among_the_grains(landing):
    assert landing["left"] == 1
    assert landing["right"] == pytest.approx(1 / 3, abs=0.02)  # 55,000 dots: 0.02 is ten standard deviations


def test_the_grains_go_on_drifting_after_the_picture_has_landed(landing):
    assert landing["later"] == pytest.approx(1, abs=0.05)  # a second of drift for a second of time, 4 s after the landing
    assert landing["shown"] == 1


def test_the_grains_rest_while_the_picture_is_off_the_screen(landing):
    assert (landing["asleep"], landing["awake"]) == (True, True)


def test_a_new_window_size_lays_the_grains_out_again_with_no_flight(landing):
    assert (landing["refit"], landing["stays"]) == (True, True)


def test_a_resize_in_the_middle_of_a_flight_still_brings_in_the_sharp_picture(landing):
    assert landing["sharp"] == 1


def test_a_window_too_small_for_grains_drops_them(landing):
    assert landing["plain"] == 0

"""There is one lot of stardust (David, 2026-12-24): while it makes a game's picture, the strand or the shape it came from is
gone, and it comes back as the dots do. morph.js says how much is left behind; field.js draws that much."""
import pytest

from harness import run_node
from test_morph import POUR
from test_stardust import FIELD

LEFT = FIELD.split("const out = {};")[0] + r"""
const out = {}; L.field.setStop("hero", box, 0); frames(300);
const count = (v) => { L.field.veil(v); frames(1); return drawn().length; };
out.all = drawn().length; out.half = count(0.5); out.beads = document.body.style.getPropertyValue("--strand"); out.none = count(0); out.back = count(1); out.dust = dust();
say(out);
"""


@pytest.fixture(scope="module")
def left():
    return run_node(LEFT)


def test_the_strand_goes_grain_by_grain_and_its_beads_with_it(left):
    assert left["dust"] < left["half"] < left["all"]
    assert left["beads"] == 0.5


def test_only_the_background_dust_stays_when_the_strand_has_gone(left):
    assert left["none"] == left["dust"]
    assert left["back"] == left["all"]


FOLLOW = POUR.split("const small =")[0].replace("veil() {}", "veil: (v) => left.push(v)") + r"""
const left = [], place = () => ({ left: 0, top: 900, width: 200, height: 100, cls: 0 }), pick = () => LAB.morph.play(img, frame, () => {}, 0, null);
(async () => {
  const out = {}; LAB.morph.leave("down", 1, place); await pick(); run(10, 3000); out.past = Math.min(...left); // the first picture, picked as the page ran by
  global.scrollY = -500; LAB.morph.leave("up", 0.6); await pick(); run(3000, 3050); out.start = left.at(-1); run(3050, 5000); out.formed = left.at(-1);
  global.scrollY = 0; LAB.morph.leave("up", 0); run(5000, 7000);
  left.length = 0; await pick(); run(7000, 10000); out.between = Math.max(...left);
  LAB.morph.leave("down", 0.8, place); run(10000, 11000); out.arriving = left.at(-1);
  LAB.morph.leave("down", 1, place); run(11000, 12000); out.tool = left.at(-1);
  global.scrollY = -800; LAB.morph.leave("up", 1); await pick(); run(12000, 13500); out.sent = left.at(-1); run(13500, 17000); out.home = left.at(-1);
  say(out);
})();
"""


@pytest.fixture(scope="module")
def follow():
    return run_node(FOLLOW)


def test_the_strand_empties_into_the_picture(follow):
    assert (follow["start"], follow["formed"]) == (1, 0)


def test_the_strand_stays_empty_from_one_picture_to_the_next(follow):
    assert follow["between"] == 0


def test_the_next_tools_shape_fills_up_as_the_dots_arrive(follow):
    assert 0 < follow["arriving"] < 1
    assert follow["tool"] == 1


def test_a_strand_left_empty_by_a_visitor_who_never_came_down_fills_up_again(follow):
    assert (follow["sent"], follow["home"]) == (0, 1)  # a bead was picked, then the scroll to its picture was stopped


def test_running_straight_past_the_games_leaves_the_next_shape_alone(follow):
    assert follow["past"] > 0.9

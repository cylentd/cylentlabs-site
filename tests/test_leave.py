"""Scrolling away from the games takes the picture apart (David, 2026-12-24): its dots travel down to the next section, or back
up to the strand, and come back the same way. games.js says how far away the page is; morph.js moves the dots."""
import pytest

from harness import run_node
from test_morph import POUR

SCROLL = r"""
const L = (global.LAB = {}); load("shapes");
// a screen 800 px high; the games start at y 800 and hold for 400 px, so the page is on them from 800 to 1200
const rect = (top, height) => ({ getBoundingClientRect: () => ({ top: top - scrollY, bottom: top + height - scrollY, left: 0, width: 1000, height }) });
const stage = el("div", { offsetHeight: 800 }), motif = el("div", rect(2100, 200)), tool = el("section", { dataset: { stop: L.TOOLS[0] }, querySelector: () => motif });
const dots = L.GAMES.map(() => el("button"));
Object.assign(page, { ".games": el("section", rect(800, 1200)), ".games__stage": stage, ".games__dots button": dots, ".chapter": tool });
TOK.top = "0px"; const style = getComputedStyle; global.getComputedStyle = (e) => ({ ...style(e), top: "0px" });
global.IntersectionObserver = class { observe() {} };
let last; L.morph = { play() {}, leave: (side, far, place) => { last = { side, far, place: place && place() }; } };
load("games");
const at = (y) => { global.scrollY = y; send(root, "scroll"); return last; };
say({ hero: at(0), nearly: at(780), on: at(1000), leaving: at(1450), gone: at(1700), hue: L.hue(L.TOOLS[0]) });
"""


@pytest.fixture(scope="module")
def scroll():
    return run_node(SCROLL)


@pytest.mark.parametrize("place, far", [("hero", 1), ("nearly", 0), ("on", 0), ("gone", 1)])
def test_the_picture_is_whole_on_the_games_and_gone_a_screen_away(scroll, place, far):
    assert scroll[place]["far"] == far


def test_it_leaves_for_the_strand_above_and_the_next_tool_below(scroll):
    assert (scroll["hero"]["side"], scroll["leaving"]["side"]) == ("up", "down")
    assert 0 < scroll["leaving"]["far"] < 1


def test_the_dots_head_for_the_next_tools_shape_in_its_colour(scroll):
    assert scroll["leaving"]["place"] == {"left": 0, "top": 650, "width": 1000, "height": 200, "cls": scroll["hue"]}


LEAVING = POUR.split("const small =")[0].replace("uniform1f: (name, v) => {", "uniform1f: (name, v) => { said[name] = v;").replace(
    "rgb: [[0, 0, 0]]", "rgb: [[0, 0, 0], [9, 8, 7]]") + r"""
const said = {}, shows = [], place = () => ({ left: 400, top: 900, width: 200, height: 100, cls: 1 });
const settle = (ms) => { run(ms, ms + 2000); return said.t; };
(async () => {
  const out = {}; LAB.morph.leave("up", 0.6);
  await LAB.morph.play(img, frame, (up) => shows.push(up), 0, null); run(10, 3000); out.arriving = said.t; // the first picture forms while the page is still coming down
  LAB.morph.leave("up", 0); settle(3000); out.landed = shows.slice();
  sent.length = 0; LAB.morph.leave("down", 0.5, place); out.half = settle(5000); out.hidden = shows.at(-1);
  const to = sent[0]; let inside = 0;
  for (let i = 0; i < to.length; i += 2) if (to[i] >= 400 && to[i] <= 600 && to[i + 1] >= 900 && to[i + 1] <= 1000) inside++;
  out.inside = inside / (to.length / 2); out.colour = [...sent[2].slice(0, 3)];
  LAB.morph.leave("down", 1, place); out.gone = settle(7000); out.rests = next === null;
  LAB.morph.leave("down", 0, place); out.back = settle(9000); out.shown = shows.at(-1); out.stops = next === null;
  say(out);
})();
"""


@pytest.fixture(scope="module")
def leaving():
    return run_node(LEAVING)


def test_a_picture_forms_whole_while_the_page_is_still_on_its_way_to_it(leaving):
    assert leaving["arriving"] == 1
    assert leaving["landed"] == [True]


def test_scrolling_on_takes_the_picture_apart_as_far_as_the_page_has_gone(leaving):
    assert leaving["half"] == pytest.approx(0.5)
    assert leaving["hidden"] is False


def test_the_dots_travel_to_the_next_section_and_take_its_colour(leaving):
    assert leaving["inside"] == 1
    assert leaving["colour"] == [9, 8, 7]


def test_nothing_is_drawn_once_the_dots_have_gone(leaving):
    assert (leaving["gone"], leaving["rests"]) == (0, True)


def test_scrolling_back_puts_the_picture_together_again(leaving):
    assert (leaving["back"], leaving["shown"], leaving["stops"]) == (1, True, True)

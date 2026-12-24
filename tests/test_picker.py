"""Picking a game on the games stage: from its bead, its dot, a swipe or the arrow keys. games.js runs in Node against
tests/dom_stub.js, once with the dots' flight (morph.js) stubbed in and once without it, as on a screen with no WebGL."""
import pytest

from harness import run_node

HARNESS = r"""
const L = (global.LAB = {});
load("shapes");
const ids = L.GAMES, three = (tag) => ids.map((id) => el(tag, { dataset: { bead: id } }));
const names = three("a"), arts = three("div"), cards = three("article"), dots = three("button"), box = el("section"), stage = el("div");
arts.forEach((a) => { a.img = el("img"); a.querySelector = () => a.img; });
Object.assign(page, { ".games": box, ".games__stage": stage, '.helix__names a[href="#games"]': names, ".games__art": arts, ".games__card": cards, ".games__dots button": dots });
let seen; global.IntersectionObserver = class { constructor(f) { seen = f; } observe() {} disconnect() {} };
const flights = [];
if (mode === "flight") L.morph = { play: (img, frame, done, cls, small) => flights.push({ img, done, cls, small }), leave() {} };
load("games");

const lit = (list) => ids.filter((_, i) => list[i].classList.contains("is-on"));
const now = () => ({ card: lit(cards), art: lit(arts), dot: ids.filter((_, i) => dots[i].attrs["aria-pressed"] === "true") });
const spot = (x, y) => ({ clientX: x, clientY: y });
const swipe = (dx, dy = 0, fingers = 1) => {
  stage.fire("touchstart", { touches: Array(fingers).fill(spot(200, 600)) }); stage.fire("touchend", { touches: [], changedTouches: [spot(200 + dx, 600 + dy)] });
  return lit(cards)[0];
};
const key = (k) => { const i = ids.indexOf(lit(cards)[0]); return dots[i].fire("keydown", { key: k }).prevented; };
const out = { ids, load: now(), early: flights.length };
if (mode === "flight") {
  seen([{ isIntersecting: true }]); out.scrolledIn = { flew: flights.length, art: lit(arts) };
  flights[0].done(); out.landed = lit(arts);
  dots.forEach((b) => { b.img = el("img"); b.querySelector = () => b.img; });
  dots[1].fire("click"); out.fromRow = flights[1].small === dots[1].img; out.second = { card: lit(cards), art: lit(arts), hue: flights[1].cls === L.hue(ids[1]) };
  dots[1].fire("click"); out.again = flights.length;
  dots[2].fire("click"); flights[1].done(); out.stale = lit(arts); flights[2].done(); out.last = lit(arts);
} else {
  seen([{ isIntersecting: true }]); out.scrolledIn = now();
  out.bead = { blocked: names[2].fire("click").prevented, now: now(), scrolled: !!box.scrolled, focused: !!cards[2].focused };
  dots[0].fire("click"); out.dot = now();
  out.swipes = [swipe(-60), swipe(-60), swipe(60), swipe(-30)];
  out.scrolls = [swipe(-45, -500), swipe(-60, 0, 2)];
  dots[0].fire("click"); out.wrapBack = swipe(60); out.wrapOn = swipe(-60);
  out.keys = [key("ArrowRight"), lit(cards)[0], key("ArrowLeft"), lit(cards)[0], key("Tab"), lit(cards)[0]]; out.focused = !!dots[1].focused;
}
say(out);
"""


@pytest.fixture(scope="module")
def picker():
    return run_node(HARNESS, "motion")


@pytest.fixture(scope="module")
def flight():
    return run_node(HARNESS, "flight")


def only(game):
    return {"card": [game], "art": [game], "dot": [game]}


def test_the_first_game_waits_with_its_words_up(picker):
    assert picker["load"]["card"] == picker["ids"][:1]
    assert picker["load"]["dot"] == picker["ids"][:1]


def test_with_no_flight_the_first_picture_shows_at_once(picker):
    assert picker["scrolledIn"] == only(picker["ids"][0])


def test_a_bead_picks_its_game_and_moves_the_page_and_the_focus_to_it(picker):
    assert picker["bead"] == {"blocked": True, "now": only(picker["ids"][2]), "scrolled": True, "focused": True}


def test_a_dot_picks_its_game(picker):
    assert picker["dot"] == only(picker["ids"][0])


def test_a_swipe_steps_and_a_nudge_does_not(picker):
    a, b, c = picker["ids"][:3]
    assert picker["swipes"] == [b, c, b, b]  # left, left, right, then 30 px of drift


def test_a_scroll_or_a_pinch_keeps_the_game(picker):
    kept = picker["swipes"][-1]
    assert picker["scrolls"] == [kept, kept]  # 500 px up with 45 px of sideways drift, then two fingers


def test_the_games_run_in_a_ring(picker):
    assert (picker["wrapBack"], picker["wrapOn"]) == (picker["ids"][-1], picker["ids"][0])


def test_the_arrow_keys_step_and_take_the_focus_along(picker):
    a, b = picker["ids"][:2]
    assert picker["keys"] == [True, b, True, a, False, a]
    assert picker["focused"]


def test_the_picture_waits_for_the_dots_to_land(flight):
    assert flight["early"] == 0  # nothing flies until the stage scrolls into view
    assert flight["scrolledIn"] == {"flew": 1, "art": []}
    assert flight["landed"] == flight["ids"][:1]


def test_the_dots_leave_from_the_picked_games_own_rungs(flight):
    assert flight["second"] == {"card": [flight["ids"][1]], "art": [], "hue": True}


def test_the_flight_is_told_which_small_picture_was_picked(flight):
    assert flight["fromRow"]


def test_a_flight_overtaken_by_a_newer_pick_shows_nothing(flight):
    assert (flight["stale"], flight["last"]) == ([], [flight["ids"][2]])


def test_picking_the_game_already_up_flies_nothing(flight):
    assert flight["again"] == 2

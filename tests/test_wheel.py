"""The beads on the hero's strand: which one is open, how a pointer opens one, how a drag from a bead spins the strand.
The site's own helix.js, beads.js and wheel.js run in Node against tests/dom_stub.js; the clock is the harness's."""
import json
import math
import pathlib

import pytest

from harness import run_node

REPO = pathlib.Path(__file__).resolve().parents[1]
GAMES = [g["id"] for g in json.loads((REPO / "data" / "games.json").read_text(encoding="utf-8"))["games"]]
TOOLS = [p["id"] for p in json.loads((REPO / "data" / "projects.json").read_text(encoding="utf-8"))["projects"]]

HARNESS = r"""
const FRAME = 1000 / 60, PACE = parseFloat(TOK["--field-pace"]);
const link = (id) => el("a", { dataset: { bead: id, sign: `${id}.svg`, pic: `${id}.webp` }, attrs: { href: `#${id}` },
  childNodes: [{ text: id, cloneNode() { return this; } }] });
global.Image = class { async decode() { if (mode === "broken") throw new Error("no picture"); } };
const L = (global.LAB = {});
load("shapes");
const nav = el("nav"), big = el("a"), box = el("div"), stage = el("div"), hero = el("header"), links = {};
for (const id of L.HUES) { links[id] = link(id); page[`[data-bead="${id}"]`] = links[id]; }
Object.assign(page, { ".hero": hero, ".helix": box, ".helix__names": nav, ".helix__stage": stage, ".hero__now": big, "#field": el("canvas") });
box.classList.add("js-wait");
load("helix"); L.field = { POUR: 2.2 }; load("beads", "wheel");

const n = 400, P = { n, w: 1280, h: 800, tx: new Float32Array(n), ty: new Float32Array(n), cls: new Uint8Array(n), lit: new Uint8Array(n),
  amb: new Uint8Array(n), fast: new Uint8Array(n), lvl: new Uint8Array(n), ord: new Float32Array(n), sz: new Float32Array(n), enter: new Float32Array(n) };
const c = { small: false, sx: 0, sy: 0, sw: 1000, sh: 800 }, S = L.shapes.hero, out = {};
const opened = () => Object.keys(links).filter((id) => links[id].classList.contains("is-reading"));
const name = () => big.childNodes.map((k) => k.text).join("");
const frames = (k, each) => { for (let i = 0; i < k; i++) { clock.now += FRAME; S.step(P, c, (clock.now / 1000) * PACE); if (each) each(); } };
const seconds = (s, each) => frames(Math.round(s * 60), each);
const turn = () => L.helixState().phase;
const at = (more) => ({ pointerId: 1, pointerType: "mouse", button: 0, buttons: 1, clientX: 300, timeStamp: clock.now, ...more });

(async () => {
  S.init(P, c); S.step(P, c, 0);
  await new Promise(setImmediate); // the signs and pictures have loaded, or failed to
  out.placed = box.classList.contains("is-placed"); out.waiting = box.classList.contains("js-wait");
  out.places = L.helix.places.map(({ id, tool }) => ({ id, tool }));
  out.first = { opened: opened(), name: name() };
  if (mode === "broken") return say(out);

  const far = () => L.HUES.reduce((a, id) => (near(id) < near(a) ? id : a)), near = (id) => L.helix.spot(L.helix.places.findIndex((p) => p.id === id)).near;
  if (mode === "reduce") {
    const id = far(), before = turn(); links[id].fire("pointerenter");
    out.hover = { id, opened: opened(), name: name() }; out.navListens = nav.listens();
    seconds(2); out.moved = turn() - before; // the field steps a still page too, after a resize
    return say(out);
  }
  // where each bead is on load, down the page and around the strand
  out.spots = L.helix.places.map((_, k) => L.helix.spot(k)); out.turns = L.helix.turns;
  // one whole turn of the strand: every bead that opened, in order
  const from = turn(), seen = [name()];
  while (turn() - from < 2 * Math.PI) frames(1, () => { if (seen[seen.length - 1] !== name()) seen.push(name()); });
  out.turn = seen;
  // which beads one frame drew behind the strand's dots, and which it should have: the far half, unless open
  const discs = L.beads.back.getContext("2d").calls.filter((k) => k[0] === "arc"), spot = (id) => L.helix.spot(L.HUES.indexOf(id) < 0 ? 0 : L.helix.places.findIndex((p) => p.id === id));
  const behind = (id) => discs.some(([, x, y]) => Math.hypot(x - spot(id).x, y - spot(id).y) < 0.01);
  out.behind = L.HUES.filter(behind); out.far = L.HUES.filter((id) => near(id) < 0 && id !== opened()[0]);

  // the pointer rests on the bead that is farthest away
  const id = far(); links[id].fire("pointerenter"); seconds(1.5);
  const held = turn(); seconds(1);
  out.hover = { id, opened: opened(), name: name(), href: big.href, drift: turn() - held };
  links[id].fire("pointerleave"); seconds(1.2); out.afterShort = opened()[0] === id;
  seconds(1.2); out.afterLong = opened()[0]; out.front = L.HUES.reduce((a, b) => (near(b) > near(a) ? b : a));

  // the big name does what the open bead does
  let clicks = 0; links[opened()[0]].addEventListener("click", () => clicks++); big.fire("click"); out.bigClicks = clicks;

  // presses that start on a bead: a drag of `step` px per frame, six frames long, over the bead itself or, once a quick
  // one has left it, the stage (`over`); then the click the browser sends after it
  const press = (step, more = {}, over = nav) => {
    const a = links[opened()[0]]; let x = 300;
    nav.fire("pointerdown", at({ target: a, ...more }));
    for (let k = 0; k < 6; k++) { clock.now += FRAME; x += step; send(over, "pointermove", at({ target: over === nav ? a : over, clientX: x, ...more })); }
    send(over, "pointerup", at({ target: over === nav ? a : over, clientX: x, buttons: 0, ...more }));
    return { spin: L.helixState().spin, blocked: more.noClick ? null : nav.fire("click", { target: a }).prevented };
  };
  const rested = (...a) => { seconds(20); return press(...a); }; // the last spin has died down
  out.tap = press(1); out.nudge = rested(1.5); out.drag = rested(30); out.left = rested(-30); out.finger = rested(30, { pointerType: "touch" });
  rested(30, { noClick: true }); out.tapAfterDrag = rested(0);
  out.quick = rested(70, {}, stage);
  // a press whose release the page never hears (let go outside the window), then the bare mouse crossing the beads
  seconds(20); nav.fire("pointerdown", at({ target: links[opened()[0]] }));
  for (let x = 300; x < 500; x += 40) { clock.now += FRAME; send(nav, "pointermove", at({ clientX: x, buttons: 0 })); }
  out.bareMouse = L.helixState().held;
  say(out);
})();
"""


@pytest.fixture(scope="module")
def wheel():
    return run_node(HARNESS, "motion")


@pytest.fixture(scope="module")
def still():
    return run_node(HARNESS, "reduce")


@pytest.fixture(scope="module")
def broken():
    """The beads' pictures fail to load."""
    return run_node(HARNESS, "broken")


def test_games_ride_one_strand_and_tools_the_other(wheel):
    assert [p["id"] for p in wheel["places"] if not p["tool"]] == GAMES
    assert [p["id"] for p in wheel["places"] if p["tool"]] == TOOLS


def test_the_tools_sit_between_the_games(wheel):
    assert [p["tool"] for p in wheel["places"]] == [False, True, False, True, False, True, False, True, False]
    heights = [s["y"] for s in wheel["spots"]]
    assert heights == sorted(heights)  # listed from the top down


def test_the_two_strands_are_half_a_turn_apart(wheel):
    # nearness is the cosine of a bead's place around the axis, and the first game faces the viewer on load
    n = len(wheel["places"])
    around = [math.tau * wheel["turns"] * k / n + (math.pi if p["tool"] else 0) for k, p in enumerate(wheel["places"])]
    assert [s["near"] for s in wheel["spots"]] == pytest.approx([math.cos(a) for a in around], abs=0.02)


def test_the_beads_come_to_the_front_at_even_intervals(wheel):
    n = len(wheel["places"])
    around = sorted((math.tau * wheel["turns"] * (k + 0.5) / n + (math.pi if p["tool"] else 0)) % math.tau for k, p in enumerate(wheel["places"]))
    gaps = [b - a for a, b in zip(around, [*around[1:], around[0] + math.tau])]
    assert min(gaps) > 0.8 * math.tau / n  # a bead that follows too close opens before the last one has been seen


def test_the_first_game_is_open_on_load(wheel):
    assert wheel["first"] == {"opened": [GAMES[0]], "name": GAMES[0]}


def test_one_turn_opens_every_bead_once(wheel):
    # it ends where it began, so the first may show again; a bead that opened twice in a row was two level ones swapping
    assert sorted(wheel["turn"][:len(GAMES + TOOLS)]) == sorted(GAMES + TOOLS)
    assert len(wheel["turn"]) <= len(GAMES + TOOLS) + 1


def test_only_the_far_beads_are_drawn_behind_the_strand(wheel):
    assert wheel["far"]
    assert wheel["behind"] == wheel["far"]


def test_resting_on_a_bead_opens_it_and_stops_the_strand(wheel):
    hover = wheel["hover"]
    assert (hover["opened"], hover["name"], hover["href"]) == ([hover["id"]], hover["id"], f'#{hover["id"]}')
    assert hover["drift"] == pytest.approx(0, abs=0.01)  # rad over a second; the strand's own turn is 0.18


def test_letting_go_gives_the_front_bead_the_name_after_a_pause(wheel):
    assert wheel["afterShort"]  # 1.2 s after leaving: still the one the visitor chose
    assert wheel["afterLong"] == wheel["front"]  # 2.4 s after: at 2 s two beads are level, and the open one keeps its place


def test_the_big_name_clicks_the_open_bead(wheel):
    assert wheel["bigClicks"] == 1


def test_a_tap_on_a_bead_is_a_pick(wheel):
    assert wheel["tap"] == {"spin": 0, "blocked": False}  # 6 px of wobble in all


def test_nine_pixels_of_travel_make_a_drag(wheel):
    assert wheel["nudge"]["blocked"]


@pytest.mark.parametrize("press,way", [("drag", 1), ("left", -1), ("finger", 1), ("quick", 1)])
def test_a_drag_from_a_bead_spins_the_strand_and_picks_nothing(wheel, press, way):
    assert wheel[press]["spin"] * way > 1  # rad/s; positive is to the right
    assert wheel[press]["blocked"]


def test_a_mouse_with_no_button_down_never_drags_the_strand(wheel):
    assert not wheel["bareMouse"]


def test_a_tap_works_after_a_drag_that_ended_without_a_click(wheel):
    assert not wheel["tapAfterDrag"]["blocked"]


def test_reduced_motion_still_opens_a_bead_under_the_pointer(still):
    assert still["hover"]["opened"] == [still["hover"]["id"]]
    assert still["hover"]["name"] == still["hover"]["id"]


def test_reduced_motion_never_turns_the_strand(still):
    assert still["moved"] == 0
    assert "pointerdown" not in still["navListens"]


def test_the_beads_take_over_from_the_plain_names(wheel):
    assert (wheel["placed"], wheel["waiting"]) == (True, False)


def test_without_its_pictures_the_plain_names_stay(broken):
    assert (broken["placed"], broken["waiting"]) == (False, False)

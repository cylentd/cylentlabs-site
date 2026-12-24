"""The page's ending: the stardust falls into a black hole (David, 2026-12-24: the written goodbye was too cartoony), and the
hole answers the scroll. And while a game's picture forms, the strand's big name steps aside, so it never reads as that
game's title."""
import pytest

from harness import run_node

HOLE = r"""
page[".foot__sky"] = el("div"); global.LAB = {}; load("shapes", "hole");
const L = LAB, n = 9000, base = 1500, f = () => new Float32Array(n), b = () => new Uint8Array(n), out = {};
const P = { n, base, w: 390, h: 800, tx: f(), ty: f(), cls: b(), lit: b(), amb: b(), fast: b(), lvl: b(), ord: f(), sz: f(), enter: f() };
const c = { small: true, sx: 0, sy: 5000, sw: 390, sh: 480 }, S = L.shapes.foot, all = [...P.tx.keys()];
const grains = () => all.filter((i) => !P.amb[i]), dust = () => all.filter((i) => P.amb[i]);
global.scrollY = 4850; S.init(P, c); S.step(P, c, 10);
const { x, y, r, lean } = L.hole.at(), far = (i, top) => Math.hypot(P.tx[i] - x, P.ty[i] - (y - top));
// a grain's place seen level with the disc, in the hole's own radii
const flat = (i) => { const u = (P.tx[i] - x) / r, v = (P.ty[i] - y) / r, k = Math.cos(L.hole.at().lean), s = Math.sin(L.hole.at().lean); return { u: u * k + v * s, v: v * k - u * s }; };
const run = (from, to) => { for (let t = from; t < to; t += 0.05) S.step(P, c, t); }, shown = () => grains().filter((i) => P.sz[i] > 0);
out.arriving = shown().length; run(10, 14); out.settled = shown().length; out.dust = dust().length;
const places = shown().map(flat);
out.dark = places.filter((p) => p.v < -0.15 && Math.hypot(p.u, p.v) < 0.97).length; // 0.15: the disc in front has some thickness
out.across = places.filter((p) => p.v > 0 && Math.hypot(p.u, p.v) < 0.97).length;
const above = (s) => places.filter((p) => Math.abs(p.u) < 0.4 && p.v * s > 1 && p.v * s < 2.5).length; out.arch = above(-1); out.under = above(1);
// how far the disc reaches toward you, beside the hole, where nothing is bent
const thick = () => { const v = shown().map(flat).filter((p) => p.u > 2.2 && p.u < 2.6).map((p) => p.v); return Math.max(...v); };
const was = () => grains().map((i) => [P.tx[i], P.ty[i]]), moved = (a) => { const z = was(); return a.reduce((s, q, k) => s + Math.hypot(q[0] - z[k][0], q[1] - z[k][1]), 0) / a.length; };
let a = was(); S.step(P, c, 14); S.step(P, c, 14.05); out.turns = moved(a);
out.near = Math.min(...dust().map((i) => far(i, scrollY))) / r; out.level = thick();
const still = () => { const q = was(); S.step(P, c, 14.05); return moved(q); };
out.held = still(); global.scrollY = 4840; out.scrolled = still();
global.scrollY = 4500; S.step(P, c, 14.05); out.above = thick(); out.nearLater = Math.min(...dust().map((i) => far(i, scrollY))) / r;
say(out);
"""


@pytest.fixture(scope="module")
def hole():
    return run_node(HOLE)


def test_the_disc_lights_up_from_the_hole_outward(hole):
    assert hole["arriving"] < hole["settled"] / 4
    assert hole["dust"] == 240  # 0.16 of the page's own 1500 dots drift on behind


def test_nothing_shines_in_the_hole_but_the_disc_passing_in_front(hole):
    assert hole["dark"] == 0
    assert hole["across"] > 100


def test_the_light_from_behind_arches_over_the_top(hole):
    assert hole["arch"] > 2 * hole["under"] > 0  # its copy underneath is the fainter one


def test_the_disc_turns_by_itself(hole):
    assert hole["turns"] > 0


def test_scrolling_turns_the_disc(hole):
    assert hole["held"] == 0
    assert hole["scrolled"] > 0


def test_the_disc_is_seen_from_above_low_on_the_screen_and_edge_on_at_the_end(hole):
    assert hole["above"] > 2 * hole["level"]


def test_the_background_dust_bends_round_the_hole_wherever_it_is_on_screen(hole):
    assert hole["near"] >= 1
    assert hole["nearLater"] >= 1


def test_reduced_motion_shows_one_still_hole():
    still = run_node(HOLE, "reduce")
    assert still["arriving"] == still["settled"]
    assert (still["turns"], still["scrolled"]) == (0, 0)


SCROLL = r"""
const rect = (top, height) => ({ getBoundingClientRect: () => ({ top: top - scrollY, left: 0, width: 390, height }) });
const tool = { dataset: { stop: "tcg" }, querySelector: (q) => (q === ".chapter__head" ? rect(1500, 200) : rect(2000, 100)) };
page[".helix__stage"] = el("div"); page[".chapter"] = [tool]; page[".foot__sky"] = rect(4000, 150);
let stop = null; global.LAB = { shapes: { foot: {} }, field: { setStop: (id, geo) => { stop = { id, geo }; }, setOffset() {} } };
global.requestAnimationFrame = (f) => f();
load("chapters");
const at = (y) => { global.scrollY = y; send(root, "scroll"); return stop; };
const reading = (y) => { at(y); return document.body.dataset.reading; };
say({ peeking: at(2000 - 700).id, above: at(3000).id, end: at(4000 - 550), early: reading(1500 - 481), read: reading(1500 - 479) });
"""


def test_a_motif_forms_as_soon_as_its_place_comes_into_view():
    assert run_node(SCROLL)["peeking"] == "tcg"  # 100 px up from the foot of an 800 px screen


def test_the_rail_waits_for_a_chapters_name_to_come_up_the_screen():
    out = run_node(SCROLL)
    assert (out["early"], out["read"]) == ("hero", "tcg")


def test_the_footer_is_the_last_stop():
    out = run_node(SCROLL)
    assert out["above"] == "tcg"
    assert out["end"] == {"id": "foot", "geo": {"sx": 0, "sy": 4000, "sw": 390, "sh": 150}}


STAGE = r"""
const L = (global.LAB = {}); load("shapes");
const three = (n) => Array.from({ length: n }, (_, i) => el("a", { dataset: { bead: L.GAMES[i % L.GAMES.length] } })), k = L.GAMES.length;
const names = three(k), cards = three(k), arts = three(k);
Object.assign(page, { ".games": el("section"), ".games__stage": el("div"), '.helix__names a[href="#games"]': names, ".games__art": arts, ".games__card": cards, ".games__dots button": three(k) });
let seen; global.IntersectionObserver = class { constructor(f) { seen = f; } observe() {} disconnect() { seen = () => {}; } };
load("games");
const aside = () => document.body.classList.contains("is-playing"), out = { load: aside() };
seen([{ isIntersecting: true }]); out.forming = aside();
seen([{ isIntersecting: false }]); out.backUp = aside();
say(out);
"""


def test_the_strands_name_steps_aside_while_a_picture_is_up():
    out = run_node(STAGE)
    assert (out["load"], out["forming"], out["backUp"]) == (False, True, False)

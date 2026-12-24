"""The page's ending: the stardust writes the goodbye (David, 2026-12-24: something other than the strand again). And while
a game's picture forms, the strand's big name steps aside, so it never reads as that game's title."""
import pytest

from harness import run_node

WORDS = r"""
const bye = el("p"); page[".foot__bye"] = bye; page["#field"] = el("canvas");
global.LAB = {}; load("shapes", "words");
const L = LAB, n = 4000, base = 1500, f = () => new Float32Array(n), b = () => new Uint8Array(n), out = {};
// the letters' ink, in place of a browser's: a bar 300 px long and 40 px high
L.ink = () => Array.from({ length: 1200 }, (_, k) => ({ x: (k % 300), y: 10 * Math.floor(k / 300), at: (k % 300) / 299 }));
const P = { n, base, w: 390, h: 844, tx: f(), ty: f(), cls: b(), lit: b(), amb: b(), fast: b(), lvl: b(), ord: f(), sz: f(), enter: f() };
const c = { small: true, sx: 20, sy: 5000, sw: 350, sh: 150 }, S = L.shapes.foot;
const grains = () => [...P.tx.keys()].filter((i) => !P.amb[i]), extra = () => grains().filter((i) => i >= base);
const seen = (list) => list.filter((i) => P.sz[i] > 0), mean = (list, a) => list.reduce((s, i) => s + a[i], 0) / list.length;
S.init(P, c); S.step(P, c, 10);
out.clear = root.classList.contains("has-ink"); out.dust = n - grains().length;
out.onInk = grains().filter((i) => P.tx[i] >= 20 && P.tx[i] <= 320 && P.ty[i] >= 5000 && P.ty[i] <= 5030).length / grains().length;
out.hues = L.HUES.map((id) => mean(grains().filter((i) => P.cls[i] === L.hue(id)), P.tx));
out.start = seen(extra()).length;
for (let t = 10; t < 10.5; t += 0.05) S.step(P, c, t);
out.halfway = { all: seen(extra()).length === extra().length, at: Math.max(...seen(extra()).map((i) => P.tx[i])) };
for (let t = 10.5; t < 12; t += 0.05) S.step(P, c, t);
out.written = seen(extra()).length === extra().length;
S.init(P, c); S.step(P, c, 12.05); out.resized = seen(extra()).length === extra().length; // re-measured, as when the fonts arrive
S.step(P, c, 40); out.again = seen(extra()).length;
say(out);
"""


@pytest.fixture(scope="module")
def words():
    return run_node(WORDS)


def test_the_grains_sit_on_the_letters(words):
    assert words["onInk"] > 0.93  # one in twenty hangs loose around them
    assert words["dust"] == 240  # 0.16 of the page's own 1500 dots drift on behind


def test_the_words_run_through_every_projects_colour(words):
    assert words["hues"] == sorted(words["hues"])


def test_the_goodbye_is_written_from_left_to_right(words):
    assert words["start"] == 0
    assert not words["halfway"]["all"] and words["halfway"]["at"] < 200  # the bar ends at 320
    assert words["written"]


def test_a_resize_does_not_write_it_again_but_coming_back_does(words):
    assert words["resized"]
    assert words["again"] == 0


def test_reduced_motion_shows_it_already_written():
    still = run_node(WORDS, "reduce")
    assert still["start"] == 4000 - 1500


def test_the_text_itself_goes_clear_only_once_the_dust_can_write_it(words):
    assert words["clear"]


SCROLL = r"""
const rect = (top, height) => ({ getBoundingClientRect: () => ({ top: top - scrollY, left: 0, width: 390, height }) });
const tool = { dataset: { stop: "tcg" }, querySelector: (q) => (q === ".chapter__head" ? rect(1500, 200) : rect(2000, 100)) };
page[".helix__stage"] = el("div"); page[".chapter"] = [tool]; page[".foot__bye"] = rect(4000, 150);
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

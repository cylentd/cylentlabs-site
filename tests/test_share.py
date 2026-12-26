"""Sharing a game: its short address (/gridblaze), the page there that previews it and passes a visitor on, and the Share
button on its card."""
import copy
import re
import struct

import pytest

from harness import run_node
from test_games import COPY, DATA, IN_HUB, OUT, SOON, SRC, build, checks, stage
from test_site import DATA as SITE

from core import short

HOME = "https://www.cylentlabs.com"
CARZ = next(g for g in DATA["offstage"] if g["id"] == "carz")


@pytest.fixture(scope="module")
def pages():
    return build.build_short(COPY, SITE, DATA)


def tag(page, name):
    return re.search(rf'<meta (?:property|name)="{name}" content="([^"]*)">', page).group(1)


# the addresses
def test_every_game_has_a_short_address(pages):
    assert sorted(pages) == sorted(f"{i}/index.html" for i in ("gridblaze", "rumble", "valley", "dozer", "blackice", "carz"))


def test_a_game_with_nowhere_to_go_gets_no_address():
    assert short.listed({"games": [OUT, SOON], "offstage": []}) == [OUT]


def test_carz_has_an_address_but_no_place_on_the_page():
    page, _ = build.build()
    assert CARZ["href"] == "https://carz.cylentlabs.com/"
    assert "carz" not in page.lower()


@pytest.mark.parametrize("group,field,value", [
    ("games", "id", "lab"),  # it would write over the lab notes
    ("games", "id", "assets"),
    ("games", "href", "https://one.example/?room=1"),  # the visitor's own query goes on the end
    ("games", "href", "https://one.example/#top"),
    ("games", "preview_alt", ""),
    ("offstage", "id", DATA["games"][0]["id"]),
    ("offstage", "href", None),
    ("offstage", "hook", ""),
])
def test_contract_rejects_a_bad_address(group, field, value):
    bad = copy.deepcopy(DATA)
    bad[group][0][field] = value
    with pytest.raises(ValueError, match=rf"games\.json: .*\.{field} must"):
        checks.check_games(bad)


# what a chat app reads there
def test_the_preview_names_and_describes_its_own_game(pages):
    page = pages["carz/index.html"]
    assert (tag(page, "og:title"), tag(page, "og:description"), tag(page, "description")) == (CARZ["name"], CARZ["hook"], CARZ["hook"])
    assert f"<title>{CARZ['name']}</title>" in page
    assert tag(page, "og:image:alt") == CARZ["preview_alt"]


def test_the_preview_points_at_the_short_address(pages):
    page = pages["gridblaze/index.html"]
    assert tag(page, "og:url") == f"{HOME}/gridblaze"
    assert f'<link rel="canonical" href="{HOME}/gridblaze">' in page


def test_the_preview_shows_the_games_picture_large(pages):
    page = pages["rumble/index.html"]
    assert tag(page, "og:image") == f"{HOME}/assets/share/rumble.jpg"
    assert tag(page, "twitter:card") == "summary_large_image"


def test_no_page_jumps_in_a_way_that_skips_its_preview(pages):
    assert [name for name, page in pages.items() if "http-equiv" in page] == []


def test_with_scripts_off_a_link_leads_to_the_game(pages):
    assert re.findall(r'<a class="btn btn--use" href="([^"]+)">([^<]+)</a>', pages["valley/index.html"]) == [
        ("https://loftio.cylentlabs.com/play/valley/", f'{COPY["games"]["play"]} Plush Valley')]


@pytest.mark.parametrize("game", [g["id"] for g in short.listed(DATA)])
def test_every_preview_picture_is_the_size_its_page_says(game):
    raw = (SRC / short.picture(game)).read_bytes()
    size_at = re.search(rb"\xff[\xc0\xc2]\x00\x11\x08", raw).end()  # a JPEG's frame header holds its height, then its width
    assert struct.unpack(">HH", raw[size_at:size_at + 4]) == (630, 1200)
    assert len(raw) < 300_000  # WhatsApp is reported to drop a heavier one


# the jump: short.js against a stub page
JUMP = r"""
const went = [];
global.location = { search: process.argv[4], hash: process.argv[5], replace: (to) => went.push(to) };
page[".short a"] = el("a", { href: "https://one.example/" });
load("short");
say(went);
"""


@pytest.mark.parametrize("search,hash_", [("", ""), ("?room=ab&x=1", "#two"), ("?to=//evil.example", "")])
def test_a_visitor_goes_on_to_the_game_with_what_they_brought(search, hash_):
    assert run_node(JUMP, "motion", search, hash_) == [f"https://one.example/{search}{hash_}"]


# the button on the card
def test_a_released_game_shares_its_short_address():
    html = stage(OUT)
    button = re.search(r'<button type="button" class="btn games__share"[^>]*>[^<]*</button>', html).group(0)
    assert 'data-url="https://site.example/one"' in button and 'data-name="One &amp; Only"' in button
    assert button.endswith(f'aria-label="{COPY["games"]["share"]} One &amp; Only">{COPY["games"]["share"]}</button>')


def test_an_unreleased_game_has_nothing_to_share():
    assert "games__share" not in stage(SOON)


def test_share_sits_between_play_and_the_hub():
    html = stage(IN_HUB)
    assert html.index("btn--use") < html.index("games__share") < html.index(COPY["games"]["hub"])


def test_the_built_page_shares_the_public_address():
    page, _ = build.build()
    assert re.findall(r'data-url="([^"]+)"', page) == [f'{HOME}/{g["id"]}' for g in DATA["games"]]


# share.js against a stub page. argv 4 is how the phone's share menu ends, argv 5 whether copying works
SHARE = r"""
const [menu, clip] = process.argv.slice(4), calls = { shared: [], copied: [], selected: 0 }, timers = [];
const fail = (name) => Promise.reject(Object.assign(new Error(name), { name }));
const nav = {};
if (menu !== "none") nav.share = (what) => { calls.shared.push(what); return menu === "ok" ? Promise.resolve() : fail(menu); };
if (clip !== "none") nav.clipboard = { writeText: (text) => { calls.copied.push(text); return clip === "ok" ? Promise.resolve() : fail("NotAllowedError"); } };
Object.defineProperty(global, "navigator", { value: nav, configurable: true });
global.setTimeout = (f, ms, ...given) => timers.push(() => f(...given)); global.clearTimeout = () => {};
global.getSelection = () => ({ selectAllChildren: () => { calls.selected++; } });
const holds = (e) => { e.contains = (t) => t === e; return e; };
const note = holds(el("span", { textContent: "", dataset: { copied: "Copied!" } }));
const button = holds(el("button", { dataset: { name: "One", url: "https://site.example/one" }, nextElementSibling: note }));
page[".games__share"] = [button];
load("share");
const rest = () => new Promise((done) => setImmediate(done));
(async () => {
  button.fire("click"); await rest();
  const out = { ...calls, note: note.textContent, address: note.classList.contains("is-address") };
  document.fire("click", { target: button }); document.fire("click", { target: note }); out.kept = note.textContent;
  document.fire("click", { target: el("p") }); out.elsewhere = note.textContent;
  button.fire("click"); await rest(); timers.forEach((f) => f()); out.later = note.textContent;
  say(out);
})();
"""
URL = "https://site.example/one"


def press(menu, clip):
    return run_node(SHARE, "motion", menu, clip)


def test_share_opens_the_phones_menu_with_the_name_and_address():
    out = press("ok", "ok")
    assert out["shared"][0] == {"title": "One", "text": "One", "url": URL}
    assert (out["copied"], out["note"]) == ([], "")


@pytest.mark.parametrize("ending", ["AbortError", "InvalidStateError"])  # closed by hand; pressed twice while it opens
def test_closing_the_menu_does_nothing(ending):
    out = press(ending, "ok")
    assert (out["copied"], out["note"]) == ([], "")


@pytest.mark.parametrize("menu", ["none", "NotAllowedError"])
def test_with_no_working_menu_the_address_is_copied_and_it_says_so(menu):
    out = press(menu, "ok")
    assert (out["copied"][0], out["note"], out["address"]) == (URL, "Copied!", False)
    assert out["later"] == ""  # the word leaves by itself


@pytest.mark.parametrize("clip", ["none", "refused"])
def test_when_copying_fails_the_address_shows_ready_to_select(clip):
    out = press("none", clip)
    assert (out["note"], out["address"], out["selected"] > 0) == (URL, True, True)


def test_the_shown_address_stays_until_a_tap_elsewhere():
    out = press("none", "refused")
    assert (out["kept"], out["elsewhere"], out["later"]) == (URL, "", URL)


def test_the_word_lands_where_screen_readers_listen():
    live = stage(OUT).split('aria-live="polite"')[1].split('class="games__dots"')[0]
    assert f'<span class="games__note" data-copied="{COPY["games"]["copied"]}"></span>' in live


# share.js with games.js on a stage of several cards. Copying, the share menu and the timers end only when the harness says so
CARDS = r"""
load("shapes");
const ids = LAB.GAMES, each = (f) => ids.map(f), holds = (e) => { e.contains = (t) => t === e; return e; };
const notes = each(() => holds(el("span", { textContent: "", dataset: { copied: "Copied!" } })));
const buttons = each((id, i) => holds(el("button", { dataset: { name: id, url: id }, nextElementSibling: notes[i] })));
const cards = each(() => el("article")), dots = each(() => el("button"));
Object.assign(page, { ".games": el("section"), ".games__stage": el("div"), ".games__card": cards, ".games__dots button": dots, ".games__share": buttons });
let seen; global.IntersectionObserver = class { constructor(f) { seen = f; } observe() {} };
const copies = [], menus = [], timers = new Map(), selected = [], nav = {};
const fault = (name) => Object.assign(new Error(), { name });
const later = (list) => new Promise((ok, no) => list.push({ ok, refuse: () => no(fault("NotAllowedError")), busy: () => no(fault("InvalidStateError")) }));
nav.clipboard = { writeText: () => later(copies) };
Object.defineProperty(global, "navigator", { value: nav, configurable: true });
let set = 0; global.setTimeout = (f, ms, ...given) => { timers.set(++set, () => f(...given)); return set; }; global.clearTimeout = (id) => timers.delete(id);
global.getSelection = () => ({ selectAllChildren: (n) => selected.push(n.textContent) });
load("games", "share");
const press = (i) => { buttons[i].fire("click"); document.fire("click", { target: buttons[i] }); };
const arrow = (key) => dots[0].fire("keydown", { key }), words = () => notes.slice(0, 2).map((n) => n.textContent);
const ends = (list, how) => { list.pop()[how](); return new Promise((done) => setImmediate(done)); };
const SCENES = {
  async overtaken() { press(0); const old = copies.pop(); arrow("ArrowRight"); press(1); await ends(copies, "refuse"); await ends([old], "refuse"); return [words(), selected]; },
  async menu() { nav.share = () => later(menus); press(0); arrow("ArrowRight"); await ends(menus, "refuse"); return copies.length; },
  async arrive() { press(0); seen([{ isIntersecting: true }]); await ends(copies, "refuse"); return words(); },
  async twice() { nav.share = () => later(menus); press(0); press(0); await ends(menus, "busy"); await ends(menus, "refuse"); await ends(copies, "ok"); return words(); },
  async away() { press(0); await ends(copies, "refuse"); const shown = words(); arrow("ArrowRight"); arrow("ArrowLeft"); return [shown, words(), notes[0].classList.contains("is-address")]; },
  async escape() { press(0); await ends(copies, "refuse"); document.fire("keydown", { key: "a" }); const kept = words(); document.fire("keydown", { key: "Escape" }); return [kept, words()]; },
  async timer() { press(0); await ends(copies, "ok"); press(0); await ends(copies, "refuse"); timers.forEach((f) => f()); return words(); },
};
SCENES[process.argv[4]]().then(say);
"""
FIRST, SECOND = [g["id"] for g in DATA["games"]][:2]  # each stub button's address is its game's id


def scene(name):
    return run_node(CARDS, "motion", name)


def test_a_late_failure_leaves_the_next_cards_address_alone():
    assert scene("overtaken") == [["", SECOND], [SECOND]]


def test_a_menu_refused_after_moving_on_copies_nothing():
    assert scene("menu") == 0


def test_the_stage_coming_into_view_does_not_lose_a_share_under_way():
    assert scene("arrive") == [FIRST, ""]


def test_a_second_press_does_not_lose_the_first_menus_answer():
    assert scene("twice") == ["Copied!", ""]


def test_a_shown_address_is_gone_when_its_card_comes_back():
    assert scene("away") == [[FIRST, ""], ["", ""], False]


def test_escape_puts_a_shown_address_away():
    assert scene("escape") == [[FIRST, ""], ["", ""]]


def test_an_earlier_copys_timer_does_not_take_the_address_away():
    assert scene("timer") == [FIRST, ""]

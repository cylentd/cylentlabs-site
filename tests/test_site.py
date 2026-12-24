import copy
import json
import pathlib
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "app"))

from contracts import checks  # noqa: E402
from core import render  # noqa: E402
import build  # noqa: E402

SRC = REPO / "design" / "src"
DATA = json.loads((REPO / "data" / "projects.json").read_text(encoding="utf-8"))
GAMES = json.loads((REPO / "data" / "games.json").read_text(encoding="utf-8"))["games"]
COPY = json.loads((SRC / "content.json").read_text(encoding="utf-8"))


# unit: core/render is pure
def test_fill_escapes_and_fails_on_missing_key():
    assert render.fill("{{a.b}}", {"a": {"b": "<x>"}}) == "&lt;x&gt;"
    assert render.fill("{{a}}", {"a": "<b>"}, raw={"a"}) == "<b>"
    with pytest.raises(KeyError):
        render.fill("{{nope}}", {})


def test_chapter_without_a_link_says_in_design():
    p = {"id": "lock", "name": "N", "hook": "H", "use": [], "how": None, "clips": [{"poster": "a.webp", "alt": "A"}]}
    html = render.chapter(p, COPY["card"])
    assert "btn--use" not in html and COPY["card"]["in_design"] in html
    assert "<img" in html and "<video" not in html  # no clip src: the still stands in
    p["use"] = [{"href": "https://example.com"}]
    p["clips"][0]["src"] = "a.mp4"
    html = render.chapter(p, COPY["card"])
    assert "btn--use" in html and COPY["card"]["use"] in html and "<video" in html


def test_a_phone_per_clip_and_labels_when_several_links():
    bad_chapters = []
    for p in DATA["projects"]:
        html = render.chapter(p, COPY["card"])
        if f'data-count="{len(p["clips"])}"' not in html or html.count("btn--use") != 1:  # one main door; test_the_other_doors_wait_below
            bad_chapters.append(p["id"])
    assert bad_chapters == []
    bad = copy.deepcopy(DATA)
    bad["projects"][0]["use"] = [{"href": "https://a.example"}, {"href": "https://b.example"}]
    with pytest.raises(ValueError):
        checks.check_projects(bad)


TWO_DOORS = {"id": "seat", "name": "N", "hook": "H", "how": None, "clips": [{"poster": "a.webp", "alt": "A"}],
             "use": [{"label": "N", "href": "https://a.example"}, {"label": "Second", "href": "https://b.example"}]}


# the way in sits with the name and the line, before the clips: on a phone it was a screen and a half further down
def test_the_main_door_sits_above_the_clips():
    html = render.chapter(TWO_DOORS, COPY["card"])
    assert html.index("<h2>") < html.index('href="https://a.example"') < html.index("chapter__shows")


def test_the_main_door_says_what_to_do_and_names_its_tool():
    html = render.chapter(TWO_DOORS, COPY["card"])
    use = COPY["card"]["use"]
    assert f'aria-label="{use}: N">{use}</a>' in html  # a label that only repeats the heading gives way to the verb


def test_a_main_door_keeps_a_label_of_its_own():
    p = dict(TWO_DOORS, use=[{"label": "Look", "href": "https://a.example"}])
    assert 'aria-label="Look: N">Look</a>' in render.chapter(p, COPY["card"])


def test_the_other_doors_wait_below():
    html = render.chapter(TWO_DOORS, COPY["card"])
    assert html.index("chapter__shows") < html.index('<a class="btn" href="https://b.example">Second</a>')


# a <button> brings the browser's own grey box and font unless the style says otherwise
def test_a_plain_button_drops_the_browsers_look():
    css = (SRC / "css" / "chapters.css").read_text(encoding="utf-8")
    rule = re.search(r"^\.btn \{(.*?)^\}", css, re.S | re.M).group(1)
    assert [d for d in ("background: none;", "color: inherit;", "font-family: inherit;") if d not in rule] == []


def test_the_page_ends_with_a_goodbye_and_named_links():
    page, _ = build.build()
    foot = page[page.index("<footer"):page.index("</footer>")]
    assert COPY["foot"]["bye"] in foot
    assert re.findall(r'<a href="([^"]+)">(LinkedIn|GitHub)</a>', foot) == [(DATA["contact"]["linkedin"], "LinkedIn"), (DATA["contact"]["github"], "GitHub")]


# rail.js against a stub page: it names the project being read, so it leaves once the note or the footer is up
RAIL_HARNESS = r"""
const fs = require("fs"), src = process.argv[2], seen = {}, classes = new Set();
const el = (more) => ({ style: {}, addEventListener() {}, setAttribute() {}, getAttribute: () => "false", removeAttribute() {}, ...more });
const parts = { ".rail__pill": el(), ".rail__now": el({ textContent: "Projects" }) };
const rail = el({ querySelector: (q) => parts[q], querySelectorAll: () => [], contains: () => false,
  classList: { toggle: (c, on) => (on ? classes.add(c) : classes.delete(c)) } });
const page = { ".rail": rail, ".notes": { name: "notes" }, ".foot": { name: "foot" } };
global.IntersectionObserver = class { constructor(cb) { this.cb = cb; } observe(t) { seen[t.name] = (on) => this.cb([{ target: t, isIntersecting: on }]); } };
global.MutationObserver = class { observe() {} };
global.getComputedStyle = () => ({ getPropertyValue: () => "600ms" });
global.addEventListener = () => {};
global.document = { querySelector: (q) => page[q], addEventListener() {}, body: { dataset: {} }, documentElement: { dataset: {} } };
eval(fs.readFileSync(src + "/rail.js", "utf8"));
const off = () => classes.has("is-off"), out = {};
seen.notes(false); seen.foot(false); out.reading = off();
seen.notes(true); out.note = off();
seen.foot(true); seen.notes(false); out.footOnly = off();
seen.foot(false); out.backUp = off();
console.log(JSON.stringify(out));
"""


def test_the_rail_leaves_once_the_projects_are_read():
    if not shutil.which("node"):
        pytest.skip("node not installed")
    res = subprocess.run(["node", "-", str(SRC / "js")], input=RAIL_HARNESS, capture_output=True, text=True, timeout=30, check=True)
    assert json.loads(res.stdout) == {"reading": False, "note": True, "footOnly": True, "backUp": False}


def test_date_label_reads_like_a_date():
    assert render.date_label("2026-10-03") == "Oct 3, 2026"


def test_headline_is_optional():
    assert render.headline({"headline": None}) == ""
    assert "+55" in render.headline({"headline": {"value": "+55", "label": "pts"}})


# contract: a bad field fails the build, not the page
def test_shipped_data_passes_contracts():
    checks.check_copy(COPY)
    checks.check_projects(DATA)


def test_contract_rejects_unknown_project_id():
    bad = copy.deepcopy(DATA)
    bad["projects"][0]["id"] = "mystery"
    with pytest.raises(ValueError):
        checks.check_projects(bad)


def file_problems(project_id, path, limit):
    if not path.is_file():
        return [f"{project_id}: {path.name} missing"]
    if path.stat().st_size >= limit:
        return [f"{project_id}: {path.name} over {limit // 1000} KB"]
    return []


def test_every_clip_file_exists_and_is_small():
    problems = []
    for p in DATA["projects"]:
        for c in p["clips"]:
            problems += file_problems(p["id"], SRC / c["poster"], 200_000)
            if c.get("src"):
                problems += file_problems(p["id"], SRC / c["src"], 900_000)
    assert problems == []


def test_contract_rejects_non_https_use_link():
    bad = copy.deepcopy(DATA)
    bad["projects"][1]["use"] = [{"href": "http://insecure.example"}]
    with pytest.raises(ValueError):
        checks.check_projects(bad)


def test_contract_rejects_missing_copy_key():
    bad = copy.deepcopy(COPY)
    del bad["hero"]["name"]
    with pytest.raises(ValueError):
        checks.check_copy(bad)


# tokens or nothing: no colour literal outside tokens.css
LITERAL = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\(\s*\d|hsla?\(\s*\d")


def test_no_colour_literals_outside_tokens():
    files = [p for p in (SRC / "css").glob("*.css") if p.name != "tokens.css"]
    files += list((SRC / "js").glob("*.js"))
    bad = [f.name for f in files if LITERAL.search(f.read_text(encoding="utf-8"))]
    assert not bad, f"colour literals outside tokens.css: {bad}"


# every project has a motif in the JS, and the JS lists the games and the projects in the page's order, each with a hue
def test_every_project_has_a_shape_and_a_hue():
    js = (SRC / "js" / "shapes.js").read_text(encoding="utf-8")
    tokens = (SRC / "css" / "tokens.css").read_text(encoding="utf-8")
    assert [pid for pid in checks.SHAPE_IDS if f"L.shapes.{pid}" not in js] == []
    assert "L.shapes.hero" in (SRC / "js" / "helix.js").read_text(encoding="utf-8")
    listed = [re.findall(r'"(\w+)"', re.search(rf"L\.{name} = \[([^\]]+)\]", js).group(1)) for name in ("GAMES", "TOOLS")]
    assert listed == [[g["id"] for g in GAMES], [p["id"] for p in DATA["projects"]]]
    assert [i for ids in listed for i in ids if f"--hue-{i}:" not in tokens] == []


# golden skeleton: the built page keeps its landmarks
def test_built_page_landmarks():
    page, _ = build.build()
    assert page.count('class="chapter"') == len(DATA["projects"])
    assert page.count('data-stop="') == len(DATA["projects"]) + 1  # plus the hero
    # the helix names jump to each chapter, and the rail has a link to each
    unlinked = [p["id"] for p in DATA["projects"] if f'href="#{p["id"]}"' not in page or f'data-for="{p["id"]}"' not in page]
    assert unlinked == []
    assert page.count('class="rail"') == 1
    assert 'id="field"' in page and 'class="slide' not in page  # the pathology hero was dropped
    assert "{{" not in page


def test_no_js_file_closes_its_script_tag_early():
    assert [name for name in build.JS if "</script>" in (SRC / "js" / f"{name}.js").read_text(encoding="utf-8")] == []


class Landmarks(HTMLParser):
    """Records each header and footer start tag with whether it sits inside <main>."""
    def __init__(self):
        super().__init__()
        self.depth, self.found = 0, []

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.depth += 1
        elif tag in ("header", "footer"):
            self.found.append((tag, self.depth > 0))

    def handle_endtag(self, tag):
        if tag == "main":
            self.depth -= 1


def landmarks(page):
    p = Landmarks()
    p.feed(page)
    return p.found


def built_pages():
    page, _ = build.build()
    pages = {"index.html": page, "404.html": build.build_missing(COPY, DATA)}
    pages.update(build.build_lab(COPY, DATA, build.load_posts()))
    return pages


# a header inside <main> is not a banner, a footer there not contentinfo
def test_header_and_footer_sit_outside_main_on_every_page():
    problems = []
    for name, page in built_pages().items():
        found = landmarks(page)
        if {t for t, _ in found} != {"header", "footer"}:
            problems.append(f"{name}: landmarks {found}")
        if any(inside for _, inside in found):
            problems.append(f"{name}: a landmark sits inside main")
        if page.count("<main") != 1:
            problems.append(f"{name}: not exactly one main")
    assert problems == []


# WCAG 2.2.2: anything that loops gets a pause control
def test_every_clip_has_a_pause_control():
    page, _ = build.build()
    figures = re.findall(r'<figure class="chapter__show">(.*?)</figure>', page)
    videos = [f for f in figures if "<video" in f]
    assert len(videos) == sum(1 for p in DATA["projects"] for c in p["clips"] if c.get("src"))
    assert all('class="chapter__pause" aria-pressed="false"' in f for f in videos)
    # demos.js unhides the control unless reduced motion
    assert all(f'aria-label="{COPY["card"]["pause"]}"' in f and " hidden>" in f for f in videos)
    assert all("chapter__pause" not in f for f in figures if "<video" not in f)


# calm while scrolling: the timings are tokens, and the scripts read them rather than carrying their own numbers
def test_scroll_calm_timings_are_tokens():
    tokens = (SRC / "css" / "tokens.css").read_text(encoding="utf-8")
    assert [name for name in ("--t-chrome-back", "--t-clip-settle") if not re.search(rf"{name}:\s*\d+ms;", tokens)] == []
    ratio = float(re.search(r"--clip-in-view:\s*([\d.]+);", tokens).group(1))
    assert 0.5 <= ratio <= 1
    assert '"--t-chrome-back"' in (SRC / "js" / "rail.js").read_text(encoding="utf-8")
    demos = (SRC / "js" / "demos.js").read_text(encoding="utf-8")
    assert '"--clip-in-view"' in demos and '"--t-clip-settle"' in demos
    # the phone chrome steps aside only below the wide-screen rail, and never while open or keyboard-focused
    rail_css = (SRC / "css" / "rail.css").read_text(encoding="utf-8")
    assert re.search(r"max-width: 1099px\)[^@]*data-scrolling[^{]*aria-expanded=\"true\"[^{]*:focus-visible", rail_css)


# demos.js against a stub DOM: a clip waits for the scroll to settle, plays on until it leaves, and a held clip stays held
DEMOS_HARNESS = r"""
const fs = require("fs"), src = process.argv[2];
let timers = new Map(), tid = 0, observer, scrollHandler;
global.setTimeout = (f) => { timers.set(++tid, f); return tid; };
global.clearTimeout = (id) => timers.delete(id);
const settle = () => { const fs_ = [...timers.values()]; timers.clear(); fs_.forEach((f) => f()); };
global.matchMedia = () => ({ matches: false });
global.getComputedStyle = () => ({ getPropertyValue: (n) => ({ "--clip-in-view": " 0.6", "--t-clip-settle": " 280ms" })[n] });
global.IntersectionObserver = class { constructor(cb, o) { this.cb = cb; this.o = o; observer = this; } observe() {} };
const btn = { hidden: true, attrs: { "aria-pressed": "false" }, on: {},
  getAttribute(k) { return this.attrs[k]; }, setAttribute(k, v) { this.attrs[k] = v; }, addEventListener(t, f) { this.on[t] = f; } };
const v = { paused: true, dataset: {}, preload: "none", plays: 0,
  play() { this.paused = false; this.plays++; return Promise.resolve(); }, pause() { this.paused = true; },
  parentElement: { querySelector: () => btn } };
global.document = { documentElement: {}, querySelectorAll: () => [v],
  addEventListener: (t, f, o) => { if (t === "scroll" && o && o.capture) scrollHandler = f; } };
eval(fs.readFileSync(src + "/demos.js", "utf8"));
const see = (r) => observer.cb([{ target: v, isIntersecting: r > 0, intersectionRatio: r }]);
const out = { thresholds: observer.o.threshold, unhidden: !btn.hidden };
see(0.7); scrollHandler();                  // mostly on screen, but the thumb is still moving
out.midScroll = v.paused;
settle();                                   // still for --t-clip-settle
out.settled = !v.paused;
see(0.3); settle(); out.keepsPlaying = !v.paused; // drifting out, still partly on screen: no stop-start
see(0); out.leftPaused = v.paused;
btn.on.click(); see(1); settle(); out.heldStays = v.paused; // held by the button: scrolling back does not restart it
btn.on.click(); out.unheld = !v.paused;
see(0.4); see(0); see(0.4); settle(); out.partlyWaits = v.paused; // back on screen but under the bar: wait
console.log(JSON.stringify(out));
"""


def test_a_clip_waits_for_the_scroll_to_settle():
    if not shutil.which("node"):
        pytest.skip("node not installed")
    res = subprocess.run(["node", "-", str(SRC / "js")], input=DEMOS_HARNESS, capture_output=True, text=True, timeout=30, check=True)
    out = json.loads(res.stdout)
    assert out == {"thresholds": [0, 0.6], "unhidden": True, "midScroll": True, "settled": True, "keepsPlaying": True,
                   "leftPaused": True, "heldStays": True, "unheld": True, "partlyWaits": True}, out


# the rail is reached before the chapters by keyboard, not after the footer
def test_rail_precedes_the_chapters():
    page, _ = build.build()
    assert page.index('class="rail"') < page.index('id="projects"')


# the browser bar colour is the --bg token, not a second copy of it
def test_theme_color_comes_from_the_bg_token():
    tokens = (SRC / "css" / "tokens.css").read_text(encoding="utf-8")
    bg = re.search(r"--bg:\s*([^;]+);", tokens).group(1).strip()
    unthemed = [name for name, page in built_pages().items() if f'<meta name="theme-color" content="{bg}">' not in page]
    assert unthemed == []
    literal = [shell for shell in ("shell.html", "lab.html") if LITERAL.search((SRC / shell).read_text(encoding="utf-8"))]
    assert literal == []

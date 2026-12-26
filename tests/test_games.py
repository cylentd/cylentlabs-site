"""The games: their contract, their names on the strand, their stage, and the newest lab note under the projects."""
import copy
import json
import pathlib
import re
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "app"))

from contracts import checks  # noqa: E402
from core import games, lab, render  # noqa: E402
import build  # noqa: E402

SRC = REPO / "design" / "src"
COPY = json.loads((SRC / "content.json").read_text(encoding="utf-8"))
DATA = json.loads((REPO / "data" / "games.json").read_text(encoding="utf-8"))
PROJECTS = json.loads((REPO / "data" / "projects.json").read_text(encoding="utf-8"))["projects"]

HUB, SITE = "https://hub.example/", "https://site.example"
OUT = {"id": "one", "name": "One & Only", "hook": "Go <fast>.", "focus": "50% 12%", "href": "https://one.example/", "hub": False}
SOON = dict(OUT, id="two", name="Two", href=None)
IN_HUB = dict(OUT, id="three", name="Three", hub=True)


def stage(*listed):
    return games.stage({"hub": HUB, "games": list(listed)}, COPY["games"], SITE)


# contract
def test_shipped_games_pass_the_contract():
    checks.check_games(DATA)


@pytest.mark.parametrize("field,value", [
    ("href", "http://insecure.example/"),
    ("id", PROJECTS[0]["id"]),
    ("id", "Not A Token"),
    ("focus", "left"),
    ("hub", "yes"),
    ("name", ""),
])
def test_contract_rejects_a_bad_game_field(field, value):
    bad = copy.deepcopy(DATA)
    bad["games"][0][field] = value
    with pytest.raises(ValueError, match=rf"games\.json: .*\.{field} must"):
        checks.check_games(bad)


def test_contract_rejects_two_games_with_one_id():
    bad = copy.deepcopy(DATA)
    bad["games"][1]["id"] = bad["games"][0]["id"]
    with pytest.raises(ValueError, match=r"games\.json: .*\.id must .*duplicate"):
        checks.check_games(bad)


def test_every_bead_and_stage_picture_exists_and_is_small():
    ids = [g["id"] for g in DATA["games"]]
    files = {SRC / games.art(i): 260_000 for i in ids}  # bytes; the stage picture fills a desktop screen
    files.update({SRC / f: 40_000 for i in ids + [p["id"] for p in PROJECTS] for f in render.faces(i)})
    assert [f.name for f, limit in files.items() if not f.is_file() or f.stat().st_size > limit] == []


# the strand's list
def test_the_strand_lists_the_games_then_the_tools():
    nav = render.names([OUT, SOON], [{"id": "seat", "name": "Seat"}], COPY)
    assert re.findall(r'<a href="([^"]+)" data-bead="(\w+)"', nav) == [("#games", "one"), ("#games", "two"), ("#seat", "seat")]


def test_a_bead_names_its_two_faces_and_its_hue():
    nav = render.names([OUT], [], COPY)
    sign, pic = render.faces("one")
    assert f'data-sign="{sign}"' in nav and f'data-pic="{pic}"' in nav
    assert "var(--hue-one)" in nav


def test_only_an_unreleased_game_says_soon():
    mark = f'<small>{COPY["games"]["soon_short"]}</small>'
    assert mark in render.names([SOON], [], COPY)
    assert mark not in render.names([OUT], [], COPY)


# the stage
def test_each_game_gets_a_picture_a_card_and_a_dot():
    html = stage(OUT, SOON, IN_HUB)
    assert (html.count('class="games__art"'), html.count("<article"), html.count('<button type="button" aria-pressed')) == (3, 3, 3)
    assert f'src="{games.art("one")}"' in html and "--focus: 50% 12%" in html


def test_the_row_shows_every_games_small_picture_and_name():
    row = stage(OUT, SOON).split('class="games__dots"')[1]
    assert re.findall(r'<img src="([^"]+)" alt=""', row) == [render.faces("one")[1], render.faces("two")[1]]
    assert re.findall(r"<span>([^<]+)</span>", row) == ["One &amp; Only", "Two"]


def test_a_released_game_plays_in_a_new_tab():
    html = stage(OUT)
    assert f'<a class="btn btn--use" href="https://one.example/" target="_blank" rel="noopener" aria-label="{COPY["games"]["play"]} One &amp; Only">' in html
    assert COPY["games"]["soon"] not in html


def test_an_unreleased_game_has_no_play_link():
    html = stage(SOON)
    assert COPY["games"]["soon"] in html
    assert "<a " not in html


def test_only_a_hub_game_links_to_the_hub():
    assert f'href="{HUB}"' in stage(IN_HUB)
    assert HUB not in stage(OUT)


def test_the_stage_escapes_its_copy():
    assert "Go &lt;fast&gt;." in stage(OUT)


# the newest note
NOTE = {"slug": "new", "title": "New <one>", "date": "2026-10-03", "summary": "Sum.", "draft": False, "tags": [],
        "body": "Hi.\n\n![d](../../assets/lab/plan.svg)\n\n![a](../../assets/lab/cafe-day.webp)\n![b](../../assets/lab/cafe-night.webp)\n"}


def test_the_newest_published_note_leads():
    older, draft = dict(NOTE, slug="old", date="2026-01-01"), dict(NOTE, slug="wip", date="2026-12-01", draft=True)
    html = lab.newest([older, draft, NOTE], COPY["lab"])
    assert re.findall(r'href="(/lab/[^"]*)"', html) == ["/lab/new/", "/lab/"]
    assert "New &lt;one&gt;" in html


def test_the_note_says_how_long_it_takes_to_read():
    long = dict(NOTE, body="word " * (lab.WORDS_PER_MINUTE * 2 + 1))
    assert f'3 {COPY["lab"]["read"]}' in lab.newest([long], COPY["lab"])


def test_the_note_is_led_by_its_first_photo():
    # a drawing crops badly, so the svg above the photo is passed over; the front page sits at the root, so no ../
    assert re.findall(r'<img src="([^"]+)"', lab.newest([NOTE], COPY["lab"])) == ["assets/lab/cafe-day.webp"]


def test_a_note_can_name_its_own_cover():
    html = lab.newest([dict(NOTE, cover="../../assets/lab/lantern.webp")], COPY["lab"])
    assert re.findall(r'<img src="([^"]+)"', html) == ["assets/lab/lantern.webp"]


def test_the_note_sits_under_a_heading():
    html = lab.newest([NOTE], COPY["lab"])
    assert f'aria-labelledby="notes-h"><h2 id="notes-h">{COPY["lab"]["newest"]}</h2>' in html


def test_a_note_with_no_photo_still_shows():
    html = lab.newest([dict(NOTE, body="Hi.")], COPY["lab"])
    assert "<img" not in html and "/lab/new/" in html


def test_no_published_note_no_section():
    assert lab.newest([dict(NOTE, draft=True)], COPY["lab"]) == ""


# the built page, top to bottom: the strand, the games, the projects, the note
def test_the_front_page_keeps_its_order():
    page, _ = build.build()
    marks = ['class="helix__names"', 'class="hero__now"', 'id="games"', 'id="projects"', 'class="notes"', "<footer"]
    at = [page.index(m) for m in marks]
    assert at == sorted(at)
    assert page.count('class="games__card"') == len(DATA["games"])


def test_the_skip_link_lands_on_the_first_section():
    page, _ = build.build()
    assert 'class="skip" href="#games"' in page


# Team Watch and ff-jarvis are one product now, and Team Lock is gone (David, 2026-12-23)
def test_team_watch_carries_the_models_result_and_both_doors():
    team = next(p for p in PROJECTS if p["id"] == "teamwatch")
    assert team["headline"]["value"] == "+24 to +55"
    assert [u["label"] for u in team["use"]] == ["Team Watch", "Draft War Room"]


def test_the_front_page_lists_the_tools_in_order():
    assert [p["name"] for p in PROJECTS] == ["Team Watch", "Flowstate", "Restock Watch", "Seat Scout"]

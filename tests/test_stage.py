"""The games are a place on the page like any tool (David, 2026-12-24): the side list names them first, and marks them while
they are read."""
import re

from harness import run_node
from test_games import COPY, PROJECTS, build, render

READING = r"""
const rect = (top, height) => ({ getBoundingClientRect: () => ({ top: top - scrollY, left: 0, width: 390, height }) });
const tool = { dataset: { stop: "tcg" }, querySelector: () => rect(2500, 200) };
Object.assign(page, { ".helix__stage": el("div"), ".games": rect(800, 1200), ".chapter": [tool] });
const stops = []; global.LAB = { field: { setStop: (id) => stops.push(id), setOffset() {} } };
global.requestAnimationFrame = (f) => f();
load("chapters");
const at = (y) => { global.scrollY = y; send(root, "scroll"); return document.body.dataset.reading; };
say({ top: at(0), games: at(800), tool: at(2500), back: at(800), stops });
"""


def test_the_games_count_as_a_place_being_read():
    out = run_node(READING)
    assert [out[k] for k in ("top", "games", "tool", "back")] == ["hero", "games", "tcg", "games"]


def test_the_strand_keeps_its_shape_while_the_games_are_read():
    assert run_node(READING)["stops"] == ["hero", "tcg", "hero"]  # the games have no shape of their own


def test_the_side_list_names_the_games_then_the_tools():
    links = re.findall(r'<a href="#(\w+)" data-for="(\w+)"[^>]*>([^<]+)<', render.section_nav(PROJECTS, COPY))
    assert links == [("games", "games", COPY["games"]["label"])] + [(p["id"], p["id"], p["name"]) for p in PROJECTS]


def test_the_built_page_lists_the_games_in_its_side_list():
    page, _ = build.build()
    assert 'data-for="games"' in page

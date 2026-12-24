"""The field with reduced motion: it draws no frames of its own, but its shape stays on its place on the page."""
import pytest

from harness import run_node

HARNESS = r"""
let frames = 0; global.requestAnimationFrame = () => ++frames;
const L = (global.LAB = {}), cv = el("canvas"); page["#field"] = cv;
load("shapes", "helix", "field");
const box = { sx: 0, sy: 0, sw: 1000, sh: 700 };
// the mean height the strand's dots are drawn at, told from the dust by their x, which scrolling leaves alone
const height = () => {
  const shape = new Set(), d = L.field.dots(); d.amb.forEach((a, i) => { if (!a) shape.add(d.x[i]); });
  const ys = cv.getContext("2d").calls.filter((c) => c[0] === "arc" && shape.has(c[1])).map((c) => c[2]);
  return ys.reduce((s, y) => s + y, 0) / ys.length;
};
L.field.setStop("hero", box, 0); const top = height();
L.field.setOffset(-600);
say({ moved: height() - top, frames });
"""


@pytest.fixture(scope="module")
def still():
    return run_node(HARNESS, "reduce")


def test_a_still_helix_scrolls_away_with_its_stage(still):
    # it used to stay on the screen, over the games
    assert still["moved"] == pytest.approx(-600, abs=1)


def test_a_still_field_runs_no_frames(still):
    assert still["frames"] == 0

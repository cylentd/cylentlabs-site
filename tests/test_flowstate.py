"""Flowstate's motif: one line of dots is your ask, it splits into a lane for each agent, and the lanes join again when
the work lands. Light runs along it from your end to the finished one (David, 2026-12-24: "let's add Flowstate")."""
import pytest

from harness import run_node

FLOW = r"""
global.innerWidth = 390;
load("shapes");
const L = LAB, H = L.hue("flowstate"), out = {};
const boxes = {
  phone: { n: 1500, small: true, sx: 16, sy: 900, sw: 358, sh: 150 },
  wide: { n: 5200, small: false, sx: 120, sy: 900, sw: 560, sh: 420 },
};
for (const [name, c] of Object.entries(boxes)) {
  const n = c.n, f = () => new Float32Array(n), b = () => new Uint8Array(n);
  const P = { n, w: 1440, h: 844, tx: f(), ty: f(), cls: b(), lit: b(), amb: b(), fast: b(), lvl: b(), ord: f(), sz: f().fill(1), enter: f() };
  L.shapes.flowstate.init(P, c);
  const dots = [...P.tx.keys()].filter((i) => !P.amb[i]);
  const x = (i) => (P.tx[i] - c.sx) / c.sw, y = (i) => (P.ty[i] - c.sy) / c.sh;
  const tall = (from, to) => { const ys = dots.filter((i) => x(i) >= from && x(i) <= to).map(y); return Math.max(...ys) - Math.min(...ys); };
  const o = { start: tall(0.14, 0.2), middle: tall(0.4, 0.6), end: tall(0.8, 0.86), lit: [], reach: [] };
  for (let t = 0; t < 8; t += 0.25) {
    L.shapes.flowstate.step(P, c, t);
    const lit = dots.filter((i) => P.lit[i]);
    o.lit.push(lit.length); o.reach.push(Math.max(...lit.map(x)));
    o.plain = (o.plain || 0) + lit.filter((i) => P.cls[i] !== H).length;
  }
  out[name] = o;
}
say(out);
"""


@pytest.fixture(scope="module", params=["phone", "wide"])
def flow(request):
    return run_node(FLOW)[request.param]


def test_one_line_splits_into_lanes_and_joins_again(flow):
    assert flow["start"] < 0.05  # of the box: one line, no thicker than its dots' spread
    assert flow["middle"] > 0.6
    assert flow["end"] < 0.05


def test_the_work_is_lit_in_its_own_colour_at_every_moment(flow):
    assert min(flow["lit"]) >= 5  # reduced motion shows one still moment, whichever it is
    assert flow["plain"] == 0


def test_the_light_runs_from_the_ask_to_the_finished_work(flow):
    first_lap = flow["reach"][: flow["reach"].index(max(flow["reach"])) + 1]
    assert first_lap == sorted(first_lap)
    assert first_lap[0] < 0.2
    assert first_lap[-1] > 0.85

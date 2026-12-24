"""The helix is stardust: fine grains in its projects' colours, gathered along two strands (David's pick, 2026-12-24).
It needs far more dots than the rest of the page, so the extra grains exist only while the helix is the shape on show."""
import pytest

from harness import run_node

STRAND = r"""
load("shapes", "helix");
const L = LAB, n = 4000, f = () => new Float32Array(n), b = () => new Uint8Array(n), out = {};
const P = { n, w: 390, h: 844, tx: f(), ty: f(), cls: b().fill(1), lit: b(), amb: b(), fast: b(), lvl: b(), ord: f(), sz: f().fill(1), enter: f() };
const c = { small: true, sx: 0, sy: 0, sw: 390, sh: 600 };
L.shapes.hero.init(P, c); L.shapes.hero.step(P, c, 0);
const dots = [...P.tx.keys()].filter((i) => !P.amb[i]), mean = (list, a) => list.reduce((s, i) => s + a[i], 0) / list.length;
out.plain = dots.filter((i) => P.cls[i] < 2).length;
// how far each project's dust sits from its own bead, down the page, as a share of the stage
out.off = L.helix.places.map((p, k) => Math.abs(mean(dots.filter((i) => P.cls[i] === L.hue(p.id)), P.ty) - L.helix.spot(k).y) / c.sh);
const near = L.helix.places.map((_, k) => L.helix.spot(k)).sort((p, q) => q.near - p.near);
const beside = (s) => dots.filter((i) => Math.hypot(P.tx[i] - s.x, P.ty[i] - s.y) < 20); // px: the grains round a bead
out.front = mean(beside(near[0]), P.sz); out.back = mean(beside(near[near.length - 1]), P.sz);
say(out);
"""


@pytest.fixture(scope="module")
def strand():
    return run_node(STRAND)


def test_every_grain_wears_a_projects_colour(strand):
    assert strand["plain"] == 0


def test_each_colour_gathers_round_its_own_bead(strand):
    assert max(strand["off"]) < 0.08  # the nine beads are 0.11 of the stage apart


def test_the_front_of_the_helix_is_larger_than_the_back(strand):
    assert strand["front"] > 1.5 * strand["back"]


FIELD = r"""
Object.assign(TOK, { "--field-count": "1500", "--field-base": "600" });
let raf = []; global.requestAnimationFrame = (g) => raf.push(g); global.cancelAnimationFrame = () => { raf = []; };
global.LAB = {}; const cv = el("canvas"); page["#field"] = cv;
load("shapes", "helix", "field");
const L = LAB, box = { sx: 0, sy: 0, sw: 1000, sh: 700 };
const frames = (k) => { for (let i = 0; i < k; i++) { clock.now += 1000 / 60; const q = raf; raf = []; q.forEach((g) => g(clock.now)); } };
const drawn = () => cv.getContext("2d").calls.filter((k) => k[0] === "arc" && k[3] > 0), size = () => drawn().reduce((s, k) => s + k[3], 0);
const dust = () => L.field.dots().amb.reduce((s, a) => s + a, 0);
const out = {};
L.field.setStop("hero", box, 0); frames(300);
out.hero = drawn().length; out.heroDust = dust();
L.field.setStop("tcg", box, 0); frames(1); out.leaving = drawn().length; frames(120); out.tool = drawn().length;
L.field.setStop("hero", box, 0); frames(1); const small = size(); frames(120); out.back = drawn().length; out.grows = size() / small;
say(out);
"""


@pytest.fixture(scope="module")
def field():
    return run_node(FIELD)


def test_only_the_helix_draws_the_extra_grains(field):
    assert field["hero"] == 1500
    assert field["tool"] == 600
    assert field["back"] == 1500


def test_the_extra_grains_fade_out_and_in(field):
    assert field["leaving"] == 1500  # still there a frame after the page moves on, shrinking
    assert field["grows"] > 1.3


def test_the_grains_are_never_background_dust(field):
    assert field["heroDust"] < 0.2 * 600  # a sixth of the page's own dots, as before


CHIP = r"""
let raf = []; global.requestAnimationFrame = (g) => raf.push(g); global.cancelAnimationFrame = () => { raf = []; };
global.LAB = {}; global.WebGL2RenderingContext = 1;
const cv = el("canvas"), asked = [], drawn = [], sent = [];
const name = process.argv[4], gl = new Proxy({}, { get: (_, k) => (k === "getExtension" ? () => null : k === "getParameter" ? () => name :k === "drawArrays" ? (mode, from, n) => drawn.push(n) : k === "bufferData" ? (at, b) => sent.push(b.length) : () => ({})) });
const pen2d = cv.getContext(); cv.getContext = (kind) => { asked.push(kind); return kind === "2d" ? pen2d : gl; };
const make = document.createElement; document.createElement = (t) => Object.assign(make(t), { getContext: () => gl }); page["#field"] = cv;
load("shapes", "helix", "points", "field");
const L = LAB, box = { sx: 0, sy: 0, sw: 1000, sh: 700 }, count = (n) => parseFloat(TOK[n]);
const frames = (k) => { for (let i = 0; i < k; i++) { clock.now += 1000 / 60; const q = raf; raf = []; drawn.length = sent.length = 0; q.forEach((g) => g(clock.now)); } };
const out = { all: count("--field-count"), base: count("--field-base") };
L.field.setStop("hero", box, 0); frames(200); out.hero = [...drawn]; out.bytes = sent[0] / drawn[0];
L.field.setStop("tcg", box, 0); frames(120); out.tool = [...drawn];
cv.fire("webglcontextlost"); frames(1); out.lost = drawn.length;
cv.fire("webglcontextrestored"); out.restored = drawn.length;
out.asked = asked; say(out);
"""


@pytest.fixture(scope="module")
def chip():
    return run_node(CHIP, "motion", "NVIDIA GeForce RTX 3060 Ti")


def test_the_graphics_chip_draws_every_dot_in_one_call(chip):
    assert chip["asked"] == ["webgl2"]  # one canvas, one context: never the circles as well
    assert chip["hero"] == [chip["all"]]
    assert chip["tool"] == [chip["base"]]
    assert chip["bytes"] == 16  # x, y and radius at 4 bytes each, and a colour of 4


def test_a_lost_graphics_context_comes_back(chip):
    assert chip["lost"] == 0
    assert chip["restored"] == 1


@pytest.mark.parametrize("name", ["ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device), SwiftShader driver)", "llvmpipe (LLVM 15.0.7, 256 bits)"])
def test_without_a_real_chip_the_dots_are_circles(name):
    soft = run_node(CHIP, "motion", name)
    assert set(soft["asked"]) == {"2d"}
    assert soft["hero"] == []

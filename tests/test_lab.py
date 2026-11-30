import json
import pathlib
import re
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "app"))

from contracts import checks  # noqa: E402
from core import lab  # noqa: E402
import build  # noqa: E402

COPY = json.loads((REPO / "design" / "src" / "content.json").read_text(encoding="utf-8"))
DATA = json.loads((REPO / "data" / "projects.json").read_text(encoding="utf-8"))
POST = "---\ntitle: A note\ndate: 2026-10-03\nsummary: What broke.\ndraft: false\n---\n## What broke\n\nOne <b>line</b>.\n"


# unit: core/lab is pure
def test_parse_reads_front_matter_and_body():
    p = lab.parse(POST.replace("\n", "\r\n"), "a-note")
    assert p["title"] == "A note" and p["draft"] is False and p["slug"] == "a-note"
    assert p["body"].startswith("## What broke")


def test_parse_needs_front_matter():
    with pytest.raises(ValueError):
        lab.parse("no front matter", "x")


def test_markdown_subset_escapes_html():
    out = lab.markdown("## Head\n\nSay **this** with `code` and [a link](https://x.dev).\n\n- one\n- two\n\n```\n<raw>\n```")
    assert "<h2>Head</h2>" in out
    assert "<strong>this</strong>" in out and "<code>code</code>" in out and '<a href="https://x.dev">a link</a>' in out
    assert "<ul><li>one</li><li>two</li></ul>" in out
    assert "&lt;raw&gt;" in out and "<raw>" not in out


def test_markdown_drops_unsafe_link_schemes():
    assert "<a " not in lab.markdown("[x](javascript:alert(1))")


# images: a line holding only ![alt](src "caption") becomes a figure; relative src so a preview under a mount still loads
def test_markdown_image_line_becomes_figure():
    out = lab.markdown('Before.\n![A tree in <three> steps](../../assets/lab/tree.svg "Build, shade, sway")\nAfter.')
    assert '<figure class="note__fig"><img src="../../assets/lab/tree.svg" alt="A tree in &lt;three&gt; steps" loading="lazy">' in out
    assert "<figcaption>Build, shade, sway</figcaption></figure>" in out
    assert out.index("<p>Before.</p>") < out.index("<figure") < out.index("<p>After.</p>")


def test_markdown_image_caption_is_optional():
    out = lab.markdown("![Layers](../../assets/lab/layers.svg)")
    assert '<img src="../../assets/lab/layers.svg" alt="Layers" loading="lazy"></figure>' in out
    assert "<figcaption>" not in out


@pytest.mark.parametrize("src", ["https://x.dev/a.svg", "javascript:alert(1)", "../../assets/fonts/a.svg", "../../assets/lab/a.svg.exe"])
def test_markdown_drops_images_outside_the_lab_assets(src):
    assert "<img" not in lab.markdown(f"![x]({src})")


NOTE_IMAGES = [(p["slug"], src) for p in build.load_posts() for src in re.findall(r'<img src="([^"]+)"', lab.markdown(p["body"]))]


# every image a real note names ships: src is relative to dist/lab/<slug>/, which maps onto design/src/
@pytest.mark.parametrize("slug,src", NOTE_IMAGES)
def test_note_images_exist(slug, src):
    assert (REPO / "design" / "src" / src.replace("../../", "", 1)).is_file()


# contract
def test_contract_rejects_bad_posts():
    good = lab.parse(POST, "a-note")
    checks.check_posts([good])
    for bad in (dict(good, slug="Bad Name"), dict(good, date="Oct 3"), dict(good, draft="yes"), dict(good, title="")):
        with pytest.raises(ValueError):
            checks.check_posts([bad])
    checks.check_posts([])  # no notes yet is fine: the index says one is coming


# golden: notes build into an index and one page each; the home page links the lab from its header and footer
def test_lab_pages_build():
    older = dict(lab.parse(POST, "older"), date="2026-09-01", title="Older")
    posts = [older, lab.parse(POST, "a-note")]
    pages = build.build_lab(COPY, DATA, posts)
    assert set(pages) == {"lab/index.html", "lab/older/index.html", "lab/a-note/index.html"}
    for html in pages.values():
        assert "{{" not in html and 'href="/"' in html
    idx = pages["lab/index.html"]
    assert idx.index("/lab/a-note/") < idx.index("/lab/older/")  # newest first
    assert "<h2>What broke</h2>" in pages["lab/a-note/index.html"]


def test_not_found_page_builds():
    html = build.build_missing(COPY, DATA)
    assert "{{" not in html
    assert '<meta name="robots" content="noindex">' in html
    assert 'rel="canonical"' not in html and "og:url" not in html  # it answers at any path, so it claims none
    assert html.count('href="/"') >= 2  # the wordmark and the way back home
    assert 'href="/lab/"' in html
    assert COPY["missing"]["line"] in html and html.count("<h1") == 1


def test_empty_lab_says_so():
    assert COPY["lab"]["empty"] in build.build_lab(COPY, DATA, [])["lab/index.html"]


def test_home_links_the_lab_twice():
    page, _ = build.build()
    assert page.count('class="lablink" href="/lab/"') == 2


# fonts come from this site: no third-party font host, and every font file a page names exists
def test_fonts_are_self_hosted():
    page, _ = build.build()
    pages = [page] + list(build.build_lab(COPY, DATA, [lab.parse(POST, "a-note")]).values())
    for html in pages:
        assert "fonts.googleapis.com" not in html and "fonts.gstatic.com" not in html
        for f in re.findall(r"/assets/fonts/([\w-]+\.woff2)", html):
            assert (REPO / "design" / "src" / "assets" / "fonts" / f).is_file(), f


# every page carries its own canonical URL and a preview card with an absolute image URL
def test_preview_cards():
    page, _ = build.build()
    site = DATA["siteUrl"]
    assert f'<link rel="canonical" href="{site}/">' in page
    assert f'<meta property="og:image" content="{site}/{DATA["previewImage"]}">' in page
    assert '<meta name="twitter:card" content="summary_large_image">' in page
    assert page.count("<title>") == 1
    pages = build.build_lab(COPY, DATA, [lab.parse(POST, "a-note")])
    assert f'<link rel="canonical" href="{site}/lab/">' in pages["lab/index.html"]
    note = pages["lab/a-note/index.html"]
    assert f'<meta property="og:url" content="{site}/lab/a-note/">' in note
    assert '<meta property="og:type" content="article">' in note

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
    assert '<h2 id="head"><a class="note__anchor" href="#head">Head</a></h2>' in out
    assert "<strong>this</strong>" in out and "<code>code</code>" in out
    assert '<a href="https://x.dev" target="_blank" rel="noopener">a link</a>' in out
    assert "<ul><li>one</li><li>two</li></ul>" in out
    assert "&lt;raw&gt;" in out and "<raw>" not in out


# tags: a comma list in the front matter; none is fine
def test_parse_splits_tags():
    p = lab.parse(POST.replace("draft:", "tags: game-dev, 3d-art\ndraft:"), "a-note")
    assert p["tags"] == ["game-dev", "3d-art"]


def test_parse_without_tags_gives_none():
    assert lab.parse(POST, "a-note")["tags"] == []


def test_contract_rejects_a_tag_that_is_not_a_slug():
    with pytest.raises(ValueError):
        checks.check_posts([dict(lab.parse(POST, "a-note"), tags=["Game Dev"])])


def test_post_and_index_show_tags():
    p = lab.parse(POST.replace("draft:", "tags: game-dev, 3d-art\ndraft:"), "a-note")
    want = '<ul class="lab__tags"><li>game-dev</li><li>3d-art</li></ul>'
    assert want in lab.post(p, COPY["lab"]) and want in lab.index([p], COPY["lab"])


def test_no_tags_no_list():
    assert "lab__tags" not in lab.post(lab.parse(POST, "a-note"), COPY["lab"])


# reading time: words over a reading speed, rounded up; code and image lines are not prose
@pytest.mark.parametrize("words,minutes", [(1, 1), (lab.WORDS_PER_MINUTE, 1), (lab.WORDS_PER_MINUTE + 1, 2)])
def test_read_minutes_rounds_up(words, minutes):
    assert lab.read_minutes("word " * words) == minutes


def test_read_minutes_skips_code_and_images():
    body = "word " * lab.WORDS_PER_MINUTE + "\n```\n" + "code " * 500 + "\n```\n" + '![alt ' + "x " * 500 + '](../../assets/lab/a.svg)\n'
    assert lab.read_minutes(body) == 1


def test_post_and_index_show_reading_time():
    p = lab.parse(POST, "a-note")
    want = f'1 {COPY["lab"]["read"]}'
    assert want in lab.post(p, COPY["lab"]) and want in lab.index([p], COPY["lab"])


# heading anchors: each heading links to itself, ids are unique on the page
def test_heading_ids_strip_markup_and_punctuation():
    assert '<h2 id="what-code-cant-draw">' in lab.markdown("## What code can't draw")
    assert '<h3 id="the-code-step">' in lab.markdown("### The `code` step")


def test_repeated_headings_get_unique_ids():
    out = lab.markdown("## Sources\n\n## Sources")
    assert 'id="sources"' in out and 'id="sources-2"' in out


# feed: RSS 2.0 of published notes, newest first, absolute links
FEED_SITE = "https://example.dev"


def test_feed_lists_published_notes_newest_first():
    older = dict(lab.parse(POST, "older"), date="2026-09-01", title="Older")
    newer = dict(lab.parse(POST, "newer"), tags=["game-dev"])
    xml = lab.feed([older, newer], FEED_SITE, COPY["lab"])
    assert xml.startswith('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"')
    assert xml.index("https://example.dev/lab/newer/") < xml.index("https://example.dev/lab/older/")
    assert "<pubDate>Sat, 03 Oct 2026 00:00:00 +0000</pubDate>" in xml
    assert "<category>game-dev</category>" in xml


def test_feed_leaves_out_drafts():
    draft = dict(lab.parse(POST, "draft-note"), draft=True)
    assert "draft-note" not in lab.feed([draft], FEED_SITE, COPY["lab"])


def test_feed_escapes_text():
    p = dict(lab.parse(POST, "a-note"), title="A & B <c>")
    assert "<title>A &amp; B &lt;c&gt;</title>" in lab.feed([p], FEED_SITE, COPY["lab"])


def test_build_writes_the_feed_and_pages_point_to_it():
    posts = [lab.parse(POST, "a-note")]
    assert f'{DATA["siteUrl"]}/lab/a-note/' in build.build_feed(COPY, DATA, posts)
    pages = build.build_lab(COPY, DATA, posts)
    assert 'type="application/rss+xml"' in pages["lab/a-note/index.html"]
    assert 'href="/lab/feed.xml"' in pages["lab/index.html"]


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


# a drag compare: `::compare <caption>` then two image lines, before and after, each image's title its corner tag
COMPARE_NOTE = ('::compare Same spot, two times of day.\n'
                '![The cafe by day](../../assets/lab/cafe-day.webp "Day")\n'
                '![The cafe by night](../../assets/lab/cafe-night.webp "Night")\n')


def test_compare_line_stacks_the_two_pictures_in_one_figure():
    out = lab.markdown(COMPARE_NOTE, copy=COPY["lab"])
    assert out.count("<figure") == 1 and 'data-compare' in out
    assert out.index('src="../../assets/lab/cafe-day.webp"') < out.index('src="../../assets/lab/cafe-night.webp"')
    assert 'alt="The cafe by day"' in out and 'alt="The cafe by night"' in out
    assert ">Day</span>" in out and ">Night</span>" in out
    assert "<figcaption>Same spot, two times of day.</figcaption>" in out
    assert "::compare" not in out


def test_compare_carries_a_keyboard_range_hidden_until_scripts_run():
    out = lab.markdown(COMPARE_NOTE, copy=COPY["lab"])
    assert f'aria-label="{COPY["lab"]["compare_label"]}"' in out
    assert re.search(r'<input class="compare__range" type="range" min="0" max="100" value="50"[^>]* hidden>', out)


def test_compare_needs_two_pictures_after_it():
    with pytest.raises(ValueError):
        lab.markdown('::compare Caption.\n![One](../../assets/lab/cafe-day.webp "Day")\nJust prose.', copy=COPY["lab"])
    with pytest.raises(ValueError):
        lab.markdown('::compare Caption.\n![One](../../assets/lab/cafe-day.webp "Day")\n', copy=COPY["lab"])


# a call to action: a `::cta [text](url)` line becomes one pill link in its own paragraph
def test_cta_line_becomes_a_pill_link():
    out = lab.markdown("Before.\n::cta [Come <see>](https://x.dev/play/)\nAfter.")
    assert ('<p class="note__cta"><a class="cta" href="https://x.dev/play/" target="_blank" rel="noopener">'
            'Come &lt;see&gt;</a></p>') in out
    assert out.index("<p>Before.</p>") < out.index("note__cta") < out.index("<p>After.</p>")


# a portal: a ::cta line with a picture on the very next line becomes one link, the picture with the words on it
PORTAL_NOTE = '::cta [Play <now>](https://x.dev/play/) @ 44% 50%\n![Lanterns](../../assets/lab/lantern-grove.webp)\n'


def test_cta_with_a_picture_under_it_becomes_one_portal_link():
    out = lab.markdown(PORTAL_NOTE)
    assert out.count("<a ") == 1 and 'class="cta"' not in out
    assert ('<a class="portal" href="https://x.dev/play/" data-portal style="--focus: 44% 50%">'
            '<img src="../../assets/lab/lantern-grove.webp" alt="Lanterns" loading="lazy">'
            '<span class="portal__label">Play &lt;now&gt;</span></a>') in out


def test_portal_without_a_focus_zooms_to_the_middle():
    out = lab.markdown(PORTAL_NOTE.replace(" @ 44% 50%", ""))
    assert 'data-portal style="--focus: 50% 50%"' in out


def test_cta_without_a_picture_right_under_it_stays_a_pill():
    out = lab.markdown('::cta [Play](https://x.dev/play/)\n\n![Lanterns](../../assets/lab/lantern-grove.webp)\n')
    assert '<a class="cta" href="https://x.dev/play/" target="_blank" rel="noopener">Play</a>' in out and "portal" not in out
    assert '<a class="cta"' in lab.markdown("::cta [Play](https://x.dev/play/)")


def test_cta_drops_unsafe_link_schemes():
    assert "<a " not in lab.markdown("::cta [x](javascript:alert(1))")


# links: another site opens in a new tab so the note stays open; the site's own pages and the portal stay in this tab
def test_links_to_other_sites_open_a_new_tab_and_own_pages_do_not():
    out = lab.markdown("[away](https://x.dev/a) and [home](/lab/)")
    assert '<a href="https://x.dev/a" target="_blank" rel="noopener">away</a>' in out
    assert '<a href="/lab/">home</a>' in out


def test_a_pill_to_another_site_opens_a_new_tab():
    out = lab.markdown("::cta [Play](https://x.dev/play/)")
    assert '<a class="cta" href="https://x.dev/play/" target="_blank" rel="noopener">Play</a>' in out


def test_the_portal_stays_in_this_tab_so_its_zoom_leads_into_the_page():
    assert "_blank" not in lab.markdown(PORTAL_NOTE)


# an embed: `::embed [label](url)` with a picture under it. The picture is a link to the url (a new tab without
# scripts); embed.js swaps it for the live page in a frame on the first tap, so nothing heavy loads until asked.
EMBED_URL = "https://wlt-ai-cdn.art/spark/explore.html?url=a.rad&x=1"
EMBED_NOTE = f'::embed [Walk <in>]({EMBED_URL})\n![Hobbit holes](../../assets/lab/hobbiton.webp "A splat.")\n'


def test_embed_is_a_poster_link_until_tapped():
    out = lab.markdown(EMBED_NOTE, copy=COPY["lab"])
    url = EMBED_URL.replace("&", "&amp;")
    assert '<figure class="note__fig embed" data-embed>' in out
    assert f'<a class="embed__start" href="{url}" target="_blank" rel="noopener">' in out
    assert '<img src="../../assets/lab/hobbiton.webp" alt="Hobbit holes" loading="lazy">' in out
    assert '<span class="embed__label">Walk &lt;in&gt;</span>' in out
    assert "<iframe" not in out
    assert "<figcaption>A splat.</figcaption>" in out


def test_embed_only_frames_hosts_on_the_list():
    with pytest.raises(ValueError):
        lab.markdown(EMBED_NOTE.replace("wlt-ai-cdn.art", "evil.example"), copy=COPY["lab"])


def test_embed_frames_a_supersplat_viewer():
    viewer = "https://superspl.at/s?id=eff9c25d"  # SuperSplat's bare viewer, the page its own scene pages frame
    out = lab.markdown(EMBED_NOTE.replace(EMBED_URL, viewer), copy=COPY["lab"])
    assert f'<a class="embed__start" href="{viewer}" target="_blank" rel="noopener">' in out


def test_embed_needs_a_picture_right_under_it():
    with pytest.raises(ValueError):
        lab.markdown(f"::embed [Walk]({EMBED_URL})\n\nText.", copy=COPY["lab"])


# widgets: a `::widget <name>` line marks the next image's figure; the image stays as the no-script fallback
TREE_NOTE = '::widget tree\n![Trees](../../assets/lab/seeds.svg "Grow trees")\n'


def test_widget_line_marks_the_next_figure():
    out = lab.markdown(TREE_NOTE, {"tree": "<div class=\"widget\" hidden></div>"})
    assert '<figure class="note__fig" data-widget="tree"><img src="../../assets/lab/seeds.svg"' in out
    assert '<div class="widget" hidden></div><figcaption>Grow trees</figcaption></figure>' in out
    assert "::widget" not in out


def test_widget_line_without_an_image_after_it_is_an_error():
    with pytest.raises(ValueError):
        lab.markdown("::widget tree\nJust prose.", {"tree": ""})


def test_unknown_widget_is_an_error():
    with pytest.raises(ValueError):
        lab.markdown(TREE_NOTE, {})


def tree_post():
    return lab.post(lab.parse(POST.replace("One <b>line</b>.\n", TREE_NOTE), "a-note"), COPY["lab"])


def test_post_renders_the_tree_controls():
    html = tree_post()
    assert 'data-in="branches"' in html and 'data-in="puffs"' in html and "data-seed=" in html
    assert '<div class="widget" hidden>' in html


@pytest.mark.parametrize("key", ["tree_branches", "tree_puffs", "tree_seed", "tree_new", "tree_hint"])
def test_tree_controls_take_their_words_from_copy(key):
    assert COPY["lab"][key] in tree_post()


@pytest.mark.parametrize("name,keys", [("puffs", ("count", "pull")), ("bow", ("lift", "segments"))])
def test_math_widgets_light_their_numbers_in_the_formula(name, keys):
    html = lab.widgets(COPY["lab"])[name]
    assert html.count('class="widget__formula"') >= 1
    assert all(f'data-in="{k}"' in html for k in keys)
    assert all(f'<b data-out="{k}">' in html for k in keys if k != "segments")


@pytest.mark.parametrize("key", ["puffs_count", "puffs_pull", "puffs_hint", "bow_lift", "bow_segments", "bow_hint"])
def test_math_widgets_take_their_words_from_copy(key):
    assert COPY["lab"][key] in "".join(lab.widgets(COPY["lab"]).values())


@pytest.mark.parametrize("name", ["LAB_OAK", "LAB_TREE", "LAB_PUFFS", "LAB_BOW", "LAB_COMPARE", "LAB_PORTAL", "LAB_EMBED"])
def test_lab_pages_carry_the_widget_scripts(name):
    pages = build.build_lab(COPY, DATA, [lab.parse(POST.replace("One <b>line</b>.\n", TREE_NOTE), "a-note")])
    assert name in pages["lab/a-note/index.html"]


NOTE_IMAGES = [(p["slug"], src) for p in build.load_posts() for src in re.findall(r'<img [^>]*?src="([^"]+)"', lab.markdown(p["body"], lab.widgets(COPY["lab"]), COPY["lab"]))]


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
    assert all("{{" not in html and 'href="/"' in html for html in pages.values())
    idx = pages["lab/index.html"]
    assert idx.index("/lab/a-note/") < idx.index("/lab/older/")  # newest first
    assert '<h2 id="what-broke">' in pages["lab/a-note/index.html"]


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
    assert not any("fonts.googleapis.com" in html or "fonts.gstatic.com" in html for html in pages)
    fonts = [f for html in pages for f in re.findall(r"/assets/fonts/([\w-]+\.woff2)", html)]
    assert [f for f in fonts if not (REPO / "design" / "src" / "assets" / "fonts" / f).is_file()] == []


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

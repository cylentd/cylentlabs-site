"""Lab notes: one markdown file per post in data/lab/, front matter on top. Pure: text in, data or HTML out."""
import math
import re
from datetime import date

from core.render import MONTHS, date_label, esc

FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
# silent reading speed of adult English non-fiction: Brysbaert 2019, "How many words do we read per minute?", J. Memory and Language
WORDS_PER_MINUTE = 238


def parse(text, slug):
    """Front matter (key: value lines) plus the markdown body. Booleans read as true/false."""
    text = text.replace("\r\n", "\n")
    m = FRONT.match(text)
    if not m:
        raise ValueError(f"data/lab/{slug}.md: needs front matter between --- lines")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        v = v.strip()
        meta[k.strip()] = {"true": True, "false": False}.get(v, v)
    meta["tags"] = [t.strip() for t in str(meta.get("tags", "")).split(",") if t.strip()]
    return dict(meta, slug=slug, body=text[m.end():])


def read_minutes(body):
    """Minutes to read the prose, rounded up, at least 1. Code blocks and image lines are skipped."""
    prose, in_code = [], False
    for line in body.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        elif not in_code and not IMAGE.fullmatch(line) and not WIDGET.fullmatch(line):
            prose.append(line)
    return max(1, math.ceil(len(" ".join(prose).split()) / WORDS_PER_MINUTE))


def tags_list(tags):
    return '<ul class="lab__tags">' + "".join(f"<li>{esc(t)}</li>" for t in tags) + "</ul>" if tags else ""


def heading_id(text, seen):
    """A URL fragment from a heading's text: lowercase words joined by hyphens, -2, -3 on repeats."""
    base = re.sub(r"[^a-z0-9]+", "-", re.sub(r"['’`*]", "", text.lower())).strip("-") or "section"
    seen[base] = seen.get(base, 0) + 1
    return base if seen[base] == 1 else f"{base}-{seen[base]}"


# a small markdown subset: ## and ### headings, paragraphs, - lists, ``` code blocks, image lines; inline `code`, **bold**, [text](url)
INLINE = [
    (re.compile(r"`([^`]+)`"), r"<code>\1</code>"),
    (re.compile(r"\*\*([^*]+)\*\*"), r"<strong>\1</strong>"),
    (re.compile(r"\[([^\]]+)\]\(((?:https://|/)[^)\s]*)\)"), r'<a href="\2">\1</a>'),
]


# a line holding only ![alt](src "caption"): src must be a file under assets/lab/, reached by ../ from the note's page
IMAGE = re.compile(r'!\[([^\]]*)\]\(((?:\.\./)*assets/lab/[\w-]+\.(?:svg|webp|png))(?: "([^"]*)")?\)\s*')


# a line holding only `::widget <name>`: the next line must be an image, whose figure the widget's script takes over
WIDGET = re.compile(r"::widget ([\w-]+)\s*")


# a line holding only `::cta [text](url)`: one pill link in its own paragraph, the note's call to action
CTA = re.compile(r"::cta \[([^\]]+)\]\(((?:https://|/)[^)\s]*)\)\s*")


def figure(m, widget=None, extra=""):
    alt, src, caption = m.groups()
    cap = f"<figcaption>{inline(caption)}</figcaption>" if caption else ""
    mark = f' data-widget="{esc(widget)}"' if widget else ""
    return f'<figure class="note__fig"{mark}><img src="{esc(src)}" alt="{esc(alt)}" loading="lazy">{extra}{cap}</figure>'


# widgets: each one's script (design/src/js/<name>.js) draws into the box, in the same frame as its fallback picture.
WIDGET_VIEW = "0 0 600 400"
# sliders as (min, max, step, start). Start values are Plush Valley's oak (loftio world.js, tree-clay-data.mjs);
# the ranges go past the game's so the reader can see the rule bend.
# tree: the game rolls 3-4 branches and 9-11 puffs; seed 19 is the oak's
TREE_SLIDERS = {"branches": (1, 8, 1, "4"), "puffs": (3, 16, 1, "10")}
TREE_SEED = 19
# puffs: the ring holds 8-10 puffs (the 9-11 less the one on top); every other one comes 30% closer in
PUFFS_SLIDERS = {"count": (3, 16, 1, "9"), "pull": (0, 0.6, 0.01, "0.30")}
# bow: a branch lifts by a tenth of its length at the middle, drawn in 3 segments
BOW_SLIDERS = {"lift": (0, 0.5, 0.01, "0.10"), "segments": (1, 12, 1, "3")}
# light: the hour, midnight to midnight in quarter hours; it opens at 18:00 because the valley opens at dusk (day-data.mjs startT .75)
LIGHT_SLIDERS = {"time": (0, 24, 0.25, "18:00")}


def slider(copy, widget, key, spec):
    """`start` is the text the output shows first; the slider's value is its leading number (18:00 starts at 18)."""
    lo, hi, step, start = spec
    value = re.match(r"[\d.]+", start).group()
    return (f'<label class="widget__ctl"><span>{esc(copy[widget + "_" + key])} <output data-out="{key}">{start}</output></span>'
            f'<input type="range" min="{lo}" max="{hi}" step="{step}" value="{value}" data-in="{key}"></label>')


def lit(key, spec):
    """A number in a formula that follows its slider."""
    return f'<b data-out="{key}">{spec[-1]}</b>'


def widget_box(copy, widget, sliders, top=""):
    """A widget's frame, hidden until its script draws: the drawing, `top`, the sliders, the hint."""
    return (
        f'<div class="widget" hidden><svg class="widget__svg" viewBox="{WIDGET_VIEW}" aria-hidden="true"><g class="widget__g"></g></svg>'
        + top + "".join(slider(copy, widget, k, s) for k, s in sliders.items())
        + f'<p class="widget__hint">{esc(copy[widget + "_hint"])}</p></div>'
    )


def formula(*lines):
    return "".join(f'<p class="widget__formula"><code>{line}</code></p>' for line in lines)


def tree_controls(copy):
    seed = (f'<p class="widget__seed">{esc(copy["tree_seed"])} <output data-out="seed">{TREE_SEED}</output>'
            f'<button type="button" class="widget__btn" data-seed="{TREE_SEED}">{esc(copy["tree_new"])}</button></p>')
    return widget_box(copy, "tree", TREE_SLIDERS, seed)


def puffs_controls(copy):
    s = PUFFS_SLIDERS
    return widget_box(copy, "puffs", s, formula(
        f'angle = i / {lit("count", s["count"])} × 2π',
        'distance = 1.2 × leaf',
        f'odd i: distance × (1 − {lit("pull", s["pull"])})'))


def bow_controls(copy):
    s = BOW_SLIDERS
    return widget_box(copy, "bow", s, formula(f'lift = sin(π × f) × length × {lit("lift", s["lift"])}'))


def light_controls(copy):
    return widget_box(copy, "light", LIGHT_SLIDERS, formula(
        'facing = n · sun',
        'sun = sun color × smoothstep(−0.1, 0.9, facing)',
        'light = sun + moon + sky'))


def inline(s):
    s = esc(s)
    for pat, rep in INLINE:
        s = pat.sub(rep, s)
    return s


def widgets(copy):
    """Every widget a note can name with `::widget <name>`, mapped to the HTML its figure carries."""
    return {"tree": tree_controls(copy), "puffs": puffs_controls(copy), "bow": bow_controls(copy), "light": light_controls(copy)}


def markdown(text, widget_html=None):
    """`widget_html` maps a widget name to the HTML its figure carries (see WIDGET and widgets())."""
    widget_html = widget_html or {}
    out, para, items, code, seen, widget = [], [], [], None, {}, None

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for line in text.splitlines():
        if widget and not IMAGE.fullmatch(line):
            raise ValueError(f"::widget {widget}: the next line must be an image")
        if code is not None:
            if line.startswith("```"):
                out.append(f"<pre><code>{esc(chr(10).join(code))}</code></pre>")
                code = None
            else:
                code.append(line)
        elif line.startswith("```"):
            flush()
            code = []
        elif m := WIDGET.fullmatch(line):
            flush()
            widget = m.group(1)
            if widget not in widget_html:
                raise ValueError(f"::widget {widget}: no such widget")
        elif m := CTA.fullmatch(line):
            flush()
            out.append(f'<p class="note__cta"><a class="cta" href="{esc(m.group(2))}">{inline(m.group(1))}</a></p>')
        elif m := IMAGE.fullmatch(line):
            flush()
            out.append(figure(m, widget, widget_html.get(widget, "")))
            widget = None
        elif m := re.match(r"(#{2,3}) (.+)", line):
            flush()
            n = len(m.group(1))
            hid = heading_id(m.group(2), seen)
            out.append(f'<h{n} id="{hid}"><a class="note__anchor" href="#{hid}">{inline(m.group(2))}</a></h{n}>')
        elif line.startswith("- "):
            if para:
                flush()
            items.append(line[2:])
        elif not line.strip():
            flush()
        else:
            if items:
                flush()
            para.append(line.strip())
    if widget:
        raise ValueError(f"::widget {widget}: the next line must be an image")
    flush()
    return "\n".join(out)


def newest_first(posts):
    return sorted(posts, key=lambda p: p["date"], reverse=True)


def item(p, copy):
    tag = f' <span class="lab__tag">{esc(copy["draft"])}</span>' if p["draft"] else ""
    return (
        f'<li><a href="/lab/{esc(p["slug"])}/"><span class="lab__title">{esc(p["title"])}</span>{tag}</a>'
        f'{when(p, copy)}'
        f'<p>{esc(p["summary"])}</p>{tags_list(p["tags"])}</li>'
    )


def when(p, copy):
    """The date and the reading time, one dim line."""
    return (f'<span class="lab__when"><time datetime="{esc(p["date"])}">{esc(date_label(p["date"]))}</time>'
            f' · {read_minutes(p["body"])} {esc(copy["read"])}</span>')


def index(posts, copy):
    items = "".join(item(p, copy) for p in newest_first(posts))
    listing = f'<ol class="lab__list">{items}</ol>' if items else f'<p class="lab__empty">{esc(copy["empty"])}</p>'
    return (
        f'<h1 class="lab__h1">{esc(copy["index_title"])}</h1>'
        f'<p class="lab__intro">{esc(copy["intro"])}</p>'
        f'{listing}'
        f'<p class="lab__feed"><a href="/lab/feed.xml">{esc(copy["feed"])}</a></p>'
    )


def missing(copy, lab_copy):
    """The not-found page's body: one line, then home and the notes. `copy` is content.json's missing group."""
    return (
        f'<h1 class="lab__h1">{esc(copy["line"])}</h1>'
        f'<p class="missing__links"><a class="lablink" href="/">{esc(copy["home"])}</a>'
        f'<a class="lablink" href="/lab/">{esc(lab_copy["nav"])}</a></p>'
    )


def post(p, copy):
    tag = f'<span class="lab__tag">{esc(copy["draft"])}</span>' if p["draft"] else ""
    return (
        f'<article class="note">'
        f'<a class="note__back" href="/lab/">{esc(copy["back"])}</a>'
        f'<h1 class="lab__h1">{esc(p["title"])}</h1>'
        f'<p class="note__meta">{when(p, copy)}{tag}</p>'
        f'{tags_list(p["tags"])}'
        f'{markdown(p["body"], widgets(copy))}'
        f'</article>'
    )


DAYS = "Mon Tue Wed Thu Fri Sat Sun".split()


def rfc822(iso):
    """2026-10-03 -> Sat, 03 Oct 2026 00:00:00 +0000, the date form RSS 2.0 asks for."""
    d = date.fromisoformat(iso)
    return f"{DAYS[d.weekday()]}, {d.day:02d} {MONTHS[d.month - 1]} {d.year} 00:00:00 +0000"


def feed(posts, site_url, copy):
    """RSS 2.0 of the published notes, newest first. Links are absolute, as feed readers need."""
    items = []
    for p in newest_first([p for p in posts if not p["draft"]]):
        url = f'{site_url}/lab/{p["slug"]}/'
        cats = "".join(f"<category>{esc(t)}</category>" for t in p["tags"])
        items.append(f'<item><title>{esc(p["title"])}</title><link>{esc(url)}</link><guid>{esc(url)}</guid>'
                     f'<pubDate>{rfc822(p["date"])}</pubDate><description>{esc(p["summary"])}</description>{cats}</item>')
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        f'<title>{esc(copy["feed_title"])}</title><link>{esc(site_url)}/lab/</link>'
        f'<description>{esc(copy["description"])}</description>'
        + "".join(items) + "</channel></rss>\n"
    )

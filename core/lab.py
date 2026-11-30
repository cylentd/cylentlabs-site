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
        elif not in_code and not IMAGE.fullmatch(line):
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


def figure(m):
    alt, src, caption = m.groups()
    cap = f"<figcaption>{inline(caption)}</figcaption>" if caption else ""
    return f'<figure class="note__fig"><img src="{esc(src)}" alt="{esc(alt)}" loading="lazy">{cap}</figure>'


def inline(s):
    s = esc(s)
    for pat, rep in INLINE:
        s = pat.sub(rep, s)
    return s


def markdown(text):
    out, para, items, code, seen = [], [], [], None, {}

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for line in text.splitlines():
        if code is not None:
            if line.startswith("```"):
                out.append(f"<pre><code>{esc(chr(10).join(code))}</code></pre>")
                code = None
            else:
                code.append(line)
        elif line.startswith("```"):
            flush()
            code = []
        elif m := IMAGE.fullmatch(line):
            flush()
            out.append(figure(m))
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
        f'{markdown(p["body"])}'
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

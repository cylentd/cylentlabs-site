"""Pure rendering: plain data in, HTML strings out. No I/O, no clock, no env."""
import html
import re

SLOT = re.compile(r"\{\{([\w.]+)\}\}")


def esc(s):
    return html.escape(str(s), quote=True)


def lookup(values, dotted):
    node = values
    for part in dotted.split("."):
        node = node[part]
    return node


def fill(template, values, raw=()):
    """Replace {{a.b}} slots. Keys listed in `raw` are inserted as-is (already-built HTML, css, js)."""
    def sub(m):
        key = m.group(1)
        val = lookup(values, key)
        return str(val) if key in raw else esc(val)
    return SLOT.sub(sub, template)


MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def date_label(iso):
    """2026-10-03 -> Oct 3, 2026."""
    y, mth, d = (int(x) for x in iso.split("-"))
    return f"{MONTHS[mth - 1]} {d}, {y}"


def meta(site, copy, path, title, description, kind="website"):
    """The head tags a search result and a link preview read: title, description, canonical URL, and an Open Graph and
    Twitter card. `site` holds siteUrl and previewImage from projects.json, `copy` is content.json's site group, and
    `path` is the page's own, like /lab/."""
    url = site["siteUrl"] + path
    image = f'{site["siteUrl"]}/{site["previewImage"]}'
    tags = [
        f"<title>{esc(title)}</title>",
        f'<meta name="description" content="{esc(description)}">',
        f'<link rel="canonical" href="{esc(url)}">',
    ]
    image_alt = copy["preview_alt"]
    og = {"type": kind, "site_name": copy["title"], "title": title, "description": description, "url": url,
          "image": image, "image:width": 1200, "image:height": 630, "image:alt": image_alt}
    tags += [f'<meta property="og:{k}" content="{esc(v)}">' for k, v in og.items()]
    tags.append('<meta name="twitter:card" content="summary_large_image">')
    return "\n".join(tags)


def meta_noindex(title):
    """The not-found page's head: a title, kept out of search, and no canonical (it answers at any missing path)."""
    return f'<title>{esc(title)}</title>\n<meta name="robots" content="noindex">'


def hue(pid):
    # ids are checked against a fixed set by the contract, so this only ever names a token
    return f'style="--hue: var(--hue-{esc(pid)})"'


def link(href, label):
    return f'<a class="btn" href="{esc(href)}">{esc(label)}</a>'


def main_door(p, copy):
    """The project's first link, right under its line, so nobody scrolls past the clips to find it. A label that only
    repeats the heading above it gives way to the verb; the name goes to screen readers, who may jump link to link."""
    if not p["use"]:
        return f'<span class="chapter__status">{esc(copy["in_design"])}</span>'
    first = p["use"][0]
    label = first.get("label")
    if not label or label == p["name"]:
        label = copy["use"]
    return f'<a class="btn btn--use" href="{esc(first["href"])}" aria-label="{esc(label)}: {esc(p["name"])}">{esc(label)}</a>'


def faces(bead):
    """The two pictures of a bead on the helix: its sign, a black disc with holes, and the picture it opens into."""
    return f"assets/beads/{bead}.svg", f"assets/beads/{bead}.webp"


def bead(item, href, mark=""):
    sign, pic = faces(esc(item["id"]))
    return f'<a href="{href}" data-bead="{esc(item["id"])}" data-sign="{sign}" data-pic="{pic}" {hue(item["id"])}>{esc(item["name"])}{mark}</a>'


def names(games, projects, copy):
    """The helix's links, one per game and project: wheel.js puts each on its bead. `copy` is all of content.json."""
    soon = f'<small>{esc(copy["games"]["soon_short"])}</small>'
    items = [bead(g, "#games", "" if g["href"] else soon) for g in games] + [bead(p, f'#{esc(p["id"])}') for p in projects]
    return f'<nav class="helix__names" aria-label="{esc(copy["hero"]["names_label"])}">{"".join(items)}</nav>'


def section_nav(projects, copy):
    """The rail, shown once the hero scrolls away: a list on the left of a wide screen, a pill that opens the same list on a
    phone. The games come first, as one entry, then each project. rail.js marks the one being read; the pill names it.
    `copy` is all of content.json."""
    entry = '<li><a href="#{0}" data-for="{0}" {1}>{2}</a></li>'.format
    items = entry("games", 'style="--hue: var(--ember)"', esc(copy["games"]["label"]))
    items += "".join(entry(esc(p["id"]), hue(p["id"]), esc(p["name"])) for p in projects)
    copy = copy["rail"]
    return (
        f'<nav class="rail" aria-label="{esc(copy["label"])}">'
        f'<button type="button" class="rail__pill" aria-expanded="false" aria-controls="rail-list">'
        f'<span class="rail__dot" aria-hidden="true"></span><span class="rail__now">{esc(copy["label"])}</span></button>'
        f'<ol class="rail__list" id="rail-list">{items}</ol></nav>'
    )


def headline(p):
    """One result number, or nothing: builder stats live under How it's built."""
    h = p.get("headline")
    if not h:
        return ""
    return f'<p class="chapter__num"><strong>{esc(h["value"])}</strong><span>{esc(h["label"])}</span></p>'


def motif_labels(p):
    return "".join(
        f'<span class="{"is-lit" if lb["lit"] else ""}" style="left: {float(lb["at"]):g}%">{esc(lb["text"])}</span>'
        for lb in p.get("motif_labels") or []
    )


def shows(p, copy):
    """One or two phones, side by side; on a narrow screen the second peeks in and swipes."""
    return f'<div class="chapter__shows" data-count="{len(p["clips"])}">{"".join(show(c, copy) for c in p["clips"])}</div>'


def show(c, copy):
    """The project's own screen at phone size. A clip plays muted on a loop, with a pause button that demos.js unhides
    (WCAG 2.2.2); its poster is the reduced-motion still, so there the button stays hidden."""
    alt = esc(c["alt"])
    if c.get("src"):
        media = (
            f'<video class="chapter__demo" src="{esc(c["src"])}" poster="{esc(c["poster"])}" width="390" height="844" '
            f'muted loop playsinline preload="none" aria-label="{alt}"></video>'
            f'<button type="button" class="chapter__pause" aria-pressed="false" aria-label="{esc(copy["pause"])}" hidden>'
            f'<span aria-hidden="true"></span></button>'
        )
    else:  # a landscape still in the portrait frame: `focus` says which part of it to keep
        focus = f' style="object-position: {esc(c["focus"])}"' if c.get("focus") else ""
        media = f'<img src="{esc(c["poster"])}" alt="{alt}" width="390" height="844" loading="lazy"{focus}>'
    return f'<figure class="chapter__show">{media}</figure>'


def built_toggle(p, copy):
    if not p.get("built"):
        return ""
    pid = esc(p["id"])
    return f'<button type="button" class="btn chapter__how" aria-expanded="false" aria-controls="built-{pid}">{esc(copy["how"])}</button>'


def built(p):
    """Opens in the page's flow under the buttons: it pushes the next chapter down instead of covering its motif."""
    b = p.get("built")
    if not b:
        return ""
    tags = "".join(f"<li>{esc(s)}</li>" for s in b["stack"])
    pts = "".join(f"<li>{esc(x)}</li>" for x in b["points"])
    return (
        f'<div class="chapter__built" id="built-{esc(p["id"])}" hidden>'
        f'<ul class="chapter__stack">{tags}</ul><ul class="chapter__points">{pts}</ul></div>'
    )


def chapter(p, copy):
    links = [link(u["href"], u["label"]) for u in p["use"][1:]]  # the contract gives each of several links a label
    if p.get("how"):
        links.append(link(p["how"], copy["how"]))
    links.append(built_toggle(p, copy))
    pid = esc(p["id"])
    # name first: the motif, the name and the way in read in one glance, then the clips prove the hook
    motif = f'    <div class="chapter__motif" aria-hidden="true">{motif_labels(p)}</div>\n'
    scene = p.get("scene")  # a scene's dots gather around the clip, not above the name: Seat Scout's phone is the screen
    return (
        f'  <section class="chapter" id="{pid}" data-stop="{pid}"{f' data-scene="{esc(scene)}"' if scene else ""} {hue(p["id"])}>\n'
        f'{"" if scene else motif}'
        f'    <div class="chapter__head">\n'
        f'      <h2>{esc(p["name"])}</h2>\n'
        f'      <p class="chapter__hook">{esc(p["hook"])}</p>\n'
        f'      {main_door(p, copy)}\n'
        f'    </div>\n'
        f'    {shows(p, copy)}\n'
        f'{motif if scene else ""}'
        f'    <div class="chapter__text">\n'
        f'      {headline(p)}\n'
        f'      <div class="chapter__links">{"".join(links)}</div>\n'
        f'      {built(p)}\n'
        f'    </div>\n'
        f'  </section>'
    )


def foot_links(contact, copy):
    """The footer's profiles in words: the header's icons say it small, the last thing on the page says it plainly."""
    return "".join(f'<a href="{esc(contact[k])}">{esc(copy[k + "_label"])}</a>' for k in ("linkedin", "github") if contact.get(k))


def contact_links(contact, copy, icons):
    """The name, then an icon link per profile. `icons` maps linkedin/github to inline SVG (trusted, from design/src/icons)."""
    out = [f'<span class="contact__name">{esc(copy["name"])}</span>']
    if contact.get("email"):
        out.append(f'<a href="mailto:{esc(contact["email"])}">{esc(copy["email_label"])}</a>')
    for key in ("linkedin", "github"):
        if contact.get(key):
            out.append(f'<a class="contact__icon" href="{esc(contact[key])}" aria-label="{esc(copy[key + "_label"])}">{icons[key]}</a>')
    return f'<span class="contact">{"".join(out)}</span>'

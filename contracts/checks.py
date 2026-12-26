"""Shape checks where data enters the build. A missing field fails the build, not the page."""
import re

SHAPE_IDS = {"teamwatch", "flowstate", "tcg", "seat"}  # one per shape in design/src/js/shapes.js
SCENES = {"house"}  # a chapter whose dots gather round its clip; drawn by its shape, laid out by chapters.css
COPY_KEYS = {
    "site": {"title", "description", "skip", "preview_alt"},
    "hero": {"wordmark", "name", "email_label", "github_label", "linkedin_label", "names_label", "quote"},
    "games": {"label", "play", "soon", "soon_short", "hub", "share", "copied"},
    "rail": {"label"},
    "lab": {"nav", "intro", "empty", "index_title", "description", "back", "home", "draft", "read", "newest", "all", "feed", "feed_title", "tree_branches", "tree_puffs", "tree_seed", "tree_new", "tree_hint",
            "puffs_count", "puffs_pull", "puffs_hint", "bow_lift", "bow_segments", "bow_hint"},
    "card": {"use", "how", "in_design", "pause"},
    "missing": {"title", "line", "home"},
    "foot": {"to_top", "bye"},
}


def need(cond, msg):
    if not cond:
        raise ValueError(msg)


def check_copy(copy):
    for group, keys in COPY_KEYS.items():
        need(group in copy, f"content.json: missing group {group!r}")
        missing = keys - set(copy[group])
        need(not missing, f"content.json: {group} missing {sorted(missing)}")


def check_projects(data):
    need({"contact", "projects", "factsAsOf", "siteUrl", "previewImage"} <= set(data), "projects.json: needs contact, projects, factsAsOf, siteUrl, previewImage")
    need(re.fullmatch(r"https://[^/\s]+", data["siteUrl"]), "projects.json: siteUrl must be https://host with no trailing slash")
    for k in ("linkedin", "github"):
        v = data["contact"].get(k)
        need(v is None or str(v).startswith("https://"), f"projects.json: contact.{k} must be null or https")
    ids = [p.get("id") for p in data["projects"]]
    need(set(ids) == SHAPE_IDS, f"projects.json: ids {ids} must match shapes {sorted(SHAPE_IDS)}")
    need(len(ids) == len(set(ids)), "projects.json: duplicate id")
    for p in data["projects"]:
        pid = p.get("id")
        for k in ("name", "hook", "draft", "clips", "use"):
            need(k in p, f"projects.json: {pid} missing {k!r}")
        need(p.get("how") is None or str(p["how"]).startswith("https://"), f"projects.json: {pid}.how must be null or https")
        for u in p["use"]:
            need(str(u.get("href", "")).startswith("https://"), f"projects.json: {pid}.use hrefs must be https")
        need(len(p["use"]) < 2 or all(u.get("label") for u in p["use"]), f"projects.json: {pid} has several use links, so each needs a label")
        need(p.get("scene") is None or p["scene"] in SCENES, f"projects.json: {pid}.scene must be null or one of {sorted(SCENES)}")
        hl = p.get("headline")
        need(hl is None or {"value", "label"} <= set(hl), f"projects.json: {pid}.headline needs value and label")
        need(1 <= len(p["clips"]) <= 3, f"projects.json: {pid}.clips holds one to three phone clips")
        for c in p["clips"]:
            need({"poster", "alt"} <= set(c), f"projects.json: {pid}.clips need poster and alt (src is optional)")
        for lb in p.get("motif_labels") or []:
            need({"text", "at", "lit"} <= set(lb) and 0 <= lb["at"] <= 100, f"projects.json: {pid}.motif_labels need text, at 0-100, lit")
        bt = p.get("built")
        need(bt is None or {"stack", "points"} <= set(bt), f"projects.json: {pid}.built needs stack and points")
        if bt:
            need(isinstance(bt["stack"], list) and all(isinstance(s, str) for s in bt["stack"]), f"projects.json: {pid}.built.stack is a list of tags")
            need(all(isinstance(x, str) for x in bt["points"]), f"projects.json: {pid}.built.points are plain sentences")


GAME_ID = re.compile(r"[a-z]+")  # it names a hue token, a bead, its files and its short address
TAKEN = {"assets", "lab"}  # folders of the site, so not free as a short address
FOCUS = re.compile(r"\d{1,3}% \d{1,3}%")  # morph.js reads it as two percentages


def check_game(g, seen):
    """What a game needs wherever it is listed. `seen` holds the ids so far."""
    gid = g.get("id")
    need(isinstance(gid, str) and GAME_ID.fullmatch(gid), f"games.json: {gid}.id must be lowercase letters")
    need(gid not in SHAPE_IDS, f"games.json: {gid}.id must not be a project's id")
    need(gid not in TAKEN, f"games.json: {gid}.id must not be a folder of the site")
    need(gid not in seen, f"games.json: {gid}.id must be its own, got a duplicate")
    seen.add(gid)
    for k in ("name", "hook", "preview_alt"):
        need(isinstance(g.get(k), str) and g[k], f"games.json: {gid}.{k} must be text")
    need("href" in g and (g["href"] is None or str(g["href"]).startswith("https://")), f"games.json: {gid}.href must be null or https")
    need(not set("?#") & set(g["href"] or ""), f"games.json: {gid}.href must end before any ? or #: a visitor's own go on the end")


def check_games(data):
    """The games on the strand and their stage, then `offstage`, the ones with only a short address. `href` is null until a
    game can be played; `hub` marks the ones that live in the hub site."""
    need({"hub", "games", "offstage"} <= set(data), "games.json: needs hub, games and offstage")
    need(str(data["hub"]).startswith("https://"), "games.json: hub must be https")
    seen = set()
    for g in data["games"] + data["offstage"]:
        check_game(g, seen)
    for g in data["offstage"]:
        need(g["href"], f"games.json: {g['id']}.href must be https: an address has to lead somewhere")
    for g in data["games"]:
        gid = g["id"]
        need(isinstance(g.get("hub"), bool), f"games.json: {gid}.hub must be true or false")
        need(FOCUS.fullmatch(str(g.get("focus"))), f"games.json: {gid}.focus must be like 50% 12%")


SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def check_posts(posts):
    """Lab notes: each needs a title, an ISO date, a summary, a draft flag and a URL-safe file name."""
    for p in posts:
        slug = p["slug"]
        need(SLUG.fullmatch(slug), f"data/lab/{slug}.md: file name must be lowercase words joined by hyphens")
        for k in ("title", "date", "summary"):
            need(isinstance(p.get(k), str) and p[k], f"data/lab/{slug}.md: missing {k!r}")
        need(re.fullmatch(r"\d{4}-\d{2}-\d{2}", p["date"]), f"data/lab/{slug}.md: date must be YYYY-MM-DD")
        need(isinstance(p.get("draft"), bool), f"data/lab/{slug}.md: draft must be true or false")
        bad = [t for t in p.get("tags", []) if not SLUG.fullmatch(t)]
        need(not bad, f"data/lab/{slug}.md: tags must be lowercase words joined by hyphens, got {bad}")


def drafts(data):
    """Names of chapters whose copy David has not confirmed."""
    return [p["name"] for p in data["projects"] if p["draft"]]

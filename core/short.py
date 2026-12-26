"""Short addresses: cylentlabs.com/gridblaze is easy to say and to send. The page there holds what a chat app's link preview
reads, and short.js passes a visitor on to the game. Pure."""
from core import render


def listed(data):
    """Every game with somewhere to go, `data` being games.json: the ones on the stage, then the ones kept off it."""
    return [g for g in data["games"] + data["offstage"] if g["href"]]


def address(site_url, game_id):
    return f"{site_url}/{game_id}"


def picture(game_id):
    """The game's link preview, 1200x630, as a path from the site's root."""
    return f"assets/share/{game_id}.jpg"


def head(g, site, copy):
    """`site` is projects.json, `copy` content.json's site group."""
    site, copy = dict(site, previewImage=picture(g["id"])), dict(copy, preview_alt=g["preview_alt"])
    return render.meta(site, copy, f'/{g["id"]}', g["name"], g["hook"])

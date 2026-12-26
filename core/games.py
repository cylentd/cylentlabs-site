"""The games stage: one big picture, one card of words and one small picture in the row per game; games.js shows one game at a time. Pure."""
from core import short
from core.render import esc, faces, hue


def art(game_id):
    """The picture that fills a game's stage, as a path from the site's root."""
    return f"assets/games/{game_id}.webp"


def picture(g):
    return f'<div class="games__art"><img src="{art(esc(g["id"]))}" alt="" style="--focus: {esc(g["focus"])}" loading="lazy"></div>'


def away(href, label, cls="btn", extra=""):
    """Games open in a new tab, so the page stays open behind them."""
    return f'<a class="{cls}" href="{esc(href)}" target="_blank" rel="noopener"{extra}>{esc(label)}</a>'


def share(g, copy, site_url):
    """share.js opens the phone's share menu or copies the address, and writes what happened in the note beside it."""
    label, name = esc(copy["share"]), esc(g["name"])
    return (
        f'<button type="button" class="btn games__share" data-name="{name}" data-url="{esc(short.address(site_url, g["id"]))}" '
        f'aria-label="{label} {name}">{label}</button><span class="games__note" data-copied="{esc(copy["copied"])}"></span>'
    )


def card(g, hub, copy, site_url):
    if g["href"]:
        go = away(g["href"], copy["play"], "btn btn--use", f' aria-label="{esc(copy["play"])} {esc(g["name"])}"') + share(g, copy, site_url)
    else:
        go = f'<span class="games__soon">{esc(copy["soon"])}</span>'
    if g["hub"]:
        go += away(hub, copy["hub"])
    return f'<article class="games__card" tabindex="-1" {hue(g["id"])}><h2>{esc(g["name"])}</h2><p>{esc(g["hook"])}</p><div class="games__go">{go}</div></article>'


def dot(g):
    """A game in the row under the stage: the picture its bead opens into, and its name."""
    small = faces(esc(g["id"]))[1]
    return f'<button type="button" aria-pressed="false" {hue(g["id"])}><img src="{small}" alt="" width="336" height="336"><span>{esc(g["name"])}</span></button>'


def stage(data, copy, site_url):
    """`data` is games.json, `copy` content.json's games group. A game is shared at its short address under `site_url`."""
    games, label = data["games"], esc(copy["label"])
    return (
        f'  <section class="games" id="games" aria-label="{label}"><div class="games__stage">\n'
        f'    {"".join(picture(g) for g in games)}\n'
        f'    <div aria-live="polite">{"".join(card(g, data["hub"], copy, site_url) for g in games)}</div>\n'
        f'    <div class="games__dots" role="group" aria-label="{label}">{"".join(dot(g) for g in games)}</div>\n'
        f'  </div></section>'
    )

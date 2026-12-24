"""Every shape puts its dots inside its stage, on wide screens and on phones. Needs Node; skipped without it.
Guards the 2026-10-03 bug where a comment swallowed the helix's wide-screen branch and the hero drew nothing."""
import json
import pathlib
import shutil
import subprocess

import pytest

HERE = pathlib.Path(__file__).resolve().parent


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_every_shape_lands_in_its_stage():
    res = subprocess.run(["node", str(HERE / "shapes_harness.js")], capture_output=True, text=True, timeout=30, check=True)
    stats = json.loads(res.stdout)
    assert {k.split("/")[0] for k in stats} >= {"hero", "teamwatch", "tcg", "seat"}
    # each shape claims more than 100 dots and keeps over 95% of them inside its stage
    assert [k for k, s in stats.items() if s["claimed"] <= 100 or s["inside"] / s["claimed"] <= 0.95] == []
    # the hero's helix stands upright and fills its stage's height (2026-10-03: a lying helix sat at 40-50% of it),
    # and every grain of it wears a hue, unlit (David's stardust pick, 2026-12-24; test_stardust.py checks which hue goes where)
    assert [k for k in ("hero/wide", "hero/phone")
            if not (stats[k]["fillH"] > 0.6 and stats[k]["fillW"] > 0.15) or stats[k]["stray"] != stats[k]["claimed"]] == []

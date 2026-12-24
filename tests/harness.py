"""Runs a JS harness in Node against the site's scripts and returns the JSON it prints. Needs Node; fails without it.
tests/dom_stub.js is put in front of the harness, so its `el`, `page` and `clock` are there to use."""
import json
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent / "design" / "src" / "js"
TIMEOUT_S = 60  # a hung harness fails instead of blocking the suite


def run_node(harness, *args):
    script = (HERE / "dom_stub.js").read_text(encoding="utf-8") + harness
    res = subprocess.run(["node", "-", str(SRC), *args], input=script, capture_output=True, text=True, timeout=TIMEOUT_S, encoding="utf-8")
    assert res.returncode == 0, res.stderr
    return json.loads(res.stdout)

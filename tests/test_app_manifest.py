"""The site installs to a phone's home screen: the page links a web app manifest, the build puts it at the
dist root, and every icon the manifest names is a file the build ships.

Oracle: the manifest's own icon paths (read from design/src/manifest.webmanifest), and the root path
the page must link to (/manifest.webmanifest, the path Vercel serves dist/ from).
"""
import json
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "app"))

import build  # noqa: E402

SRC = REPO / "design" / "src"
ICONS = json.loads((SRC / "manifest.webmanifest").read_text(encoding="utf-8"))["icons"]


def test_the_page_links_its_manifest_at_the_root():
    page, _ = build.build()

    assert '<link rel="manifest" href="/manifest.webmanifest">' in page


def test_the_build_copies_the_manifest_to_the_dist_root(tmp_path):
    build.copy_manifest(tmp_path)

    assert (tmp_path / "manifest.webmanifest").read_text(encoding="utf-8") == (SRC / "manifest.webmanifest").read_text(encoding="utf-8")


@pytest.mark.parametrize("icon", ICONS, ids=lambda i: i["sizes"])
def test_each_manifest_icon_is_a_shipped_file(icon):
    assert (SRC / icon["src"].lstrip("/")).is_file()

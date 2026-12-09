"""Pages shared on WhatsApp, Facebook, X, LinkedIn etc. show public/brand/og.png."""

import re
import struct
from pathlib import Path

import pytest

PUBLIC = Path(__file__).resolve().parent.parent / "public"
OG_URL = "https://nylang.iamyami.com/brand/og.png"


def test_og_image_is_1200_by_630_png():
    data = (PUBLIC / "brand" / "og.png").read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = struct.unpack(">II", data[16:24])
    assert (width, height) == (1200, 630)
    assert len(data) < 600_000  # WhatsApp skips large previews


@pytest.mark.parametrize("page", ["index.html", "learn.html"])
def test_page_has_share_tags(page):
    html = (PUBLIC / page).read_text(encoding="utf-8")
    for prop in ("og:title", "og:description", "og:url", "og:image"):
        assert re.search(rf'<meta property="{prop}" content="[^"]+">', html), prop
    assert f'<meta property="og:image" content="{OG_URL}">' in html
    assert '<meta name="twitter:card" content="summary_large_image">' in html

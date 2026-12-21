from io import BytesIO

import pytest

from src import parsers
from src.config import REQUEST_TIMEOUT


def test_parse_links_resolves_and_filters_hrefs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    html = b"""
        <a href="../image.jpg?itok=1">Image</a>
        <a href="mailto:user@example.com">Mail</a>
        <a href="#top">Top</a>
    """

    def fake_urlopen(url: str, timeout: int) -> BytesIO:
        assert url == "http://example.com/category/index.html"
        assert timeout == REQUEST_TIMEOUT
        return BytesIO(html)

    monkeypatch.setattr(parsers, "urlopen", fake_urlopen)
    assert parsers.parse_links("http://example.com/category/index.html") == {
        "http://example.com/image.jpg?itok=1",
    }


def test_parse_homepage_excludes_the_homepage(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_parse_links(_url: str) -> set[str]:
        return {"http://example.com/", "http://example.com/category/page"}

    monkeypatch.setattr(parsers, "parse_links", fake_parse_links)
    assert parsers.parse_homepage("http://example.com") == {
        "http://example.com/category/page",
    }

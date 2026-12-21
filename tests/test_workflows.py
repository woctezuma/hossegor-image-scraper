from pathlib import Path
from urllib.error import URLError

import pytest

from src import workflows
from src.disk import load


def _identity(values: list[str]) -> list[str]:
    return values


def _configure(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(workflows, "REQUEST_DELAY", 0)
    monkeypatch.setattr(workflows, "RETRY_BACKOFF", 0)
    monkeypatch.setattr(workflows, "tqdm", _identity)


def test_workflow_normalizes_filters_and_saves_legacy_paths(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    _configure(monkeypatch)

    def fake_homepage(_url: str) -> set[str]:
        return {
            "/category/page",
            "http://external.test/page",
            "mailto:user@example.com",
        }

    def fake_parse_links(url: str) -> set[str]:
        assert url == "http://example.com/category/page"
        return {
            "/category/child",
            "/dsbinterface/download/1",
            "/images/photo.jpg?itok=abc",
            "http://external.test/external.jpg",
            "/photos.xml",
        }

    monkeypatch.setattr(workflows, "parse_homepage", fake_homepage)
    monkeypatch.setattr(workflows, "parse_links", fake_parse_links)

    pending = workflows.run_workflow("http://example.com", data_dir=tmp_path)

    assert pending == {"http://example.com/category/child"}
    assert load(tmp_path / "main_categories.json") == {"category/page"}
    assert load(tmp_path / "categories.json") == {"category/page", "category/child"}
    assert load(tmp_path / "downloads.json") == {"/dsbinterface/download/1"}
    assert load(tmp_path / "images.json") == {"http://example.com/images/photo.jpg"}


def test_failed_fetch_is_retried_without_being_marked_visited(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    _configure(monkeypatch)
    monkeypatch.setattr(workflows, "MAX_RETRIES", 1)
    calls = 0

    def fake_homepage(_url: str) -> set[str]:
        return {"/category/page"}

    def fake_parse_links(_url: str) -> set[str]:
        nonlocal calls
        calls += 1
        msg = "temporary failure"
        raise URLError(msg)

    monkeypatch.setattr(workflows, "parse_homepage", fake_homepage)
    monkeypatch.setattr(workflows, "parse_links", fake_parse_links)

    assert not workflows.run_workflow("http://example.com", data_dir=tmp_path)
    assert calls == workflows.MAX_RETRIES + 1
    assert not load(tmp_path / "main_categories.json")
    assert load(tmp_path / "categories.json") == {"category/page"}


def test_failed_fetch_can_succeed_on_a_later_run(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    _configure(monkeypatch)
    monkeypatch.setattr(workflows, "MAX_RETRIES", 0)
    should_fail = True

    def fake_homepage(_url: str) -> set[str]:
        return {"/category/page"}

    def fake_parse_links(_url: str) -> set[str]:
        if should_fail:
            msg = "temporary failure"
            raise URLError(msg)
        return set()

    monkeypatch.setattr(workflows, "parse_homepage", fake_homepage)
    monkeypatch.setattr(workflows, "parse_links", fake_parse_links)

    workflows.run_workflow("http://example.com", data_dir=tmp_path)
    should_fail = False
    workflows.run_workflow("http://example.com", data_dir=tmp_path)

    assert load(tmp_path / "main_categories.json") == {"category/page"}

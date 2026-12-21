import json
from pathlib import Path

from src.disk import load, save


def test_save_creates_parent_and_atomically_replaces_data(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "urls.json"
    save({"/old"}, path)
    save({"/b", "/a"}, path)

    assert load(path) == {"/a", "/b"}
    assert json.loads(path.read_text(encoding="utf8")) == ["/a", "/b"]
    assert list(path.parent.iterdir()) == [path]


def test_load_returns_an_empty_set_for_a_missing_file(tmp_path: Path) -> None:
    assert not load(tmp_path / "missing.json")

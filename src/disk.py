import json
from collections.abc import Iterable
from os import fsync
from pathlib import Path
from tempfile import NamedTemporaryFile


def save(data: Iterable[str], fname: str | Path) -> None:
    path = Path(fname)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as f:
            temporary_path = Path(f.name)
            json.dump(sorted(data), f, indent=2, ensure_ascii=False)
            f.write("\n")
            f.flush()
            fsync(f.fileno())
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def load(fname: str | Path) -> set[str]:
    try:
        with Path(fname).open(encoding="utf8") as f:
            data = json.load(f)
    except FileNotFoundError:
        data = []
    return set(data)

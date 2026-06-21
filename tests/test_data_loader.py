"""Тесты загрузки CSV/JSON."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from docpack.data_loader import DataLoadError, load_records  # noqa: E402


def test_load_csv(tmp_path: Path):
    p = tmp_path / "x.csv"
    p.write_text("a,b\n1,2\n3,4\n", encoding="utf-8")
    rows = load_records(p)
    assert rows == [{"a": "1", "b": "2"}, {"a": "3", "b": "4"}]


def test_load_json(tmp_path: Path):
    p = tmp_path / "x.json"
    p.write_text(json.dumps([{"a": 1}, {"a": 2}]), encoding="utf-8")
    rows = load_records(p)
    assert rows == [{"a": 1}, {"a": 2}]


def test_missing_file(tmp_path: Path):
    try:
        load_records(tmp_path / "nope.csv")
    except DataLoadError:
        return
    raise AssertionError("expected DataLoadError")


def test_unsupported_suffix(tmp_path: Path):
    p = tmp_path / "x.txt"
    p.write_text("a,b\n1,2\n", encoding="utf-8")
    try:
        load_records(p)
    except DataLoadError:
        return
    raise AssertionError("expected DataLoadError")


if __name__ == "__main__":
    import tempfile
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            with tempfile.TemporaryDirectory() as td:
                fn(Path(td)) if fn.__code__.co_argcount else fn()
            print(f"OK {name}")

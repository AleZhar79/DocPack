"""Load counterparty records from CSV or JSON."""

from __future__ import annotations

import csv
import json
import logging
from pathlib import Path
from typing import Any

log = logging.getLogger("docpack")


class DataLoadError(Exception):
    """Raised when input data file cannot be loaded or parsed."""


def load_records(
    path: Path,
    encoding: str = "utf-8",
    delimiter: str = ",",
) -> list[dict[str, Any]]:
    """Load a list of dict records from CSV or JSON, auto-detected by suffix."""
    if not path.exists():
        raise DataLoadError(f"Файл данных не найден: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        return _load_csv(path, encoding=encoding, delimiter=delimiter)
    if suffix == ".json":
        return _load_json(path, encoding=encoding)
    raise DataLoadError(
        f"Неподдерживаемое расширение: {suffix}. Поддерживаются: .csv, .json"
    )


def _load_csv(path: Path, encoding: str, delimiter: str) -> list[dict[str, Any]]:
    try:
        with path.open("r", encoding=encoding, newline="") as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            if not reader.fieldnames:
                raise DataLoadError("CSV не содержит заголовков")
            rows = [
                {(k or "").strip(): (v.strip() if isinstance(v, str) else v)
                 for k, v in row.items()}
                for row in reader
            ]
    except UnicodeDecodeError as e:
        raise DataLoadError(
            f"Кодировка CSV не {encoding}: {e}. Попробуйте --encoding cp1251"
        ) from e
    except csv.Error as e:
        raise DataLoadError(f"Ошибка чтения CSV: {e}") from e

    if not rows:
        raise DataLoadError("CSV не содержит строк данных")
    log.info("Загружено записей из CSV: %d", len(rows))
    return rows


def _load_json(path: Path, encoding: str) -> list[dict[str, Any]]:
    try:
        with path.open("r", encoding=encoding) as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise DataLoadError(f"Ошибка парсинга JSON: {e}") from e

    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list) or not all(isinstance(r, dict) for r in data):
        raise DataLoadError("JSON должен быть массивом объектов или одним объектом")
    if not data:
        raise DataLoadError("JSON не содержит записей")
    log.info("Загружено записей из JSON: %d", len(data))
    return data

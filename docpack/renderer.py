"""Render .docx templates with docxtpl."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

from docxtpl import DocxTemplate
from jinja2 import Environment, meta

from docpack.utils import safe_filename

log = logging.getLogger("docpack")


class RenderError(Exception):
    """Raised on template loading or rendering errors."""


# matches {{ var }} / {{ var.attr }} / {% ... %} variable references
_PLACEHOLDER_RE = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_\.]*)")


def extract_placeholders(template_path: Path) -> set[str]:
    """Return the set of top-level Jinja variables referenced in a docx template."""
    try:
        doc = DocxTemplate(str(template_path))
        env = Environment()
        src = doc.get_undeclared_template_variables(env)
        if src:
            return set(src)
    except Exception:  # noqa: BLE001 — fall back to regex scan
        pass

    # Fallback: scan XML for {{ ... }} occurrences
    import zipfile
    names: set[str] = set()
    try:
        with zipfile.ZipFile(template_path) as z:
            for entry in z.namelist():
                if entry.endswith(".xml"):
                    text = z.read(entry).decode("utf-8", errors="ignore")
                    for m in _PLACEHOLDER_RE.finditer(text):
                        names.add(m.group(1).split(".")[0])
    except Exception as e:  # noqa: BLE001
        raise RenderError(f"Не удалось прочитать шаблон {template_path}: {e}") from e
    return names


def validate_record(
    record: dict[str, Any],
    required: set[str],
) -> list[str]:
    """Return a list of missing field names for a single record."""
    missing = []
    for field in required:
        if field not in record or record[field] in (None, ""):
            missing.append(field)
    return missing


def render_template(
    template_path: Path,
    record: dict[str, Any],
    output_path: Path,
) -> None:
    """Render a single template with a single record into output_path."""
    try:
        doc = DocxTemplate(str(template_path))
        doc.render(record)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(output_path))
        log.debug("Сохранено: %s", output_path)
    except Exception as e:  # noqa: BLE001
        raise RenderError(
            f"Ошибка рендера {template_path.name}: {e}"
        ) from e


def output_path_for(
    base_dir: Path,
    template_path: Path,
    record: dict[str, Any],
    index: int,
) -> Path:
    """Build the output path: base/<counterparty>/<template_stem>.docx."""
    folder_name = (
        record.get("name")
        or record.get("inn")
        or record.get("contract_no")
        or f"record_{index + 1:03d}"
    )
    folder = safe_filename(str(folder_name))
    filename = safe_filename(template_path.stem) + ".docx"
    return base_dir / folder / filename

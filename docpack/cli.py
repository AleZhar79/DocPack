"""Command-line interface for DocPack."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from docpack import __version__
from docpack.data_loader import DataLoadError, load_records
from docpack.enrich import enrich
from docpack.renderer import (
    RenderError,
    extract_placeholders,
    output_path_for,
    render_template,
    validate_record,
)
from docpack.utils import setup_logging


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="docpack",
        description=(
            "DocPack — пакетная генерация .docx документов "
            "(договоры, спецификации, акты) из шаблонов и CSV/JSON."
        ),
    )
    p.add_argument("--version", action="version", version=f"DocPack {__version__}")
    p.add_argument(
        "-t", "--template",
        action="append",
        required=True,
        type=Path,
        help="Путь к шаблону .docx (можно указать несколько раз).",
    )
    p.add_argument(
        "-d", "--data",
        required=True,
        type=Path,
        help="Путь к CSV или JSON с данными контрагентов.",
    )
    p.add_argument(
        "-o", "--output",
        type=Path,
        default=Path("./out"),
        help="Папка для результатов (по умолчанию ./out).",
    )
    p.add_argument("--encoding", default="utf-8", help="Кодировка CSV (по умолчанию utf-8).")
    p.add_argument("--delimiter", default=",", help="Разделитель CSV (по умолчанию ',').")
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Только валидация: проверить шаблоны и данные, ничего не сохранять.",
    )
    p.add_argument("-v", "--verbose", action="store_true", help="Подробный вывод.")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    log = setup_logging(verbose=args.verbose, log_file=args.output / "docpack.log")

    # 1. Проверка шаблонов
    for tpl in args.template:
        if not tpl.exists():
            log.error("Шаблон не найден: %s", tpl)
            return 2
        if tpl.suffix.lower() != ".docx":
            log.error("Шаблон должен быть .docx: %s", tpl)
            return 2

    # 2. Загрузка данных
    try:
        records = load_records(
            args.data, encoding=args.encoding, delimiter=args.delimiter
        )
    except DataLoadError as e:
        log.error("%s", e)
        return 2

    # 3. Сбор всех плейсхолдеров из всех шаблонов
    placeholders_by_template: dict[Path, set[str]] = {}
    all_placeholders: set[str] = set()
    for tpl in args.template:
        try:
            placeholders = extract_placeholders(tpl)
        except RenderError as e:
            log.error("%s", e)
            return 2
        placeholders_by_template[tpl] = placeholders
        all_placeholders |= placeholders
        log.info("Шаблон %s: плейсхолдеров %d", tpl.name, len(placeholders))

    # Поля, которые проставляются автоматически — их можно не требовать от пользователя
    auto_fields = {
        "today", "today_iso",
        "amount_in_words", "vat_20", "amount_without_vat",
    }

    # 4. Валидация записей и рендеринг
    total_ok = 0
    total_fail = 0
    for i, record in enumerate(records):
        enriched = enrich(record)
        row_label = (
            enriched.get("name")
            or enriched.get("inn")
            or f"строка {i + 1}"
        )

        # Собираем все обязательные поля по всем шаблонам, минус автополя
        required = all_placeholders - auto_fields
        missing = validate_record(enriched, required)
        if missing:
            log.error(
                "Запись #%d (%s): отсутствуют поля: %s",
                i + 1, row_label, ", ".join(sorted(missing)),
            )
            total_fail += 1
            continue

        if args.dry_run:
            log.info("[dry-run] OK: %s", row_label)
            total_ok += 1
            continue

        # Рендерим каждый шаблон для этой записи
        record_ok = True
        for tpl in args.template:
            out_path = output_path_for(args.output, tpl, enriched, i)
            try:
                render_template(tpl, enriched, out_path)
            except RenderError as e:
                log.error("Запись #%d (%s): %s", i + 1, row_label, e)
                record_ok = False

        if record_ok:
            log.info("OK: %s → %s", row_label, args.output / row_label)
            total_ok += 1
        else:
            total_fail += 1

    # 5. Итог
    log.info("=" * 50)
    log.info(
        "Готово. Успешно: %d, с ошибками: %d, всего: %d",
        total_ok, total_fail, len(records),
    )
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

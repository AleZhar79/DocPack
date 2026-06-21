"""Enrich records with derived fields (date, amount-in-words, VAT)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

from docpack.num2words_ru import rubles_in_words


def _to_decimal(value: Any) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value).replace(" ", "").replace(",", "."))
    except (InvalidOperation, ValueError):
        return None


def enrich(record: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of record with derived fields added."""
    out = dict(record)
    today = date.today()
    out.setdefault("today", today.strftime("%d.%m.%Y"))
    out.setdefault("today_iso", today.isoformat())

    amount = _to_decimal(out.get("amount"))
    if amount is not None:
        out.setdefault("amount_in_words", rubles_in_words(amount))
        vat = (amount * Decimal("20") / Decimal("120")).quantize(Decimal("0.01"))
        without_vat = (amount - vat).quantize(Decimal("0.01"))
        out.setdefault("vat_20", f"{vat:.2f}".replace(".", ","))
        out.setdefault("amount_without_vat", f"{without_vat:.2f}".replace(".", ","))
        out["amount"] = f"{amount:.2f}".replace(".", ",")
    return out

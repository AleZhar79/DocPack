"""Минимальная реализация: сумма прописью на русском (рубли и копейки).

Без внешних зависимостей. Поддерживает целые и дробные значения до 999 999 999,99.
"""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

_UNITS_M = [
    "ноль", "один", "два", "три", "четыре",
    "пять", "шесть", "семь", "восемь", "девять",
]
_UNITS_F = [
    "ноль", "одна", "две", "три", "четыре",
    "пять", "шесть", "семь", "восемь", "девять",
]
_TEENS = [
    "десять", "одиннадцать", "двенадцать", "тринадцать", "четырнадцать",
    "пятнадцать", "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать",
]
_TENS = [
    "", "", "двадцать", "тридцать", "сорок", "пятьдесят",
    "шестьдесят", "семьдесят", "восемьдесят", "девяносто",
]
_HUNDREDS = [
    "", "сто", "двести", "триста", "четыреста",
    "пятьсот", "шестьсот", "семьсот", "восемьсот", "девятьсот",
]


def _triplet(n: int, feminine: bool = False) -> list[str]:
    """Convert 0..999 to a list of Russian words."""
    words: list[str] = []
    h, rem = divmod(n, 100)
    if h:
        words.append(_HUNDREDS[h])
    if 10 <= rem < 20:
        words.append(_TEENS[rem - 10])
    else:
        t, u = divmod(rem, 10)
        if t:
            words.append(_TENS[t])
        if u:
            words.append(_UNITS_F[u] if feminine else _UNITS_M[u])
    return words


def _plural(n: int, forms: tuple[str, str, str]) -> str:
    """Pick correct Russian plural form: (1, 2-4, 5+)."""
    n = abs(n) % 100
    if 10 < n < 20:
        return forms[2]
    n %= 10
    if n == 1:
        return forms[0]
    if 2 <= n <= 4:
        return forms[1]
    return forms[2]


def _int_to_words(n: int) -> list[str]:
    """0..999_999_999 -> words (masculine, used for thousands/millions stacking)."""
    if n == 0:
        return ["ноль"]

    parts: list[str] = []
    millions, rem = divmod(n, 1_000_000)
    thousands, units = divmod(rem, 1_000)

    if millions:
        parts.extend(_triplet(millions, feminine=False))
        parts.append(_plural(millions, ("миллион", "миллиона", "миллионов")))
    if thousands:
        parts.extend(_triplet(thousands, feminine=True))
        parts.append(_plural(thousands, ("тысяча", "тысячи", "тысяч")))
    if units:
        parts.extend(_triplet(units, feminine=False))
    return parts


def rubles_in_words(amount) -> str:
    """Convert numeric amount to Russian words: '150 000,50' -> 'сто пятьдесят тысяч рублей 50 копеек'."""
    try:
        d = Decimal(str(amount).replace(" ", "").replace(",", "."))
    except Exception:
        return str(amount)

    d = d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    rubles = int(d)
    kopecks = int((d - rubles) * 100)

    words = _int_to_words(rubles)
    rub_form = _plural(rubles, ("рубль", "рубля", "рублей"))
    kop_form = _plural(kopecks, ("копейка", "копейки", "копеек"))

    result = " ".join(words) + f" {rub_form} {kopecks:02d} {kop_form}"
    return result[0].upper() + result[1:]

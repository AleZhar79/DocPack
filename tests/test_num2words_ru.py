"""Тесты для суммы прописью."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from docpack.num2words_ru import rubles_in_words  # noqa: E402


def test_zero():
    assert rubles_in_words(0).startswith("Ноль рублей")


def test_one_ruble():
    assert rubles_in_words(1) == "Один рубль 00 копеек"


def test_two_rubles():
    assert rubles_in_words(2) == "Два рубля 00 копеек"


def test_150k():
    assert rubles_in_words(150000) == "Сто пятьдесят тысяч рублей 00 копеек"


def test_kopecks():
    assert rubles_in_words("275500,50") == (
        "Двести семьдесят пять тысяч пятьсот рублей 50 копеек"
    )


def test_millions():
    assert rubles_in_words(1200000) == "Один миллион двести тысяч рублей 00 копеек"


def test_feminine_one_thousand():
    # 'одна тысяча', not 'один тысяча'
    assert "одна тысяча" in rubles_in_words(1000).lower()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"OK {name}")

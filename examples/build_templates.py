"""Создаёт 3 примерных .docx-шаблона: договор, спецификация, акт.

Запуск:
    python examples/build_templates.py
"""

from pathlib import Path

from docx import Document
from docx.shared import Pt


HERE = Path(__file__).parent / "templates"
HERE.mkdir(parents=True, exist_ok=True)


def _set_font(doc: Document) -> None:
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)


def build_contract() -> None:
    doc = Document()
    _set_font(doc)
    doc.add_heading("ДОГОВОР № {{ contract_no }}", level=1)
    doc.add_paragraph("от {{ contract_date }}")
    doc.add_paragraph(
        "{{ name }}, ИНН {{ inn }}, адрес: {{ address }}, "
        "в лице директора {{ director }}, действующего на основании Устава, "
        "именуемое в дальнейшем «Контрагент», с одной стороны, заключили настоящий договор о нижеследующем."
    )
    doc.add_heading("1. Предмет договора", level=2)
    doc.add_paragraph("1.1. Предмет договора: {{ subject }}.")
    doc.add_heading("2. Цена договора", level=2)
    doc.add_paragraph(
        "2.1. Общая сумма договора составляет {{ amount }} руб. ({{ amount_in_words }}), "
        "в том числе НДС 20% — {{ vat_20 }} руб."
    )
    doc.add_heading("3. Реквизиты сторон", level=2)
    doc.add_paragraph("Контрагент: {{ name }}, ИНН {{ inn }}, {{ address }}.")
    doc.add_paragraph("Дата формирования документа: {{ today }}.")
    doc.save(HERE / "contract.docx")


def build_specification() -> None:
    doc = Document()
    _set_font(doc)
    doc.add_heading(
        "Спецификация № 1 к Договору № {{ contract_no }} от {{ contract_date }}",
        level=1,
    )
    doc.add_paragraph("Контрагент: {{ name }}, ИНН {{ inn }}.")
    doc.add_paragraph("Наименование товара/услуги: {{ subject }}.")
    doc.add_paragraph(
        "Стоимость: {{ amount }} руб. ({{ amount_in_words }}), "
        "включая НДС 20% — {{ vat_20 }} руб., без НДС — {{ amount_without_vat }} руб."
    )
    doc.add_paragraph("Дата: {{ today }}.")
    doc.save(HERE / "specification.docx")


def build_act() -> None:
    doc = Document()
    _set_font(doc)
    doc.add_heading(
        "АКТ выполненных работ к Договору № {{ contract_no }} от {{ contract_date }}",
        level=1,
    )
    doc.add_paragraph(
        "Мы, нижеподписавшиеся, составили настоящий акт о том, что обязательства "
        "по договору № {{ contract_no }} выполнены в полном объёме."
    )
    doc.add_paragraph("Контрагент: {{ name }}, ИНН {{ inn }}, {{ address }}.")
    doc.add_paragraph("Директор контрагента: {{ director }}.")
    doc.add_paragraph(
        "Стоимость выполненных работ/поставленных товаров: "
        "{{ amount }} руб. ({{ amount_in_words }})."
    )
    doc.add_paragraph("Дата подписания акта: {{ today }}.")
    doc.save(HERE / "act.docx")


if __name__ == "__main__":
    build_contract()
    build_specification()
    build_act()
    print(f"Шаблоны созданы в {HERE}")

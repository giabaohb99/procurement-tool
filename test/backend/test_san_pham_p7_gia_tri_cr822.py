"""P7a chuẩn hóa giá trị ô (duoc-CR-822): số kiểu Việt, ngày, số đo, kích thước, ô lỗi, ký tự lạ. Chỉ dữ liệu giả."""
from datetime import date
from decimal import Decimal

import pytest

from app.modules.production_data_loader.cell_values import (
    clean_text, is_error_text, is_placeholder, parse_date, parse_dimensions, parse_measure, parse_number, split_parties, to_base)


@pytest.mark.parametrize("text", ["#N/A", "#REF!", "#VALUE!", "#DIV/0!", "#NAME?", "#NULL!", "#NUM!", " #n/a "])
def test_excel_errors_detected(text):
    assert is_error_text(text) and clean_text(text) == ("", False)


@pytest.mark.parametrize("text", ["n/a", "N/A", "-", "0", "  "])
def test_placeholders(text):
    assert is_placeholder(text) or not text.strip()


@pytest.mark.parametrize("raw,want", [("1.000", 1000), ("1,5", Decimal("1.5")), ("1.234,5", Decimal("1234.5")), (12, 12), ("abc", None), ("1-2", None)])
def test_parse_number(raw, want):
    assert parse_number(raw) == (None if want is None else Decimal(str(want)))


def test_dates_including_bad_serial():
    assert parse_date(date(2026, 1, 2)) == (date(2026, 1, 2), "ok")
    assert parse_date("31/12/2025") == (date(2025, 12, 31), "ok")
    assert parse_date(6692037.0)[1] == "bad"
    assert parse_date("vô thời hạn")[1] == "perpetual"
    assert parse_date("sắp có")[1] == "bad" and parse_date(None)[1] == "blank"
    assert parse_date("31/02/2025")[1] == "bad"


def test_measures_and_dimensions():
    assert parse_measure("500ml") == (Decimal(500), "vol", "ml")
    assert to_base(Decimal(1), "l") == Decimal(1000)
    number, group, unit = parse_measure("0,5kg")
    assert to_base(number, unit) == Decimal(500) and group == "mass"
    assert parse_measure("500-1000ml")[0] is None and parse_measure("5 xyz")[0] is None
    assert parse_dimensions("30 x 20 x 10") == (Decimal(300), Decimal(200), Decimal(100))
    assert parse_dimensions("30 x 20") is None


def test_invisible_chars_cleaned_and_flagged():
    assert clean_text("A\u200b B\u00a0C") == ("A B C", True)
    assert clean_text(None) == ("", False)


def test_split_parties():
    assert split_parties("Bên A;\nBên B; -\n") == ["Bên A", "Bên B"]

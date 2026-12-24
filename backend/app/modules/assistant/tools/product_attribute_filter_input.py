"""Đổi điều kiện nói bằng TÊN (thuộc tính, lựa chọn, đơn vị) thành `AttributeFilter` cho công cụ `product_attributes` (duoc-CR-899).

Không hiểu được thì trả dict có `error`, kèm `available_text` là các tên đúng để model chọn lại.
"""
from __future__ import annotations

import re

from sqlalchemy.orm import Session

from app.core.product_codes import AttributeDataType
from app.modules.catalog.model import Unit
from app.modules.catalog.name_key import normalize_name_key
from app.modules.product_attribute.attribute_filter_service import AttributeFilter

from .product_spec_common import cut, to_decimal

NAME_MAX_LEN = 100
MAX_NAMES = 60                  # trần số tên / lựa chọn liệt kê ra một lượt
YES_WORDS, NO_WORDS = {"co", "yes", "true", "1"}, {"khong", "no", "false", "0"}
NUMBER_WITH_UNIT = re.compile(r"^\s*(\d+(?:[.,]\d+)?)\s*(\D*)$")


def match_names(rows: list[dict], wanted: str, field: str) -> list[dict]:
    """Dòng có tên khớp hẳn (bỏ dấu, chữ hoa thường); không có thì các dòng CHỨA chữ đó."""
    key = normalize_name_key(wanted)
    if not key:
        return []
    exact = [r for r in rows if normalize_name_key(r[field]) == key]
    return exact or [r for r in rows if key in normalize_name_key(r[field])]


def _match_options(options: list[dict], wanted: str) -> list[dict]:
    """Mọi lựa chọn có ĐỦ các từ được hỏi: *HDPE* ra cả *Chai HDPE*, *Nắp HDPE* (dữ liệu cũ gõ lẫn). So nguyên từ nên *43* không ra *43.5*."""
    words = set(re.split(r"[\s,;()]+", normalize_name_key(wanted))) - {""}
    return [o for o in options if words and words <= set(re.split(r"[\s,;()]+", normalize_name_key(o["label"])))]


def build_unknown_name_error(what: str, given: str, names: list[str]) -> dict:
    return {"error": f"Không có {what} \"{cut(given, NAME_MAX_LEN)}\". Chọn đúng một tên trong available_text.",
            "available_text": names[:MAX_NAMES]}


def _find_unit(db: Session, text: str) -> Unit | None:
    key = normalize_name_key(text)
    #  Danh mục đơn vị chỉ vài chục dòng; so bằng khóa bỏ dấu nên đọc cả danh mục.
    return next((u for u in db.query(Unit).order_by(Unit.id) if key in {normalize_name_key(v) for v in (u.name, u.symbol, u.code) if v}), None)


def _number_condition(db: Session, attr: dict, entry: dict) -> AttributeFilter | dict:
    unit_text = cut(entry.get("unit"), NAME_MAX_LEN)
    low, high = to_decimal(entry.get("min")), to_decimal(entry.get("max"))
    if low is None and high is None:
        hit = NUMBER_WITH_UNIT.match(cut(entry.get("value"), NAME_MAX_LEN))
        if hit is None:
            return {"error": f"Thuộc tính \"{attr['name']}\" là số: truyền value (ví dụ 500 ml) hoặc min / max kèm unit."}
        low = high = to_decimal(hit.group(1).replace(",", "."))
        unit_text = unit_text or hit.group(2).strip()
    unit = _find_unit(db, unit_text) if unit_text else None
    if unit_text and unit is None:
        return {"error": f"Không có đơn vị \"{unit_text}\"; đơn vị gốc của \"{attr['name']}\" là {attr['unit_name'] or 'số đếm, không đơn vị'}."}
    return AttributeFilter(attribute_id=attr["id"], kind="num_between", min=low, max=high, unit_id=unit.id if unit else None)


def build_attribute_condition(db: Session, attributes: list[dict], entry: dict) -> AttributeFilter | dict:
    """Một điều kiện nói bằng tên thành `AttributeFilter`; không hiểu được thì trả dict có `error`."""
    name = cut(entry.get("attribute"), NAME_MAX_LEN)
    hits = match_names(attributes, name, "name")
    if len(hits) != 1:
        return build_unknown_name_error("thuộc tính", name, [a["name"] for a in hits or attributes])
    attr, value = hits[0], cut(entry.get("value"), NAME_MAX_LEN)
    if attr["data_type"] == AttributeDataType.NUMBER:
        return _number_condition(db, attr, entry)
    if attr["data_type"] == AttributeDataType.CHOICE:
        options = _match_options(attr["options"], value)
        if not options:
            return build_unknown_name_error(f"lựa chọn của {attr['name']}", value, [o["label"] for o in attr["options"]])
        return AttributeFilter(attribute_id=attr["id"], kind="option_in", option_ids=[o["id"] for o in options][:300])
    if attr["data_type"] == AttributeDataType.BOOLEAN:
        key = normalize_name_key(value)
        if key not in YES_WORDS | NO_WORDS:
            return {"error": f"Thuộc tính \"{attr['name']}\" chỉ nhận Có hoặc Không."}
        return AttributeFilter(attribute_id=attr["id"], kind="bool", state="yes" if key in YES_WORDS else "no")
    return {"error": f"Thuộc tính \"{attr['name']}\" là chữ tự do, không tìm mã theo nó được."}

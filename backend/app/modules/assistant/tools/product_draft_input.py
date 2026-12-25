"""Đổi lời mô tả một mã hàng (tên loại mã, phân loại, đơn vị, thương hiệu, thuộc tính nói bằng TÊN) về đúng danh mục, cho công cụ
`draft_product` (duoc-CR-902).

Không khớp, hoặc khớp nhiều hơn một dòng danh mục, thì ném `DraftProblem` kèm câu hỏi lại: KHÔNG tự chọn hộ, KHÔNG tự thêm danh mục.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter

from sqlalchemy.orm import Session

from app.core.product_codes import ITEM_ROLE_LABELS, AttributeDataType, ItemRole
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.catalog.name_key import normalize_name_key
from app.modules.product.model import Product, ProductBrand
from app.modules.product_attribute.schema import AttributeValueInput

from .product_attribute_filter_input import (MAX_NAMES, NAME_MAX_LEN, NO_WORDS, NUMBER_WITH_UNIT, YES_WORDS, find_unit,
                                              match_names, match_options)
from .product_spec_common import cut, fmt_exact, to_decimal

ROLE_NAMES = {"vat_tu_bao_bi": ItemRole.PACKAGING, "nguyen_lieu": ItemRole.MATERIAL, "ban_thanh_pham": ItemRole.SEMI_FINISHED,
              "thanh_pham": ItemRole.FINISHED, "phi_dich_vu": ItemRole.FEE_SERVICE}
NAMES_IN_QUESTION = 12
GUESS_MIN_SAMPLES = 3            # ít hơn ba mã cùng phân loại thì chưa đủ căn cứ để đoán
GUESS_MIN_SHARE = 0.8
#  *1.000 ml* đọc được hai kiểu (một nghìn, hoặc một): hỏi lại, đừng lưu nhầm một nghìn lần.
AMBIGUOUS_THOUSANDS = re.compile(r"^\s*[1-9]\d{0,2}(\.\d{3})+(?!\d)")

HEADER_WITH_UNIT = re.compile(r"^\s*(.+?)\s*\(([^()]+)\)\s*$")


class DraftProblem(Exception):
    """Chưa soạn được; nội dung là câu tiếng Việt đọc thẳng cho người dùng."""


def _join_names(names: list[str]) -> str:
    more = len(names) - NAMES_IN_QUESTION
    return ", ".join(names[:NAMES_IN_QUESTION]) + (f" và {more} tên khác" if more > 0 else "")


def _keep_accents(text: str) -> str:
    return unicodedata.normalize("NFC", " ".join(str(text or "").split())).lower()


def pick_one(rows: list[dict], wanted: str, what: str, field: str = "name") -> dict:
    """Đúng một dòng khớp tên (bỏ dấu, hoa thường). Khớp nhiều hay không khớp thì hỏi lại kèm các tên đúng."""
    hits = match_names(rows, wanted, field)
    if len(hits) > 1:
        #  Bỏ dấu thì *Cổ* khớp cả *Cổ chai* lẫn *Có ganty*: người dùng gõ có dấu thì ưu tiên dòng khớp đúng dấu.
        hits = [r for r in hits if _keep_accents(wanted) in _keep_accents(r[field])] or hits
    if len(hits) == 1:
        return hits[0]
    names = [r[field] for r in hits or rows]
    if hits:
        raise DraftProblem(f"Có nhiều {what} khớp \"{cut(wanted, NAME_MAX_LEN)}\": {_join_names(names)}. Bạn chọn cái nào?")
    raise DraftProblem(f"Danh mục không có {what} \"{cut(wanted, NAME_MAX_LEN)}\". Đang có: {_join_names(names)}.")


def find_role(text: str) -> ItemRole | None:
    """Loại mã theo khóa của công cụ hoặc theo nhãn trên màn; trống là chưa nói."""
    key = normalize_name_key(text)
    if not key:
        return None
    if (role := ROLE_NAMES.get(key.replace(" ", "_"))) is not None:
        return role
    by_label = {normalize_name_key(label): role for role, label in ITEM_ROLE_LABELS.items() if role != ItemRole.UNCLASSIFIED}
    if key in by_label:
        return by_label[key]
    raise DraftProblem(f"Không có loại mã \"{cut(text, NAME_MAX_LEN)}\". Loại mã là một trong: "
                       + ", ".join(ITEM_ROLE_LABELS[r] for r in ROLE_NAMES.values()) + ".")


def find_group(db: Session, text: str) -> dict | None:
    if not text:
        return None
    rows = [{"id": g.id, "name": g.name, "code": g.code} for g in
            db.query(ItemGroup).filter(ItemGroup.is_active.is_(True)).order_by(ItemGroup.name)]
    by_code = [r for r in rows if normalize_name_key(r["code"]) == normalize_name_key(text)]
    return by_code[0] if by_code else pick_one(rows, text, "phân loại hàng")


def find_brand(db: Session, text: str) -> dict | None:
    if not text:
        return None
    rows = [{"id": b.id, "name": b.name, "code": b.code} for b in db.query(ProductBrand).order_by(ProductBrand.name)]
    by_code = [r for r in rows if normalize_name_key(r["code"]) == normalize_name_key(text)]
    return by_code[0] if by_code else pick_one(rows, text, "thương hiệu")


def find_active_unit(db: Session, text: str) -> Unit | None:
    if not text:
        return None
    unit = find_unit(db, text)
    if unit is None or not unit.is_active:
        names = [n for (n,) in db.query(Unit.name).filter(Unit.is_active.is_(True)).order_by(Unit.id)]
        raise DraftProblem(f"Danh mục không có đơn vị \"{cut(text, NAME_MAX_LEN)}\". Đang có: {_join_names(names)}.")
    return unit


def guess_from_group(db: Session, group_name: str, column) -> object | None:
    """Giá trị mà gần như mọi mã cùng phân loại đang dùng (từ 80%), để khỏi hỏi điều hiển nhiên. Lẫn lộn thì None.

    Phân loại mới chưa có mã nào (*Nắp Hdpe*) thì nhìn cả họ theo chữ đầu (*Nắp*, *Nắp ...*)."""
    family = get_group_family(group_name)
    for scope in (Product.item_group == group_name, (Product.item_group == family) | Product.item_group.startswith(f"{family} ", autoescape=True)):
        values = [v for (v,) in db.query(column).filter(scope) if v]
        if len(values) >= GUESS_MIN_SAMPLES:
            value, count = Counter(values).most_common(1)[0]
            return value if count >= GUESS_MIN_SHARE * len(values) else None
    return None


def get_group_family(group_name: str) -> str:
    """Chữ đầu của tên phân loại: *Nắp Hdpe* thuộc họ *Nắp*."""
    return (group_name.split() or [""])[0]


def _number_input(db: Session, attr: dict, entry: dict) -> tuple[AttributeValueInput, str]:
    raw = entry.get("value")
    text = fmt_exact(raw).replace(".", ",") if isinstance(raw, (int, float)) and not isinstance(raw, bool) else cut(raw, NAME_MAX_LEN)
    if AMBIGUOUS_THOUSANDS.match(text):
        raise DraftProblem(f"\"{attr['name']}\" ghi \"{text}\" đọc được hai kiểu. Bạn cho lại số không có dấu chấm (ví dụ 1000 hoặc 1).")
    hit = NUMBER_WITH_UNIT.match(text)
    number = to_decimal(hit.group(1).replace(",", ".")) if hit else None
    if hit is None or number is None:
        raise DraftProblem(f"\"{attr['name']}\" là số, không hiểu \"{text}\". Ví dụ đúng: 500 {attr['unit_name']}".rstrip() + ".")
    unit_text = cut(entry.get("unit"), NAME_MAX_LEN) or hit.group(2).strip()
    unit = find_active_unit(db, unit_text)
    shown = f"{fmt_exact(number).replace('.', ',')} {unit.name if unit else attr['unit_name']}".strip()
    return AttributeValueInput(attribute_id=attr["id"], value=float(number), unit_id=unit.id if unit else None), shown


def _choice_input(attr: dict, wanted: str) -> tuple[AttributeValueInput, str]:
    options = [o for o in attr["options"] if o["is_active"]]
    key = normalize_name_key(wanted)
    hits = [o for o in options if normalize_name_key(o["label"]) == key] or match_options(options, wanted)
    if len(hits) != 1:
        names = _join_names([o["label"] for o in hits or options][:MAX_NAMES])
        lead = f"\"{attr['name']}\" có nhiều lựa chọn khớp \"{wanted}\"" if hits else f"\"{attr['name']}\" không có lựa chọn \"{wanted}\""
        raise DraftProblem(f"{lead}: {names}. Bạn chọn cái nào?")
    return AttributeValueInput(attribute_id=attr["id"], option_id=hits[0]["id"]), hits[0]["label"]


def _split_unit_from_header(attributes: list[dict], entry: dict) -> dict:
    """Tiêu đề cột kèm đơn vị, *Trọng lượng (Kg)*: tách đơn vị ra khỏi tên. Ô ghi sẵn đơn vị thì theo ô (duoc-CR-905)."""
    name = cut(entry.get("attribute"), NAME_MAX_LEN)
    hit = HEADER_WITH_UNIT.match(name)
    if hit is None or match_names(attributes, name, "name"):
        return entry
    number = NUMBER_WITH_UNIT.match(cut(entry.get("value"), NAME_MAX_LEN))
    has_unit = bool(cut(entry.get("unit"), NAME_MAX_LEN) or (number and number.group(2).strip()))
    return {**entry, "attribute": hit.group(1)} | ({} if has_unit else {"unit": hit.group(2).strip()})


def build_attribute_value(db: Session, attributes: list[dict], entry: dict) -> tuple[AttributeValueInput, dict]:
    """Một thuộc tính nói bằng tên thành phần tử lưu được, kèm bản `{attribute, value}` đã chuẩn tên để soạn lại ra đúng kết quả cũ."""
    entry = _split_unit_from_header(attributes, entry)
    attr = pick_one(attributes, cut(entry.get("attribute"), NAME_MAX_LEN), "thuộc tính")
    value = cut(entry.get("value"), NAME_MAX_LEN)
    if not value:
        raise DraftProblem(f"Thiếu giá trị của \"{attr['name']}\".")
    if attr["data_type"] == AttributeDataType.NUMBER:
        item, shown = _number_input(db, attr, entry)
    elif attr["data_type"] == AttributeDataType.CHOICE:
        item, shown = _choice_input(attr, value)
    elif attr["data_type"] == AttributeDataType.BOOLEAN:
        key = normalize_name_key(value)
        if key not in YES_WORDS | NO_WORDS:
            raise DraftProblem(f"\"{attr['name']}\" chỉ nhận Có hoặc Không.")
        shown = "Có" if key in YES_WORDS else "Không"
        item = AttributeValueInput(attribute_id=attr["id"], value=key in YES_WORDS)
    else:
        shown, item = value, AttributeValueInput(attribute_id=attr["id"], value=value)
    return item, {"attribute": attr["name"], "value": shown}

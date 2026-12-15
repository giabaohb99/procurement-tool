"""Chuyển dòng sheet pháp lý thành MỤC GHI (tên, hồ sơ, bên, giấy, phạm vi) cho bộ ghi (duoc-CR-822, phase 01 mục 2.3). Thuần, không đụng DB.

Cùng luật với `planner_legal*.py` (khóa tên, khóa hồ sơ, độ dài, ô lỗi là ô thiếu); khác ở chỗ dựng giá trị cụ thể. Chữ tự do không vào
được cột mã (hình thức sở hữu lạ, link không phải đường dẫn...) vào GHI CHÚ của hồ sơ / giấy, không mất.
"""
from collections import Counter
from dataclasses import dataclass, field
from datetime import date

from app.modules.catalog.name_key import normalize_name_key

from .cell_values import clean_text, is_placeholder, parse_date, split_parties
from .planner_legal import INGREDIENT_MAX, NAME_MAX, URL_MAX, name_code, record_ref
from .planner_legal_children import DOC_BLOCKS, DOC_NO_MAX, PARTY_FIELDS, PARTY_MAX
from .source_rows import SourceRow
from .value_mapping import ValueMapping

NOTE_MAX = 500
DOC_TYPES = {"auth": 1, "reg": 2, "cert": 3, "decl": 4, "notice": 5}
PARTY_ROLES = {"lessor": 1, "lessee": 2, "reg_party": 3}
MIN_DATE, MAX_DATE = date(1950, 1, 1), date(2100, 12, 31)    # đúng dải của schema giấy tờ


@dataclass
class NameItem:
    key: str
    raw_name: str
    code: str
    category: int
    ingredient: str


@dataclass
class DocItem:
    doc_type: int
    doc_no: str = ""
    issued_date: date | None = None
    valid_from: date | None = None
    valid_to: date | None = None
    is_perpetual: bool = False
    note: str = ""


@dataclass
class RecordItem:
    key: str
    row_no: int
    ref: str
    biz_status: int = 1
    ownership_type: int = 0
    supply_mode: int = 0
    invoice_company_text: str = ""
    document_url: str = ""
    note: str = ""
    parties: list[tuple[int, str]] = field(default_factory=list)
    documents: list[DocItem] = field(default_factory=list)
    scopes: list[tuple[str, str]] = field(default_factory=list)      # (chữ nơi gia công, chữ quan hệ)


def _usable(row: SourceRow, fname: str) -> str:
    """Chữ dùng được của trường: rỗng khi ô thiếu, ô lỗi công thức hoặc chữ giữ chỗ."""
    if fname in row.errors:
        return ""
    text = row.text(fname)
    return "" if is_placeholder(text) else text


def _category(row: SourceRow, mapping: ValueMapping) -> int:
    text = _usable(row, "category")
    value = mapping.lookup("legal_category", text) if text else None
    return int(value) if value is not None else 9


def build_name(row: SourceRow, key: str, mapping: ValueMapping) -> NameItem:
    ingredient = row.text("formula")
    return NameItem(key, row.text("name"), name_code(key), _category(row, mapping), "" if len(ingredient) > INGREDIENT_MAX else ingredient)


def _coded(row: SourceRow, fname: str, block: str, mapping: ValueMapping, label: str, notes: list[str], default: int) -> int:
    text = _usable(row, fname)
    if not text:
        return default
    value = mapping.lookup(block, text)
    if value is None:
        notes.append(f"{label}: {text}")
        return default
    return int(value)


def _document(row: SourceRow, block: str, no_field: str, date_fields: tuple[str, ...]) -> DocItem | None:
    doc = DocItem(DOC_TYPES[block])
    no_text = _usable(row, no_field)
    doc.doc_no = "" if len(no_text) > DOC_NO_MAX else no_text
    has_date, values, notes = False, [], []
    for fname in date_fields:
        if fname in row.errors:
            has_date = True
            values.append(None)
            continue
        if fname not in row.raw:
            values.append(None)
            continue
        parsed, state = parse_date(row.raw[fname])
        has_date = has_date or state != "blank"
        if state == "perpetual":
            doc.is_perpetual = True
        if state == "bad" or (parsed is not None and not MIN_DATE <= parsed <= MAX_DATE):
            notes.append(f"{fname}: {clean_text(row.raw[fname])[0][:40]}")
            parsed = None
        values.append(parsed if state == "ok" else None)
    if not (no_text or has_date):
        return None
    if block in ("cert", "decl"):
        doc.issued_date = values[0] if values else None
    else:
        doc.valid_from, doc.valid_to = (values + [None, None])[:2]
    if doc.valid_from and doc.valid_to and doc.valid_to < doc.valid_from:
        notes.append(f"ngày hết hạn trước ngày hiệu lực: {doc.valid_to.isoformat()}")
        doc.valid_to = None
    doc.note = "; ".join(notes)[:NOTE_MAX]
    return doc


def build_record(row: SourceRow, key: str, ref: str, mapping: ValueMapping) -> RecordItem:
    notes: list[str] = []
    item = RecordItem(key, row.row_no, ref)
    item.biz_status = _coded(row, "biz_text", "biz_text", mapping, "Tình trạng", notes, 1)
    item.ownership_type = _coded(row, "ownership", "ownership", mapping, "Hình thức sở hữu", notes, 0)
    item.supply_mode = _coded(row, "supply", "supply_mode", mapping, "Cách có hàng", notes, 0)
    item.invoice_company_text = _usable(row, "invoice_company")
    link = _usable(row, "link")
    if link and len(link) <= URL_MAX and link.lower().startswith(("http://", "https://")):
        item.document_url = link
    elif link and len(link) <= URL_MAX:
        notes.append(f"Link: {link}")
    for fname in PARTY_FIELDS:
        if fname in row.errors or fname not in row.raw:
            continue
        item.parties += [(PARTY_ROLES[fname], p) for p in split_parties(str(row.raw[fname])) if len(p) <= PARTY_MAX]
    for block, no_field, date_fields in DOC_BLOCKS:
        doc = _document(row, block, no_field, date_fields)
        if doc is not None:
            item.documents.append(doc)
    for i in (1, 2, 3):
        text = _usable(row, f"ncc{i}")
        if text:
            item.scopes.append((text, row.text(f"rel{i}")))
    item.note = "; ".join(notes)[:NOTE_MAX]
    return item


def build_legal_items(rows: list[SourceRow], mapping: ValueMapping) -> tuple[dict[str, NameItem], list[RecordItem], Counter]:
    """(tên theo khóa, hồ sơ theo thứ tự dòng, số dòng nguồn mỗi tên). Dòng không có tên dùng được bị bỏ (kế hoạch đã ghi L19 / L21 / L13)."""
    names: dict[str, NameItem] = {}
    records: list[RecordItem] = []
    ordinals: Counter = Counter()
    per_name: Counter = Counter()
    usable: list[tuple[SourceRow, str]] = []
    for row in rows:
        name = "" if "name" in row.errors else row.text("name")
        if not name or is_placeholder(name) or len(name) > NAME_MAX:
            continue
        key = normalize_name_key(name)
        usable.append((row, key))
        per_name[key] += 1
    for row, key in usable:
        if key not in names:
            names[key] = build_name(row, key, mapping)
        reg_no = row.text("reg_no")
        ref = record_ref(key, reg_no, ordinals[(key, reg_no)])
        ordinals[(key, reg_no)] += 1
        records.append(build_record(row, key, ref, mapping))
    return names, records, per_name

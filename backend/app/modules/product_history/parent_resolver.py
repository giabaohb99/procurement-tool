"""Quy dòng thay đổi của bảng con về ĐÚNG đối tượng đang xem (duoc-CR-816, quyết 5).

Vì sao cần: dòng thay đổi (`tab_change_log`) chỉ nối với dòng hành động qua `request_id`, mà một lượt gọi có thể chạm nhiều đối tượng
(`PUT /api/products/legal-name` gắn tên cho ba mã, lưu tính chất nhiều mã, duyệt cặp mã hàng loạt). Lấy theo `request_id` thôi thì lịch sử
mã A kéo theo dòng con của mã B. Luật quy về cha:

* bảng chính: giữ dòng `row_id = id` của đối tượng;
* bảng con, thêm (`op = 1`) và xóa (`op = 3`): đọc khóa cha trong `snapshot_json` (các cột khóa cha KHÔNG nằm trong cột bị che, bài canh kiểm);
* bảng con, sửa (`op = 2`): chỉ có `row_id`, nên giữ khi `row_id` thuộc tập id con HIỆN CÓ của cha, hoặc đã học được từ dòng thêm / xóa của
  cùng lô (dòng con đã bị xóa sau đó mà lượt thêm hay xóa có trong lô);
* bảng cháu (bên, giấy, phạm vi của hồ sơ pháp lý): cha là hồ sơ, hồ sơ đã quy về tên;
* dòng sửa của dòng con đã bị xóa về sau mà dòng thêm / xóa nằm ở TRANG KHÁC (ngoài lô): một câu tra `tab_change_log` theo
  `(bảng con, row_id)` không giới hạn theo `request_id`, đọc khóa cha trong chụp JSON của dòng thêm / xóa đó;
* không quy được thì BỎ (thà thiếu còn hơn lẫn dữ liệu đối tượng khác).

Số truy vấn cố định, không tăng theo số dòng: mỗi bảng con tầng một một câu lấy id hiện có; các bảng cháu gộp một câu `UNION ALL`; mỗi
bảng con thêm tối đa một câu tra dòng thêm / xóa cũ (chỉ khi còn dòng sửa chưa quy được). Chỉ chạy khi trong lô thật sự có dòng của bảng đó.
"""
import json
from dataclasses import dataclass

from sqlalchemy import literal, select, union_all
from sqlalchemy.orm import Session

from app.core.logging_codes import CHANGE_OP_UPDATE
from app.modules.bom.model import Bom, BomFee, BomLine
from app.modules.change_log.model import ChangeLog
from app.modules.legal_name.model import LegalDocument, LegalName, LegalRecord, LegalRecordParty, LegalRecordScope
from app.modules.product.model import Product
from app.modules.product_attribute.model import AttributeValue
from app.modules.product_supplier_code.model import ProductSupplierCode


@dataclass(frozen=True)
class ChildSpec:
    table: str
    model: type
    parent_col: str                                   # cột khóa cha: ở model và trong `snapshot_json`
    via: str | None = None                            # None: cha là chính đối tượng; ngược lại: bảng con tầng một chứa cha
    fixed: tuple[tuple[str, int], ...] = ()           # cột cố định khi xét (vd `source_type = 1`)


@dataclass(frozen=True)
class HistorySpec:
    name: str                                         # `product` | `bom` | `legal_name`
    perm_entity: str                                  # khóa quyền đọc đối tượng
    model: type
    main_table: str
    children: tuple[ChildSpec, ...]


SPECS: dict[str, HistorySpec] = {
    "product": HistorySpec("product", "product", Product, "tab_product", (
        ChildSpec("tab_attribute_value", AttributeValue, "source_id", fixed=(("source_type", 1),)),
        ChildSpec("tab_product_supplier_code", ProductSupplierCode, "product_id"),
    )),
    "bom": HistorySpec("bom", "bom", Bom, "tab_bom", (
        ChildSpec("tab_bom_line", BomLine, "bom_id"),
        ChildSpec("tab_bom_fee", BomFee, "bom_id"),       # duoc-CR-876; giá trị chỉ hiện khi có `bom_cost.read`
    )),
    "legal_name": HistorySpec("legal_name", "legal_name", LegalName, "tab_legal_name", (
        ChildSpec("tab_legal_record", LegalRecord, "legal_name_id"),
        ChildSpec("tab_legal_record_party", LegalRecordParty, "legal_record_id", via="tab_legal_record"),
        ChildSpec("tab_legal_document", LegalDocument, "legal_record_id", via="tab_legal_record"),
        ChildSpec("tab_legal_record_scope", LegalRecordScope, "legal_record_id", via="tab_legal_record"),
    )),
}


def all_tables(spec: HistorySpec) -> list[str]:
    return [spec.main_table, *(c.table for c in spec.children)]


def _snapshot(row: ChangeLog) -> dict:
    snap = row.snapshot_json
    if isinstance(snap, str):
        try:
            snap = json.loads(snap)
        except ValueError:
            return {}
    return snap if isinstance(snap, dict) else {}


def _int_or_none(value) -> int | None:
    try:
        return int(str(value))
    except (TypeError, ValueError):
        return None


def _snapshot_parent_ok(row: ChangeLog, child: ChildSpec, valid_parents: set[int]) -> bool:
    """Dòng thêm / xóa: khóa cha trong chụp JSON thuộc tập cha hợp lệ, và các cột cố định khớp."""
    snap = _snapshot(row)
    if _int_or_none(snap.get(child.parent_col)) not in valid_parents:
        return False
    return all(_int_or_none(snap.get(col)) == want for col, want in child.fixed)


def _current_ids(db: Session, child: ChildSpec, parent_ids: set[int]) -> set[int]:
    col = getattr(child.model, child.parent_col)
    conds = [col.in_(parent_ids), *(getattr(child.model, c) == v for c, v in child.fixed)]
    return set(db.scalars(select(child.model.id).where(*conds)))


def _current_grandchild_ids(db: Session, children: list[ChildSpec], record_ids: set[int]) -> dict[str, set[int]]:
    """Id hiện có của các bảng cháu theo tập hồ sơ: MỘT câu `UNION ALL`."""
    if not children or not record_ids:
        return {}
    parts = [select(literal(c.table).label("t"), c.model.id.label("i")).where(getattr(c.model, c.parent_col).in_(record_ids))
             for c in children]
    out: dict[str, set[int]] = {c.table: set() for c in children}
    for table, row_id in db.execute(union_all(*parts)):
        out[table].add(int(row_id))
    return out


def scope_changes(db: Session, spec: HistorySpec, object_id: int, changes: list[ChangeLog]) -> list[ChangeLog]:
    """Giữ đúng dòng thay đổi thuộc đối tượng `object_id`; thứ tự đầu vào giữ nguyên."""
    present = {c.table_name for c in changes}
    owned: dict[str, set[int]] = {c.table: set() for c in spec.children}
    level1 = [c for c in spec.children if c.via is None]
    level2 = [c for c in spec.children if c.via is not None]
    deep_needed = {c.table for c in level2 if c.table in present}
    for child in level1:
        if child.table in present or any(c.via == child.table for c in level2 if c.table in present):
            owned[child.table] |= _current_ids(db, child, {object_id})
        _learn(changes, child, {object_id}, owned)
        _learn_from_history(db, changes, child, {object_id}, owned)
    for via in {c.via for c in level2 if c.table in deep_needed}:
        records = owned[via]
        if not records:
            continue
        needed = [c for c in level2 if c.via == via and c.table in present]
        for table, ids in _current_grandchild_ids(db, needed, records).items():
            owned[table] |= ids
        for child in needed:
            _learn(changes, child, records, owned)
            _learn_from_history(db, changes, child, records, owned)
    kept = []
    for row in changes:
        if row.table_name == spec.main_table:
            if row.row_id == object_id:
                kept.append(row)
            continue
        child = next((c for c in spec.children if c.table == row.table_name), None)
        if child is None:
            continue
        if row.op == CHANGE_OP_UPDATE:
            if row.row_id in owned[child.table]:
                kept.append(row)
        else:
            valid = {object_id} if child.via is None else owned[child.via]
            if _snapshot_parent_ok(row, child, valid):
                kept.append(row)
    return kept


def _learn(changes: list[ChangeLog], child: ChildSpec, valid_parents: set[int], owned: dict[str, set[int]]) -> None:
    """Học id con từ dòng thêm / xóa trong lô có cha hợp lệ (để quy được dòng sửa của con đã bị xóa sau đó)."""
    for row in changes:
        if row.table_name == child.table and row.op != CHANGE_OP_UPDATE and _snapshot_parent_ok(row, child, valid_parents):
            owned[child.table].add(row.row_id)


MAX_PENDING_IDS = 5000


def _learn_from_history(db: Session, changes: list[ChangeLog], child: ChildSpec, valid_parents: set[int],
                        owned: dict[str, set[int]]) -> None:
    """Dòng sửa của dòng con chưa quy được (dòng con đã bị xóa, dòng thêm / xóa nằm ngoài lô): tra dòng thêm / xóa của cùng bảng con, MỘT câu."""
    pending = {r.row_id for r in changes if r.table_name == child.table and r.op == CHANGE_OP_UPDATE and r.row_id not in owned[child.table]}
    if not pending:
        return
    rows = db.execute(select(ChangeLog.row_id, ChangeLog.snapshot_json)
                      .where(ChangeLog.table_name == child.table, ChangeLog.row_id.in_(sorted(pending)[:MAX_PENDING_IDS]),
                             ChangeLog.op != CHANGE_OP_UPDATE))
    for row_id, snapshot in rows:
        fake = ChangeLog(row_id=row_id, snapshot_json=snapshot)
        if _snapshot_parent_ok(fake, child, valid_parents):
            owned[child.table].add(row_id)

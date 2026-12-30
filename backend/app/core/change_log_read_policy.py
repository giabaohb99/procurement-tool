"""Chính sách ĐỌC nhật ký thay đổi: che theo quyền của NGƯỜI XEM (duoc-CR-816, quyết 2, 3, 4).

Vì sao có tệp này: định mức sản phẩm (`tab_bom`, `tab_bom_line`) lưu giá trị thật trong `tab_change_log` để người có `bom.read`
xem được "đổi từ bao nhiêu sang bao nhiêu". Người thiếu `bom.read` (kể cả người có `change_log.read`) KHÔNG được thấy giá trị
công thức, nên MỌI đường trả giá trị nhật ký ra ngoài phải đi qua `mask_changes_for_viewer`, và mọi đường trả câu hành động
phải đi qua `audit_message_for_viewer`. Bài canh `test_san_pham_p6_canh_cr816.py` quét `app/` tìm đường đọc sót.

Ba loại gác (mỗi loại khai MỘT dòng ở bảng dưới, thêm gác mới chỉ thêm một dòng):

* `READ_GATED_COLUMNS`: cột nào của bảng nào bị che giá trị khi thiếu quyền (dòng thay đổi vẫn hiện: còn dấu "ai đổi dòng nào").
* `READ_GATED_TABLES`: cả dòng thay đổi của bảng bị bỏ khi thiếu quyền.
* `READ_GATED_ACTIONS`: câu của dòng hành động nhật ký (`tab_audit_log.message`) thành câu chung khi thiếu quyền.

Một cổng là một TẬP cặp `(khóa, hành động)`: giữ MỘT trong các cặp là qua.
"""
from __future__ import annotations

from typing import Iterable

Pair = tuple[str, str]
Gate = tuple[Pair, ...]

MASK_TOKEN = "***"
#  Lý do che, trả kèm dòng để giao diện nói đúng: thiếu quyền, hay giá trị vốn KHÔNG được lưu (dòng ghi lúc còn che lúc ghi).
REASON_NO_PERMISSION = "no_permission"
REASON_NOT_STORED = "not_stored"

_BOM_READ: Gate = (("bom", "read"),)
_FORMULA_READ: Gate = (("bom_formula", "read"),)      # mốc *xem đủ mọi loại*: dòng sửa không mang vai nên không tách được từng loại, đóng hết
_SUPPLIER_CODE_READ: Gate = (("product_supplier_code", "read"),)
_LEGAL_READ: Gate = (("legal_name", "read"),)
_PROCESSOR_READ: Gate = (("allowed_processor", "read"), ("legal_name", "write"))   # duoc-CR-939: nơi gia công trong hồ sơ pháp lý
_STOCK_VALUE_READ: Gate = (("stock_value", "read"),)   # bao-CR-810 D18: tiền phiếu kho
_PRODUCTION_PRICE_READ: Gate = (("production_price", "read"),)   # đơn giá gia công, tiền phải trả của đơn sản xuất

#  Bảng -> (cổng, tập cột bị che). Đúng tám cột P4 đã che lúc ghi và `tab_bom.density`.
READ_GATED_COLUMNS: dict[str, tuple[Gate, frozenset[str]]] = {
    "tab_bom_line": (_FORMULA_READ, frozenset({"qty", "loss_pct", "density", "component_id", "component_code",
                                           "component_text", "component_bom_id", "same_as_product_id", "note"})),
    "tab_bom": (_FORMULA_READ, frozenset({"density"})),
    "tab_stock_doc_line": (_STOCK_VALUE_READ, frozenset({"unit_cost", "amount", "expense_amount", "sale_price", "sale_amount"})),
    "tab_stock_doc": (_STOCK_VALUE_READ, frozenset({"extra_cost"})),
    "tab_legal_record_scope": (_PROCESSOR_READ, frozenset({"supplier_id", "relation_type", "note"})),
    "tab_legal_document": (_PROCESSOR_READ, frozenset({"supplier_id"})),
    #  Plan Sản xuất mục 11: người thiếu `production_price.read` không thấy số tiền ở bất kỳ đâu (rà của Agent 2, A1).
    "tab_production_order_line": (_PRODUCTION_PRICE_READ, frozenset({"unit_price"})),
    "tab_production_order": (_PRODUCTION_PRICE_READ, frozenset({"amount_payable", "amount_paid"})),
}

#  Bảng mà thiếu cổng thì BỎ cả dòng thay đổi (mã bên nhà cung cấp, tên nhà cung cấp nằm trong giá trị).
READ_GATED_TABLES: dict[str, Gate] = {
    "tab_product_supplier_code": _SUPPLIER_CODE_READ,
    "tab_waste_set": _BOM_READ,
    "tab_waste_set_item": _BOM_READ,
    "tab_bom_waste_item": _BOM_READ,
}

#  Hành động -> (cổng, câu chung thay cho câu gốc). `changed_fields` của dòng hành động vẫn giữ (chỉ là tên trường).
READ_GATED_ACTIONS: dict[str, tuple[Gate, str]] = {
    "product_supplier_code": (_SUPPLIER_CODE_READ, "Đổi mã theo nhà cung cấp (không đủ quyền xem chi tiết)"),
    "legal_change": (_LEGAL_READ, "Đổi hồ sơ pháp lý (không đủ quyền xem chi tiết)"),
}


#  Đầu câu -> (cổng, câu chung): dòng hành động thường (`update`) mà câu mang số tiền. Áp cả dòng đã ghi trước đây vì che lúc ĐỌC.
#  Đầu câu đủ riêng để không trúng phân hệ khác (`payable_service.set_price` ghi đúng khuôn này).
READ_GATED_MESSAGE_PREFIXES: dict[str, tuple[Gate, str]] = {
    "Đơn giá gia công dòng ": (_PRODUCTION_PRICE_READ, "Sửa đơn giá gia công (không đủ quyền xem số tiền)"),
}

#  Đoạn giữa câu -> (cổng, chữ thay): câu gộp nhiều thay đổi, chỉ che ĐOẠN mang số tiền, phần còn lại vẫn đọc được. Đoạn kéo tới
#  dấu `;` kế tiếp hoặc hết câu. Bản lưu đơn hàng sản xuất trước eca5d17bf ghi đơn giá kiểu
#  *Dòng 1 (SXA01): Đơn giá gia công: (trống) → 1.234; Dự trù nhãn: ...* (rà Agent 3, A1 29/12), câu đó còn trong nhật ký dev.
READ_GATED_MESSAGE_PARTS: dict[str, tuple[Gate, str]] = {
    "Đơn giá gia công: ": (_PRODUCTION_PRICE_READ, "Đơn giá gia công: (không đủ quyền xem số tiền)"),
}


def _all_pairs() -> frozenset[Pair]:
    pairs: set[Pair] = set()
    for gate, _cols in READ_GATED_COLUMNS.values():
        pairs.update(gate)
    for gate in READ_GATED_TABLES.values():
        pairs.update(gate)
    for gate, _msg in READ_GATED_ACTIONS.values():
        pairs.update(gate)
    for gate, _msg in READ_GATED_MESSAGE_PREFIXES.values():
        pairs.update(gate)
    for gate, _msg in READ_GATED_MESSAGE_PARTS.values():
        pairs.update(gate)
    return frozenset(pairs)


#  Hợp mọi cặp quyền ở ba bảng trên — sinh tự động, khỏi khai hai nơi.
REQUIRED_PAIRS: frozenset[Pair] = _all_pairs()


def viewer_gates(db, user) -> frozenset[Pair]:
    """Các cặp quyền trong `REQUIRED_PAIRS` mà người xem giữ. `user = None` -> rỗng (đóng hết)."""
    if user is None:
        return frozenset()
    from app.core.auth import user_has_permission

    held = frozenset(p for p in REQUIRED_PAIRS if user_has_permission(db, user, p[0], p[1]))
    #  Phạm vi định mức theo người lập (duoc-CR-933) mà một dòng nhật ký không cho biết bản của ai: ở màn chung chỉ mở cho người xem
    #  được của mọi người. Lịch sử của MỘT bản thì mở lại theo đúng bản đó (`open_bom_gates`).
    if held & {*_BOM_READ, *_FORMULA_READ}:
        from app.modules.bom.content_access import resolve_access

        access = resolve_access(db, user)
        if access.bom_condition() is not None:
            held -= set(_BOM_READ)
        if not access.sees_all:
            held -= set(_FORMULA_READ)
    return held


def open_bom_gates(gates: frozenset[Pair], *, visible: bool, everything: bool) -> frozenset[Pair]:
    """Cổng khi xem lịch sử của MỘT bản định mức: `visible` mở được bản, `everything` xem được mọi loại nội dung của nó."""
    gates = gates - {*_BOM_READ, *_FORMULA_READ}
    return gates | set(_BOM_READ if visible else ()) | set(_FORMULA_READ if everything else ())


def viewer_gates_of(db, viewer) -> frozenset[Pair]:
    """Như `viewer_gates` nhưng nhận `viewer = (user, profile)` hay `None` của Nhật ký hệ thống."""
    if not viewer:
        return frozenset()
    return viewer_gates(db, viewer[0])


def _passes(gate: Gate, gates: frozenset[Pair]) -> bool:
    return any(p in gates for p in gate)


def audit_message_for_viewer(action: str | None, message: str | None, gates: frozenset[Pair]) -> str:
    """Câu hành động đã che theo người xem: câu gốc, hoặc câu chung khi thiếu cổng. Không phụ thuộc tên khóa."""
    rule = READ_GATED_ACTIONS.get(action or "")
    if rule is not None and not _passes(rule[0], gates):
        return rule[1]
    for prefix, (gate, generic) in READ_GATED_MESSAGE_PREFIXES.items():
        if (message or "").startswith(prefix) and not _passes(gate, gates):
            return generic
    text = message or ""
    for part, (gate, replacement) in READ_GATED_MESSAGE_PARTS.items():
        if part in text and not _passes(gate, gates):
            text = _mask_parts(text, part, replacement)
    return text


def _mask_parts(text: str, part: str, replacement: str) -> str:
    """Thay mọi đoạn bắt đầu bằng `part`, kéo tới dấu `;` kế tiếp (hoặc hết câu), bằng `replacement`."""
    out, start = [], 0
    while True:
        i = text.find(part, start)
        if i < 0:
            out.append(text[start:])
            return "".join(out)
        end = text.find(";", i)
        out.append(text[start:i])
        out.append(replacement)
        if end < 0:
            return "".join(out)
        start = end


def blocked_message_prefixes(gates: frozenset[Pair]) -> list[str]:
    """Đầu câu mà người này KHÔNG được đọc (loại khỏi ô tìm theo nội dung câu, như `blocked_actions`)."""
    return [p for p, (gate, _m) in READ_GATED_MESSAGE_PREFIXES.items() if not _passes(gate, gates)]


def price_message_patterns() -> list[str]:
    """Mẫu LIKE của mọi câu mang đơn giá gia công (đầu câu, đoạn giữa câu): Sản xuất loại khỏi ô tìm theo phạm vi công ty."""
    return ([f"{p}%" for p, (gate, _m) in READ_GATED_MESSAGE_PREFIXES.items() if gate == _PRODUCTION_PRICE_READ]
            + [f"%{p}%" for p, (gate, _m) in READ_GATED_MESSAGE_PARTS.items() if gate == _PRODUCTION_PRICE_READ])


def blocked_message_parts(gates: frozenset[Pair]) -> list[str]:
    """Đoạn giữa câu mà người này KHÔNG được đọc: câu chứa đoạn đó loại khỏi ô tìm theo nội dung (tìm số tiền ra dòng = lộ)."""
    return [p for p, (gate, _m) in READ_GATED_MESSAGE_PARTS.items() if not _passes(gate, gates)]


def blocked_actions(gates: frozenset[Pair]) -> set[str]:
    """Hành động mà người này KHÔNG được đọc câu (dùng loại khỏi ô tìm theo nội dung câu)."""
    return {a for a, (gate, _m) in READ_GATED_ACTIONS.items() if not _passes(gate, gates)}


def mask_change_row(row: dict, gates: frozenset[Pair]) -> dict | None:
    """Che một dòng thay đổi đã `serialize_change`. Trả bản đã che (sao chép), hoặc `None` = bỏ dòng.

    `op = 2`: cột gác thiếu quyền -> `before_value = after_value = None`, `is_masked = True`, `mask_reason = no_permission`.
    `op = 1, 3`: khóa gác trong `snapshot_json` thành `"***"`. Dòng đã `is_masked` sẵn (ghi từ P4 tới P6) mang `not_stored`
    để người CÓ quyền không bị báo nhầm là thiếu quyền.
    """
    table = row.get("table_name") or ""
    gate = READ_GATED_TABLES.get(table)
    if gate is not None and not _passes(gate, gates):
        return None
    out = dict(row)
    out["mask_reason"] = REASON_NOT_STORED if row.get("is_masked") else None
    col_rule = READ_GATED_COLUMNS.get(table)
    if col_rule is None:
        return out
    col_gate, columns = col_rule
    allowed = _passes(col_gate, gates)
    op = row.get("op")
    if op == 2:
        #  Dòng đã `is_masked` sẵn (giá trị vốn KHÔNG lưu, ghi lúc còn che lúc ghi) giữ `not_stored` cho mọi người xem.
        if (row.get("field") or "") in columns and not allowed and not row.get("is_masked"):
            out.update(before_value=None, after_value=None, is_masked=True, mask_reason=REASON_NO_PERMISSION)
        return out
    snap = row.get("snapshot_json")
    if isinstance(snap, dict):
        if not allowed:
            hit = [c for c in columns if c in snap and snap[c] != MASK_TOKEN]
            if hit:
                out["snapshot_json"] = {**snap, **dict.fromkeys(hit, MASK_TOKEN)}
                out.update(is_masked=True, mask_reason=REASON_NO_PERMISSION)
        elif any(snap.get(c) == MASK_TOKEN for c in columns):
            out["mask_reason"] = REASON_NOT_STORED
    return out


def mask_changes_for_viewer(rows: Iterable[dict], gates: frozenset[Pair]) -> list[dict]:
    """Che cả danh sách dòng thay đổi (đã `serialize_change`), bỏ dòng bị gác nguyên bảng."""
    out = []
    for r in rows:
        m = mask_change_row(r, gates)
        if m is not None:
            out.append(m)
    return out

"""Che đơn giá gia công ở lịch sử THEO PHẠM VI CÔNG TY của khóa `production_price` (A1 chốt 29/12, làm 30/12).

Cổng che chung (`core.change_log_read_policy.viewer_gates`) chỉ biết người xem CÓ cặp quyền (`production_price`, `read`) hay không.
Người có quyền giá chỉ ở công ty 1 vẫn đọc được câu giá của đơn công ty 2. Tệp này là NHÁNH RIÊNG cho Sản xuất, chỉ hai nơi đọc
lịch sử gọi (`audit.controller`, `system_log.service`): với dòng của đơn ngoài phạm vi giá thì bỏ cặp giá khỏi `gates` của riêng
dòng đó, nên hàm che chung tự che như với người không có quyền. Hàm che chung và các phân hệ khác không đổi.

Chi phí: không có quyền giá, hoặc phạm vi giá phủ toàn bộ, hoặc trang không có dòng Sản xuất thì KHÔNG thêm câu nào. Ngược lại
thêm một câu đọc id đơn trong phạm vi (cộng một câu tra đơn của dòng đơn khi có dòng thay đổi `tab_production_order_line`).
"""
from sqlalchemy.orm import Session

PRICE_PAIR = ("production_price", "read")
ORDER_ENTITY = "production_order"
ORDER_TABLE = "tab_production_order"
LINE_TABLE = "tab_production_order_line"


def limited_scope(db: Session, user):
    """Điều kiện phạm vi đọc giá trên `ProductionOrder` khi người xem có quyền giá nhưng KHÔNG phủ toàn bộ; ngược lại `None`
    (không có quyền thì cổng chung đã che hết; phạm vi toàn bộ thì thấy hết). Không chạy câu nào."""
    if user is None:
        return None
    from app.core.auth import get_perm_profile, user_has_permission
    from app.core.scoping import scope_condition

    from .model import ProductionOrder

    if not user_has_permission(db, user, *PRICE_PAIR):
        return None
    return scope_condition(ProductionOrder, PRICE_PAIR[0], user, get_perm_profile(db, user), PRICE_PAIR[1])


def hidden_orders(db: Session, user, order_ids) -> set[int]:
    """Id đơn trong `order_ids` nằm NGOÀI phạm vi giá của người xem (rỗng khi không áp dụng). Tối đa một câu."""
    ids = {int(i) for i in order_ids if i}
    if not ids:
        return set()
    cond = limited_scope(db, user)
    if cond is None:
        return set()
    from .model import ProductionOrder

    visible = {r[0] for r in db.query(ProductionOrder.id).filter(ProductionOrder.id.in_(ids), cond)}
    return ids - visible


def orders_of_lines(db: Session, line_ids) -> dict[int, int]:
    """Dòng đơn -> đơn, một câu (dòng thay đổi `unit_price` ghi theo id dòng đơn)."""
    ids = {int(i) for i in line_ids if i}
    if not ids:
        return {}
    from .model import ProductionOrderLine

    return dict(db.query(ProductionOrderLine.id, ProductionOrderLine.order_id).filter(ProductionOrderLine.id.in_(ids)))


def gates_for(gates: frozenset, hidden: set[int], entity: str | None, entity_id: int | None) -> frozenset:
    """`gates` của một dòng nhật ký: đơn ngoài phạm vi giá thì bỏ cặp giá (hàm che chung che như người không có quyền)."""
    if hidden and entity == ORDER_ENTITY and entity_id in hidden:
        return gates - {PRICE_PAIR}
    return gates


def audit_hidden(db: Session, user, audits) -> set[int]:
    """Đơn ngoài phạm vi giá trong một trang dòng hành động (`tab_audit_log`)."""
    if limited_scope(db, user) is None:
        return set()
    return hidden_orders(db, user, [a.entity_id for a in audits if a is not None and a.entity == ORDER_ENTITY])


def mask_changes(db: Session, user, rows: list[dict], gates: frozenset) -> list[dict]:
    """Che dòng thay đổi (dict đã dựng ở `system_log`) của đơn ngoài phạm vi giá, dùng hàm che chung với `gates` đã bỏ cặp giá.
    Không áp dụng thì trả nguyên `rows` (nơi gọi đã che theo `gates` chung)."""
    from app.core.change_log_read_policy import mask_change_row

    mine = [r for r in rows if r.get("table_name") in (ORDER_TABLE, LINE_TABLE)]
    if not mine or PRICE_PAIR not in gates or limited_scope(db, user) is None:
        return rows
    line_orders = orders_of_lines(db, [r.get("row_id") for r in mine if r.get("table_name") == LINE_TABLE])
    order_of = {id(r): (r.get("row_id") if r.get("table_name") == ORDER_TABLE else line_orders.get(r.get("row_id")))
                for r in mine}
    hidden = hidden_orders(db, user, order_of.values())
    if not hidden:
        return rows
    narrowed = gates - {PRICE_PAIR}
    out = []
    for r in rows:
        if id(r) in order_of and order_of[id(r)] in hidden:
            masked = mask_change_row(r, narrowed)
            if masked is not None:
                out.append(masked)
        else:
            out.append(r)
    return out


def search_exclusion(db: Session, user, model, parts: list[str]):
    """Điều kiện LOẠI khỏi ô tìm: câu mang số tiền (`parts`: đầu câu, đoạn giữa câu) của đơn ngoài phạm vi giá. `None` khi không
    áp dụng. Câu con chạy trong cùng câu tìm, không thêm lượt."""
    cond = limited_scope(db, user)
    if cond is None or not parts:
        return None
    from sqlalchemy import and_, not_, or_, select

    from .model import ProductionOrder

    in_scope = select(ProductionOrder.id).where(cond)
    money = or_(*[model.message.like(p) for p in parts])
    return not_(and_(model.entity == ORDER_ENTITY, money, model.entity_id.notin_(in_scope)))

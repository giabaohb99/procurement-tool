"""Bốn ô duyệt nhãn, khảo sát VTBB, dự trù nhãn, dự trù BTP trên dòng đơn (plan điều 59 bản 0.10, 61 L05; hợp đồng 0.9 mục 6.11).

Ai đổi ô nào:
- có `production_order.write` phủ công ty của đơn (Chuyên viên, Quản lý sản xuất): cả bốn ô;
- người duyệt nhánh Vật tư bao bì (`VTBB`): duyệt nhãn, khảo sát, dự trù nhãn;
- người duyệt nhánh Nguyên liệu (`NVL`): dự trù BTP.
"Người duyệt nhánh" là người được khai ở bước duyệt nhánh đó của luồng duyệt Đơn hàng sản xuất đang bật, áp cho công ty của đơn
(luồng của đúng công ty hoặc luồng dùng chung). Không cần đơn đã gửi duyệt, không thêm khóa quyền mới. Đơn đóng, hủy: không ai đổi.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record

from .common import FieldErrors, bump_content, employee_of_user
from .model import ProductionOrder, ProductionOrderLine

ENTITY = "production_order"
FIELDS = ("label_approval", "packaging_survey", "label_plan_ref", "semi_plan_ref")
BRANCH_FIELDS = {"VTBB": ("label_approval", "packaging_survey", "label_plan_ref"), "NVL": ("semi_plan_ref",)}
LABELS = {"label_approval": "Trạng thái NCC duyệt nhãn", "packaging_survey": "Khảo sát VTBB",
          "label_plan_ref": "Dự trù nhãn", "semi_plan_ref": "Dự trù BTP"}
WORDS = {"label_approval": ("Chưa duyệt", "Đã duyệt"), "packaging_survey": ("Chưa khảo sát", "Đã khảo sát")}


def branch_codes(db: Session, company_id: int, user) -> set[str]:
    """Nhánh `VTBB`, `NVL` mà người xem là người duyệt được (theo khai báo luồng, chưa cần phiên duyệt) với công ty này."""
    from sqlalchemy import or_

    from app.modules.approval.approver_resolver import resolve
    from app.modules.approval.flow_model import ApprovalFlow, ApprovalNode

    employee = employee_of_user(db, user)
    if employee is None:
        return set()
    nodes = (db.query(ApprovalNode).join(ApprovalFlow, ApprovalFlow.id == ApprovalNode.flow_id)
             .filter(ApprovalFlow.entity == ENTITY, ApprovalFlow.is_active.is_(True),
                     or_(ApprovalFlow.company_id.is_(None), ApprovalFlow.company_id == company_id),
                     ApprovalNode.branch_code.in_(tuple(BRANCH_FIELDS))).all())
    subject = {"id": 0, "company_id": company_id}
    return {node.branch_code for node in nodes if employee.id in resolve(db, node, subject, None)}


def allowed_fields(db: Session, company_id: int, user, *, writer: bool, closed: bool = False) -> list[str]:
    """Tên ô người xem đổi được, theo thứ tự `FIELDS`. `writer`: nơi gọi đã xét `production_order.write` theo phạm vi đơn."""
    if closed:
        return []
    if writer:
        return list(FIELDS)
    allowed = set()
    for code in branch_codes(db, company_id, user):
        allowed.update(BRANCH_FIELDS[code])
    return [name for name in FIELDS if name in allowed]


def _word(name: str, value) -> str:
    if name in WORDS:
        return WORDS[name][int(value or 0)]
    return value or "(trống)"


def apply(line: ProductionOrderLine, values: dict, allowed: list[str]) -> list[str]:
    """Ghi các ô có trong `values` mà người gọi được đổi; ô khác bỏ qua. Trả câu thay đổi cho lịch sử (rỗng là không đổi gì)."""
    changes = []
    for name in FIELDS:
        if name not in values or values[name] is None or name not in allowed:
            continue
        new = int(values[name]) if name in WORDS else (values[name] or "").strip()
        old = getattr(line, name)
        old = int(old or 0) if name in WORDS else (old or "")
        if new == old:
            continue
        setattr(line, name, new)
        changes.append(f"{LABELS[name]}: {_word(name, old)} → {_word(name, new)}")
    return changes


def set_checks(db: Session, order: ProductionOrder, line: ProductionOrderLine, values: dict, user, *,
               writer: bool) -> None:
    """Đường riêng `PATCH .../lines/{line_id}/checks`. Gửi ô không được đổi thì 403, không ô nào được ghi. Khóa dòng đơn rồi đầu
    đơn theo thứ tự khóa chung (rà Agent 3): lượt đóng, hủy đơn song song đi trước thì lượt này thấy đơn đã đóng và trả 409."""
    from .common import lock_order_tree
    from .order_service import is_closed

    values = {k: v for k, v in values.items() if v is not None}
    if not values:
        raise FieldErrors([{"field": "label_approval", "message": "Chưa gửi ô nào để đổi"}])
    order_id, line_id = order.id, line.id
    lock_order_tree(db, [order_id])
    order = db.get(ProductionOrder, order_id)
    line = db.get(ProductionOrderLine, line_id)
    if is_closed(order):
        raise HTTPException(409, "Đơn đã hoàn thành, đóng hoặc hủy nên không đổi được")
    allowed = allowed_fields(db, order.company_id, user, writer=writer)
    denied = [LABELS[name] for name in values if name not in allowed]
    if denied:
        raise HTTPException(403, "Bạn không đổi được: " + ", ".join(denied))
    changes = apply(line, values, allowed)
    if not changes:
        return
    actor = getattr(user, "id", 0) or 0
    line.updated_by = actor
    bump_content(order)
    record(db, actor, ENTITY, order.id, "update", f"Dòng {line.line_no} ({line.product_code}): " + "; ".join(changes),
           doc_code=order.code or "", commit=False)
    db.commit()


#  sxdh843: dòng yêu cầu CHƯA lên đơn mà có giá trị bốn ô thì giữ trong `extra` của dòng yêu cầu dưới khóa này (A1 chốt 29/12).
CARRY_KEY = "checks_before_order"


def prefill_from_request(line: ProductionOrderLine, req_line) -> None:
    """Dòng đơn mới lên từ dòng yêu cầu có mã dự trù giữ lại từ trước sxdh843: điền sẵn hai mã dự trù. Duyệt nhãn, khảo sát
    không điền vì theo từng nơi gia công (A1 chốt 29/12). Ô gửi kèm trong lần lưu vẫn ghi đè sau đó."""
    carry = (req_line.extra or {}).get(CARRY_KEY) if isinstance(req_line.extra, dict) else None
    if not carry:
        return
    for name in ("label_plan_ref", "semi_plan_ref"):
        if not getattr(line, name) and carry.get(name):
            setattr(line, name, str(carry[name])[:100])


def reset_label_approval(db: Session, order_id: int) -> int:
    """Đổi nơi gia công: nhãn do nơi gia công duyệt nên mọi dòng về Chưa duyệt. Trả số dòng đã đổi."""
    return (db.query(ProductionOrderLine)
            .filter(ProductionOrderLine.order_id == order_id, ProductionOrderLine.label_approval != 0)
            .update({ProductionOrderLine.label_approval: 0}, synchronize_session="fetch"))

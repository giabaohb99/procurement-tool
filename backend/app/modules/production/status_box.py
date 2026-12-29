"""Hộp đổi trạng thái và người phụ trách của Đơn hàng sản xuất (plan điều 70, L14; hợp đồng 6.7, 6.5).

Luật tự đặt trạng thái và 18 trạng thái giữ nguyên (`order_status`). Tệp này chỉ dựng phần đọc cho hộp: nhóm, câu giải thích,
trạng thái hợp với đơn lúc này (chỉ gợi ý, không chặn), lý do bắt buộc với trạng thái nào; và danh sách người có quyền ghi
đơn của công ty để chọn người phụ trách.
"""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.production_codes import AUTO_ORDER_STATUSES, PRODUCTION_ORDER_STATUS_LABELS
from app.core.production_codes import ProductionOrderStatus as S

from .model import ProductionOrder, ProductionOrderLine

ENTITY = "production_order"
ZERO = Decimal("0")

#  Điều 70: lý do chỉ bắt buộc với ba trạng thái này.
REASON_REQUIRED = frozenset({S.PAUSED, S.WAIT_PLAN, S.CANCELLED})

#  (mã nhóm, tên nhóm, các trạng thái) theo thứ tự hiện. Mẫu SG ở bản mẫu 2.5.
GROUPS: tuple[tuple[str, str, tuple[S, ...]], ...] = (
    ("blocked", "Đang vướng", (S.PAUSED, S.LABEL_CHECK, S.LABEL_SIGN, S.WAIT_MATERIAL, S.WAIT_PLAN, S.WAIT_INVOICE)),
    ("at_processor", "Đang làm ở nơi gia công", (S.WIP, S.READY_STOCK, S.LEFTOVER_AT_PROCESSOR)),
    ("arrived", "Hàng đã về", (S.WAIT_TEST, S.READY_DELIVERY)),
)
HINTS: dict[S, str] = {
    S.PAUSED: "Dừng lại, chưa làm tiếp",
    S.LABEL_CHECK: "Đang soát nội dung nhãn",
    S.LABEL_SIGN: "Chờ hai bên ký biên bản nhãn",
    S.WAIT_MATERIAL: "Nguyên liệu hoặc bán thành phẩm chưa tới",
    S.WAIT_PLAN: "Lab không đạt, chờ cách xử lý",
    S.WAIT_INVOICE: "Đã nhận hàng, chưa có hóa đơn",
    S.WIP: "Mới làm được một phần",
    S.READY_STOCK: "Làm xong, chờ xe tới lấy",
    S.LEFTOVER_AT_PROCESSOR: "Còn hàng lẻ ở kho nơi gia công",
    S.WAIT_TEST: "Đã lấy hàng, chờ kết quả Lab",
    S.READY_DELIVERY: "Đủ số, đạt chất lượng",
    S.CANCELLED: "Bỏ đơn, phần chưa nhận quay lại Chờ lên đơn",
    S.COMPLETED: "Bấm Đóng đơn",
}
_GROUP_OF = {status: code for code, _name, items in GROUPS for status in items}


def reason_required(status: int) -> bool:
    return status in REASON_REQUIRED


def meta_statuses() -> list[dict]:
    """18 trạng thái cho màn khác: nhóm đổi tay đứng trước, nhóm máy thường tự đặt đứng sau (giữ khóa cũ), thêm nhóm điều 70,
    câu giải thích, lý do bắt buộc."""
    manual = [s for s in S if s not in AUTO_ORDER_STATUSES]
    auto = [s for s in S if s in AUTO_ORDER_STATUSES]
    out = []
    for group, items in (("manual", manual), ("auto", auto)):
        for s in items:
            out.append({"code": int(s), "label": PRODUCTION_ORDER_STATUS_LABELS[s], "group": group,
                        "manager_only": s == S.CANCELLED, "selectable": s != S.COMPLETED,
                        "group_code": _GROUP_OF.get(s) or ("final" if s in (S.COMPLETED, S.CANCELLED) else "auto"),
                        "hint": HINTS.get(s, ""), "reason_required": reason_required(s)})
    return out


def _suitable(status: S, order: ProductionOrder, totals: dict) -> bool:
    """Trạng thái hợp với đơn lúc này (luật SFIT của bản mẫu 2.5). Chỉ để màn ẩn bớt, không chặn."""
    sent, made, received, invoiced = totals["sent"], totals["made"], totals["received"], totals["invoiced"]
    has_sent = order.sent_date is not None
    open_order = order.closed_at is None
    rules = {
        S.PAUSED: True,
        S.LABEL_CHECK: open_order,
        S.LABEL_SIGN: open_order,
        S.WAIT_MATERIAL: has_sent and made <= 0,
        S.WAIT_PLAN: made > 0,
        S.WAIT_INVOICE: received > 0 and invoiced < made,
        S.WIP: has_sent and made < sent,
        S.READY_STOCK: made > received,
        S.LEFTOVER_AT_PROCESSOR: made > received,
        S.WAIT_TEST: received > 0,
        S.READY_DELIVERY: received > 0,
    }
    return bool(rules.get(status, False))


def status_options(db: Session, order: ProductionOrder, can_cancel: bool) -> dict:
    """Gói hộp đổi trạng thái (hợp đồng 6.7). Hai câu: tổng số của các dòng, và facts để tính trạng thái tự động."""
    from sqlalchemy import func

    from .order_status import auto_status, facts_of, status_label

    row = (db.query(func.coalesce(func.sum(ProductionOrderLine.qty_ordered), 0),
                    func.coalesce(func.sum(ProductionOrderLine.qty_sample), 0),
                    func.coalesce(func.sum(ProductionOrderLine.qty_produced), 0),
                    func.coalesce(func.sum(ProductionOrderLine.qty_received), 0),
                    func.coalesce(func.sum(ProductionOrderLine.qty_invoiced), 0))
           .filter(ProductionOrderLine.order_id == order.id).one())
    ordered, sample, made, received, invoiced = (Decimal(str(v or 0)) for v in row)
    totals = {"sent": ordered + sample, "made": made, "received": received, "invoiced": invoiced}
    auto = int(auto_status(facts_of(db, order)))
    groups, hidden = [], 0
    for code, name, items in GROUPS:
        entries = []
        for s in items:
            fit = int(s) == order.status or _suitable(s, order, totals)
            hidden += 0 if fit else 1
            entries.append({"code": int(s), "label": PRODUCTION_ORDER_STATUS_LABELS[s], "hint": HINTS[s],
                            "reason_required": reason_required(s), "suitable": fit})
        groups.append({"code": code, "name": name, "items": entries})
    return {"status": order.status, "status_label": status_label(order.status), "status_mode": order.status_mode,
            "auto_status": auto, "auto_status_label": status_label(auto), "groups": groups, "hidden_count": hidden,
            "can_cancel": bool(can_cancel),
            "cancel": {"code": int(S.CANCELLED), "label": PRODUCTION_ORDER_STATUS_LABELS[S.CANCELLED],
                       "reason_required": True}}


# ── người phụ trách (L14) ───────────────────────────────────────────────────

#  Bậc phạm vi phủ được đơn của người khác (như `approval.permission_approvers.ROW_SCOPES`).
ROW_SCOPES = ("dept", "company", "all")


def owner_candidates(db: Session, order: ProductionOrder) -> list[dict]:
    """Nhân sự có quyền ghi đơn (`production_order.write`, phạm vi Phòng ban / Công ty / Tất cả, không tính vai Quản trị) mà
    phạm vi phủ được ĐƠN NÀY: tài khoản đang mở, hồ sơ đang làm. Soi phạm vi bằng MỘT câu cho mọi người (mỗi người một cột
    CASE), cùng cách `permission_approvers.resolve`. Kèm người đang phụ trách dù họ đã mất quyền, để ô chọn không trống."""
    from sqlalchemy import case, select, true

    from app.core.auth import get_perm_profile
    from app.core.privilege_escalation import system_admin_role_id
    from app.core.scoping import scope_condition
    from app.modules.employee.model import Employee
    from app.modules.role.model import Permission
    from app.modules.user.model import User, UserRole

    admin_id = system_admin_role_id(db) or 0
    role_ids = {r[0] for r in db.query(Permission.role_id).filter(
        Permission.entity == ENTITY, Permission.can_write.is_(True), Permission.scope.in_(ROW_SCOPES),
        Permission.role_id != admin_id).distinct()}
    users = []
    if role_ids:
        users = (db.query(User).join(Employee, Employee.id == User.employee_id)
                 .join(UserRole, UserRole.user_id == User.id)
                 .filter(UserRole.role_id.in_(role_ids), User.is_active.is_(True), User.employee_id > 0,
                         Employee.is_active.is_(True)).distinct().all())
    picked: set[int] = set()
    if users:
        columns = []
        for user in users:
            profile = get_perm_profile(db, user)
            narrowed = {**profile, "grants": [g for g in profile.get("grants", []) if g["role_id"] in role_ids]}
            cond = scope_condition(ProductionOrder, ENTITY, user, narrowed, "write")
            columns.append(case((true() if cond is None else cond, 1), else_=0))
        row = db.execute(select(*columns).select_from(ProductionOrder).where(ProductionOrder.id == order.id)).first()
        picked = {user.employee_id for user, hit in zip(users, row or ()) if hit}
    if order.owner_id:
        picked.add(order.owner_id)
    rows = (db.query(Employee.id, Employee.full_name, Employee.code).filter(Employee.id.in_(picked or {0}))
            .order_by(Employee.full_name, Employee.id).all())
    return [{"id": eid, "name": name or "", "code": code or "", "is_current": eid == order.owner_id}
            for eid, name, code in rows]

"""Phương án dùng tồn kho cho đơn hàng CRM (14/12/2026). Hàm không commit.

**Dòng đời:** Kinh doanh gửi (máy chọn lô theo hạn gần nhất, giữ hàng ngay) → *Chờ điều phối duyệt* → Điều phối sản xuất
**Duyệt** (đổi được lô, kho giao) → *Đã duyệt, đang giữ hàng* → luân chuyển về kho giao nếu khác kho → xuất kho → *Đã xuất kho*.

**Trả lại** bất kỳ lúc nào trước khi xuất kho, kể cả đã duyệt: nhả hàng đang giữ, Kinh doanh nhận chuông và chọn lại cho từng
dòng — dùng tồn khác, hoặc sản xuất bù (`sales_order.stock_choice.change` cộng phần bù vào đơn sản xuất).
"""
from datetime import date, datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.decision_codes import DecisionAction
from app.core.stock_codes import STOCK_PLAN_STATUS_LABELS, StockPlanStatus as P
from app.modules.decision_log.service import record_decision

from . import lots
from .model import FinishedLot, StockPlan, StockPlanLine

ENTITY = "stock_plan"
_ZERO = Decimal(0)


def of_order(db: Session, order_id: int) -> StockPlan | None:
    """Phương án gần nhất chưa hủy của đơn."""
    return (db.query(StockPlan).filter(StockPlan.sales_order_id == order_id, StockPlan.status != int(P.CANCELLED))
            .order_by(StockPlan.id.desc()).first())


def lines_of(db: Session, plan_id: int) -> list[StockPlanLine]:
    return db.query(StockPlanLine).filter(StockPlanLine.plan_id == plan_id).order_by(StockPlanLine.id).all()


def _needs_move(row: StockPlanLine) -> bool:
    return bool(row.to_warehouse_code) and row.to_warehouse_code != row.warehouse_code


def _lock_stock(db: Session, company_id: int, codes: set[str]) -> None:
    """Giữ dòng tồn của các mã tới hết giao dịch để hai đơn giữ hàng cùng lúc phải nối đuôi nhau."""
    from app.modules.inventory.model import Inventory

    (db.query(Inventory.id).filter(Inventory.company_id == company_id, Inventory.product_code.in_(codes))
     .order_by(Inventory.id).with_for_update().all())


def submit(db: Session, so, wanted: dict[int, Decimal], order_lines: list, user, note: str = "") -> StockPlan:
    """Lập (hoặc gửi lại) phương án: `wanted` = {id dòng đơn: SL dùng tồn}. 409 khi tồn khả dụng không đủ, không giữ gì."""
    from app.core.utils import generate_code

    by_id = {ln.id: ln for ln in order_lines}
    codes = {by_id[i].product_code for i in wanted}
    _lock_stock(db, so.company_id, codes)
    plan = of_order(db, so.id)
    if plan is not None and plan.status != P.RETURNED:
        raise HTTPException(409, f"Đơn đã có phương án {plan.code} ({STOCK_PLAN_STATUS_LABELS[P(plan.status)].lower()})")
    picked = _pick_lots(lots.slots_of(db, so.company_id, codes), wanted, by_id)
    if plan is None:
        plan = StockPlan(sales_order_id=so.id, created_by=user.id)
        plan.code = generate_code(db, StockPlan, f"PATK{date.today():%y%m}")
        db.add(plan)
    plan.sales_order_code, plan.customer_name, plan.company_id = so.code, so.customer_name or "", so.company_id
    plan.status, plan.requested_by, plan.requested_at = int(P.PENDING), user.id, datetime.now()
    plan.request_note, plan.return_reason, plan.updated_by = (note or "").strip()[:500], "", user.id
    plan.decided_by, plan.decided_at, plan.decision_note = 0, None, ""
    db.flush()
    db.query(StockPlanLine).filter(StockPlanLine.plan_id == plan.id).delete(synchronize_session=False)
    for ln, slot, take in picked:
        db.add(StockPlanLine(plan_id=plan.id, sales_order_line_id=ln.id, product_code=ln.product_code,
                             product_name=ln.product_name or "", unit=ln.unit or "", lot_id=slot.lot_id,
                             warehouse_code=slot.warehouse_code, from_warehouse_code=slot.warehouse_code,
                             to_warehouse_code=ln.warehouse_code or "", qty=take, created_by=user.id, updated_by=user.id))
    db.flush()
    record_decision(db, user.id, ENTITY, plan.id, DecisionAction.SUBMIT, doc_code=plan.code, evidence=[
        ("Đơn hàng", so.code), *[(by_id[i].product_code, f"dùng tồn {lots.fmt(q)}") for i, q in list(wanted.items())[:30]]])
    record(db, user.id, ENTITY, plan.id, "submit", f"Gửi phương án dùng tồn kho cho đơn {so.code}"
           + (f": {plan.request_note}" if plan.request_note else ""), doc_code=plan.code, commit=False)
    _notify_approvers(db, plan, order_lines, user)
    return plan


def _pick_lots(slots: dict[str, list], wanted: dict[int, Decimal], by_id: dict) -> list[tuple]:
    """Chọn lô cho từng dòng theo thứ tự nên lấy; thiếu thì 409 kèm số còn thật."""
    picked, errors = [], []
    for line_id, need in wanted.items():
        ln, left = by_id[line_id], Decimal(need)
        for slot in slots.get(ln.product_code, []):
            take = min(left, slot.free)
            if take <= 0:
                continue
            picked.append((ln, slot, take))
            slot.free, left = slot.free - take, left - take
        if left > 0:
            errors.append(f"{ln.product_code} cần {lots.fmt(need)}, còn {lots.fmt(Decimal(need) - left)}")
    if errors:
        raise HTTPException(409, "Hàng không đủ tồn kho: " + "; ".join(errors[:10]) + ". Chọn lại số dùng tồn kho, phần thiếu "
                                 "đưa vào đơn sản xuất")
    return picked


def _ensure(plan: StockPlan, allowed: tuple, what: str) -> None:
    if plan.status not in allowed:
        raise HTTPException(409, f"Phương án đang ở trạng thái {STOCK_PLAN_STATUS_LABELS[P(plan.status)]}, không {what} được")


def can_decide(db: Session, plan: StockPlan, user) -> bool:
    """Điều phối sản xuất (`stock_plan.approve`). Người gửi không tự duyệt phương án của mình, trừ Quản trị hệ thống."""
    from app.core.auth import user_has_permission
    from app.core.privilege_escalation import is_system_admin

    return (user_has_permission(db, user, ENTITY, "approve")
            and (user.id != plan.requested_by or is_system_admin(db, user.id)))


def _ensure_decider(db: Session, plan: StockPlan, user) -> None:
    if not can_decide(db, plan, user):
        raise HTTPException(403, "Phương án do Điều phối sản xuất duyệt; người gửi không tự duyệt")


def find_problems(db: Session, plan: StockPlan, rows: list[StockPlanLine]) -> list[str]:
    """Vì sao phương án không còn chạy được: lô hết hạn, kho không còn đủ hàng cho mọi đơn đang giữ."""
    found = lots.slots_of(db, plan.company_id, {r.product_code for r in rows}, exclude_order_id=plan.sales_order_id)
    index = {(s.product_code, s.warehouse_code, s.lot_id): s for slots in found.values() for s in slots}
    need: dict[tuple, Decimal] = {}
    for r in rows:
        key = (r.product_code, r.warehouse_code, r.lot_id)
        need[key] = need.get(key, _ZERO) + Decimal(r.qty)
    out = []
    for key, qty in need.items():
        slot = index.get(key)
        lot = slot.lot if slot else None
        label = f"{key[0]} lô {lot.lot_no or lot.receipt_code or lot.id}" if lot else key[0]
        if slot is not None and slot.expired:
            out.append(f"{label} đã hết hạn sử dụng")
        elif slot is None or slot.free < qty:
            out.append(f"{label} kho {key[1]} chỉ còn {lots.fmt(slot.free if slot else 0)}, cần {lots.fmt(qty)}")
    return out


def _replace_allocations(db: Session, plan: StockPlan, rows: list[StockPlanLine], allocations, user) -> list[StockPlanLine]:
    """Điều phối đổi lô / kho lấy hàng và kho giao. Tổng mỗi dòng đơn hàng phải giữ nguyên số Kinh doanh đã chọn."""
    from app.modules.catalog.model import Warehouse

    template = {r.sales_order_line_id: r for r in rows}
    want: dict[int, Decimal] = {}
    for r in rows:
        want[r.sales_order_line_id] = want.get(r.sales_order_line_id, _ZERO) + Decimal(r.qty)
    got: dict[int, Decimal] = {}
    for a in allocations:
        if a.sales_order_line_id not in template:
            raise HTTPException(422, "Dòng đơn hàng không thuộc phương án này")
        got[a.sales_order_line_id] = got.get(a.sales_order_line_id, _ZERO) + Decimal(a.qty)
        lot = db.get(FinishedLot, a.lot_id) if a.lot_id else None
        if a.lot_id and (lot is None or lot.company_id != plan.company_id
                         or lot.product_code != template[a.sales_order_line_id].product_code):
            raise HTTPException(422, "Lô đã chọn không đúng mã hàng hoặc không thuộc công ty đặt hàng")
    for line_id, qty in want.items():
        if got.get(line_id, _ZERO) != qty:
            raise HTTPException(422, f"{template[line_id].product_code}: tổng số lấy từ các lô là "
                                     f"{lots.fmt(got.get(line_id, 0))}, phải bằng {lots.fmt(qty)}")
    codes = {a.to_warehouse_code for a in allocations if a.to_warehouse_code}
    known = {c for (c,) in db.query(Warehouse.code).filter(Warehouse.code.in_(codes))} if codes else set()
    if codes - known:
        raise HTTPException(422, f"Kho {sorted(codes - known)[0]} không có trong danh mục kho")
    db.query(StockPlanLine).filter(StockPlanLine.plan_id == plan.id).delete(synchronize_session=False)
    for a in allocations:
        t = template[a.sales_order_line_id]
        db.add(StockPlanLine(plan_id=plan.id, sales_order_line_id=a.sales_order_line_id, product_code=t.product_code,
                             product_name=t.product_name, unit=t.unit, lot_id=a.lot_id, warehouse_code=a.warehouse_code,
                             from_warehouse_code=a.warehouse_code, to_warehouse_code=a.to_warehouse_code, qty=a.qty,
                             created_by=user.id, updated_by=user.id))
    db.flush()
    return lines_of(db, plan.id)


def approve(db: Session, plan: StockPlan, data, user) -> None:
    """Điều phối sản xuất duyệt. 409 khi lô hết hạn hoặc kho không còn đủ — khi đó đổi lô hoặc trả lại Kinh doanh."""
    from app.modules.sales_order.stock_choice import on_plan_approved

    _ensure_decider(db, plan, user)
    _ensure(plan, (P.PENDING,), "duyệt")
    rows = lines_of(db, plan.id)
    _lock_stock(db, plan.company_id, {r.product_code for r in rows})
    if data.allocations:
        rows = _replace_allocations(db, plan, rows, data.allocations, user)
    bad = find_problems(db, plan, rows)
    if bad:
        raise HTTPException(409, "Chưa duyệt được: " + "; ".join(bad[:10]) + ". Đổi lô hoặc trả lại Kinh doanh")
    plan.status, plan.decided_by, plan.decided_at = int(P.APPROVED), user.id, datetime.now()
    plan.decision_note, plan.updated_by = data.note.strip(), user.id
    record_decision(db, user.id, ENTITY, plan.id, DecisionAction.APPROVE, doc_code=plan.code, evidence=[
        ("Đơn hàng", plan.sales_order_code), ("Ghi chú", data.note or "—"), ("Số chỗ lấy hàng", len(rows))])
    on_plan_approved(db, plan)
    _notify_requester(db, plan, user, f"Đã duyệt dùng tồn kho cho đơn {plan.sales_order_code}",
                      f"Phương án {plan.code}: hàng đã được giữ cho đơn.")


def return_to_sales(db: Session, plan: StockPlan, reason: str, user) -> None:
    """Trả lại Kinh doanh chọn lại — được cả khi đã duyệt, miễn chưa xuất kho. Hàng đang giữ được nhả ngay."""
    _ensure_decider(db, plan, user)
    _ensure(plan, (P.PENDING, P.APPROVED), "trả lại")
    was_approved = plan.status == P.APPROVED
    plan.status, plan.return_reason = int(P.RETURNED), reason[:500]
    plan.decided_by, plan.decided_at, plan.updated_by = user.id, datetime.now(), user.id
    record_decision(db, user.id, ENTITY, plan.id, DecisionAction.RETURN, doc_code=plan.code, reason=reason, evidence=[
        ("Đơn hàng", plan.sales_order_code), ("Đã duyệt trước đó", was_approved)])
    _notify_requester(db, plan, user, f"Điều phối trả lại phương án dùng tồn kho đơn {plan.sales_order_code}",
                      f"{reason[:300]}. Mở đơn để chọn lại: dùng tồn khác hoặc sản xuất bù.")


def cancel(db: Session, plan: StockPlan, user, reason: str = "") -> None:
    """Bỏ phương án (đơn hủy, thu hồi, hoặc Kinh doanh đổi sang sản xuất toàn bộ). Đã xuất kho thì không bỏ được."""
    if plan.status == P.ISSUED:
        raise HTTPException(409, f"Phương án {plan.code} đã xuất kho, không hủy được")
    if plan.status == P.CANCELLED:
        return
    plan.status, plan.updated_by = int(P.CANCELLED), user.id
    record_decision(db, user.id, ENTITY, plan.id, DecisionAction.CANCEL, doc_code=plan.code,
                    reason=reason or "Đơn hàng không dùng tồn kho nữa")


# ── Luân chuyển, xuất kho ─────────────────────────────────────────────────────

def _moves(rows: list[StockPlanLine], sign: int, warehouse_of, price_of=None) -> list[dict]:
    return [{"warehouse_code": warehouse_of(r), "product_code": r.product_code, "product_name": r.product_name,
             "unit": r.unit, "qty": sign * Decimal(r.qty), "lot_id": r.lot_id,
             "unit_price": price_of(r) if price_of else None} for r in rows]


def transfer(db: Session, plan: StockPlan, user) -> int:
    """Chuyển hàng của phương án từ kho đang chứa về kho giao. Hàng vẫn giữ cho đơn ở kho mới. Trả số dòng đã chuyển."""
    from app.modules.inventory.service import _find_row
    from app.modules.outsource_order.stock_posting import post_moves

    _ensure(plan, (P.APPROVED,), "luân chuyển kho")
    rows = lines_of(db, plan.id)
    moving = [r for r in rows if _needs_move(r)]
    if not moving:
        raise HTTPException(400, "Không có dòng nào cần chuyển kho: hàng đã ở kho giao")
    bad = find_problems(db, plan, rows)
    if bad:
        raise HTTPException(409, "Chưa chuyển được: " + "; ".join(bad[:10]))
    #  Hai nửa cùng đơn giá bình quân của kho đi nên giá trị tồn không đổi.
    prices = {}
    for r in moving:
        inv = _find_row(db, plan.company_id, r.warehouse_code, r.product_code, lock=True)
        prices[r.id] = float(inv.avg_cost or 0) if inv else 0.0
    common = {"company_id": plan.company_id, "ref_type": ENTITY, "ref_id": plan.id, "user_id": user.id,
              "note": f"{plan.code} · đơn {plan.sales_order_code}"}
    post_moves(db, txn_code="XUAT_CHUYEN_KHO", **common,
               moves=_moves(moving, -1, lambda r: r.warehouse_code, lambda r: prices[r.id]))
    post_moves(db, txn_code="NHAP_CHUYEN_KHO", **common,
               moves=_moves(moving, 1, lambda r: r.to_warehouse_code, lambda r: prices[r.id]))
    for r in moving:
        r.warehouse_code, r.moved_at, r.updated_by = r.to_warehouse_code, datetime.now(), user.id
    db.flush()
    return len(moving)


def issue(db: Session, plan: StockPlan, user) -> None:
    """Xuất kho giao khách toàn bộ phương án: trừ tồn đúng lô, cộng SL đã giao lên dòng đơn hàng."""
    from app.modules.outsource_order.stock_posting import post_moves
    from app.modules.sales_order.stock_choice import on_plan_issued

    _ensure(plan, (P.APPROVED,), "xuất kho")
    rows = lines_of(db, plan.id)
    waiting = [r for r in rows if _needs_move(r)]
    if waiting:
        raise HTTPException(409, f"Còn {len(waiting)} dòng chưa chuyển về kho giao, bấm Luân chuyển kho trước")
    _lock_stock(db, plan.company_id, {r.product_code for r in rows})
    bad = find_problems(db, plan, rows)
    if bad:
        raise HTTPException(409, "Chưa xuất được: " + "; ".join(bad[:10]))
    post_moves(db, company_id=plan.company_id, txn_code="XUAT_BAN", ref_type=ENTITY, ref_id=plan.id, user_id=user.id,
               note=f"{plan.code} · đơn {plan.sales_order_code}", moves=_moves(rows, -1, lambda r: r.warehouse_code))
    now = datetime.now()
    for r in rows:
        r.issued_at, r.updated_by = now, user.id
    plan.status, plan.issued_by, plan.issued_at, plan.updated_by = int(P.ISSUED), user.id, now, user.id
    record_decision(db, user.id, ENTITY, plan.id, DecisionAction.POST, doc_code=plan.code, evidence=[
        ("Đơn hàng", plan.sales_order_code), ("Số chỗ lấy hàng", len(rows))])
    db.flush()
    on_plan_issued(db, plan, rows)


# ── Thông báo ─────────────────────────────────────────────────────────────────

def _notify(db: Session, user_ids: set[int], title: str, body: str, link: str, actor_id: int) -> None:
    from app.modules.notification.model import Notification

    for uid in sorted(u for u in user_ids if u and u != actor_id):
        db.add(Notification(user_id=uid, title=title[:255], body=body, link=link, created_by=actor_id))


def _approvers(db: Session, plan: StockPlan) -> list:
    """Tài khoản đang mở giữ quyền duyệt phương án và thấy được phương án này. Không tính vai trò Quản trị hệ thống — họ duyệt
    được nhưng không phải Điều phối sản xuất, báo cho họ chỉ làm chuông kêu thừa."""
    from app.core.auth import get_perm_profile
    from app.core.privilege_escalation import system_admin_role_id
    from app.core.scoping import get_scoped
    from app.modules.role.model import Permission
    from app.modules.user.model import User, UserRole

    rows = (db.query(User).join(UserRole, UserRole.user_id == User.id)
            .join(Permission, Permission.role_id == UserRole.role_id)
            .filter(Permission.entity == ENTITY, Permission.can_approve.is_(True), User.is_active.is_(True),
                    UserRole.role_id != (system_admin_role_id(db) or 0)).distinct().all())
    return [u for u in rows if get_scoped(db, StockPlan, ENTITY, plan.id, u, get_perm_profile(db, u), "approve")]


def _notify_approvers(db: Session, plan: StockPlan, order_lines: list, user) -> None:
    """Báo chuyên viên điều phối phụ trách các dòng; không ai trong họ giữ quyền duyệt thì báo mọi người có quyền."""
    people = _approvers(db, plan)
    coordinators = {ln.coordinator_employee_id for ln in order_lines if ln.coordinator_employee_id}
    chosen = {u.id for u in people if u.employee_id in coordinators} or {u.id for u in people}
    _notify(db, chosen, f"Duyệt phương án dùng tồn kho đơn {plan.sales_order_code}",
            f"Kinh doanh muốn lấy hàng tồn cho đơn {plan.sales_order_code} ({plan.customer_name}). Mở {plan.code} để duyệt "
            "hoặc trả lại.", f"/inventory/stock-plans/{plan.id}", user.id)


def _notify_requester(db: Session, plan: StockPlan, user, title: str, body: str) -> None:
    from app.modules.sales_order.model import SalesOrder

    so = db.get(SalesOrder, plan.sales_order_id)
    _notify(db, {plan.requested_by, so.owner_user_id if so else 0}, title, body, f"/customer/orders/{plan.sales_order_id}",
            user.id)


# ── Đọc ───────────────────────────────────────────────────────────────────────

def serialize(db: Session, plans: list[StockPlan], user=None, with_lines: bool = False) -> list[dict]:
    from app.core.audit import resolve_actor

    companies = lots.company_names(db, {p.company_id for p in plans})
    uids = {u for p in plans for u in (p.requested_by, p.decided_by, p.issued_by) if u}
    names = {uid: resolve_actor(db, uid) for uid in uids}
    ids = [p.id for p in plans]
    rows: dict[int, list[StockPlanLine]] = {}
    for r in (db.query(StockPlanLine).filter(StockPlanLine.plan_id.in_(ids)).order_by(StockPlanLine.id) if ids else []):
        rows.setdefault(r.plan_id, []).append(r)
    out = []
    for p in plans:
        mine = rows.get(p.id, [])
        row = {c.name: getattr(p, c.name) for c in StockPlan.__table__.columns}
        row.update(status_label=STOCK_PLAN_STATUS_LABELS[P(p.status)], company_name=companies.get(p.company_id, ""),
                   requested_by_name=names.get(p.requested_by, ""), decided_by_name=names.get(p.decided_by, ""),
                   issued_by_name=names.get(p.issued_by, ""),
                   total_qty=float(sum((Decimal(r.qty) for r in mine), _ZERO)),
                   product_codes=sorted({r.product_code for r in mine}),
                   warehouse_codes=sorted({r.warehouse_code for r in mine}), needs_transfer=any(_needs_move(r) for r in mine))
        if user is not None:
            row["can_decide"] = can_decide(db, p, user)
        if with_lines:
            row["lines"] = _serialize_lines(db, mine)
            row["problems"] = find_problems(db, p, mine) if p.status in (P.PENDING, P.APPROVED) and mine else []
        out.append(row)
    return out


def _serialize_lines(db: Session, rows: list[StockPlanLine]) -> list[dict]:
    from app.modules.sales_order.model import SalesOrderLine

    lot_ids, line_ids = {r.lot_id for r in rows if r.lot_id}, {r.sales_order_line_id for r in rows}
    found = {x.id: x for x in db.query(FinishedLot).filter(FinishedLot.id.in_(lot_ids))} if lot_ids else {}
    ordered = {x.id: x for x in db.query(SalesOrderLine).filter(SalesOrderLine.id.in_(line_ids))} if line_ids else {}
    out = []
    for r in rows:
        lot, so_line = found.get(r.lot_id), ordered.get(r.sales_order_line_id)
        out.append({"id": r.id, "sales_order_line_id": r.sales_order_line_id, "line_no": so_line.line_no if so_line else 0,
                    "qty_ordered": float(so_line.qty) if so_line else 0.0, "product_code": r.product_code,
                    "product_name": r.product_name, "unit": r.unit, "lot_id": r.lot_id, "lot_no": lot.lot_no if lot else "",
                    "receipt_code": lot.receipt_code if lot else "",
                    "outsource_order_code": lot.outsource_order_code if lot else "",
                    "producer_name": lot.producer_name if lot else "", "mfg_date": lot.mfg_date if lot else None,
                    "expiry_date": lot.expiry_date if lot else None,
                    "expiry_state": int(lots.expiry_state(lot.expiry_date if lot else None)),
                    "warehouse_code": r.warehouse_code, "from_warehouse_code": r.from_warehouse_code,
                    "to_warehouse_code": r.to_warehouse_code, "qty": float(r.qty), "moved_at": r.moved_at,
                    "issued_at": r.issued_at})
    return out


def list_pick_options(db: Session, plan: StockPlan) -> list[dict]:
    """Mọi lô / kho điều phối chọn được cho phương án này (tính cả phần phương án đang giữ)."""
    codes = {r.product_code for r in lines_of(db, plan.id)}
    slots = lots.slots_of(db, plan.company_id, codes, exclude_order_id=plan.sales_order_id)
    return [{"product_code": c, "slots": [lots.slot_dict(s) for s in slots.get(c, []) if s.free > 0]} for c in sorted(codes)]

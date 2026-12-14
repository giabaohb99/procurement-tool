"""Nghiệp vụ đơn sản xuất (kế hoạch 261207 P10; SX-DH-21…29). Hàm không commit; controller commit một lần.

- **Tiếp nhận:** đơn CRM gửi yêu cầu sản xuất → `create_from_sales_order` sinh đơn mang LẠI mã đơn hàng (`<chữ đầu mã công ty>TP` +
  ddmmyy ngày đặt + 2 số, quy tắc sổ đặt hàng / điều phối, chốt 09/12/2026), dòng chép từ dòng hàng, SL mẫu Lab mặc định **2** mỗi dòng (QT04 bước 2.5), bảy
  dòng bảng kiểm ở *Chưa kiểm*. Quá 3 ngày chưa xác nhận là *Lưu ý*, quá 5 ngày là *Trễ* (`processing_flag`).
- **Tạm giữ thành phẩm:** giữ một phần tồn thành phẩm đang có cho đơn → `qty_needed = qty_ordered + qty_sample − qty_reserved`.
  Không giữ quá tồn khả dụng của công ty ở kho đó (trừ phần đơn khác đang giữ).
- **Bảng kiểm 7 nhóm:** mỗi nhóm một dòng, người có `production_order.write` bấm Duyệt / Không đạt kèm ghi chú và dữ liệu riêng.
  Hệ gợi ý (không tự duyệt): định mức có chưa, đủ vật tư chưa, mã có giấy tờ pháp lý không.
- **Xác nhận** (QLSX, `approve`): chỉ khi **cả 7 nhóm Duyệt**, chọn NCC GC. **Từ chối** bắt buộc lý do, không từ chối được khi đã có
  lệnh gia công. **Hủy** (`cancel`) đơn chưa có lệnh đang chạy, nhả giữ hàng.
- **Duyệt điều phối** (một vòng, người chủ chốt 11/12/2026): đơn KD gửi sang tự gán chuyên viên điều phối từng dòng theo bảng
  *Phân công chuyên viên điều phối* (`ProductionCoordinatorAssignment`) → *Chờ TBP sản xuất duyệt* → Trưởng bộ phận sản xuất
  (`production_dispatch.approve`) duyệt, đổi người được; Admin sản xuất (`production_dispatch.write`) duyệt thay → *Đã duyệt, đã
  giao điều phối*. Chỉ từ đây bảng kiểm các bên (QT5–QT9) và sổ điều phối theo dòng mới mở. Thanh duyệt theo sổ `/ui` C-06:
  *Yêu cầu chỉnh sửa* (bắt buộc lý do) trả đơn về Kinh doanh (*Gửi lại* bằng `sales_order.write`); *Hủy bỏ* = từ chối sản xuất
  có lý do (hiện trên đơn CRM).
- **Các bên kiểm duyệt** (QT5–QT9, `check_parties.py`): mỗi nhóm kiểm chỉ người giữ vai trò của bên đó bấm được.
- **Sổ điều phối theo dòng** (sheet ĐIỀU PHỐI): NCC sản xuất thực tế, trạng thái đơn, ngày đủ NVL, SL đủ NVL, ngày sẵn kho NCC,
  diễn giải biến động, trạng thái hóa đơn nhận hàng, SL gửi đơn NCC, kế hoạch nhận, xe + tài xế, số lô, date, phiếu xuất kho,
  nguồn BTP, ghi chú. Các lần sản xuất / đã nhận đọc từ dòng đơn hàng (`tab_sales_order_line_batch`).
- **Trạng thái sản xuất** suy ra từ lệnh con (`recompute_production_status`), đơn chỉ *Đã hoàn thành* khi có cờ *Đã lập đủ lệnh*.
  Mọi thay đổi chép ngược lên đơn CRM (`sales_order.service.apply_production_progress`).
"""
from datetime import date, datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.decision_codes import DecisionAction
from app.core.production_codes import (CheckStatus, OutsourceOrderStatus, ProductionCheckGroup,
                                       ProductionConfirmStatus as C, ProductionDispatchStatus as D,
                                       ProductionRequestStatus as PR, ProductionStatus, label_of)
from app.modules.decision_log.service import record_decision

from . import check_parties
from .model import ProductionOrder, ProductionOrderCheck, ProductionOrderLine, SupplierProductionProfile

ENTITY = "production_order"
DEFAULT_SAMPLE_QTY = Decimal(2)
WARN_DAYS, LATE_DAYS = 3, 5
_DATA_MAX_BYTES = 4096


# ── Tiếp nhận ─────────────────────────────────────────────────────────────────

def _code_for(db: Session, so) -> str:
    """Mã đơn sản xuất = mã đơn hàng CRM (cùng khuôn `ATP20012605`, `sales_order/order_code.py`). Mã đó đã có đơn sản xuất
    (đơn cũ mang mã DH, hay đơn bị thu hồi rồi gửi lại) thì cấp mã mới theo ngày tiếp nhận như trước."""
    from app.modules.sales_order.order_code import ORDER_CODE_MID, generate_order_code

    code = so.code or ""
    if ORDER_CODE_MID in code and not db.query(ProductionOrder.id).filter(ProductionOrder.code == code).first():
        return code
    return generate_order_code(db, so.company_id, date.today())


def create_from_sales_order(db: Session, so, user, quantities: dict[int, Decimal] | None = None) -> ProductionOrder:
    """Sinh đơn sản xuất. `quantities` = {id dòng đơn hàng: SL phải sản xuất} sau khi trừ phần Kinh doanh dùng tồn kho (dòng lấy
    đủ từ tồn không vào đơn sản xuất); None = sản xuất đủ số đặt."""
    from app.modules.sales_order.service import lines_of

    lines = [ln for ln in lines_of(db, so.id) if quantities is None or quantities.get(ln.id, Decimal(0)) > 0]
    if not lines:
        raise HTTPException(400, f"Đơn {so.code} chưa có dòng hàng hóa")
    po = ProductionOrder(code=_code_for(db, so), sales_order_id=so.id, sales_order_code=so.code,
                         customer_id=so.customer_id, customer_name=so.customer_name, company_id=so.company_id,
                         department_id=so.department_id, production_due=so.production_due, received_at=datetime.now(),
                         confirm_status=int(C.UNCONFIRMED), production_status=int(ProductionStatus.NOT_STARTED),
                         suggested_supplier_id=next((ln.proposed_supplier_id for ln in lines if ln.proposed_supplier_id), 0),
                         note=so.description[:500], created_by=user.id, updated_by=user.id)
    db.add(po)
    db.flush()
    for ln in lines:
        _add_line(db, po, ln, Decimal(ln.qty) if quantities is None else quantities[ln.id], user)
    for g in ProductionCheckGroup:
        db.add(ProductionOrderCheck(order_id=po.id, check_group=int(g), status=int(CheckStatus.PENDING), data={},
                                    created_by=user.id, updated_by=user.id))
    db.flush()
    return po


def _add_line(db: Session, po: ProductionOrder, ln, qty: Decimal, user) -> None:
    """Một dòng đơn sản xuất từ dòng đơn hàng CRM, với số lượng phải sản xuất."""
    db.add(ProductionOrderLine(order_id=po.id, sales_order_line_id=ln.id, line_no=ln.line_no,
                               product_code=ln.product_code, product_name=ln.product_name, unit=ln.unit,
                               qty_ordered=qty, qty_sample=DEFAULT_SAMPLE_QTY, qty_needed=qty + DEFAULT_SAMPLE_QTY,
                               #  Tự gán từ dòng KD (11/12/2026): NCC đề xuất và chuyên viên theo bảng phân công của NCC
                               #  đó; Trưởng bộ phận sản xuất đổi được lúc duyệt.
                               actual_supplier_id=int(getattr(ln, "proposed_supplier_id", 0) or 0),
                               coordinator_employee_id=assigned_coordinator(db, int(ln.proposed_supplier_id or 0))
                               or int(getattr(ln, "coordinator_employee_id", 0) or 0),
                               stage=1, invoice_status=1, btp_source=1, created_by=user.id, updated_by=user.id))


def apply_sales_quantities(db: Session, po: ProductionOrder, so, lines: list, quantities: dict[int, Decimal], user) -> None:
    """Kinh doanh chọn lại dùng tồn kho sau khi Điều phối trả phương án: cập nhật số phải sản xuất của đơn đang chạy, dòng
    trước đó lấy đủ từ tồn mà nay phải làm thì thêm mới. 409 khi đơn sản xuất đã xong hoặc số mới thấp hơn số đã lập lệnh."""
    _ensure_open(po)
    have = {x.sales_order_line_id: x for x in lines_of(db, po.id)}
    changed = []
    for ln in lines:
        qty, row = quantities.get(ln.id, Decimal(0)), have.get(ln.id)
        if row is None:
            if qty > 0:
                _add_line(db, po, ln, qty, user)
                changed.append(f"{ln.product_code}: thêm {qty.normalize():f}")
            continue
        if Decimal(row.qty_ordered) == qty:
            continue
        needed = max(qty + (Decimal(row.qty_sample) if qty > 0 else Decimal(0)) - Decimal(row.qty_reserved or 0), Decimal(0))
        if needed < Decimal(row.qty_planned or 0):
            raise HTTPException(409, f"{ln.product_code}: đã lập lệnh gia công {Decimal(row.qty_planned).normalize():f}, "
                                     f"không giảm số sản xuất xuống {qty.normalize():f} được")
        changed.append(f"{ln.product_code}: {Decimal(row.qty_ordered).normalize():f} → {qty.normalize():f}")
        row.qty_ordered, row.qty_needed, row.updated_by = qty, needed, user.id
    db.flush()
    if changed:
        po.all_orders_created, po.updated_by = False, user.id   # số cần làm đổi nên cờ "đã lập đủ lệnh" hết đúng
        record_decision(db, user.id, ENTITY, po.id, DecisionAction.CONFIRM, doc_code=po.code, evidence=[
            ("Đổi số sản xuất do chọn lại tồn kho", so.code), *[("Dòng", c) for c in changed[:30]]])


def remove_unconfirmed(db: Session, po_id: int, user) -> None:
    """Đơn CRM thu hồi yêu cầu: xóa mềm đơn sản xuất còn Chưa xác nhận."""
    po = db.get(ProductionOrder, po_id) if po_id else None
    if po is None or po.is_deleted:
        return
    if po.confirm_status != C.UNCONFIRMED:
        raise HTTPException(409, "Phía sản xuất đã xác nhận đơn, không thu hồi được")
    po.is_deleted, po.deleted_at, po.deleted_by = True, datetime.now(), user.id


def processing_flag(po: ProductionOrder) -> str:
    """Hạn xử lý của ĐP TP (QT04 bước 1.0): quá 3 ngày chưa xác nhận là Lưu ý, quá 5 ngày là Trễ."""
    if po.confirm_status != C.UNCONFIRMED or not po.received_at:
        return ""
    days = (datetime.now() - po.received_at).days
    return "late" if days > LATE_DAYS else "warn" if days > WARN_DAYS else ""


# ── Dòng: mẫu Lab, tạm giữ ─────────────────────────────────────────────────────

def lines_of(db: Session, order_id: int) -> list[ProductionOrderLine]:
    return (db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order_id)
            .order_by(ProductionOrderLine.line_no).all())


def reserved_finished(db: Session, company_id: int, warehouse_code: str, product_code: str, exclude_line_id: int = 0) -> Decimal:
    q = (db.query(func.coalesce(func.sum(ProductionOrderLine.qty_reserved), 0))
         .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
         .filter(ProductionOrder.company_id == company_id, ProductionOrder.is_deleted.is_(False),
                 ProductionOrder.confirm_status.in_([int(C.UNCONFIRMED), int(C.CONFIRMED)]),
                 ProductionOrderLine.reserve_warehouse_code == warehouse_code,
                 ProductionOrderLine.product_code == product_code, ProductionOrderLine.reserve_released.is_(False),
                 ProductionOrderLine.id != exclude_line_id))
    return Decimal(q.scalar() or 0)


def _ensure_open(po: ProductionOrder) -> None:
    if po.confirm_status in (C.REJECTED, C.CANCELLED) or po.production_status == ProductionStatus.DONE:
        raise HTTPException(400, "Đơn sản xuất đã từ chối, đã hủy hoặc đã hoàn thành")


def update_line(db: Session, po: ProductionOrder, line: ProductionOrderLine, data, user) -> None:
    """Sửa SL mẫu (lý do khi khác 2), tạm giữ thành phẩm (kho + SL) hoặc bỏ giữ. Chặn giữ quá tồn khả dụng; chặn giảm số cần
    dưới số đã lập lệnh."""
    from app.modules.finished_stock.lots import held_at_warehouse
    from app.modules.inventory.model import Inventory

    _ensure_open(po)
    fields = data.model_fields_set
    if "qty_sample" in fields and data.qty_sample is not None:
        if Decimal(data.qty_sample) != DEFAULT_SAMPLE_QTY and not (data.sample_note or "").strip():
            raise HTTPException(422, "Đổi số mẫu Lab khác 2 phải ghi lý do")
        line.qty_sample, line.sample_note = data.qty_sample, (data.sample_note or "")[:500]
    if "release_reservation" in fields and data.release_reservation:
        line.reserve_released = True
    elif "qty_reserved" in fields and data.qty_reserved is not None:
        wh = (data.reserve_warehouse_code or line.reserve_warehouse_code or "").strip()
        qty = Decimal(data.qty_reserved)
        if qty > 0:
            if not wh:
                raise HTTPException(422, "Chọn kho tạm giữ thành phẩm")
            row = (db.query(Inventory).filter(Inventory.company_id == po.company_id, Inventory.warehouse_code == wh,
                                              Inventory.product_code == line.product_code).first())
            have = Decimal(row.qty or 0) if row else Decimal(0)
            free = (have - reserved_finished(db, po.company_id, wh, line.product_code, exclude_line_id=line.id)
                    - held_at_warehouse(db, po.company_id, wh, {line.product_code}).get(line.product_code, Decimal(0)))
            if qty > free:
                raise HTTPException(422, f"Kho {wh} chỉ còn {max(free, Decimal(0)).normalize():f} {line.unit} "
                                         f"mã {line.product_code} chưa ai giữ")
            if qty > Decimal(line.qty_ordered):
                raise HTTPException(422, "Không giữ quá số lượng đặt")
        line.qty_reserved, line.reserve_warehouse_code, line.reserve_released = qty, wh if qty > 0 else "", False
    _apply_coordination_fields(db, po, line, data, fields)
    needed = Decimal(line.qty_ordered) + Decimal(line.qty_sample) - Decimal(line.qty_reserved or 0)
    if needed < Decimal(line.qty_planned or 0):
        raise HTTPException(422, f"Số cần sản xuất ({needed.normalize():f}) thấp hơn số đã lập lệnh gia công "
                                 f"({Decimal(line.qty_planned).normalize():f})")
    line.qty_needed, line.updated_by = max(needed, Decimal(0)), user.id
    db.flush()


_COORD_FIELDS = ("stage", "materials_ready_date", "qty_materials_ready", "supplier_ready_date", "plan_note", "invoice_status",
                 "qty_sent_to_supplier", "receive_plan_date", "receive_vehicle", "lot_no", "lot_date", "stock_out_no",
                 "btp_source", "coordinator_note")
_COORD_NULLABLE = ("materials_ready_date", "supplier_ready_date", "receive_plan_date", "lot_date")


def _apply_coordination_fields(db: Session, po: ProductionOrder, line: ProductionOrderLine, data, fields: set[str]) -> None:
    """Các cột sổ điều phối của một dòng (sheet ĐIỀU PHỐI) — chỉ ghi được khi đơn đã phân bổ nhân viên điều phối. Gửi `null`
    ở ô ngày là xóa ngày."""
    if fields & (set(_COORD_FIELDS) | {"actual_supplier_id"}):
        _ensure_assigned(po)
    for k in _COORD_FIELDS:
        if k not in fields:
            continue
        value = getattr(data, k)
        if value is None and k not in _COORD_NULLABLE:
            continue
        setattr(line, k, int(value) if hasattr(value, "value") else (value.strip() if isinstance(value, str) else value))
    if "actual_supplier_id" in fields and data.actual_supplier_id is not None:
        line.actual_supplier_id = _supplier(db, data.actual_supplier_id).id if data.actual_supplier_id else 0


# ── Duyệt điều phối: một vòng, Trưởng bộ phận sản xuất duyệt (Admin SX duyệt thay) ─────

def _ensure_dispatch(po: ProductionOrder, expected: D, what: str) -> None:
    if po.confirm_status != C.UNCONFIRMED:
        raise HTTPException(400, "Đơn đã xác nhận, từ chối hoặc đã hủy")
    if po.dispatch_status != expected:
        raise HTTPException(409, f"Đơn đang ở bước *{label_of('production_dispatch_status', po.dispatch_status)}*, "
                                 f"không {what} được nữa")


def _ensure_assigned(po: ProductionOrder) -> None:
    if po.dispatch_status != D.ASSIGNED:
        raise HTTPException(409, "Đơn chưa duyệt điều phối (Trưởng bộ phận sản xuất duyệt và giao chuyên viên điều phối)")


def can_decide(db: Session, user) -> tuple[bool, bool]:
    """(được duyệt, là duyệt thay). Trưởng bộ phận sản xuất giữ `production_dispatch.approve`; Admin sản xuất giữ `write` và
    duyệt thay được."""
    from app.core.auth import user_has_permission

    if user_has_permission(db, user, "production_dispatch", "approve"):
        return True, False
    if user_has_permission(db, user, "production_dispatch", "write"):
        return True, True
    return False, False


def _ensure_decider(db: Session, po: ProductionOrder, user) -> bool:
    """Chặn khi đơn không còn chờ duyệt hoặc người bấm không phải TBP sản xuất / Admin SX. Trả cờ duyệt thay."""
    _ensure_dispatch(po, D.PENDING_APPROVAL, "duyệt")
    allowed, on_behalf = can_decide(db, user)
    if not allowed:
        raise HTTPException(403, "Đơn chờ Trưởng bộ phận sản xuất duyệt (Admin sản xuất duyệt thay được)")
    return on_behalf


def approve_dispatch(db: Session, po: ProductionOrder, note: str, assignments, user) -> None:
    """Duyệt đơn sản xuất và giao chuyên viên điều phối cho từng dòng (dòng không gửi giữ người đã tự gán / người gợi ý). Còn
    dòng không có người, hay người đã nghỉ → 422. Admin SX duyệt thì ghi là duyệt thay."""
    on_behalf = _ensure_decider(db, po, user)
    _assign(db, po, assignments, user)
    now = datetime.now()
    po.dispatch_status = int(D.ASSIGNED)
    po.manager_approved_by, po.manager_approved_at = user.id, now
    po.manager_note, po.updated_by = (note or "").strip()[:500], user.id
    po.admin_approved_by, po.admin_approved_at = (user.id, now) if on_behalf else (0, None)
    record_decision(db, user.id, ENTITY, po.id, DecisionAction.APPROVE, doc_code=po.code,
                    evidence=[("Bước", "Admin sản xuất duyệt thay Trưởng bộ phận sản xuất" if on_behalf
                               else "Trưởng bộ phận sản xuất duyệt"), ("Ghi chú", note or "—")])
    db.flush()


def return_for_edit(db: Session, po: ProductionOrder, reason: str, user) -> str:
    """*Yêu cầu chỉnh sửa* (C-06, bắt buộc lý do): trả đơn về Kinh doanh; lý do hiện trên đơn CRM, đơn CRM vẫn *Chưa xác nhận*."""
    _ensure_decider(db, po, user)
    reason = (reason or "").strip()[:500]
    po.dispatch_status = int(D.RETURNED)
    po.return_reason, po.returned_by, po.returned_at, po.updated_by = reason, user.id, datetime.now(), user.id
    record_decision(db, user.id, ENTITY, po.id, DecisionAction.RETURN, doc_code=po.code, reason=reason,
                    evidence=[("Trả về", "Kinh doanh")])
    _sync_sales(db, po, reject_reason=f"Sản xuất yêu cầu chỉnh sửa: {reason}")
    return "Đã trả đơn về Kinh doanh chỉnh sửa"


def resubmit(db: Session, po: ProductionOrder, note: str, user) -> None:
    """Kinh doanh *Gửi lại* đơn bị yêu cầu chỉnh sửa → về *Chờ TBP sản xuất duyệt* (một lượt mới; lượt bị trả vẫn ở sổ vết).
    Ngày nhận đơn giữ nguyên ngày nhận lần đầu nên mốc Lưu ý / Trễ không tính lại."""
    if po.confirm_status != C.UNCONFIRMED or po.dispatch_status != D.RETURNED:
        raise HTTPException(409, "Chỉ gửi lại được đơn đang bị trả về Kinh doanh chỉnh sửa")
    note = (note or "").strip()[:500]
    po.dispatch_status, po.resubmit_note, po.updated_by = int(D.PENDING_APPROVAL), note, user.id
    record_decision(db, user.id, ENTITY, po.id, DecisionAction.SUBMIT, doc_code=po.code,
                    evidence=[("Bước", "Kinh doanh gửi lại sau khi chỉnh sửa"), ("Ghi chú", note or "—")])
    _sync_sales(db, po, reject_reason="")


def reject_in_dispatch(db: Session, po: ProductionOrder, reason: str, user) -> None:
    """*Hủy bỏ* trên thanh duyệt = từ chối sản xuất có lý do, bởi Trưởng bộ phận sản xuất hoặc Admin SX."""
    _ensure_decider(db, po, user)
    reject(db, po, reason, user)


def coordinator_options(db: Session) -> list[dict]:
    """Nhân sự chọn được làm chuyên viên điều phối: người giữ vai trò Nhân viên điều phối sản xuất / QLSX / Admin SX, người có
    trong bảng phân công, cộng CVSX đang phụ trách một NCC (sơ đồ SX & MTCV)."""
    from app.modules.employee.model import Employee
    from app.modules.role.model import Role
    from app.modules.supplier.model import Supplier
    from app.modules.user.model import User, UserRole

    from .model import ProductionCoordinatorAssignment as A

    role_ids = [r for (r,) in db.query(Role.id).filter(Role.code.in_(("prod_coordinator", "prod_manager", "prod_admin")))]
    emp_ids = {e for (e,) in db.query(User.employee_id).join(UserRole, UserRole.user_id == User.id)
               .filter(UserRole.role_id.in_(role_ids), User.employee_id > 0)} if role_ids else set()
    emp_ids |= {e for (e,) in db.query(Supplier.coordinator_employee_id).filter(Supplier.coordinator_employee_id > 0)}
    emp_ids |= {e for (e,) in db.query(A.employee_id).filter(A.employee_id > 0)}
    emp_ids |= {e for (e,) in db.query(A.backup_employee_id).filter(A.backup_employee_id > 0)}
    rows = (db.query(Employee.id, Employee.code, Employee.full_name).filter(Employee.id.in_(emp_ids),
            Employee.is_active.is_(True)).order_by(Employee.full_name).all()) if emp_ids else []
    return [{"id": r.id, "code": r.code or "", "name": r.full_name or ""} for r in rows]


def assigned_coordinator(db: Session, supplier_id: int) -> int:
    """Chuyên viên phân công cho NCC (bảng *Phân công chuyên viên điều phối*; người chính nghỉ thì người dự phòng), không có
    dòng phân công thì CVSX phụ trách ghi trên NCC."""
    from app.modules.employee.model import Employee
    from app.modules.supplier.model import Supplier

    from .model import ProductionCoordinatorAssignment as A

    if not supplier_id:
        return 0
    row = db.query(A).filter(A.supplier_id == supplier_id, A.is_active.is_(True)).first()
    if row is not None:
        for emp in (row.employee_id, row.backup_employee_id):
            if emp and db.query(Employee.id).filter(Employee.id == emp, Employee.is_active.is_(True)).first():
                return int(emp)
    return int(db.query(Supplier.coordinator_employee_id).filter(Supplier.id == supplier_id).scalar() or 0)


def _suggested_coordinator(db: Session, line: ProductionOrderLine) -> int:
    """Người gợi ý cho dòng: người đã gán → phân công của NCC sản xuất thực tế → CVSX chép trên dòng đơn hàng KD → phân công
    của NCC Kinh doanh đề xuất."""
    from app.modules.sales_order.model import SalesOrderLine

    if line.coordinator_employee_id:
        return int(line.coordinator_employee_id)
    emp = assigned_coordinator(db, line.actual_supplier_id)
    if emp:
        return emp
    sl = db.query(SalesOrderLine.coordinator_employee_id, SalesOrderLine.proposed_supplier_id).filter(
        SalesOrderLine.id == line.sales_order_line_id).first() if line.sales_order_line_id else None
    if sl is not None and sl.coordinator_employee_id:
        return int(sl.coordinator_employee_id)
    return assigned_coordinator(db, sl.proposed_supplier_id) if sl is not None else 0


def _assign(db: Session, po: ProductionOrder, assignments, user) -> None:
    from app.modules.employee.model import Employee

    lines = {ln.id: ln for ln in lines_of(db, po.id)}
    picked = {a.line_id: a.coordinator_employee_id for a in assignments}
    unknown = [i for i in picked if i not in lines]
    if unknown:
        raise HTTPException(422, f"Dòng #{unknown[0]} không thuộc đơn sản xuất này")
    want = {lid: picked.get(lid) or _suggested_coordinator(db, ln) for lid, ln in lines.items()}
    missing = [lines[lid].product_code for lid, emp in want.items() if not emp]
    if missing:
        raise HTTPException(422, "Chưa giao chuyên viên điều phối cho dòng: " + ", ".join(missing[:10]))
    active = {e for (e,) in db.query(Employee.id).filter(Employee.id.in_(set(want.values())), Employee.is_active.is_(True))}
    bad = sorted({e for e in want.values() if e not in active})
    if bad:
        raise HTTPException(422, "Chuyên viên điều phối không có trong danh mục hoặc đã nghỉ")
    for lid, emp in want.items():
        lines[lid].coordinator_employee_id, lines[lid].updated_by = emp, user.id


def reassign(db: Session, po: ProductionOrder, assignments, user) -> None:
    """Đổi chuyên viên điều phối sau khi đã duyệt (Trưởng bộ phận sản xuất hoặc Admin SX)."""
    _ensure_open(po)
    _ensure_assigned(po)
    if not can_decide(db, user)[0]:
        raise HTTPException(403, "Chỉ Trưởng bộ phận sản xuất hoặc Admin sản xuất đổi được chuyên viên điều phối")
    _assign(db, po, assignments, user)
    db.flush()


# ── Bảng kiểm 7 nhóm ─────────────────────────────────────────────────────────────

def checks_of(db: Session, order_id: int) -> list[ProductionOrderCheck]:
    """Bảng kiểm của đơn, xếp theo dòng chảy QT04 bước 2 (Pháp lý → XLSC → NL/BTP → VTBB → Giá vốn → QLDL → QLSX)."""
    rows = db.query(ProductionOrderCheck).filter(ProductionOrderCheck.order_id == order_id).all()
    return sorted(rows, key=lambda r: (check_parties.flow_rank(r.check_group), r.id))


def set_check(db: Session, po: ProductionOrder, group: int, status: int, note: str, data: dict | None, user) -> None:
    import json

    _ensure_open(po)
    _ensure_assigned(po)
    if int(group) not in check_parties.editable_groups(db, user):
        qt, party, _roles = check_parties.CHECK_PARTIES.get(ProductionCheckGroup(int(group)), ("", "bên phụ trách", ()))
        raise HTTPException(403, f"Nhóm {label_of('production_check_group', group)} do {party} duyệt ({qt})")
    if po.confirm_status == C.CONFIRMED and group != ProductionCheckGroup.QLSX:
        #  Sau khi xác nhận vẫn ghi được (ví dụ cập nhật giá vốn), nhưng không được đổi thành Không đạt âm thầm.
        if status == CheckStatus.FAILED:
            raise HTTPException(400, "Đơn đã xác nhận; muốn dừng đơn thì hủy đơn hoặc điều chỉnh có lý do")
    row = next((c for c in checks_of(db, po.id) if c.check_group == group), None)
    if row is None:
        raise HTTPException(404, "Không có nhóm kiểm này")
    if status == CheckStatus.FAILED and not (note or "").strip():
        raise HTTPException(422, "Nhóm kiểm Không đạt phải ghi lý do")
    if data is not None:
        if len(json.dumps(data, ensure_ascii=False).encode("utf-8")) > _DATA_MAX_BYTES:
            raise HTTPException(422, "Dữ liệu của nhóm kiểm quá dài (tối đa 4 KB)")
        row.data = data
    row.status, row.note = int(status), (note or "")[:500]
    row.checked_by, row.checked_at, row.updated_by = user.id, datetime.now(), user.id
    record_decision(db, user.id, ENTITY, po.id, DecisionAction.CONFIRM if status == CheckStatus.PASSED
                    else DecisionAction.UNCONFIRM, doc_code=po.code,
                    evidence=[("Nhóm kiểm", label_of("production_check_group", group)),
                              ("Kết quả", label_of("check_status", status)), ("Ghi chú", note or "—")])
    db.flush()


def all_checks_passed(db: Session, order_id: int) -> bool:
    rows = checks_of(db, order_id)
    return len(rows) == len(ProductionCheckGroup) and all(r.status == CheckStatus.PASSED for r in rows)


def suggest_checks(db: Session, po: ProductionOrder) -> dict[int, dict]:
    """Gợi ý cho từng nhóm từ dữ liệu thật — không tự duyệt. `level`: ok | warn | unknown."""
    from . import material_plan

    lines = lines_of(db, po.id)
    no_bom = [ln.product_code for ln in lines if not material_plan.bom_for(db, ln.product_code)[0]]
    plan = material_plan.plan_for_order(db, po)
    short = [r["material_code"] for r in plan["rows"] if r["shortage"] > 0]
    out = {
        int(ProductionCheckGroup.VTBB): (
            {"level": "warn", "text": "Chưa có định mức bao bì: " + ", ".join(no_bom)} if no_bom else
            {"level": "warn", "text": "Thiếu vật tư: " + ", ".join(short[:8])} if short else
            {"level": "ok", "text": "Đủ định mức và đủ vật tư bao bì cho số cần sản xuất"}),
        int(ProductionCheckGroup.NL_BTP): {"level": "unknown",
                                           "text": "Định mức BTP (BĐM thành phẩm) chưa có trên ERP; nhóm NL/BTP tự xác nhận"},
        int(ProductionCheckGroup.LEGAL): {"level": "unknown", "text": "Kiểm giấy tờ pháp lý còn hạn của từng mã"},
        int(ProductionCheckGroup.COST): {"level": "unknown", "text": "Giá vốn tạm: lập phiếu duyệt giá theo QT03 mục 2.B"},
    }
    return out


# ── Xác nhận, từ chối, hủy, điều chỉnh ──────────────────────────────────────────

def _supplier(db: Session, supplier_id: int):
    from app.modules.supplier.model import Supplier

    sup = db.get(Supplier, int(supplier_id or 0)) if supplier_id else None
    if sup is None or getattr(sup, "is_deleted", False):
        raise HTTPException(422, "Chọn NCC gia công trong danh mục Nhà cung cấp")
    return sup


def _sync_sales(db: Session, po: ProductionOrder, **kw) -> None:
    from app.modules.sales_order.service import apply_production_progress

    apply_production_progress(db, po.sales_order_id, **kw)


def confirm(db: Session, po: ProductionOrder, supplier_id: int, user) -> None:
    if po.confirm_status != C.UNCONFIRMED:
        raise HTTPException(400, "Chỉ xác nhận được đơn đang Chưa xác nhận")
    _ensure_assigned(po)
    if not all_checks_passed(db, po.id):
        pending = [label_of("production_check_group", c.check_group) for c in checks_of(db, po.id)
                   if c.status != CheckStatus.PASSED]
        raise HTTPException(409, "Chưa đủ điều kiện, còn nhóm chưa Duyệt: " + ", ".join(pending))
    sup = _supplier(db, supplier_id)
    po.supplier_id, po.confirm_status = sup.id, int(C.CONFIRMED)
    po.confirmed_by, po.confirmed_at, po.updated_by = user.id, datetime.now(), user.id
    record_decision(db, user.id, ENTITY, po.id, DecisionAction.APPROVE, doc_code=po.code,
                    evidence=[("NCC gia công", sup.name), ("Đơn CRM", po.sales_order_code)])
    _sync_sales(db, po, request_status=PR.CONFIRMED)


def _has_live_outsource(db: Session, po_id: int) -> bool:
    from app.modules.outsource_order.model import OutsourceOrder

    return db.query(OutsourceOrder.id).filter(
        OutsourceOrder.production_order_id == po_id, OutsourceOrder.is_deleted.is_(False),
        OutsourceOrder.status != int(OutsourceOrderStatus.CANCELLED)).first() is not None


def reject(db: Session, po: ProductionOrder, reason: str, user) -> None:
    if po.confirm_status not in (C.UNCONFIRMED, C.CONFIRMED):
        raise HTTPException(400, "Đơn đã từ chối hoặc đã hủy")
    if _has_live_outsource(db, po.id):
        raise HTTPException(409, "Đơn đã có lệnh gia công, không từ chối được; hủy lệnh hoặc hủy đơn")
    po.confirm_status, po.reject_reason, po.updated_by = int(C.REJECTED), reason[:500], user.id
    for ln in lines_of(db, po.id):
        ln.reserve_released = True
    record_decision(db, user.id, ENTITY, po.id, DecisionAction.REJECT, doc_code=po.code, reason=reason)
    _sync_sales(db, po, request_status=PR.REJECTED, reject_reason=reason)


def cancel(db: Session, po: ProductionOrder, reason: str, user) -> None:
    """Hủy đơn (QT04 phần B). Lệnh gia công còn chạy phải hủy trước (đã gửi NCC: NCC đồng ý hủy hay chưa là việc của lệnh)."""
    if po.confirm_status in (C.REJECTED, C.CANCELLED):
        raise HTTPException(400, "Đơn đã từ chối hoặc đã hủy")
    if _has_live_outsource(db, po.id):
        raise HTTPException(409, "Còn lệnh gia công chưa hủy; hủy từng lệnh (ghi NCC có chấp nhận hủy không) rồi hủy đơn")
    po.confirm_status, po.cancel_reason, po.updated_by = int(C.CANCELLED), reason[:500], user.id
    for ln in lines_of(db, po.id):
        ln.reserve_released = True
    record_decision(db, user.id, ENTITY, po.id, DecisionAction.CANCEL, doc_code=po.code, reason=reason)
    _sync_sales(db, po, request_status=PR.CANCELLED, reject_reason=f"Đã hủy đơn sản xuất: {reason}")


def set_all_orders_created(db: Session, po: ProductionOrder, value: bool, user) -> None:
    if po.confirm_status != C.CONFIRMED:
        raise HTTPException(400, "Chỉ đánh dấu được đơn đã xác nhận")
    po.all_orders_created, po.updated_by = bool(value), user.id
    recompute_production_status(db, po)


def recompute_production_status(db: Session, po: ProductionOrder) -> None:
    """Trạng thái sản xuất suy ra từ lệnh gia công (lệnh hủy không tính) + cờ *Đã lập đủ lệnh*; chép SL về đơn CRM."""
    from app.modules.outsource_order.model import OutsourceOrder

    orders = (db.query(OutsourceOrder).filter(OutsourceOrder.production_order_id == po.id,
                                              OutsourceOrder.is_deleted.is_(False),
                                              OutsourceOrder.status != int(OutsourceOrderStatus.CANCELLED)).all())
    running = {OutsourceOrderStatus.NO_SCHEDULE, OutsourceOrderStatus.IN_PRODUCTION, OutsourceOrderStatus.READY}
    statuses = {OutsourceOrderStatus(o.status) for o in orders}
    if not orders or statuses <= {OutsourceOrderStatus.NOT_SENT}:
        new = ProductionStatus.NOT_STARTED
    elif statuses & running:
        new = ProductionStatus.IN_PROGRESS
    elif statuses == {OutsourceOrderStatus.DONE}:
        new = ProductionStatus.DONE if po.all_orders_created else ProductionStatus.IN_PROGRESS
    elif OutsourceOrderStatus.PAUSED in statuses and not (statuses & running):
        new = ProductionStatus.PAUSED
    else:
        new = ProductionStatus.IN_PROGRESS
    #  Đơn đã hoàn thành rồi bị bỏ cờ thì giữ nguyên (như MISA).
    if not (po.production_status == ProductionStatus.DONE and new != ProductionStatus.DONE and not po.all_orders_created):
        po.production_status = int(new)
    #  Cộng SL từ lệnh lên dòng đơn sản xuất, rồi chép lên đơn CRM.
    per_line: dict[int, list[Decimal]] = {}
    for o in orders:
        acc = per_line.setdefault(o.production_order_line_id, [Decimal(0), Decimal(0), Decimal(0)])
        acc[0] += Decimal(o.qty)
        acc[1] += Decimal(o.qty_produced or 0)
        acc[2] += Decimal(o.qty_stocked or 0)
    progress = {}
    for ln in lines_of(db, po.id):
        planned, produced, stocked = per_line.get(ln.id, [Decimal(0)] * 3)
        ln.qty_planned, ln.qty_produced, ln.qty_stocked = planned, produced, stocked
        if ln.sales_order_line_id:
            progress[ln.sales_order_line_id] = (produced, stocked)
    _sync_sales(db, po, production_status=po.production_status, line_progress=progress)
    db.flush()


# ── Hồ sơ sản xuất theo NCC (P12) ──────────────────────────────────────────────

def profile_of(db: Session, supplier_id: int) -> SupplierProductionProfile | None:
    if not supplier_id:
        return None
    return db.query(SupplierProductionProfile).filter(SupplierProductionProfile.supplier_id == supplier_id).first()


def save_profile(db: Session, supplier_id: int, data, user) -> SupplierProductionProfile:
    _supplier(db, supplier_id)
    row = profile_of(db, supplier_id)
    if row is None:
        row = SupplierProductionProfile(supplier_id=supplier_id, created_by=user.id)
        db.add(row)
    for k, v in data.model_dump(exclude_unset=True).items():
        if k == "holidays" and v is not None:
            v = sorted({d.isoformat() for d in v})
        setattr(row, k, v)
    row.updated_by = user.id
    db.flush()
    return row


# ── Đọc ───────────────────────────────────────────────────────────────────────

def _names(db: Session, model, ids: set[int]) -> dict[int, str]:
    ids = {i for i in ids if i}
    return {r.id: r.name for r in db.query(model.id, model.name).filter(model.id.in_(ids))} if ids else {}


def _user_name(db: Session, user_id: int) -> str:
    from app.core.audit import resolve_actor

    return resolve_actor(db, user_id) if user_id else ""


def can_see_price(db: Session, user) -> bool:
    from app.core.auth import user_has_permission

    return user_has_permission(db, user, "production_price", "read")


def _employee_names(db: Session, ids: set[int]) -> dict[int, str]:
    from app.modules.employee.model import Employee

    ids = {i for i in ids if i}
    return dict(db.query(Employee.id, Employee.full_name).filter(Employee.id.in_(ids)).all()) if ids else {}


_COORD_OUT = _COORD_FIELDS + ("coordinator_employee_id", "actual_supplier_id")
_SALES_LINE_OUT = ("line_code", "legal_name", "formula_line", "btp_color", "proposed_supplier_name", "sample_note",
                   "other_requirements", "customer_materials", "extra_packaging", "production_note")


def _coordination_of(db: Session, line: ProductionOrderLine) -> dict:
    """Sổ điều phối của một dòng kèm nhãn, tên người / NCC, thông tin KD của dòng đơn hàng và các lần sản xuất / đã nhận."""
    from app.modules.sales_order.model import SalesOrderLine, SalesOrderLineBatch
    from app.modules.supplier.model import Supplier

    out = {k: (float(getattr(line, k)) if isinstance(getattr(line, k), Decimal) else getattr(line, k)) for k in _COORD_OUT}
    out.update(stage_label=label_of("production_line_stage", line.stage),
               invoice_status_label=label_of("receipt_invoice_status", line.invoice_status),
               btp_source_label=label_of("btp_source", line.btp_source),
               coordinator_name=_employee_names(db, {line.coordinator_employee_id}).get(line.coordinator_employee_id, ""),
               suggested_coordinator_id=_suggested_coordinator(db, line),
               actual_supplier_name=(db.query(Supplier.code).filter(Supplier.id == line.actual_supplier_id).scalar() or "")
               if line.actual_supplier_id else "")
    sl = db.query(SalesOrderLine).filter(SalesOrderLine.id == line.sales_order_line_id).first() \
        if line.sales_order_line_id else None
    out["sales"] = {k: getattr(sl, k, "") or "" for k in _SALES_LINE_OUT} if sl else {}
    batches = (db.query(SalesOrderLineBatch).filter(SalesOrderLineBatch.line_id == line.sales_order_line_id)
               .order_by(SalesOrderLineBatch.batch_no, SalesOrderLineBatch.id).all()) if line.sales_order_line_id else []
    #  Đủ cột + `id` (11/12/2026): đường ghi của đơn hàng ghi THEO id, gửi lần thiếu id là xóa lần cũ (mất phiếu giao).
    from .board_service import batch_dict

    out["batches"] = [batch_dict(db, b) for b in batches]
    ready = sum((Decimal(b.ready_qty) for b in batches), Decimal(0))
    received = sum((Decimal(b.received_qty) for b in batches), Decimal(0))
    sent = Decimal(line.qty_sent_to_supplier or 0) or Decimal(line.qty_needed or 0)
    out["qty_ready_total"], out["qty_received_total"] = float(ready), float(received)
    #  Cột *Thành phẩm sẵn kho NCC chưa nhận* (= SL còn lại sẵn kho NCC) và *số lượng chưa SX* của sheet ĐIỀU PHỐI.
    out["qty_ready_not_received"] = float(max(ready - received, Decimal(0)))
    out["qty_not_produced"] = float(max(sent - ready, Decimal(0)))
    return out


def serialize(db: Session, orders: list[ProductionOrder], user, with_detail: bool = False) -> list[dict]:
    from app.modules.company.model import Company
    from app.modules.sales_order.model import SalesOrder, SalesOrderLine
    from app.modules.supplier.model import Supplier

    companies = _names(db, Company, {o.company_id for o in orders})
    suppliers = _names(db, Supplier, {o.supplier_id for o in orders} | {o.suggested_supplier_id for o in orders})
    see_price = can_see_price(db, user)
    out = []
    for o in orders:
        row = {c.name: getattr(o, c.name) for c in ProductionOrder.__table__.columns}
        lines = lines_of(db, o.id)
        checks = checks_of(db, o.id)
        row.update(dispatch_status_label=label_of("production_dispatch_status", o.dispatch_status),
                   admin_approved_by_name=_user_name(db, o.admin_approved_by),
                   manager_approved_by_name=_user_name(db, o.manager_approved_by),
                   returned_by_name=_user_name(db, o.returned_by),
                   #  Admin sản xuất duyệt thay Trưởng bộ phận sản xuất (11/12/2026).
                   approved_on_behalf=bool(o.admin_approved_by and o.admin_approved_by == o.manager_approved_by),
                   confirm_status_label=label_of("production_confirm_status", o.confirm_status),
                   production_status_label=label_of("production_status", o.production_status),
                   company_name=companies.get(o.company_id, ""), supplier_name=suppliers.get(o.supplier_id, ""),
                   suggested_supplier_name=suppliers.get(o.suggested_supplier_id, ""),
                   processing_flag=processing_flag(o), confirmed_by_name=_user_name(db, o.confirmed_by),
                   checks_passed=sum(1 for c in checks if c.status == CheckStatus.PASSED), checks_total=len(checks),
                   ready=len(checks) == len(ProductionCheckGroup) and all(c.status == CheckStatus.PASSED for c in checks),
                   coordinator_names=sorted({n for n in (_employee_names(db, {x.coordinator_employee_id for x in lines})
                                                         .values()) if n}),
                   total_needed=float(sum((Decimal(x.qty_needed) for x in lines), Decimal(0))),
                   total_produced=float(sum((Decimal(x.qty_produced) for x in lines), Decimal(0))),
                   total_stocked=float(sum((Decimal(x.qty_stocked) for x in lines), Decimal(0))),
                   product_summary=", ".join(f"{x.product_code} × {Decimal(x.qty_ordered).normalize():f}" for x in lines[:3])
                   + (" …" if len(lines) > 3 else ""), can_see_price=see_price)
        if with_detail:
            prices = {}
            if see_price:
                so = db.get(SalesOrder, o.sales_order_id)
                prices = {x.id: x for x in db.query(SalesOrderLine).filter(SalesOrderLine.order_id == o.sales_order_id)}
                row["sales_amount"] = float(so.amount) if so else None
            row["lines"] = [{**{k: (float(getattr(x, k)) if isinstance(getattr(x, k), Decimal) else getattr(x, k))
                                for k in ("id", "line_no", "sales_order_line_id", "product_code", "product_name", "unit",
                                          "qty_ordered", "qty_sample", "qty_reserved", "reserve_warehouse_code",
                                          "reserve_released", "qty_needed", "qty_planned", "qty_produced", "qty_stocked",
                                          "sample_note")},
                             "remaining_to_plan": float(max(Decimal(x.qty_needed) - Decimal(x.qty_planned), Decimal(0))),
                             **({"unit_price": float(prices[x.sales_order_line_id].unit_price)}
                                if see_price and x.sales_order_line_id in prices else {}),
                             **_coordination_of(db, x)} for x in lines]
            row["eligible_to_send"] = bool(row["ready"]) and o.dispatch_status == D.ASSIGNED
            suggestions = suggest_checks(db, o)
            mine = check_parties.editable_groups(db, user) if user is not None else set()
            parties = check_parties.CHECK_PARTIES
            row["checks"] = [{"id": c.id, "check_group": c.check_group,
                              "check_group_label": label_of("production_check_group", c.check_group),
                              "process": parties.get(ProductionCheckGroup(c.check_group), ("", "", ()))[0],
                              "party": parties.get(ProductionCheckGroup(c.check_group), ("", "", ()))[1],
                              "can_edit": int(c.check_group) in mine,
                              "status": c.status, "status_label": label_of("check_status", c.status), "note": c.note,
                              "data": c.data or {}, "checked_by_name": _user_name(db, c.checked_by),
                              "checked_at": c.checked_at, "suggestion": suggestions.get(c.check_group)} for c in checks]
        out.append(row)
    return out

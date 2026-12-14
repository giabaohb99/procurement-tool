"""Ba bảng theo dõi của Điều phối sản xuất và bảng phân công chuyên viên (người chủ chốt 11/12/2026, mỗi bảng một mục menu).

- **Tiến độ sản xuất**: các dòng sản phẩm đang sản xuất — dòng của đơn sản xuất đã xác nhận, đơn chưa hoàn thành, dòng chưa
  Hoàn thành / Hủy đơn.
- **Tiến độ gia công**: mỗi dòng là MỘT lần sản xuất / nhận hàng (`tab_sales_order_line_batch`, phân hệ đơn hàng ghi; ở đây chỉ
  đọc) của dòng đơn hàng đã sang sản xuất.
- **Quản lý nhập kho**: mỗi dòng đơn sản xuất đã xác nhận một dòng — tổng sẵn kho NCC, đã nhận, đã nhập kho thành phẩm (phiếu NCC
  báo có hàng sau KTCL), kho nhận, chi phí vận chuyển, hóa đơn. Ghi các lần qua đường của đơn hàng
  `PUT /api/sales-orders/{id}/lines/{line_id}/batches` (quyền `production_order.write`).
- **Phân công chuyên viên điều phối** theo NCC: đơn KD gửi sang tự gán theo bảng này.

Ba bảng theo dõi lọc phạm vi bằng `apply_scope` của khóa `production_order` trên đơn sản xuất. Bảng phân công là danh mục dùng
chung (không cột pháp nhân), gác bằng quyền hành động của `production_dispatch`.
"""
from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.production_codes import ProductionConfirmStatus as C, ProductionLineStage as L, ProductionStatus, label_of
from app.core.sort_order import build_blank_last_order, with_stable_tiebreak

from .model import ProductionCoordinatorAssignment, ProductionOrder, ProductionOrderLine

_Q = Decimal(0)


def _f(x) -> float:
    return float(x or 0)


def _employee_names(db: Session, ids: set[int]) -> dict[int, str]:
    from app.modules.employee.model import Employee

    ids = {i for i in ids if i}
    return dict(db.query(Employee.id, Employee.full_name).filter(Employee.id.in_(ids)).all()) if ids else {}


def _supplier_codes(db: Session, ids: set[int]) -> dict[int, str]:
    from app.modules.supplier.model import Supplier

    ids = {i for i in ids if i}
    return dict(db.query(Supplier.id, Supplier.code).filter(Supplier.id.in_(ids)).all()) if ids else {}


def _batches_by_line(db: Session, sales_line_ids: set[int]) -> dict[int, list]:
    from app.modules.sales_order.model import SalesOrderLineBatch as B

    out: dict[int, list] = {}
    ids = {i for i in sales_line_ids if i}
    if ids:
        for b in db.query(B).filter(B.line_id.in_(ids)).order_by(B.batch_no, B.id):
            out.setdefault(b.line_id, []).append(b)
    return out


def sort_query(query, request, allow: dict, tiebreak, default: list):
    """Xếp tại máy chủ theo `sort_by` / `sort_dir` (ô trống xuống cuối, khóa phụ id — luật §8); khóa lạ thì thứ tự mặc định."""
    key = (request.query_params.get("sort_by") or "").strip()
    direction = "desc" if (request.query_params.get("sort_dir") or "").lower() == "desc" else "asc"
    if key in allow:
        return query.order_by(*with_stable_tiebreak(build_blank_last_order(allow[key], direction), tiebreak))
    return query.order_by(*default)


def _line_filters(query, request, user):
    """Lọc chung của bảng theo dòng: từ khóa, NCC thực tế, chuyên viên, trạng thái dòng, đơn tôi điều phối."""
    q = (request.query_params.get("search") or "").strip()
    if q:
        like = f"%{q}%"
        query = query.filter(ProductionOrder.code.like(like) | ProductionOrder.customer_name.like(like)
                             | ProductionOrderLine.product_code.like(like) | ProductionOrderLine.product_name.like(like))
    for param, column in (("supplier_id", ProductionOrderLine.actual_supplier_id),
                          ("coordinator_employee_id", ProductionOrderLine.coordinator_employee_id),
                          ("stage", ProductionOrderLine.stage), ("company_id", ProductionOrder.company_id)):
        raw = (request.query_params.get(param) or "").strip()
        if raw:
            try:
                query = query.filter(column.in_([int(x) for x in raw.split(",") if x.strip()]))
            except ValueError:
                raise HTTPException(422, f"Giá trị lọc {param} không hợp lệ") from None
    if request.query_params.get("mine") in ("1", "true"):
        query = query.filter(ProductionOrderLine.coordinator_employee_id == int(getattr(user, "employee_id", 0) or -1))
    return query


def _line_head(po: ProductionOrder, ln: ProductionOrderLine, suppliers: dict, people: dict) -> dict:
    return {"line_id": ln.id, "production_order_id": po.id, "order_code": po.code, "sales_order_id": po.sales_order_id,
            "sales_order_line_id": ln.sales_order_line_id, "customer_name": po.customer_name, "company_id": po.company_id,
            "production_due": po.production_due, "line_no": ln.line_no, "product_code": ln.product_code,
            "product_name": ln.product_name, "unit": ln.unit, "actual_supplier_id": ln.actual_supplier_id,
            "actual_supplier_name": suppliers.get(ln.actual_supplier_id, ""),
            "coordinator_employee_id": ln.coordinator_employee_id,
            "coordinator_name": people.get(ln.coordinator_employee_id, ""),
            "stage": ln.stage, "stage_label": label_of("production_line_stage", ln.stage)}


# ── Tiến độ sản xuất ──────────────────────────────────────────────────────────────

PROGRESS_SORT = {"order_code": ProductionOrder.code, "product_code": ProductionOrderLine.product_code,
                 "production_due": ProductionOrder.production_due,
                 "supplier_ready_date": ProductionOrderLine.supplier_ready_date,
                 "customer_name": ProductionOrder.customer_name}


def progress_query(db: Session, request, user):
    query = (db.query(ProductionOrderLine, ProductionOrder)
             .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
             .filter(ProductionOrder.is_deleted.is_(False), ProductionOrder.confirm_status == int(C.CONFIRMED),
                     ProductionOrder.production_status != int(ProductionStatus.DONE),
                     ProductionOrderLine.stage.notin_([int(L.DONE), int(L.CANCELLED)])))
    return _line_filters(query, request, user)


def progress_rows(db: Session, pairs: list) -> list[dict]:
    lines = [ln for ln, _ in pairs]
    suppliers = _supplier_codes(db, {ln.actual_supplier_id for ln in lines})
    people = _employee_names(db, {ln.coordinator_employee_id for ln in lines})
    batches = _batches_by_line(db, {ln.sales_order_line_id for ln in lines})
    today = date.today()
    out = []
    for ln, po in pairs:
        bs = batches.get(ln.sales_order_line_id, [])
        ready = sum((Decimal(b.ready_qty) for b in bs), _Q)
        received = sum((Decimal(b.received_qty) for b in bs), _Q)
        sent = Decimal(ln.qty_sent_to_supplier or 0) or Decimal(ln.qty_needed or 0)
        due = ln.supplier_ready_date or po.production_due
        out.append({**_line_head(po, ln, suppliers, people),
                    "qty_needed": _f(ln.qty_needed), "qty_sent_to_supplier": _f(ln.qty_sent_to_supplier),
                    "qty_planned": _f(ln.qty_planned), "qty_ready_total": float(ready),
                    "qty_received_total": float(received), "qty_not_produced": float(max(sent - ready, _Q)),
                    "materials_ready_date": ln.materials_ready_date, "supplier_ready_date": ln.supplier_ready_date,
                    "plan_note": ln.plan_note, "batch_count": len(bs),
                    #  Trễ: quá ngày hẹn sẵn kho (hoặc hạn sẵn kho KD) mà chưa sản xuất đủ.
                    "late_days": (today - due).days if due and due < today and ready < sent else 0})
    return out


# ── Tiến độ gia công (các lần sản xuất / nhận hàng) ──────────────────────────────────

def batch_query(db: Session, request, user):
    from app.modules.sales_order.model import SalesOrderLineBatch as B

    query = (db.query(B, ProductionOrderLine, ProductionOrder)
             .join(ProductionOrderLine, ProductionOrderLine.sales_order_line_id == B.line_id)
             .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
             .filter(ProductionOrder.is_deleted.is_(False)))
    query = _line_filters(query, request, user)
    state = (request.query_params.get("state") or "").strip()
    if state == "pending":
        query = query.filter(B.received_qty < B.ready_qty)
    elif state == "received":
        query = query.filter(B.received_qty >= B.ready_qty, B.received_qty > 0)
    try:
        start = request.query_params.get("from")
        end = request.query_params.get("to")
        if start:
            query = query.filter(B.ready_date >= date.fromisoformat(start))
        if end:
            query = query.filter(B.ready_date <= date.fromisoformat(end))
    except ValueError:
        raise HTTPException(422, "Ngày không hợp lệ") from None
    return query


def batch_sort():
    from app.modules.sales_order.model import SalesOrderLineBatch as B

    return {"ready_date": B.ready_date, "received_date": B.received_date, "order_code": ProductionOrder.code,
            "product_code": ProductionOrderLine.product_code, "committed_date": B.committed_date}


_BATCH_OUT = ("id", "batch_no", "ready_date", "ready_qty", "received_date", "received_qty", "note", "warehouse_code",
              "carrier_code", "carrier_name", "ship_qty", "ship_unit", "shipping_unit_price", "shipping_amount", "other_cost",
              "invoice_no", "invoice_date", "committed_date", "std_days", "updated_at")


def batch_dict(db: Session, b, names: dict | None = None) -> dict:
    from app.core.audit import resolve_actor

    out = {k: (_f(getattr(b, k)) if isinstance(getattr(b, k, None), Decimal) else getattr(b, k, None)) for k in _BATCH_OUT}
    out["updated_by_name"] = (names or {}).get(b.updated_by) if names is not None else (
        resolve_actor(db, b.updated_by) if b.updated_by else "")
    return out


def batch_rows(db: Session, triples: list) -> list[dict]:
    from app.core.audit import resolve_actor

    lines = [ln for _, ln, _ in triples]
    suppliers = _supplier_codes(db, {ln.actual_supplier_id for ln in lines})
    people = _employee_names(db, {ln.coordinator_employee_id for ln in lines})
    actors = {u: resolve_actor(db, u) for u in {b.updated_by for b, _, _ in triples if b.updated_by}}
    out = []
    for b, ln, po in triples:
        row = {**_line_head(po, ln, suppliers, people), **batch_dict(db, b, actors)}
        row["batch_id"] = b.id
        row["qty_waiting"] = float(max(Decimal(b.ready_qty) - Decimal(b.received_qty), _Q))
        #  Trễ so ngày cam kết giao: đã nhận thì tính tới ngày nhận, chưa nhận thì tới hôm nay.
        end = b.received_date or (date.today() if Decimal(b.received_qty) < Decimal(b.ready_qty) else None)
        row["late_committed_days"] = (end - b.committed_date).days if b.committed_date and end and end > b.committed_date \
            else 0
        out.append(row)
    return out


# ── Quản lý nhập kho ──────────────────────────────────────────────────────────────

def stock_in_query(db: Session, request, user):
    query = (db.query(ProductionOrderLine, ProductionOrder)
             .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
             .filter(ProductionOrder.is_deleted.is_(False), ProductionOrder.confirm_status == int(C.CONFIRMED)))
    query = _line_filters(query, request, user)
    state = (request.query_params.get("state") or "").strip()
    if state == "open":
        query = query.filter(ProductionOrderLine.qty_stocked < ProductionOrderLine.qty_needed)
    elif state == "done":
        query = query.filter(ProductionOrderLine.qty_stocked >= ProductionOrderLine.qty_needed)
    return query


def _stocked_receipts(db: Session, line_ids: set[int]) -> dict[int, list]:
    from app.modules.outsource_order.model import OutsourceOrder, OutsourceReceipt

    out: dict[int, list] = {}
    ids = {i for i in line_ids if i}
    if ids:
        rows = (db.query(OutsourceReceipt, OutsourceOrder.production_order_line_id, OutsourceOrder.code)
                .join(OutsourceOrder, OutsourceOrder.id == OutsourceReceipt.order_id)
                .filter(OutsourceOrder.production_order_line_id.in_(ids), OutsourceOrder.is_deleted.is_(False))
                .order_by(OutsourceReceipt.report_date, OutsourceReceipt.id))
        for r, line_id, order_code in rows:
            out.setdefault(line_id, []).append({
                "receipt_id": r.id, "receipt_code": r.code, "outsource_order_code": order_code, "report_date": r.report_date,
                "qty": _f(r.qty), "qty_passed": _f(r.qty_passed), "qty_failed": _f(r.qty_failed),
                "qty_stocked": _f(r.qty_stocked), "stock_warehouse_code": r.stock_warehouse_code,
                "stocked_at": r.stocked_at, "lot_no": r.lot_no, "qc_status": r.qc_status,
                "qc_status_label": label_of("qc_status", r.qc_status)})
    return out


def stock_in_rows(db: Session, pairs: list) -> list[dict]:
    lines = [ln for ln, _ in pairs]
    suppliers = _supplier_codes(db, {ln.actual_supplier_id for ln in lines})
    people = _employee_names(db, {ln.coordinator_employee_id for ln in lines})
    batches = _batches_by_line(db, {ln.sales_order_line_id for ln in lines})
    receipts = _stocked_receipts(db, {ln.id for ln in lines})
    out = []
    for ln, po in pairs:
        bs = batches.get(ln.sales_order_line_id, [])
        ready = sum((Decimal(b.ready_qty) for b in bs), _Q)
        received = sum((Decimal(b.received_qty) for b in bs), _Q)
        rs = receipts.get(ln.id, [])
        out.append({**_line_head(po, ln, suppliers, people),
                    "qty_needed": _f(ln.qty_needed), "qty_ready_total": float(ready), "qty_received_total": float(received),
                    "qty_at_supplier": float(max(ready - received, _Q)), "qty_stocked": _f(ln.qty_stocked),
                    "qty_remaining": float(max(Decimal(ln.qty_needed or 0) - Decimal(ln.qty_stocked or 0), _Q)),
                    "batch_count": len(bs),
                    "last_received_date": max((b.received_date for b in bs if b.received_date), default=None),
                    "warehouses": sorted({b.warehouse_code for b in bs if b.warehouse_code}
                                         | {r["stock_warehouse_code"] for r in rs if r["stock_warehouse_code"]}),
                    "carriers": sorted({b.carrier_name or b.carrier_code for b in bs if b.carrier_name or b.carrier_code}),
                    "shipping_total": float(sum((Decimal(b.shipping_amount or 0) + Decimal(b.other_cost or 0) for b in bs),
                                                _Q)),
                    "invoiced_count": sum(1 for b in bs if b.invoice_no),
                    "stock_receipt_count": sum(1 for r in rs if r["qty_stocked"])})
    return out


def stock_in_detail(db: Session, ln: ProductionOrderLine, po: ProductionOrder, see_price: bool) -> dict:
    """Một dòng của bảng Quản lý nhập kho kèm đủ các lần (có `id` để ghi lại theo id), các lần NCC báo có hàng / nhập kho thành
    phẩm của lệnh gia công, và danh sách đơn vị vận chuyển để chọn."""
    from app.modules.sales_order.model import SalesOrder, SalesOrderLine
    from app.modules.sales_order.service import carrier_options

    row = stock_in_rows(db, [(ln, po)])[0]
    sl = db.get(SalesOrderLine, ln.sales_order_line_id) if ln.sales_order_line_id else None
    so = db.get(SalesOrder, po.sales_order_id) if po.sales_order_id else None
    bs = _batches_by_line(db, {ln.sales_order_line_id}).get(ln.sales_order_line_id, [])
    row.update(batches=[batch_dict(db, b) for b in bs], receipts=_stocked_receipts(db, {ln.id}).get(ln.id, []),
               carriers=carrier_options(db), sales_qty=_f(getattr(sl, "qty", 0)),
               #  Đơn giá bán chỉ trả cho người có `production_price.read` (cột Thành tiền nhận của bảng các lần).
               sales_unit_price=_f(getattr(sl, "unit_price", 0)) if see_price and sl is not None else None,
               sales_vat_pct=_f(getattr(sl, "vat_pct", 0)), order_date=getattr(so, "order_date", None))
    return row


# ── Phân công chuyên viên điều phối ────────────────────────────────────────────────

def assignment_rows(db: Session) -> list[dict]:
    from app.modules.department.model import Department
    from app.modules.supplier.model import Supplier

    rows = db.query(ProductionCoordinatorAssignment).all()
    sups = {s.id: s for s in db.query(Supplier).filter(Supplier.id.in_({r.supplier_id for r in rows}))} if rows else {}
    people = _employee_names(db, {r.employee_id for r in rows} | {r.backup_employee_id for r in rows})
    depts = dict(db.query(Department.id, Department.name).filter(
        Department.id.in_({r.department_id for r in rows if r.department_id}))) if rows else {}
    counts = dict(db.query(ProductionOrderLine.actual_supplier_id, func.count(ProductionOrderLine.id))
                  .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
                  .filter(ProductionOrder.is_deleted.is_(False), ProductionOrder.confirm_status.in_(
                      [int(C.UNCONFIRMED), int(C.CONFIRMED)]), ProductionOrder.production_status != int(ProductionStatus.DONE))
                  .group_by(ProductionOrderLine.actual_supplier_id).all())
    out = [{"id": r.id, "supplier_id": r.supplier_id,
            "supplier_code": getattr(sups.get(r.supplier_id), "code", ""),
            "supplier_name": getattr(sups.get(r.supplier_id), "name", ""),
            "employee_id": r.employee_id, "employee_name": people.get(r.employee_id, ""),
            "backup_employee_id": r.backup_employee_id, "backup_employee_name": people.get(r.backup_employee_id, ""),
            "department_id": r.department_id, "department_name": depts.get(r.department_id, ""), "note": r.note,
            "is_active": r.is_active, "open_lines": int(counts.get(r.supplier_id, 0)), "updated_at": r.updated_at}
           for r in rows]
    return sorted(out, key=lambda x: (x["supplier_code"] or "", x["id"]))


def _department_of(db: Session, employee_id: int) -> int:
    from app.modules.employee.model import Employee

    return int(db.query(Employee.department_id).filter(Employee.id == employee_id).scalar() or 0) if employee_id else 0


def save_assignment(db: Session, supplier_id: int, data, user) -> ProductionCoordinatorAssignment:
    """Có rồi thì cập nhật, chưa có thì tạo. Phòng phụ trách bỏ trống = phòng của người chính (phòng Sản xuất hiện tại). Chép
    người chính vào `tab_supplier.coordinator_employee_id`."""
    from app.modules.employee.model import Employee
    from app.modules.supplier.model import Supplier

    sup = db.get(Supplier, supplier_id)
    if sup is None or getattr(sup, "is_deleted", False):
        raise HTTPException(404, "Không tìm thấy NCC")
    ids = {data.employee_id} | ({data.backup_employee_id} if data.backup_employee_id else set())
    active = {e for (e,) in db.query(Employee.id).filter(Employee.id.in_(ids), Employee.is_active.is_(True))}
    if ids - active:
        raise HTTPException(422, "Chuyên viên không có trong danh mục nhân sự hoặc đã nghỉ")
    if data.backup_employee_id and data.backup_employee_id == data.employee_id:
        raise HTTPException(422, "Người dự phòng phải khác người chính")
    row = db.query(ProductionCoordinatorAssignment).filter(ProductionCoordinatorAssignment.supplier_id == supplier_id).first()
    if row is None:
        row = ProductionCoordinatorAssignment(supplier_id=supplier_id, created_by=user.id)
        db.add(row)
    row.employee_id, row.backup_employee_id = data.employee_id, data.backup_employee_id or 0
    row.department_id = data.department_id or _department_of(db, data.employee_id)
    row.note, row.is_active, row.updated_by = (data.note or "").strip(), bool(data.is_active), user.id
    if row.is_active:
        sup.coordinator_employee_id = data.employee_id
    db.flush()
    return row


def delete_assignment(db: Session, supplier_id: int) -> None:
    row = db.query(ProductionCoordinatorAssignment).filter(ProductionCoordinatorAssignment.supplier_id == supplier_id).first()
    if row is None:
        raise HTTPException(404, "NCC này chưa có phân công")
    db.delete(row)
    db.flush()


def auto_assign(db: Session, user, supplier_codes: tuple[str, ...] = ()) -> list[str]:
    """Tạo dòng phân công cho NCC đã có CVSX phụ trách (`tab_supplier.coordinator_employee_id`) mà chưa có dòng nào; truyền
    `supplier_codes` thì chỉ xét các NCC đó. Không đè dòng đã có."""
    from app.modules.supplier.model import Supplier

    have = {s for (s,) in db.query(ProductionCoordinatorAssignment.supplier_id)}
    q = db.query(Supplier).filter(Supplier.coordinator_employee_id > 0)
    if supplier_codes:
        q = q.filter(Supplier.code.in_(supplier_codes))
    made = []
    for sup in q.order_by(Supplier.code):
        if sup.id in have:
            continue
        db.add(ProductionCoordinatorAssignment(
            supplier_id=sup.id, employee_id=sup.coordinator_employee_id,
            department_id=_department_of(db, sup.coordinator_employee_id), is_active=True,
            note="Tạo tự động từ CVSX phụ trách NCC", created_by=user.id, updated_by=user.id))
        made.append(sup.code)
    db.flush()
    return made

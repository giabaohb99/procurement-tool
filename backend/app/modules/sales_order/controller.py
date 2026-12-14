"""Đường API đơn hàng của tab CRM (kế hoạch doc/plans/261207 P9, SX-DH-08…18; màn theo ảnh MISA B2, B3).

Khóa `sales_order`, phạm vi công ty bán / phòng ban / người phụ trách. Lập + sửa đơn nháp (`create` / `write`), trình (người lập
hoặc người phụ trách), duyệt / trả lại / từ chối (`approve` — Trưởng bộ phận thương hiệu được chọn, trong hạn mức), hủy
(`cancel` hoặc người lập), gửi / thu hồi yêu cầu sản xuất (người lập, người phụ trách hoặc `write`). Hạn mức duyệt: xem bằng
`sales_order.approve` hoặc `setting.read`, sửa bằng `setting.write`.
"""
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_current_user, get_perm_profile, require, user_has_permission
from app.core.base_controller import apply_filters, apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.production_codes import LABELS
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import core_material, service, stock_choice
from .model import SalesApprovalLimit, SalesOrder
from .schema import (BulkIdsIn, LineProductionNoteIn, ReasonIn, SalesApprovalLimitIn, SalesOrderCreate,
                     SalesOrderLineBatchesIn, SalesOrderUpdate, StockCheckIn, StockChoiceIn)

ENTITY = service.ENTITY
router = APIRouter(prefix="/api/sales-orders", tags=["sales_order"])
FILTERABLE = ["status", "production_request_status", "production_status", "customer_id", "company_id", "owner_user_id",
              "order_type"]


def _rank(column, set_name: str):
    return case(*[(column == int(k), i) for i, k in enumerate(LABELS[set_name][1], start=1)], else_=99)


_SORT_ALLOW = {"status": _rank(SalesOrder.status, "sales_order_status"),
               "production_request_status": _rank(SalesOrder.production_request_status, "production_request_status"),
               "production_status": _rank(SalesOrder.production_status, "production_status")}


def _load(db: Session, order_id: int, user, action: str = "read") -> SalesOrder:
    so = get_scoped(db, SalesOrder, ENTITY, order_id, user, get_perm_profile(db, user), action)
    if so is None and action in ("read", "approve"):
        #  Người duyệt được chọn đọc / duyệt được đơn mình được giao dù phạm vi không phủ (khuôn phiếu kho).
        so = (db.query(SalesOrder).filter(SalesOrder.id == order_id, SalesOrder.is_deleted.is_(False),
                                          SalesOrder.approver_user_id == user.id).first())
    if so is None:
        raise HTTPException(404, "Không tìm thấy đơn hàng")
    return so


def _ensure_owner_or_write(db: Session, so: SalesOrder, user, what: str) -> None:
    if user.id not in (so.created_by, so.owner_user_id) and not user_has_permission(db, user, ENTITY, "write"):
        raise HTTPException(403, f"Chỉ người lập hoặc người phụ trách đơn mới {what}")


def _done(db: Session, so: SalesOrder, user, action: str, message: str):
    record(db, user.id, ENTITY, so.id, action, message, doc_code=so.code, commit=False)
    db.commit()
    db.refresh(so)
    return success(service.serialize(db, [so], user, with_lines=True)[0], message)


def _list_query(db: Session, request: Request, user):
    query = db.query(SalesOrder).filter(SalesOrder.is_deleted.is_(False))
    query = apply_filters(query, SalesOrder, request, FILTERABLE)
    keyword = (request.query_params.get("search") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(SalesOrder.code.like(like) | SalesOrder.customer_name.like(like)
                             | SalesOrder.description.like(like) | SalesOrder.customer_po.like(like))
    for key, col, op in (("from_date", SalesOrder.order_date, "ge"), ("to_date", SalesOrder.order_date, "le")):
        raw = request.query_params.get(key)
        if raw:
            try:
                d = date.fromisoformat(raw)
            except ValueError:
                raise HTTPException(422, f"Ngày không hợp lệ: {raw}") from None
            query = query.filter(col >= d if op == "ge" else col <= d)
    return apply_scope(query, SalesOrder, ENTITY, user, get_perm_profile(db, user))


@router.get("")
def list_sales_orders(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                      user=Depends(require(ENTITY, "read"))):
    """Danh sách đơn hàng trong phạm vi. `search` theo số đơn, khách, diễn giải, số PO khách; lọc `from_date` / `to_date`.
    Kèm tổng giá trị / thực thu / còn phải thu của cả bộ lọc (dòng chân bảng) và `preview` hàng hóa từng đơn của trang này."""
    query = _list_query(db, request, user)
    sums = query.with_entities(func.coalesce(func.sum(SalesOrder.amount), 0),
                               func.coalesce(func.sum(SalesOrder.paid_amount), 0)).one()
    query = apply_sort_from_request(query, SalesOrder, request, default=SalesOrder.id.desc(), allow=_SORT_ALLOW)
    total = query.count()
    rows = query.offset(pg["offset"]).limit(pg["limit"]).all()
    amount, paid = Decimal(sums[0] or 0), Decimal(sums[1] or 0)
    return success({"total": total, "items": service.serialize(db, rows, user),
                    "totals": {"amount": float(amount), "paid": float(paid), "remaining": float(amount - paid)},
                    "preview": service.preview_lines(db, [r.id for r in rows])})


@router.get("/pick-options")
def get_sales_order_pick_options(db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Phần đầu đơn: người lập (chụp từ tài khoản, kèm bộ phận và trưởng bộ phận), danh sách công ty đặt hàng, người duyệt chọn
    được (kèm hạn mức) và NCC chọn được làm NCC thành phẩm đề xuất."""
    from app.modules.stock_doc import approver_picker as picker

    return success({"requester": vars(picker.requester_snapshot(db, user)), "companies": picker.company_options(db),
                    "approvers": service.approver_options(db), "suppliers": service.supplier_options(db),
                    "carriers": service.carrier_options(db)})


@router.get("/formula-lines")
def list_sales_order_formula_lines(legal_name: str = Query("", max_length=255), product_code: str = Query("", max_length=50),
                                   db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Dòng công thức (V1, V2…) chọn được theo tên pháp lý, kèm Màu BTP ruột của từng dòng và mã HH đang dùng, cùng dòng mặc
    định của mã hàng đang chọn (`product_code`). Mã NL / BTP ruột là bảo mật cấp 2 nên KHÔNG trả về."""
    return success(core_material.formula_line_options(db, legal_name, product_code))


@router.get("/lead-days")
def get_sales_order_lead_days(product_code: str = Query(..., min_length=1, max_length=50), db: Session = Depends(get_db),
                              user=Depends(require(ENTITY, "read"))):
    """Số ngày quy định để có hàng của một mã hàng (theo Phân loại của mã, chưa khai thì 15 ngày) — dùng tính cờ Đơn gấp
    ngay khi kinh doanh chọn mã hoặc đổi ngày sẵn kho, trước khi lưu."""
    return success({"product_code": product_code, "standard_production_days":
                    service.standard_production_days(db, product_code.strip())})


SALES_ORDER_EXPORT_MAX_ROWS = 20000


@router.get("/export/xlsx")
def export_sales_orders_xlsx(request: Request, ids: str | None = Query(None, max_length=20000),
                             db: Session = Depends(get_db), user=Depends(require(ENTITY, "export"))):
    """Xuất Excel danh sách đơn hàng theo đúng bộ lọc, ô tìm và thứ tự trên màn danh sách; `ids` = chỉ các đơn đã tick.

    Quyền `sales_order.export`, áp phạm vi của hành động xuất. Mỗi dòng hàng một dòng Excel (đơn nhiều mã lặp phần đầu đơn),
    cột theo sổ "Cập nhật dữ liệu Drive đặt hàng KD". Quá 20.000 đơn thì 400, bắt lọc bớt.
    """
    from app.core.export_xlsx import Col, parse_ids, xlsx_response

    query = db.query(SalesOrder).filter(SalesOrder.is_deleted.is_(False))
    query = apply_filters(query, SalesOrder, request, FILTERABLE)
    keyword = (request.query_params.get("search") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(SalesOrder.code.like(like) | SalesOrder.customer_name.like(like)
                             | SalesOrder.description.like(like) | SalesOrder.customer_po.like(like))
    query = apply_scope(query, SalesOrder, ENTITY, user, get_perm_profile(db, user), "export")
    id_list = parse_ids(ids)
    if id_list:
        query = query.filter(SalesOrder.id.in_(id_list))
    total = query.count()
    if total > SALES_ORDER_EXPORT_MAX_ROWS:
        raise HTTPException(400, f"Kết quả {total:,} đơn, vượt mức {SALES_ORDER_EXPORT_MAX_ROWS:,} đơn cho một lần xuất — "
                                 "hãy lọc bớt")
    orders = apply_sort_from_request(query, SalesOrder, request, default=SalesOrder.id.desc(), allow=_SORT_ALLOW).all()
    heads = service.serialize(db, orders, with_lines=True)
    rows: list[dict] = []
    for stt, head in enumerate(heads, start=1):
        for ln in head.pop("lines") or [{}]:
            rows.append({**head, "stt": stt, **{k: v for k, v in ln.items() if k not in ("id", "amount", "batches")},
                         "line_amount": ln.get("amount"),
                         "ready_qty": sum(b["ready_qty"] for b in ln.get("batches", [])),
                         "received_qty": sum(b["received_qty"] for b in ln.get("batches", []))})
    columns = [
        Col("stt", "STT", "int", 6), Col("code", "Mã đơn đặt hàng", width=16), Col("line_code", "Mã YC dòng", width=16),
        Col("order_date", "Ngày yêu cầu", "date", 12), Col("company_name", "Công ty đặt hàng", width=28),
        Col("requester", "Nhân sự YC", width=20), Col("department_name", "Bộ phận YC", width=20),
        Col("product_code", "Mã hàng", width=12), Col("product_name", "Tên SP", width=48),
        Col("legal_name", "Tên pháp lý", width=24), Col("unit", "ĐVT", width=8),
        Col("qty", "SL đặt (gồm khuyến mãi)", "qty", 14), Col("formula_line", "Dòng công thức", width=18),
        Col("btp_color", "Màu BTP ruột", width=16), Col("production_due", "Ngày sẵn kho NCC", "date", 14),
        Col("proposed_supplier_name", "NCC thành phẩm đề xuất", width=18),
        Col("coordinator_name", "Chuyên viên SX phụ trách", width=22), Col("sample_note", "Lấy mẫu", width=16),
        Col("other_requirements", "Yêu cầu khác", width=32), Col("customer_materials", "NVL khách mang qua", width=24),
        Col("extra_packaging", "VTBB phát sinh thêm ngoài", width=24), Col("production_days", "Số ngày SX", "int", 10),
        Col("is_urgent", "Đơn gấp", "bool", 8), Col("customer_name", "Tên khách hàng", width=28),
        Col("unit_price", "Giá bán KH", "price", 14), Col("expected_collect_date", "Dự kiến ngày thu tiền", "date", 14),
        Col("sellout_date", "Dự kiến ngày ra hết hàng", "date", 14), Col("stock_qty", "SL tồn", "qty", 12),
        Col("stock_sellout_date", "Ngày dự kiến ra hết tồn", "date", 14),
        Col("ready_qty", "SL đã sẵn kho NCC", "qty", 14), Col("received_qty", "SL đã nhận", "qty", 12),
        Col("production_note", "Nội dung bổ sung theo yêu cầu của SX", width=32),
        Col("line_amount", "Thành tiền", "money", 16), Col("status_label", "Tình trạng", width=14),
        Col("production_request_status_label", "Tình trạng gửi SX", width=16),
    ]
    return xlsx_response("don-hang", columns, rows, "Don hang")


@router.get("/approval-limits")
def list_approval_limits(db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Hạn mức duyệt đơn theo người duyệt. Người không có dòng = không giới hạn."""
    if not (user_has_permission(db, user, ENTITY, "approve") or user_has_permission(db, user, "setting", "read")):
        raise HTTPException(403, "Không có quyền xem hạn mức duyệt đơn hàng")
    return success([{"user_id": r.user_id, "user_name": service._user_name(db, r.user_id),
                     "max_amount": float(r.max_amount), "note": r.note} for r in db.query(SalesApprovalLimit)])


@router.put("/approval-limits")
def set_approval_limit(body: SalesApprovalLimitIn, db: Session = Depends(get_db),
                       user=Depends(require("setting", "write"))):
    """Đặt hạn mức duyệt cho một người duyệt (thêm hoặc sửa)."""
    row = db.query(SalesApprovalLimit).filter(SalesApprovalLimit.user_id == body.user_id).first()
    if row is None:
        row = SalesApprovalLimit(user_id=body.user_id, created_by=user.id)
        db.add(row)
    row.max_amount, row.note, row.updated_by = body.max_amount, body.note, user.id
    db.flush()
    record(db, user.id, ENTITY, 0, "update", f"Đặt hạn mức duyệt đơn hàng {body.max_amount:,.0f} cho tài khoản "
                                             f"{body.user_id}", commit=False)
    db.commit()
    return success({"user_id": row.user_id, "max_amount": float(row.max_amount), "note": row.note}, "Đã lưu hạn mức")


@router.delete("/approval-limits/{user_id}")
def delete_approval_limit(user_id: int, db: Session = Depends(get_db), user=Depends(require("setting", "write"))):
    """Bỏ hạn mức của một người duyệt (thành không giới hạn)."""
    db.query(SalesApprovalLimit).filter(SalesApprovalLimit.user_id == user_id).delete()
    record(db, user.id, ENTITY, 0, "update", f"Bỏ hạn mức duyệt đơn hàng của tài khoản {user_id}", commit=False)
    db.commit()
    return success(None, "Đã bỏ hạn mức")


@router.post("/bulk/request-production")
def bulk_request_production(body: BulkIdsIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Gửi yêu cầu sản xuất nhiều đơn một lần. Đơn nào không gửi được thì báo lý do, các đơn khác vẫn gửi."""
    done, errors = [], []
    for oid in body.ids:
        try:
            so = _load(db, oid, user)
            _ensure_owner_or_write(db, so, user, "gửi yêu cầu sản xuất")
            with db.begin_nested():
                service.request_production(db, so, user)
            record(db, user.id, ENTITY, so.id, "request_production", f"Gửi yêu cầu sản xuất đơn {so.code}",
                   doc_code=so.code, commit=False)
            done.append(so.code)
        except HTTPException as exc:
            errors.append(f"#{oid}: {exc.detail}")
    db.commit()
    return success({"sent": done, "errors": errors}, f"Đã gửi {len(done)} đơn")


@router.post("/stock-check")
def check_sales_order_stock(body: StockCheckIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Đối chiếu số đặt với tồn thành phẩm của công ty đặt hàng ngay lúc gõ đơn: khả dụng, thiếu, đang giữ, hết hạn, các lô nên
    lấy, tồn công ty khác và số đang sản xuất. Không trả giá vốn. `order_id` ngoài phạm vi thì bỏ qua."""
    from app.modules.finished_stock import lots

    own = get_scoped(db, SalesOrder, ENTITY, body.order_id, user, get_perm_profile(db, user)) if body.order_id else None
    company_id = body.company_id or (own.company_id if own else 0) or (get_perm_profile(db, user).get("company_id") or 0)
    return success({"company_id": company_id, "lines": lots.check_lines(
        db, company_id, [(x.product_code.strip(), x.qty) for x in body.lines], exclude_order_id=own.id if own else 0)})


@router.get("/{order_id}")
def get_sales_order(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Một đơn kèm dòng hàng, tình trạng sản xuất và cờ `can_approve`. 404 khi ngoài phạm vi."""
    return success(service.serialize(db, [_load(db, order_id, user)], user, with_lines=True)[0])


@router.get("/{order_id}/stock-lookup")
def lookup_sales_order_stock(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Tra cứu số lượng tồn (nút trên bảng hàng hóa): tồn thành phẩm từng mã theo công ty × kho, số đang sản xuất."""
    from app.modules.production_order import material_plan

    so = _load(db, order_id, user)
    return success(material_plan.finished_stock_lookup(db, [x.product_code for x in service.lines_of(db, so.id)]))


@router.post("")
def create_sales_order(body: SalesOrderCreate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Lập đơn nháp; mã đơn `<chữ công ty đặt hàng>TP` + ddmmyy ngày yêu cầu + 2 số (vd `ATP20012605`), công ty bỏ trống thì
    lấy công ty của người lập. 422 khi khách / liên hệ / công ty / NCC đề xuất / mã hàng không có trong danh mục, hoặc mã hàng
    chưa được duyệt / đã ngưng dùng."""
    so = service.create(db, body, user)
    return _done(db, so, user, "create", f"Lập đơn hàng {so.code}")


@router.patch("/{order_id}")
def update_sales_order(order_id: int, body: SalesOrderUpdate, db: Session = Depends(get_db),
                       user=Depends(require(ENTITY, "write"))):
    """Sửa đơn nháp / bị trả lại (gửi `lines` là thay cả bộ dòng); đổi công ty đặt hàng hoặc ngày yêu cầu thì cấp lại mã.
    400 khi đơn đã duyệt."""
    so = _load(db, order_id, user, "write")
    service.update(db, so, body, user)
    return _done(db, so, user, "update", f"Sửa đơn hàng {so.code}")


def _load_for_production(db: Session, order_id: int, user) -> SalesOrder:
    """Đơn mà phía sản xuất ghi được: đơn đã gửi sản xuất, đơn sản xuất nằm trong phạm vi ghi của người gọi."""
    from app.modules.production_order.model import ProductionOrder

    po = get_scoped(db, ProductionOrder, "production_order",
                    db.query(ProductionOrder.id).filter(ProductionOrder.sales_order_id == order_id,
                                                        ProductionOrder.is_deleted.is_(False)).scalar() or 0,
                    user, get_perm_profile(db, user), "write")
    if po is None:
        raise HTTPException(404, "Đơn chưa gửi sản xuất hoặc ngoài phạm vi của bạn")
    so = (db.query(SalesOrder).filter(SalesOrder.id == po.sales_order_id, SalesOrder.is_deleted.is_(False)).first())
    if so is None:
        raise HTTPException(404, "Không tìm thấy đơn hàng")
    return so


@router.put("/{order_id}/lines/{line_id}/production-note")
def set_sales_order_line_production_note(order_id: int, line_id: int, body: LineProductionNoteIn,
                                         db: Session = Depends(get_db),
                                         user=Depends(require("production_order", "write"))):
    """Phía sản xuất ghi *Nội dung bổ sung theo yêu cầu của SX* cho một dòng hàng (quyền `production_order.write`; đơn phải
    đã gửi sản xuất và nằm trong phạm vi ghi). 400 khi đơn đã hủy, 404 khi dòng không thuộc đơn."""
    so = _load_for_production(db, order_id, user)
    line = service.set_line_production_note(db, so, line_id, body.production_note, user)
    return _done(db, so, user, "update", f"Sản xuất ghi nội dung bổ sung cho {line.product_code} đơn {so.code}")


@router.put("/{order_id}/lines/{line_id}/batches")
def set_sales_order_line_batches(order_id: int, line_id: int, body: SalesOrderLineBatchesIn,
                                 db: Session = Depends(get_db), user=Depends(require("production_order", "write"))):
    """Phía sản xuất ghi các lần sản xuất xong (ngày + SL sẵn kho NCC) và ngày + SL đã nhận của một dòng hàng — thay cả bộ.
    Quyền `production_order.write`, đơn đã gửi sản xuất trong phạm vi ghi. 422 khi tổng SL đã nhận vượt tổng SL sẵn kho."""
    so = _load_for_production(db, order_id, user)
    service.set_line_batches(db, so, line_id, body.batches, user)
    return _done(db, so, user, "update", f"Cập nhật các lần sản xuất dòng #{line_id} đơn {so.code}")


@router.post("/{order_id}/submit")
def submit_sales_order(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Trình Trưởng bộ phận duyệt. 422 khi chưa chọn công ty bán / người duyệt, người duyệt không có quyền hoặc đơn vượt hạn mức
    của họ."""
    so = _load(db, order_id, user)
    _ensure_owner_or_write(db, so, user, "trình duyệt")
    service.submit(db, so, user)
    return _done(db, so, user, "submit", f"Trình duyệt đơn hàng {so.code}")


@router.post("/{order_id}/approve")
def approve_sales_order(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "approve"))):
    """Duyệt đơn. 403 khi không phải người duyệt; 422 khi đơn vượt hạn mức duyệt của người bấm."""
    so = _load(db, order_id, user, "approve")
    service.approve(db, so, user)
    return _done(db, so, user, "approve", f"Duyệt đơn hàng {so.code}")


@router.post("/{order_id}/return")
def return_sales_order(order_id: int, body: ReasonIn, db: Session = Depends(get_db),
                       user=Depends(require(ENTITY, "approve"))):
    """Trả lại người lập kèm lý do."""
    so = _load(db, order_id, user, "approve")
    service.return_to_requester(db, so, user, body.reason)
    return _done(db, so, user, "return", f"Trả lại đơn hàng {so.code}: {body.reason}")


@router.post("/{order_id}/reject")
def reject_sales_order(order_id: int, body: ReasonIn, db: Session = Depends(get_db),
                       user=Depends(require(ENTITY, "approve"))):
    """Từ chối (đơn thành Đã hủy) kèm lý do."""
    so = _load(db, order_id, user, "approve")
    service.reject(db, so, user, body.reason)
    return _done(db, so, user, "reject", f"Từ chối đơn hàng {so.code}: {body.reason}")


@router.post("/{order_id}/cancel")
def cancel_sales_order(order_id: int, body: ReasonIn, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Hủy đơn kèm lý do. 400 khi đã gửi sản xuất (thu hồi hoặc hủy đơn sản xuất trước)."""
    so = _load(db, order_id, user)
    if so.created_by != user.id and not user_has_permission(db, user, ENTITY, "cancel"):
        raise HTTPException(403, "Chỉ người lập hoặc người có quyền hủy mới hủy được đơn")
    service.cancel(db, so, user, body.reason)
    return _done(db, so, user, "cancel", f"Hủy đơn hàng {so.code}: {body.reason}")


@router.post("/{order_id}/request-production")
def request_production(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Gửi yêu cầu sản xuất: sinh đơn sản xuất, tình trạng xác nhận = Chưa xác nhận. 400 khi đơn chưa duyệt / đã gửi;
    422 khi chưa có hạn sản xuất."""
    so = _load(db, order_id, user)
    _ensure_owner_or_write(db, so, user, "gửi yêu cầu sản xuất")
    service.request_production(db, so, user)
    return _done(db, so, user, "request_production", f"Gửi yêu cầu sản xuất đơn {so.code}")


@router.post("/{order_id}/stock-choice")
def change_sales_order_stock_choice(order_id: int, body: StockChoiceIn, db: Session = Depends(get_db),
                                    user=Depends(require(ENTITY, "read"))):
    """Kinh doanh chọn lại dùng tồn kho trên đơn đã duyệt: chưa gửi đi, hoặc Điều phối vừa trả lại phương án. Phần bỏ dùng tồn
    được cộng bù vào đơn sản xuất. 409 khi phương án đang chờ duyệt / đã duyệt hoặc tồn không đủ."""
    so = _load(db, order_id, user)
    _ensure_owner_or_write(db, so, user, "chọn lại tồn kho")
    stock_choice.change(db, so, service.lines_of(db, so.id), body, user)
    return _done(db, so, user, "update", f"Chọn lại dùng tồn kho đơn {so.code}" + (f": {body.note}" if body.note else ""))


@router.post("/{order_id}/withdraw-production")
def withdraw_production(order_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Thu hồi yêu cầu sản xuất (chỉ khi phía sản xuất chưa xác nhận — 409 nếu đã xác nhận)."""
    so = _load(db, order_id, user)
    _ensure_owner_or_write(db, so, user, "thu hồi yêu cầu sản xuất")
    service.withdraw_production(db, so, user)
    return _done(db, so, user, "withdraw_production", f"Thu hồi yêu cầu sản xuất đơn {so.code}")

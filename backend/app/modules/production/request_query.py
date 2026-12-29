"""Đọc Yêu cầu sản xuất: danh sách, gói chính, thẻ Đơn liên kết, thẻ Nhập kho, xuất Excel (hop-dong-api.md mục 5.1–5.4).

Mọi truy vấn nhận `base` đã qua `apply_scope` từ controller. Tên đi kèm id lấy theo lô (một câu cho mỗi bảng tên), không nối
từng dòng. Kinh doanh không có quyền đơn: hai thẻ của đơn bỏ `order_id` và trả `can_open_order: false` (mục 3.4).
"""
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from sqlalchemy import exists, func, or_, select
from sqlalchemy.orm import Session

from app.core.production_codes import (PRODUCTION_ORDER_STATUS_LABELS, PRODUCTION_RECEIPT_KIND_LABELS,
                                       PRODUCTION_REQUEST_KIND_LABELS, PRODUCTION_REQUEST_STATUS_LABELS,
                                       ProductionRequestKind, ProductionRequestStatus)
from app.core.vn_time import vn_today

from .common import dec, name_map, order_by
from .model import (ProductionOrder, ProductionOrderLine, ProductionOrderLineRequest, ProductionReceipt,
                    ProductionRequest, ProductionRequestLine)
from .recompute import BLOCKING_ORDER_STATUSES, waiting_qty

ZERO = Decimal("0")
THOUSANDTH = Decimal("0.001")
SORTABLE = {"code": ProductionRequest.code, "request_date": ProductionRequest.request_date,
            "status": ProductionRequest.status}
#  Yêu cầu chưa duyệt thì phần trăm đã nhận về không có nghĩa.
_PCT_STATUSES = (ProductionRequestStatus.APPROVED, ProductionRequestStatus.IN_PROGRESS,
                 ProductionRequestStatus.COMPLETED)


def status_label(value: int) -> str:
    try:
        return PRODUCTION_REQUEST_STATUS_LABELS[ProductionRequestStatus(value)]
    except ValueError:
        return ""


def kind_label(value: int) -> str:
    """Chữ của loại yêu cầu (plan điều 59): 1 Mới, 2 Xử lý."""
    try:
        return PRODUCTION_REQUEST_KIND_LABELS[ProductionRequestKind(value)]
    except ValueError:
        return ""


def blocked_statuses(mask: int) -> list[int]:
    """Bit `blocked_mask` -> mã trạng thái đơn đang vướng, ví dụ 3 -> [160, 20]."""
    return [int(status) for status, flag in BLOCKING_ORDER_STATUSES.items() if (mask or 0) & int(flag)]


def apply_filters(query, *, q: str = "", statuses: list[int] | None = None, company_id: int | None = None,
                  brand_id: int | None = None, requester_id: int | None = None, date_from: date | None = None,
                  date_to: date | None = None, blocked: bool = False):
    """Bộ lọc danh sách, trừ ô trạng thái (để đếm theo trạng thái dùng lại được)."""
    text = (q or "").strip()
    if text:
        from app.modules.company.model import Company

        like = f"{text}%"
        has_product = exists().where(ProductionRequestLine.request_id == ProductionRequest.id,
                                     ProductionRequestLine.product_code.like(like))
        company_match = exists().where(Company.id == ProductionRequest.company_id,
                                       or_(Company.name.like(f"%{text}%"), Company.short_name.like(f"%{text}%")))
        query = query.filter(or_(ProductionRequest.code.like(like), has_product, company_match))
    if company_id:
        query = query.filter(ProductionRequest.company_id == company_id)
    if brand_id:
        query = query.filter(ProductionRequest.brand_id == brand_id)
    if requester_id:
        query = query.filter(ProductionRequest.requester_id == requester_id)
    if date_from:
        query = query.filter(ProductionRequest.request_date >= date_from)
    if date_to:
        query = query.filter(ProductionRequest.request_date <= date_to)
    if blocked:
        query = query.filter(ProductionRequest.blocked_mask > 0)
    return query


def list_requests(db: Session, base, filters: dict, statuses: list[int], page: dict, sort: tuple[str, str]) -> dict:
    query = apply_filters(base, **filters)
    counts_rows = (query.with_entities(ProductionRequest.status, func.count(ProductionRequest.id))
                   .group_by(ProductionRequest.status).all())
    status_counts = {str(s): n for s, n in counts_rows}
    if statuses:
        query = query.filter(ProductionRequest.status.in_(statuses))
    total = query.count()
    key, direction = sort
    column = SORTABLE.get(key, ProductionRequest.request_date)
    rows = query.order_by(*order_by(column, direction if key in SORTABLE else "desc", ProductionRequest.id)) \
        .offset(page["offset"]).limit(page["limit"]).all()
    return {"total": total, "items": _list_items(db, rows), "status_counts": status_counts}


def _line_expected(request_ids: list[int]):
    """Câu con: ngày dự kiến có hàng muộn nhất của từng dòng yêu cầu, từ các đơn chưa hủy (hợp đồng 0.9 mục 5.1, 7.6)."""
    from app.core.production_codes import ProductionOrderStatus

    rl_ids = select(ProductionRequestLine.id).where(ProductionRequestLine.request_id.in_(request_ids or [0]))
    return (select(ProductionOrderLineRequest.request_line_id.label("rl_id"),
                   func.max(ProductionOrder.expected_date).label("expected"))
            .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderLineRequest.order_line_id)
            .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
            .where(ProductionOrderLineRequest.request_line_id.in_(rl_ids), ProductionOrder.is_deleted.is_(False),
                   ProductionOrder.status != int(ProductionOrderStatus.CANCELLED))
            .group_by(ProductionOrderLineRequest.request_line_id).subquery())


def _expected_of(lines: list[tuple]) -> dict:
    """Từ (ngày cần, ngày dự kiến) của các dòng một yêu cầu: dự kiến muộn nhất, và số ngày lệch của dòng lệch nhiều nhất."""
    expected = [e for _need, e in lines if e]
    diffs = [((e - n).days, n) for n, e in lines if e and n]
    worst = max(diffs, key=lambda d: d[0]) if diffs else None
    return {"expected_date": max(expected) if expected else None,
            "expected_diff_days": worst[0] if worst else None, "expected_need_date": worst[1] if worst else None}


def _list_items(db: Session, rows: list[ProductionRequest]) -> list[dict]:
    ids = [r.id for r in rows]
    codes: dict[int, list[str]] = {}
    dates: dict[int, list[tuple]] = {}
    if ids:
        sub = _line_expected(ids)
        for rid, code, need, expected in (
                db.query(ProductionRequestLine.request_id, ProductionRequestLine.product_code,
                         ProductionRequestLine.need_date, sub.c.expected)
                .outerjoin(sub, sub.c.rl_id == ProductionRequestLine.id)
                .filter(ProductionRequestLine.request_id.in_(ids))
                .order_by(ProductionRequestLine.request_id, ProductionRequestLine.line_no)):
            codes.setdefault(rid, []).append(code)
            dates.setdefault(rid, []).append((need, expected))
    names = _head_names(db, ids)
    return [{
        "id": r.id, "code": r.code, "request_date": r.request_date,
        "company_id": r.company_id, "company_name": names.get(r.id, {}).get("company_name", ""),
        "brand_id": r.brand_id, "brand_name": names.get(r.id, {}).get("brand_name", ""),
        "product_codes": codes.get(r.id, []),
        "received_pct": dec(r.received_pct) if r.status in _PCT_STATUSES else None,
        "status": r.status, "status_label": status_label(r.status),
        "blocked_statuses": blocked_statuses(r.blocked_mask),
        "requester_id": r.requester_id, "requester_name": names.get(r.id, {}).get("requester_name", ""),
        **_expected_of(dates.get(r.id, [])),
    } for r in rows]


def _head_names(db: Session, request_ids: list[int]) -> dict[int, dict]:
    """Một câu lấy tên công ty, thương hiệu, người lập, phòng của nhiều yêu cầu (nối trái theo khóa chính)."""
    from app.modules.company.model import Company
    from app.modules.department.model import Department
    from app.modules.employee.model import Employee
    from app.modules.product.model import ProductBrand

    if not request_ids:
        return {}
    rows = (db.query(ProductionRequest.id, Company.name, ProductBrand.name, Employee.full_name, Department.name)
            .outerjoin(Company, Company.id == ProductionRequest.company_id)
            .outerjoin(ProductBrand, ProductBrand.id == ProductionRequest.brand_id)
            .outerjoin(Employee, Employee.id == ProductionRequest.requester_id)
            .outerjoin(Department, Department.id == ProductionRequest.department_id)
            .filter(ProductionRequest.id.in_(request_ids)))
    return {rid: {"company_name": c or "", "brand_name": b or "", "requester_name": e or "", "department_name": d or ""}
            for rid, c, b, e, d in rows}


def export_rows(db: Session, base, filters: dict, statuses: list[int], ids: list[int]) -> list[dict]:
    """Một dòng Excel cho mỗi dòng sản phẩm, kèm cột của yêu cầu."""
    query = apply_filters(base, **filters)
    if statuses:
        query = query.filter(ProductionRequest.status.in_(statuses))
    if ids:
        query = query.filter(ProductionRequest.id.in_(ids))
    requests = query.order_by(ProductionRequest.request_date.desc(), ProductionRequest.id.desc()).all()
    heads = {item["id"]: item for item in _list_items(db, requests)}
    if not heads:
        return []
    from app.modules.supplier.model import Supplier

    sub = _line_expected(list(heads))
    rows = (db.query(ProductionRequestLine, sub.c.expected).outerjoin(sub, sub.c.rl_id == ProductionRequestLine.id)
            .filter(ProductionRequestLine.request_id.in_(list(heads)))
            .order_by(ProductionRequestLine.request_id.desc(), ProductionRequestLine.line_no).all())
    lines = [r[0] for r in rows]
    expected_of = {r[0].id: r[1] for r in rows}
    processors = name_map(db, Supplier, (ln.wish_processor_id for ln in lines))
    out = []
    for ln in lines:
        head = heads[ln.request_id]
        out.append({**head, "product_code": ln.product_code, "pack_size": ln.pack_size, "qty_carton": ln.qty_carton,
                    "qty": ln.qty, "need_date": ln.need_date, "request_kind_label": kind_label(ln.request_kind),
                    "wish_processor_name": processors.get(ln.wish_processor_id, "") if ln.wish_processor_id else "",
                    "qty_ordered": ln.qty_ordered, "qty_received": ln.qty_received,
                    "line_expected_date": expected_of.get(ln.id),
                    "received_pct": head["received_pct"] and Decimal(head["received_pct"])})
    return out


def _line_order_statuses(db: Session, line_ids: list[int]) -> dict[int, list[int]]:
    """Trạng thái các đơn còn sống nối tới từng dòng yêu cầu."""
    out: dict[int, list[int]] = {}
    if not line_ids:
        return out
    rows = (db.query(ProductionOrderLineRequest.request_line_id, ProductionOrder.status)
            .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderLineRequest.order_line_id)
            .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
            .filter(ProductionOrderLineRequest.request_line_id.in_(line_ids), ProductionOrder.is_deleted.is_(False)))
    for lid, status in rows:
        out.setdefault(lid, []).append(status)
    return out


def _count_text(done: int, total: int, yes: str, no: str) -> str:
    if total == 0:
        return "Chưa lên đơn"
    if done >= total:
        return yes
    return f"{yes} {done}/{total} đơn" if done else no


def order_sync(db: Session, lines: list[ProductionRequestLine], can_open_order: bool) -> dict[int, dict]:
    """Đồng bộ từ đơn về từng dòng yêu cầu (plan điều 59 bản 0.10, L05, 62, 68; hợp đồng 0.9 mục 5.2): bốn ô nhãn của các đơn,
    bốn ngày, mảng đơn. Đơn chưa hủy. MỘT câu cho mọi dòng (ngày nhận về gần nhất là câu con tương quan), không lưu bản chép."""
    from app.core.production_codes import ProductionOrderStatus, ProductionReceiptKind
    from app.modules.supplier.model import Supplier

    from .recompute import _share

    out = {ln.id: {"order_count": 0, "label_approved_count": 0, "packaging_surveyed_count": 0, "sent_date": None,
                   "material_ready_date": None, "expected_date": None, "expected_date_count": 0,
                   "expected_diff_days": None, "last_received_date": None, "orders": []} for ln in lines}
    if lines:
        home = (select(func.max(ProductionReceipt.doc_date))
                .where(ProductionReceipt.order_line_id == ProductionOrderLine.id,
                       ProductionReceipt.is_cancelled.is_(False),
                       ProductionReceipt.kind == int(ProductionReceiptKind.BRING_HOME))
                .correlate(ProductionOrderLine).scalar_subquery())
        rows = (db.query(ProductionOrderLineRequest.request_line_id, ProductionOrderLineRequest.qty, ProductionOrder.id,
                         ProductionOrder.code, ProductionOrder.sent_date, ProductionOrder.material_ready_date,
                         ProductionOrder.expected_date, Supplier.name, ProductionOrderLine.qty_ordered,
                         ProductionOrderLine.qty_produced, ProductionOrderLine.qty_received,
                         ProductionOrderLine.label_approval, ProductionOrderLine.packaging_survey,
                         ProductionOrderLine.label_plan_ref, ProductionOrderLine.semi_plan_ref, home)
                .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderLineRequest.order_line_id)
                .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
                .outerjoin(Supplier, Supplier.id == ProductionOrder.processor_id)
                .filter(ProductionOrderLineRequest.request_line_id.in_(list(out)),
                        ProductionOrder.is_deleted.is_(False),
                        ProductionOrder.status != int(ProductionOrderStatus.CANCELLED))
                .order_by(ProductionOrder.order_date, ProductionOrder.id).all())
        for (rl_id, link_qty, order_id, code, sent, ready, expected, processor, line_qty, produced, received,
             label, survey, label_ref, semi_ref, last_home) in rows:
            share = _share(link_qty or ZERO, line_qty or ZERO)
            item = {"order_code": code, "processor_name": processor or "", "qty_ordered": dec(link_qty),
                    "expected_date": expected, "qty_produced": dec(((produced or ZERO) * share).quantize(THOUSANDTH)),
                    "qty_received": dec(((received or ZERO) * share).quantize(THOUSANDTH)),
                    "label_approval": int(label or 0), "packaging_survey": int(survey or 0),
                    "label_plan_ref": label_ref or "", "semi_plan_ref": semi_ref or ""}
            if can_open_order:
                item = {"order_id": order_id, **item}
            out[rl_id]["orders"].append((item, sent, ready, last_home))
    need = {ln.id: ln.need_date for ln in lines}
    for rl_id, data in out.items():
        entries = data.pop("orders")
        orders = [e[0] for e in entries]
        n = len(orders)

        def latest(values):
            values = [v for v in values if v]
            return max(values) if values else None

        expected = latest(o["expected_date"] for o in orders)
        approved = sum(o["label_approval"] for o in orders)
        surveyed = sum(o["packaging_survey"] for o in orders)
        data.update({
            "order_count": n, "label_approved_count": approved, "packaging_surveyed_count": surveyed,
            "label_approval_text": _count_text(approved, n, "Đã duyệt", "Chưa duyệt"),
            "packaging_survey_text": _count_text(surveyed, n, "Đã khảo sát", "Chưa khảo sát"),
            "label_plan_text": "; ".join(f"{o['order_code']}: {o['label_plan_ref'] or 'chưa ghi'}" for o in orders)
            or "Chưa lên đơn",
            "semi_plan_text": "; ".join(f"{o['order_code']}: {o['semi_plan_ref'] or 'chưa ghi'}" for o in orders)
            or "Chưa lên đơn",
            "sent_date": latest(e[1] for e in entries), "material_ready_date": latest(e[2] for e in entries),
            "expected_date": expected, "expected_date_count": sum(1 for o in orders if o["expected_date"]),
            "expected_diff_days": (expected - need[rl_id]).days if expected and need.get(rl_id) else None,
            "last_received_date": latest(e[3] for e in entries), "orders": orders,
        })
    return out


def detail(db: Session, req: ProductionRequest, build_actions, can_open_order: bool = False) -> dict:
    """Gói chính của trang chi tiết (M2) gồm mọi ô của popup dòng (M4). `build_actions(lines)` dựng khối nút từ các dòng
    đã đọc, để không đọc lại dòng."""
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier

    #  Dòng kèm tên sản phẩm, đơn vị, nơi gia công đề xuất trong MỘT câu (nối trái theo khóa chính; đo H04 của Agent 3).
    rows = (db.query(ProductionRequestLine, Product.name, Product.legal_name, Product.item_group, Unit.name,
                     Supplier.name)
            .outerjoin(Product, Product.id == ProductionRequestLine.product_id)
            .outerjoin(Unit, Unit.id == ProductionRequestLine.unit_id)
            .outerjoin(Supplier, Supplier.id == ProductionRequestLine.wish_processor_id)
            .filter(ProductionRequestLine.request_id == req.id)
            .order_by(ProductionRequestLine.line_no).all())
    lines = [r[0] for r in rows]
    products = {r[0].id: SimpleNamespace(name=r[1] or "", legal_name=r[2] or "", item_group=r[3] or "") for r in rows}
    units = {r[0].unit_id: r[4] or "" for r in rows if r[0].unit_id}
    processors = {r[0].wish_processor_id: r[5] or "" for r in rows if r[0].wish_processor_id}
    order_statuses = _line_order_statuses(db, [ln.id for ln in lines])
    synced = order_sync(db, lines, can_open_order)
    blocking = {int(s) for s in BLOCKING_ORDER_STATUSES}
    out_lines = []
    for ln in lines:
        product = products.get(ln.id)
        lead_days = (ln.need_date - req.request_date).days if ln.need_date and req.request_date else None
        out_lines.append({
            "id": ln.id, "line_no": ln.line_no, "product_id": ln.product_id, "product_code": ln.product_code,
            "product_name": product.name if product else "", "legal_name": product.legal_name if product else "",
            "category_name": product.item_group if product else "",
            "unit_id": ln.unit_id, "unit_name": units.get(ln.unit_id, "") if ln.unit_id else "",
            "pack_size": ln.pack_size, "lead_days": lead_days, "qty_carton": dec(ln.qty_carton), "qty": dec(ln.qty),
            "need_date": ln.need_date, "wish_processor_id": ln.wish_processor_id,
            "wish_processor_name": processors.get(ln.wish_processor_id, "") if ln.wish_processor_id else "",
            "qty_ordered": dec(ln.qty_ordered), "qty_produced": dec(ln.qty_produced),
            "qty_received": dec(ln.qty_received), "qty_skipped": dec(ln.qty_skipped),
            "qty_remaining": dec(waiting_qty(ln)),
            "blocked_statuses": sorted({s for s in order_statuses.get(ln.id, []) if s in blocking}),
            "request_kind": ln.request_kind, "request_kind_label": kind_label(ln.request_kind),
            "bdm_btp_code": ln.bdm_btp_code, "other_material_note": ln.other_material_note,
            "customer_material_note": ln.customer_material_note, "min_sale_price": dec(ln.min_sale_price),
            "note": ln.note,
            **synced[ln.id],
        })
    names = _head_names(db, [req.id]).get(req.id, {})
    #  Điều 72: số chỉ xem của Thông tin chung, tính từ các dòng vừa dựng (không thêm câu).
    needs = [x["need_date"] for x in out_lines if x["need_date"]]
    synced_lines = [(x["need_date"], x["expected_date"]) for x in out_lines]
    order_codes = {o["order_code"] for x in out_lines for o in x["orders"]}
    head_extra = {
        "earliest_need_date": min(needs) if needs else None,
        **_expected_of(synced_lines),
        "order_count": len(order_codes),
        "waiting_line_count": sum(1 for ln in lines if ln.is_open and waiting_qty(ln) > 0),
    }
    return {
        **head_extra,
        "id": req.id, "code": req.code, "request_date": req.request_date,
        "content_version": req.content_version,   # L25: màn gửi lại khi Lưu, Gửi duyệt
        "created_at": req.created_at,
        "company_id": req.company_id, "company_name": names.get("company_name", ""),
        "brand_id": req.brand_id, "brand_name": names.get("brand_name", ""),
        "requester_id": req.requester_id, "requester_name": names.get("requester_name", ""),
        "department_id": req.department_id, "department_name": names.get("department_name", ""),
        "status": req.status, "status_label": status_label(req.status),
        "approval_text": approval_text(db, req), "approved_at": req.approved_at,
        "note": req.note, "decision_reason": req.decision_reason,
        "received_pct": dec(req.received_pct) if req.status in _PCT_STATUSES else None,
        "blocked_statuses": blocked_statuses(req.blocked_mask),
        "lines": out_lines, "actions": build_actions(lines),
    }


def approval_text(db: Session, req: ProductionRequest) -> str:
    """Chữ *Chờ ...* khi đang chờ duyệt: tên bước đang mở của phiên duyệt."""
    if req.status != ProductionRequestStatus.PENDING:
        return ""
    from app.modules.approval.instance_model import ApprovalTask
    from app.modules.approval.instance_service import running_instance

    instance = running_instance(db, "production_request", req.id)
    if instance is None:
        return "Chờ duyệt"
    names = sorted({t.node_name for t in db.query(ApprovalTask)
                    .filter(ApprovalTask.instance_id == instance.id, ApprovalTask.node_seq == instance.current_seq)
                    if t.node_name})
    return "Chờ " + ", ".join(names) if names else "Chờ duyệt"


def _order_warning(order: ProductionOrder, today: date) -> str | None:
    from .order_rules import order_warning

    return order_warning(order, today)


def linked_orders(db: Session, req: ProductionRequest, can_open_order: bool) -> dict:
    """Thẻ Đơn hàng sản xuất liên kết: một dòng cho mỗi dòng đơn trỏ tới yêu cầu; số là phần dành cho dòng yêu cầu."""
    from app.core.production_codes import ProductionOrderStatus
    from app.modules.supplier.model import Supplier

    from .recompute import _share

    rows = (db.query(ProductionOrderLineRequest, ProductionOrderLine, ProductionOrder,
                     ProductionRequestLine.product_code)
            .join(ProductionOrderLine, ProductionOrderLine.id == ProductionOrderLineRequest.order_line_id)
            .join(ProductionOrder, ProductionOrder.id == ProductionOrderLine.order_id)
            .join(ProductionRequestLine, ProductionRequestLine.id == ProductionOrderLineRequest.request_line_id)
            .filter(ProductionRequestLine.request_id == req.id, ProductionOrder.is_deleted.is_(False))
            .order_by(ProductionOrder.order_date.desc(), ProductionOrder.id.desc(), ProductionOrderLine.line_no)
            .all())
    processors = name_map(db, Supplier, (o.processor_id for _, _, o, _ in rows))
    today = vn_today()
    items = []
    for link, line, order, product_code in rows:
        share = _share(link.qty, line.qty_ordered)
        item = {
            "order_code": order.code, "order_date": order.order_date,
            "processor_name": processors.get(order.processor_id, ""), "request_line_id": link.request_line_id,
            "product_code": product_code, "status": order.status,
            "status_label": PRODUCTION_ORDER_STATUS_LABELS.get(ProductionOrderStatus(order.status), ""),
            "approval_state": order.approval_state, "approval_done": order.approval_done,
            "approval_total": order.approval_total, "is_manual": order.status_mode == 2,
            "warning": _order_warning(order, today), "sent_date": order.sent_date, "expected_date": order.expected_date,
            "qty_ordered": dec(link.qty), "qty_produced": dec((line.qty_produced or 0) * share),
            "qty_received": dec((line.qty_received or 0) * share),
        }
        if can_open_order:
            item["order_id"] = order.id
        items.append(item)
    return {"order_count": len({o.id for _, _, o, _ in rows}), "can_open_order": can_open_order, "items": items}


def linked_receipts(db: Session, req: ProductionRequest, can_open_order: bool) -> dict:
    """Thẻ Nhập kho của yêu cầu: lần nhập đã vào sổ (khớp sổ, chưa bỏ) của mọi dòng đơn nối tới yêu cầu, mới nhất trước."""
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.model import StockDoc

    order_line_ids = (db.query(ProductionOrderLineRequest.order_line_id)
                      .join(ProductionRequestLine,
                            ProductionRequestLine.id == ProductionOrderLineRequest.request_line_id)
                      .filter(ProductionRequestLine.request_id == req.id))
    rows = (db.query(ProductionReceipt, ProductionOrderLine.product_code, ProductionOrder.code)
            .join(ProductionOrderLine, ProductionOrderLine.id == ProductionReceipt.order_line_id)
            .join(ProductionOrder, ProductionOrder.id == ProductionReceipt.order_id)
            #  Lần nhập đang có số trong sổ kho (kể cả lần đã bỏ mà phiếu chưa gỡ được).
            .filter(ProductionReceipt.order_line_id.in_(order_line_ids), ProductionReceipt.posted_qty > 0,
                    ProductionOrder.is_deleted.is_(False))
            .order_by(ProductionReceipt.doc_date.desc(), ProductionReceipt.id.desc()).all())
    doc_codes = name_map(db, StockDoc, (r.stock_doc_id for r, _, _ in rows), "code")
    warehouse_ids = {r.to_warehouse_id for r, _, _ in rows if r.to_warehouse_id}
    warehouses = {w.id: w for w in db.query(Warehouse.id, Warehouse.name, Warehouse.parent_id)
                  .filter(Warehouse.id.in_(warehouse_ids))} if warehouse_ids else {}
    parents = name_map(db, Warehouse, (w.parent_id for w in warehouses.values()))
    items = []
    for receipt, product_code, order_code in rows:
        wh = warehouses.get(receipt.to_warehouse_id)
        label = ""
        if wh is not None:
            label = f"{parents[wh.parent_id]} / {wh.name}" if wh.parent_id in parents else wh.name
        from app.core.production_codes import ProductionReceiptKind

        item = {
            "doc_date": receipt.doc_date, "stock_doc_code": doc_codes.get(receipt.stock_doc_id, ""),
            "kind": receipt.kind, "kind_label": PRODUCTION_RECEIPT_KIND_LABELS.get(ProductionReceiptKind(receipt.kind), ""),
            "product_code": product_code, "qty": dec(receipt.posted_qty), "lot_no": receipt.lot_no,
            "warehouse_label": label, "order_code": order_code,
        }
        if can_open_order:
            item["order_id"] = receipt.order_id
        items.append(item)
    return {"doc_count": len({r.stock_doc_id for r, _, _ in rows if r.stock_doc_id}), "can_open_order": can_open_order,
            "items": items}


def meta_requesters(db: Session, base) -> list[dict]:
    """Người lập các yêu cầu trong phạm vi người xem, xếp theo tên."""
    from app.modules.employee.model import Employee

    ids = base.with_entities(ProductionRequest.requester_id).filter(ProductionRequest.requester_id.isnot(None)).distinct()
    rows = db.query(Employee.id, Employee.full_name).filter(Employee.id.in_(ids)).order_by(Employee.full_name)
    return [{"id": i, "name": n or ""} for i, n in rows]


def suggested_pack_sizes(db: Session, product_ids: list[int]) -> list[dict]:
    """Quy cách thùng gợi ý cho từng mã (hợp đồng 5.7, plan điều 27): quy cách của dòng phiếu kho đã xác nhận gần nhất có ghi
    quy cách (cùng bộ lọc với phần Kho, `pack_spec.posted_factor_query`). Mã chưa có thì 0, người dùng tự gõ."""
    from app.core.stock_codes import StockDocType
    from app.modules.product.model import Product
    from app.modules.stock.model import StockDoc, StockDocLine
    from app.modules.stock.pack_spec import posted_factor_query

    ids = sorted({int(i) for i in product_ids if i})[:200]
    if not ids:
        return []
    #  Cùng luật `pack_spec.latest_factors` của Kho (rà Agent 4): chỉ phiếu NHẬP đã xác nhận, chỉ dòng đúng đơn vị tồn hiện
    #  nay của mã (mã đổi đơn vị tồn thì quy cách cũ bỏ), lấy dòng mới nhất.
    newest = (posted_factor_query(db)
              .join(Product, Product.id == StockDocLine.product_id)
              .filter(StockDoc.doc_type == int(StockDocType.RECEIPT), StockDocLine.product_id.in_(ids),
                      StockDocLine.pack_size > 0, StockDocLine.unit_id == Product.stock_unit_id)
              .with_entities(func.max(StockDocLine.id)).group_by(StockDocLine.product_id))
    sizes = dict(db.query(StockDocLine.product_id, StockDocLine.pack_size).filter(StockDocLine.id.in_(newest)).all())
    return [{"product_id": pid, "pack_size": int(sizes.get(pid) or 0)} for pid in ids]

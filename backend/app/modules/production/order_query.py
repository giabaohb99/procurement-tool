"""Đọc Đơn hàng sản xuất: danh sách, thẻ Chờ lên đơn, điền sẵn trang tạo, gói chính, danh mục gọn, xuất Excel
(hop-dong-api.md mục 6.1–6.4, 6.6, 6.7).

Mọi truy vấn danh sách nhận `base` đã qua `apply_scope` từ controller. Tên đi kèm id lấy theo lô hoặc nối trái theo khóa chính,
không nối từng dòng.
"""
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import and_, case, exists, func, or_
from sqlalchemy.orm import Session, aliased

from app.core.production_codes import (CLOSED_ORDER_STATUSES, ProductionApprovalState, StatusChangeMode)
from app.core.vn_time import vn_today

from .common import dec, name_map, order_by
from .model import (ProductionOrder, ProductionOrderLine, ProductionOrderLineRequest, ProductionRequest,
                    ProductionRequestLine)
from .order_rules import LATE_AFTER_DAYS, NOTICE_AFTER_DAYS, order_warning
from .order_status import auto_status, facts_of, status_label
from .payable_service import vat_rate_from
from .recompute import waiting_qty

ZERO = Decimal("0")
SORTABLE = {"code": ProductionOrder.code, "order_date": ProductionOrder.order_date,
            "sent_date": ProductionOrder.sent_date, "expected_date": ProductionOrder.expected_date}


def _warning_filter(kind: str, today: date):
    """`notice`, `late` như cảnh báo tính lúc đọc (`order_rules.order_warning`), viết thành điều kiện SQL trên từng dòng (Tiến độ
    dùng trong `CASE`)."""
    low, high = (NOTICE_AFTER_DAYS, LATE_AFTER_DAYS) if kind == "notice" else (LATE_AFTER_DAYS, None)
    open_status = ProductionOrder.status.notin_([int(s) for s in CLOSED_ORDER_STATUSES])
    unsent = [ProductionOrder.sent_date.is_(None), open_status,
              ProductionOrder.order_date < today - timedelta(days=low)]
    sent = [ProductionOrder.sent_date.isnot(None), open_status, ProductionOrder.send_delay_days > low]
    if high is not None:
        unsent.append(ProductionOrder.order_date >= today - timedelta(days=high))
        sent.append(ProductionOrder.send_delay_days <= high)
    return or_(and_(*unsent), and_(*sent))


def _warning_ids_filter(kind: str, today: date, company_id: int | None = None):
    """Cùng luật `_warning_filter` cho ô lọc danh sách đơn.

    Hai nhánh (chưa gửi theo ngày đơn, đã gửi theo số ngày trễ) viết thành `id IN (nhánh 1 UNION ALL nhánh 2)`: mỗi nhánh dùng
    được chỉ mục riêng (`ix_..._sent` sent_date + order_date, `ix_..._send_delay`). Viết `OR` thì MySQL quét cả chỉ mục công ty
    (EXPLAIN H02 của Agent 3: 98.922 dòng, 359 ms). Hai nhánh loại trừ nhau theo `sent_date` nên không trùng id."""
    from sqlalchemy import select, union_all

    low, high = (NOTICE_AFTER_DAYS, LATE_AFTER_DAYS) if kind == "notice" else (LATE_AFTER_DAYS, None)
    closed = [int(s) for s in CLOSED_ORDER_STATUSES]
    a, b = aliased(ProductionOrder), aliased(ProductionOrder)
    unsent = [a.sent_date.is_(None), a.order_date < today - timedelta(days=low), a.status.notin_(closed)]
    sent = [b.sent_date.isnot(None), b.send_delay_days > low, b.status.notin_(closed)]
    if high is not None:
        unsent.append(a.order_date >= today - timedelta(days=high))
        sent.append(b.send_delay_days <= high)
    if company_id:   # thu hẹp ngay trong từng nhánh, khỏi lấy id của mọi công ty rồi mới lọc
        unsent.append(a.company_id == company_id)
        sent.append(b.company_id == company_id)
    ids = union_all(select(a.id).where(*unsent), select(b.id).where(*sent)).subquery()
    return ProductionOrder.id.in_(select(ids.c.id))


def _before_send(state: int):
    """Đơn đang ở một mốc TRƯỚC khi gửi nơi gia công, đúng luật nhãn duy nhất của màn: đặt tay hay đã hủy thì theo trạng thái; đang
    duyệt và đủ duyệt chỉ tính khi đơn chưa gửi (trạng thái 10)."""
    rule = [ProductionOrder.approval_state == state, ProductionOrder.status_mode != int(StatusChangeMode.MANUAL),
            ProductionOrder.status != 180]
    if state in (int(ProductionApprovalState.APPROVING), int(ProductionApprovalState.APPROVED)):
        rule.append(ProductionOrder.status == 10)
    return and_(*rule)


def apply_filters(query, *, q: str = "", processor_id: int | None = None, warning: str | None = None,
                  owner_id: int | None = None, date_from: date | None = None, date_to: date | None = None,
                  approving: bool = False, before_send: int | None = None, manual: bool = False, my_approval_employee: int | None = None,
                  company_id: int | None = None):
    """Bộ lọc danh sách đơn, trừ ô trạng thái (để đếm theo trạng thái dùng lại được)."""
    text = (q or "").strip()
    if text:
        from app.modules.supplier.model import Supplier

        like = f"{text}%"
        has_product = exists().where(ProductionOrderLine.order_id == ProductionOrder.id,
                                     ProductionOrderLine.product_code.like(like))
        processor_match = exists().where(Supplier.id == ProductionOrder.processor_id,
                                         or_(Supplier.code.like(like), Supplier.name.like(f"%{text}%")))
        query = query.filter(or_(ProductionOrder.code.like(like), ProductionOrder.legacy_code.like(like),
                                 has_product, processor_match))
    if company_id:
        query = query.filter(ProductionOrder.company_id == company_id)
    if processor_id:
        query = query.filter(ProductionOrder.processor_id == processor_id)
    if owner_id:
        query = query.filter(ProductionOrder.owner_id == owner_id)
    if date_from:
        query = query.filter(ProductionOrder.order_date >= date_from)
    if date_to:
        query = query.filter(ProductionOrder.order_date <= date_to)
    if warning in ("notice", "late"):
        query = query.filter(_warning_ids_filter(warning, vn_today(), company_id))
    if approving:
        query = query.filter(ProductionOrder.approval_state == int(ProductionApprovalState.APPROVING))
    if before_send:
        query = query.filter(_before_send(before_send))
    if manual:
        query = query.filter(ProductionOrder.status_mode == int(StatusChangeMode.MANUAL))
    if my_approval_employee is not None:
        from app.modules.approval.steps_service import filter_pending_for_me

        query = filter_pending_for_me(query, ProductionOrder, "production_order", my_approval_employee or 0)
    return query


def list_orders(db: Session, base, filters: dict, statuses: list[int], page: dict, sort: tuple[str, str],
                waiting_base) -> dict:
    #  MySQL chọn nhầm chỉ mục một cột `is_deleted` (gần như mọi dòng 0) cho câu đếm và câu trang, quét 50.000 dòng; bỏ qua nó
    #  thì dùng chỉ mục nơi gia công / công ty (EXPLAIN H02 của Agent 3: 98 -> 50 ms, 132 -> 48 ms). Chỉ mục do sxdh830 tạo.
    query = apply_filters(base, **filters).with_hint(ProductionOrder, "IGNORE INDEX (ix_tab_production_order_is_deleted)",
                                                     "mysql")
    #  Hai bộ số đếm của ô lọc trạng thái không tính chính ô đó, kẻo đang chọn một mốc thì các mốc khác hiện 0.
    others = {**filters, "before_send": None}
    counted = query if not filters.get("before_send") else apply_filters(base, **others)
    counts = (counted.with_entities(ProductionOrder.status, func.count(ProductionOrder.id))
              .group_by(ProductionOrder.status).all())
    before = dict.fromkeys(range(1, 6), 0)
    for state, code, n in (apply_filters(base, **others)
                           .filter(ProductionOrder.status_mode != int(StatusChangeMode.MANUAL), ProductionOrder.status != 180)
                           .with_entities(ProductionOrder.approval_state, ProductionOrder.status, func.count(ProductionOrder.id))
                           .group_by(ProductionOrder.approval_state, ProductionOrder.status)):
        if state in before and (state not in (int(ProductionApprovalState.APPROVING), int(ProductionApprovalState.APPROVED)) or code == 10):
            before[state] += n
    #  Không lọc trạng thái thì tổng là cộng các nhóm vừa đếm (bỏ một câu); có lọc thì đếm thẳng, không bọc bảng tạm
    #  (đo của Agent 3 trên bộ dữ liệu lớn: H02).
    if statuses or filters.get("before_send"):
        if statuses:
            query = query.filter(ProductionOrder.status.in_(statuses))
        total = query.with_entities(func.count(ProductionOrder.id)).scalar() or 0
    else:
        total = sum(n for _, n in counts)
    key, direction = sort
    column = SORTABLE.get(key, ProductionOrder.order_date)
    rows = (query.order_by(*order_by(column, direction if key in SORTABLE else "desc", ProductionOrder.id))
            .offset(page["offset"]).limit(page["limit"]).all())
    return {"total": total, "items": list_items(db, rows), "status_counts": {str(s): n for s, n in counts},
            "waiting_line_count": (waiting_base.with_entities(func.count(ProductionRequestLine.id)).scalar() or 0)
            if waiting_base is not None else 0,
            "before_send_counts": {str(s): before[s] for s in sorted(before)}}


def list_items(db: Session, rows: list[ProductionOrder]) -> list[dict]:
    from app.modules.employee.model import Employee
    from app.modules.supplier.model import Supplier

    ids = [o.id for o in rows]
    codes: dict[int, list[str]] = {}
    if ids:
        for oid, code in (db.query(ProductionOrderLine.order_id, ProductionOrderLine.product_code)
                          .filter(ProductionOrderLine.order_id.in_(ids))
                          .order_by(ProductionOrderLine.order_id, ProductionOrderLine.line_no)):
            bucket = codes.setdefault(oid, [])
            if code not in bucket:   # đơn có hai dòng cùng mã thì hiện một lần
                bucket.append(code)
    names: dict[int, tuple[str, str]] = {}
    if ids:
        names = {oid: (p or "", e or "") for oid, p, e in
                 db.query(ProductionOrder.id, Supplier.name, Employee.full_name)
                 .outerjoin(Supplier, Supplier.id == ProductionOrder.processor_id)
                 .outerjoin(Employee, Employee.id == ProductionOrder.owner_id)
                 .filter(ProductionOrder.id.in_(ids))}
    today = vn_today()
    return [{
        "id": o.id, "code": o.code, "legacy_code": o.legacy_code, "order_date": o.order_date,
        "company_id": o.company_id, "processor_id": o.processor_id,
        "processor_name": names.get(o.id, ("", ""))[0], "product_codes": codes.get(o.id, []),
        "status": o.status, "status_label": status_label(o.status),
        "approval_state": o.approval_state, "approval_done": o.approval_done, "approval_total": o.approval_total,
        "is_manual": o.status_mode == int(StatusChangeMode.MANUAL), "warning": order_warning(o, today),
        "sent_date": o.sent_date, "expected_date": o.expected_date,
        "qty_ordered_total": dec(o.qty_ordered_total), "qty_produced_total": dec(o.qty_produced_total),
        "qty_received_total": dec(o.qty_received_total),
        "owner_id": o.owner_id, "owner_name": names.get(o.id, ("", ""))[1],
    } for o in rows]


def export_rows(db: Session, base, filters: dict, statuses: list[int], ids: list[int]) -> list[dict]:
    """Một dòng Excel cho mỗi dòng đơn, kèm cột của đơn."""
    query = apply_filters(base, **filters)
    if statuses:
        query = query.filter(ProductionOrder.status.in_(statuses))
    if ids:
        query = query.filter(ProductionOrder.id.in_(ids))
    orders = query.order_by(ProductionOrder.order_date.desc(), ProductionOrder.id.desc()).all()
    heads = {item["id"]: item for item in list_items(db, orders)}
    if not heads:
        return []
    from app.modules.product.model import Product

    lines = (db.query(ProductionOrderLine, Product.name)
             .outerjoin(Product, Product.id == ProductionOrderLine.product_id)
             .filter(ProductionOrderLine.order_id.in_(list(heads)))
             .order_by(ProductionOrderLine.order_id.desc(), ProductionOrderLine.line_no).all())
    warning_labels = {"notice": "Lưu ý", "late": "Trễ đơn"}
    out = []
    for ln, product_name in lines:
        head = heads[ln.order_id]
        out.append({**head, "warning_label": warning_labels.get(head["warning"], ""),
                    "product_code": ln.product_code, "product_name": product_name or "",
                    "qty_ordered": ln.qty_ordered, "qty_sample": ln.qty_sample, "qty_produced": ln.qty_produced,
                    "qty_received": ln.qty_received})
    return out


# ── thẻ Chờ lên đơn ──────────────────────────────────────────────────────────


def request_infos(db: Session, request_line_ids) -> dict[int, dict]:
    """Khối *Kinh doanh ghi ở yêu cầu* (hợp đồng 0.9 mục 6.4, plan điều 66, 67) của nhiều dòng yêu cầu trong MỘT câu nối trái."""
    ids = sorted({int(i) for i in request_line_ids if i})
    if not ids:
        return {}
    rows = _info_query(db).filter(ProductionRequestLine.id.in_(ids))
    return {r[0].id: info_dict(*r) for r in rows}


def _info_query(db: Session, *head):
    """Câu nối trái lấy dòng yêu cầu kèm số yêu cầu, nơi gia công đề xuất, thương hiệu, người lập. `head`: cột thêm ở đầu."""
    from app.modules.employee.model import Employee
    from app.modules.product.model import ProductBrand
    from app.modules.supplier.model import Supplier

    return (db.query(*head, ProductionRequestLine, ProductionRequest.code, Supplier.name, ProductBrand.name,
                     Employee.full_name)
            .select_from(ProductionRequestLine)
            .join(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
            .outerjoin(Supplier, Supplier.id == ProductionRequestLine.wish_processor_id)
            .outerjoin(ProductBrand, ProductBrand.id == ProductionRequest.brand_id)
            .outerjoin(Employee, Employee.id == ProductionRequest.requester_id))


def info_dict(ln: ProductionRequestLine, code, wish_name, brand_name, requester) -> dict:
    from .request_query import kind_label

    return {
        "request_id": ln.request_id, "request_code": code or "", "request_kind": ln.request_kind,
        "request_kind_label": kind_label(ln.request_kind), "bdm_btp_code": ln.bdm_btp_code or "",
        "other_material_note": ln.other_material_note or "", "customer_material_note": ln.customer_material_note or "",
        "note": ln.note or "", "need_date": ln.need_date, "wish_processor_id": ln.wish_processor_id,
        "wish_processor_name": wish_name or "", "brand_name": brand_name or "", "requester_name": requester or "",
    }


def line_extra(ln: ProductionOrderLine) -> dict:
    """Ô của dòng đơn thêm ở hợp đồng 0.9: ba ô số lượng (L11), đơn giá (controller bỏ khi người xem không có quyền), bốn ô nhãn."""
    pack = int(ln.pack_size or 0)
    invoiced_waiting = max((ln.qty_invoiced or ZERO) - (ln.qty_received or ZERO), ZERO).quantize(Decimal("0.001"))
    return {
        "qty_invoiced_not_received": dec(invoiced_waiting),   # điều 72: hóa đơn chưa nhận về của dòng
        "qty_carton": dec(((ln.qty_ordered or ZERO) / Decimal(pack)).quantize(Decimal("0.001"))) if pack >= 1 else None,
        "unit_price": dec(ln.unit_price) if ln.unit_price is not None else None,
        "label_approval": int(ln.label_approval or 0), "packaging_survey": int(ln.packaging_survey or 0),
        "label_plan_ref": ln.label_plan_ref or "", "semi_plan_ref": ln.semi_plan_ref or "",
    }


def waiting_query(db: Session, *, company_ids_subquery=None, company_id: int | None = None,
                  wish_processor_id: int | None = None, q: str = "", skipped: bool = False):
    """Dòng yêu cầu đang chờ lên đơn (`is_open`), hoặc với `skipped` là các dòng đã bỏ phần còn lại để hoàn lại."""
    #  Đi từ dòng yêu cầu theo chỉ mục `is_open, need_date` rồi tra yêu cầu theo khóa chính; MySQL tự chọn quét cả bảng yêu
    #  cầu nên ép thứ tự nối (đo của Agent 3: đếm 200 ms trên 50.000 yêu cầu).
    query = (db.query(ProductionRequestLine).prefix_with("STRAIGHT_JOIN", dialect="mysql")
             .join(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
             .filter(ProductionRequest.is_deleted.is_(False)))
    if skipped:
        query = query.filter(ProductionRequestLine.qty_skipped > 0)
    else:
        query = query.filter(ProductionRequestLine.is_open.is_(True))
    if company_ids_subquery is not None:
        query = query.filter(ProductionRequest.company_id.in_(company_ids_subquery))
    if company_id:
        query = query.filter(ProductionRequest.company_id == company_id)
    if wish_processor_id:
        query = query.filter(ProductionRequestLine.wish_processor_id == wish_processor_id)
    text = (q or "").strip()
    if text:
        #  Ô tìm ghi *Tìm mã hàng, số yêu cầu*: khớp đầu mã hàng HOẶC đầu số yêu cầu (rà của Agent 6, bước B4 hướng dẫn).
        query = query.filter(or_(ProductionRequestLine.product_code.startswith(text, autoescape=True),
                                 ProductionRequest.code.startswith(text, autoescape=True)))
    return query


def _need_date_then_id() -> list:
    """Hợp đồng 6.2: ngày cần tăng (ô trống cuối), rồi id tăng."""
    from app.core.sort_order import build_blank_last_order

    return [*build_blank_last_order(ProductionRequestLine.need_date, "asc"), ProductionRequestLine.id.asc()]


def waiting_lines(db: Session, query, page: dict, can_skip: bool, can_restore: bool) -> dict:
    from app.modules.company.model import Company
    from app.modules.employee.model import Employee
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier

    total = query.with_entities(func.count(ProductionRequestLine.id)).scalar() or 0
    rows = (query.add_columns(ProductionRequest.code, ProductionRequest.company_id)
            .order_by(*_need_date_then_id())
            .offset(page["offset"]).limit(page["limit"]).all())
    lines = [r[0] for r in rows]
    products = name_map(db, Product, (ln.product_id for ln in lines))
    processors = name_map(db, Supplier, (ln.wish_processor_id for ln in lines))
    companies = name_map(db, Company, (r[2] for r in rows))
    people = name_map(db, Employee, (ln.skipped_by for ln in lines), "full_name")
    infos = request_infos(db, [ln.id for ln in lines])
    items = []
    for ln, request_code, company_id in rows:
        waiting = waiting_qty(ln)
        items.append({
            "request_line_id": ln.id, "request_id": ln.request_id, "request_code": request_code,
            "product_id": ln.product_id, "product_code": ln.product_code,
            "product_name": products.get(ln.product_id, ""), "qty": dec(ln.qty), "qty_ordered": dec(ln.qty_ordered),
            "qty_remaining": dec(waiting), "need_date": ln.need_date, "wish_processor_id": ln.wish_processor_id,
            "wish_processor_name": processors.get(ln.wish_processor_id, "") if ln.wish_processor_id else "",
            "company_id": company_id, "company_name": companies.get(company_id, ""),
            "qty_skipped": dec(ln.qty_skipped), "skip_reason": ln.skip_reason,
            "skipped_by_name": people.get(ln.skipped_by, "") if ln.skipped_by else "", "skipped_at": ln.skipped_at,
            "can_skip": can_skip and ln.is_open and waiting > 0,
            "can_restore": can_restore and (ln.qty_skipped or ZERO) > 0,
            "request_info": infos.get(ln.id),
        })
    return {"total": total, "items": items}


def prefill(db: Session, request_lines: list[ProductionRequestLine]) -> dict:
    """Điền sẵn trang tạo / sửa đơn từ các dòng đã chọn, giữ đúng thứ tự gửi lên. Tên lấy bằng một câu nối trái."""
    from app.modules.catalog.model import Unit
    from app.modules.company.model import Company
    from app.modules.product.model import Product, ProductBrand
    from app.modules.supplier.model import Supplier

    if not request_lines:
        return {"suggested_processor_id": None, "suggested_processor_name": "", "suggested_company_id": None,
                "suggested_company_name": "", "lines": []}
    line_unit = aliased(Unit)
    product_unit = aliased(Unit)
    rows = (db.query(ProductionRequestLine.id, ProductionRequest.code, ProductionRequest.company_id, Company.name,
                     Product.name, Product.legal_name, func.coalesce(line_unit.name, product_unit.name),
                     ProductBrand.name, Supplier.name, Product.item_group)
            .join(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
            .outerjoin(Company, Company.id == ProductionRequest.company_id)
            .outerjoin(Product, Product.id == ProductionRequestLine.product_id)
            .outerjoin(line_unit, line_unit.id == ProductionRequestLine.unit_id)
            .outerjoin(product_unit, product_unit.id == Product.stock_unit_id)
            .outerjoin(ProductBrand, ProductBrand.id == ProductionRequest.brand_id)
            .outerjoin(Supplier, Supplier.id == ProductionRequestLine.wish_processor_id)
            .filter(ProductionRequestLine.id.in_([ln.id for ln in request_lines])))
    names = {r[0]: r[1:] for r in rows}
    infos = request_infos(db, [ln.id for ln in request_lines])
    out_lines = []
    for ln in request_lines:
        code, company_id, _company, product_name, legal_name, unit_name, brand_name, wish_name, category = names.get(
            ln.id, ("", None, "", "", "", "", "", "", ""))
        out_lines.append({
            "request_line_id": ln.id, "request_code": code or "", "company_id": company_id,
            "product_id": ln.product_id, "product_code": ln.product_code, "product_name": product_name or "",
            "legal_name": legal_name or "", "unit_name": unit_name or "", "pack_size": ln.pack_size,
            "brand_name": brand_name or "", "wish_processor_name": wish_name or "", "category_name": category or "",
            #  Số thô, KHÔNG chặn dưới ở 0: trang sửa đơn cộng lại phần đơn đang sửa giữ thì ra đúng số còn được lên, kể cả
            #  khi đơn đã đặt vượt (âm cộng với phần của đơn).
            "qty_remaining": dec(((ln.qty or 0) - (ln.qty_ordered or 0) - (ln.qty_skipped or 0))),
            "request_info": infos.get(ln.id),
        })
    first = names.get(request_lines[0].id, ("", None, "", "", "", "", "", "", ""))
    return {
        "suggested_processor_id": request_lines[0].wish_processor_id,
        "suggested_processor_name": first[7] or "",
        "suggested_company_id": first[1], "suggested_company_name": first[2] or "",
        "lines": out_lines,
    }


# ── gói chính ────────────────────────────────────────────────────────────────


def produce_label(line: ProductionOrderLine) -> str:
    """So số nơi gia công đã làm với số gửi (đặt + mẫu)."""
    sent = (line.qty_ordered or ZERO) + (line.qty_sample or ZERO)
    produced = line.qty_produced or ZERO
    if produced < sent:
        return "under"
    return "exact" if produced == sent else "over"


def _material_ready_all_date(db: Session, line_ids: list[int]) -> date | None:
    """Ngày đủ NVL của cả đơn (plan 18.2): mọi dòng có ngày đủ nội bộ ở cả khối Nguyên liệu và khối Vật tư bao bì thì lấy
    ngày muộn nhất, thiếu một ô thì None. Một câu đếm và lấy lớn nhất."""
    from .dept_seed import DEPTS_WITH_READY_DATES
    from .model import ProductionDept, ProductionOrderDeptInfo

    if not line_ids:
        return None
    filled, latest = (db.query(func.count(ProductionOrderDeptInfo.ready_date_internal),
                               func.max(ProductionOrderDeptInfo.ready_date_internal))
                      .join(ProductionDept, ProductionDept.id == ProductionOrderDeptInfo.dept_id)
                      .filter(ProductionDept.code.in_(DEPTS_WITH_READY_DATES),
                              ProductionOrderDeptInfo.order_line_id.in_(line_ids)).one())
    return latest if filled == len(line_ids) * len(DEPTS_WITH_READY_DATES) else None


def detail(db: Session, order: ProductionOrder, build_actions) -> dict:
    """Gói chính của trang chi tiết (M7 thẻ 1 và 2). `build_actions(lines)` dựng khối nút từ các dòng đã đọc."""
    from app.modules.catalog.model import Unit
    from app.modules.company.model import Company
    from app.modules.employee.model import Employee
    from app.modules.product.model import Product, ProductBrand
    from app.modules.supplier.model import Supplier

    from .model import ProductionReceipt

    rows = (db.query(ProductionOrderLine, Product.name, Product.legal_name, Product.item_group, Unit.name,
                     ProductBrand.name)
            .outerjoin(Product, Product.id == ProductionOrderLine.product_id)
            .outerjoin(Unit, Unit.id == ProductionOrderLine.unit_id)
            .outerjoin(ProductBrand, ProductBrand.id == ProductionOrderLine.brand_id)
            .filter(ProductionOrderLine.order_id == order.id)
            .order_by(ProductionOrderLine.line_no).all())
    lines = [r[0] for r in rows]
    names = {r[0].id: r[1:] for r in rows}
    line_ids = [ln.id for ln in lines]
    links: dict[int, tuple] = {}
    infos: dict[int, dict] = {}
    if line_ids:
        #  Dòng nối kèm khối *Kinh doanh ghi* (hợp đồng 0.9) trong cùng một câu, giữ ngưỡng 8 câu của gói chính.
        for order_line_id, rl, req_code, wish_name, brand_name, requester in (
                _info_query(db, ProductionOrderLineRequest.order_line_id)
                .join(ProductionOrderLineRequest, ProductionOrderLineRequest.request_line_id == ProductionRequestLine.id)
                .filter(ProductionOrderLineRequest.order_line_id.in_(line_ids))):
            links[order_line_id] = (rl.id, rl.request_id, req_code, rl.wish_processor_id, wish_name or "")
            infos[rl.id] = info_dict(rl, req_code, wish_name, brand_name, requester)
    receipt_counts: dict[int, int] = {}
    returned_at = None
    if line_ids:
        from app.core.production_codes import ProductionReceiptKind

        home = case((ProductionReceipt.kind == int(ProductionReceiptKind.BRING_HOME), ProductionReceipt.doc_date))
        for lid, count, last_home in (db.query(ProductionReceipt.order_line_id, func.count(ProductionReceipt.id),
                                               func.max(home))
                                      .filter(ProductionReceipt.order_line_id.in_(line_ids),
                                              ProductionReceipt.is_cancelled.is_(False))
                                      .group_by(ProductionReceipt.order_line_id)):
            receipt_counts[lid] = count
            if last_home and (returned_at is None or last_home > returned_at):
                returned_at = last_home
    #  Tên công ty, nơi gia công, người phụ trách, người đặt tay, số đơn gốc: một câu nối trái.
    setter = aliased(Employee)
    parent = aliased(ProductionOrder)
    head = (db.query(Company.name, Supplier.name, Employee.full_name, setter.full_name, parent.code, Supplier.vat)
            .select_from(ProductionOrder)
            .outerjoin(Company, Company.id == ProductionOrder.company_id)
            .outerjoin(Supplier, Supplier.id == ProductionOrder.processor_id)
            .outerjoin(Employee, Employee.id == ProductionOrder.owner_id)
            .outerjoin(setter, setter.id == ProductionOrder.status_set_by)
            .outerjoin(parent, parent.id == ProductionOrder.split_from_id)
            .filter(ProductionOrder.id == order.id).first()) or ("", "", "", "", "", None)
    out_lines = []
    for ln in lines:
        product_name, legal_name, category_name, unit_name, brand_name = names.get(ln.id, ("",) * 5)
        link = links.get(ln.id)
        sent = (ln.qty_ordered or ZERO) + (ln.qty_sample or ZERO)
        out_lines.append({
            "id": ln.id, "line_no": ln.line_no, "product_id": ln.product_id, "product_code": ln.product_code,
            "product_name": product_name or "", "legal_name": legal_name or "", "category_name": category_name or "",
            "unit_name": unit_name or "", "pack_size": ln.pack_size, "brand_name": brand_name or "",
            "qty_ordered": dec(ln.qty_ordered), "qty_sample": dec(ln.qty_sample), "qty_sent": dec(sent),
            "qty_produced": dec(ln.qty_produced), "qty_invoiced": dec(ln.qty_invoiced),
            "qty_received": dec(ln.qty_received), "qty_returned": dec(ln.qty_returned),
            "qty_remaining": dec(max(sent - (ln.qty_produced or ZERO), ZERO)), "produce_label": produce_label(ln),
            "receipt_count": receipt_counts.get(ln.id, 0), "note": ln.note,
            "request_line_id": link[0] if link else None, "request_code": link[2] if link else "",
            "wish_processor_name": link[4] if link else "",
            **line_extra(ln),
            "need_date": infos[link[0]]["need_date"] if link and link[0] in infos else None,
            "request_info": infos.get(link[0]) if link else None,
        })
    requests: dict[int, dict] = {}
    for link in links.values():
        info = infos.get(link[0]) or {}
        requests.setdefault(link[1], {"id": link[1], "code": link[2], "brand_name": info.get("brand_name", ""),
                                      "requester_name": info.get("requester_name", "")})
    needs = [i["need_date"] for i in infos.values() if i.get("need_date")]
    wish_set = {v[3] for v in links.values() if v[3]}
    auto = int(auto_status(facts_of(db, order)))
    manual_auto = (order.status_auto_at_manual if order.status_mode == int(StatusChangeMode.MANUAL) else None)
    today = vn_today()
    return {
        "id": order.id, "code": order.code, "legacy_code": order.legacy_code,
        "content_version": order.content_version,   # L25: màn gửi lại khi Lưu, Gửi duyệt
        "created_at": order.created_at,
        "company_id": order.company_id, "company_name": head[0] or "",
        #  Điều 72: thương hiệu, người lập của yêu cầu nguồn; ngày yêu cầu sẵn kho sớm nhất trong các dòng.
        "requests": [requests[rid] for rid in sorted(requests)],
        "earliest_need_date": min(needs) if needs else None,
        "processor_vat_rate": dec(vat_rate_from(head[5])),   # controller bỏ khi người xem không xem được đơn giá
        "processor_id": order.processor_id, "processor_name": head[1] or "",
        "owner_id": order.owner_id, "owner_name": head[2] or "",
        "order_date": order.order_date, "sent_date": order.sent_date,
        "material_ready_date": order.material_ready_date, "expected_date": order.expected_date,
        "plan_change_note": order.plan_change_note, "processor_note": order.processor_note, "note": order.note,
        "split_from": {"id": order.split_from_id, "code": head[4] or ""} if order.split_from_id else None,
        "status": order.status, "status_label": status_label(order.status), "status_mode": order.status_mode,
        "auto_status": auto, "auto_status_label": status_label(auto),
        #  Điều 70: trạng thái tự động lúc đặt tay; `auto_moved` khi tiến độ đã sang bước khác (màn nhắc, máy không đè).
        "manual_auto_status": manual_auto, "manual_auto_status_label": status_label(manual_auto) if manual_auto else "",
        "auto_moved": manual_auto is not None and manual_auto != int(auto),
        "manual_by_name": (head[3] or "") if order.status_mode == int(StatusChangeMode.MANUAL) else "",
        "manual_at": order.status_set_at if order.status_mode == int(StatusChangeMode.MANUAL) else None,
        "manual_reason": order.status_reason, "closed": order.closed_at is not None, "close_reason": order.close_reason,
        "fully_received": bool(lines) and all((ln.qty_received or ZERO) >= (ln.qty_ordered or ZERO) for ln in lines),
        "approval_state": order.approval_state, "approval_done": order.approval_done,
        "approval_total": order.approval_total, "approved_at": order.approved_at,
        "warning": order_warning(order, today),
        "delay_days": (order.send_delay_days if order.sent_date else
                       ((today - order.order_date).days if order.order_date else None)),
        #  Plan 18.2: ngày muộn nhất trong ngày đủ (nội bộ) của hai khối Nguyên liệu, Vật tư bao bì; thiếu ô nào thì None.
        "material_ready_all_date": _material_ready_all_date(db, [ln.id for ln in lines]),
        "processor_check": (None if not wish_set else ("match" if wish_set == {order.processor_id} else "mismatch")),
        "last_receipt_date": order.last_receipt_date,
        "last_return_date": returned_at,
        #  Mã hàng của dòng có nơi Kinh doanh đề xuất khác nơi gia công của đơn (dải *Cần chú ý*, điều 63).
        "processor_mismatch_codes": sorted({ln.product_code for ln in lines if ln.id in links and links[ln.id][3]
                                            and links[ln.id][3] != order.processor_id}),
        "qty_invoiced_not_received_total": dec(sum((max((ln.qty_invoiced or ZERO) - (ln.qty_received or ZERO), ZERO)
                                                    for ln in lines), ZERO).quantize(Decimal("0.001"))),
        "lines": out_lines, "actions": build_actions(lines),
    }


# ── danh mục gọn ─────────────────────────────────────────────────────────────


def meta_statuses() -> list[dict]:
    """18 trạng thái (hợp đồng 6.7); dựng ở `status_box` (điều 70 thêm nhóm, câu giải thích, lý do bắt buộc)."""
    from .status_box import meta_statuses as build

    return build()


def meta_processors(db: Session, q: str = "", limit: int = 50, *, with_vat: bool = False) -> list[dict]:
    """Ô Nơi gia công. `with_vat` (người gọi có `production_price.read`): kèm `vat_rate` dạng tỉ lệ như `processor_vat_rate` của
    gói đơn, để trang tạo đơn hiện Thuế suất theo nơi đang chọn (Agent 6, A1 giao 29/12)."""
    from app.modules.supplier.model import Supplier

    query = db.query(Supplier.id, Supplier.code, Supplier.name, Supplier.vat).filter(Supplier.is_processor.is_(True),
                                                                                     Supplier.is_active.is_(True))
    text = (q or "").strip()
    if text:
        query = query.filter(or_(Supplier.code.like(f"{text}%"), Supplier.name.like(f"%{text}%")))
    out = []
    for i, c, n, vat in query.order_by(Supplier.code).limit(limit):
        item = {"id": i, "code": c, "name": n}
        if with_vat:
            item["vat_rate"] = dec(vat_rate_from(vat))
        out.append(item)
    return out


def meta_owners(db: Session, base) -> list[dict]:
    """Người đang phụ trách đơn trong phạm vi người xem."""
    from app.modules.employee.model import Employee

    owner_ids = base.with_entities(ProductionOrder.owner_id).filter(ProductionOrder.owner_id.isnot(None)).distinct()
    rows = (db.query(Employee.id, Employee.full_name).filter(Employee.id.in_(owner_ids))
            .order_by(Employee.full_name))
    return [{"id": i, "name": n or ""} for i, n in rows]


def split_targets(db: Session, query) -> list[dict]:
    orders = query.order_by(ProductionOrder.order_date.desc(), ProductionOrder.id.desc()).limit(50).all()
    codes: dict[int, list[str]] = {}
    if orders:
        for oid, code in (db.query(ProductionOrderLine.order_id, ProductionOrderLine.product_code)
                          .filter(ProductionOrderLine.order_id.in_([o.id for o in orders]))
                          .order_by(ProductionOrderLine.order_id, ProductionOrderLine.line_no)):
            bucket = codes.setdefault(oid, [])
            if code not in bucket:   # đơn có hai dòng cùng mã thì hiện một lần
                bucket.append(code)
    return [{"id": o.id, "code": o.code, "product_codes": codes.get(o.id, [])} for o in orders]


def creatable_companies(db: Session, user, profile: dict) -> list[dict]:
    """Công ty người xem lập đơn được (plan điều 34), cùng hàm với ô Công ty của yêu cầu."""
    from .common import companies_in_scope

    return companies_in_scope(db, user, profile, ProductionOrder, "production_order", "create")

"""Màn Tiến độ sản xuất (hop-dong-api 7.4, điều kiện T37, phiếu kiểm 5.10, 8.4, 9). TỆP CỦA AGENT 3 (A1 chuyển 26/12;
bản đầu của Agent 5 a5237f2fe, Agent 3 viết lại phần phạm vi Kinh doanh, câu con theo dòng, xuất Excel đếm trước).

Mỗi dòng = một lần nhập chưa bỏ của một dòng đơn; dòng đơn chưa có lần nhập vẫn ra một dòng (các cột lần nhập trống).
Câu đọc bắt đầu từ bảng đơn (lọc theo index: công ty, nơi gia công, trạng thái, ngày đơn), nối xuống dòng đơn rồi nối trái
sang lần nhập (thiết kế dữ liệu mục 10). Một trang = HAI câu (đếm, lấy trang); tên đi kèm lấy bằng nối trái theo khóa chính
và câu con theo dòng trong cùng câu, không truy vấn trong vòng lặp.

Phạm vi (plan mục 11): người có `production_order.read` thấy các đơn trong phạm vi đơn; Kinh doanh (chỉ có
`production_request.read`) thấy các dòng đơn nối với yêu cầu trong phạm vi yêu cầu của mình. Có cả hai thì thấy hợp hai phần.
"""
from datetime import date
from decimal import Decimal

from sqlalchemy import and_, case, exists, false, func, literal, or_, select
from sqlalchemy.orm import Session

from app.core.production_codes import LAB_RESULT_LABELS
from app.core.vn_time import vn_today

from .model import (ProductionOrder, ProductionOrderLine, ProductionOrderLineRequest, ProductionReceipt,
                    ProductionRequest, ProductionRequestLine)
from .common import dec
from .order_query import _warning_filter
from .receipt_service import kind_label
from .order_status import status_label

ZERO = Decimal("0")
RECEIVE_STATES = ("none", "partial", "full")
RECEIVE_STATE_LABELS = {"none": "Chưa nhận", "partial": "Nhận một phần", "full": "Nhận đủ"}
WARNING_LABELS = {"notice": "Lưu ý", "late": "Trễ đơn"}


def _entities():
    from app.modules.catalog.model import Unit
    from app.modules.company.model import Company
    from app.modules.employee.model import Employee
    from app.modules.product.model import Product, ProductBrand
    from app.modules.stock.model import StockDoc
    from app.modules.supplier.model import Supplier

    return Unit, Company, Employee, Product, ProductBrand, StockDoc, Supplier


def _request_code_col():
    """Số yêu cầu đầu tiên (nhỏ nhất) nối với dòng đơn — câu con theo dòng, chạy trong câu chính."""
    return (select(func.min(ProductionRequest.code))
            .select_from(ProductionOrderLineRequest)
            .join(ProductionRequestLine, ProductionRequestLine.id == ProductionOrderLineRequest.request_line_id)
            .join(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
            .where(ProductionOrderLineRequest.order_line_id == ProductionOrderLine.id)
            .correlate(ProductionOrderLine).scalar_subquery())


def _request_id_col():
    return (select(func.min(ProductionRequestLine.request_id))
            .select_from(ProductionOrderLineRequest)
            .join(ProductionRequestLine, ProductionRequestLine.id == ProductionOrderLineRequest.request_line_id)
            .where(ProductionOrderLineRequest.order_line_id == ProductionOrderLine.id)
            .correlate(ProductionOrderLine).scalar_subquery())


def _file_count_col():
    from app.modules.attachment.model import FileLink

    cond = [FileLink.entity == "production_order", FileLink.entity_id == ProductionOrder.id]
    if hasattr(FileLink, "is_deleted"):
        cond.append(FileLink.is_deleted.is_(False))
    return select(func.count(FileLink.id)).where(*cond).correlate(ProductionOrder).scalar_subquery()


def _receipt_alive():
    """Lần nhập còn ra dòng: chưa bỏ, HOẶC đã bỏ mà phiếu kho chưa gỡ được (`posted_qty` > 0, vẫn còn trong sổ kho —
    Agent 5 bắt 26/12)."""
    return or_(ProductionReceipt.is_cancelled.is_(False), ProductionReceipt.posted_qty > 0)


def _receive_state_col():
    received, ordered = ProductionOrderLine.qty_received, ProductionOrderLine.qty_ordered
    return case((received <= 0, literal("none")), (received < ordered, literal("partial")), else_=literal("full"))


def _warning_rank_col(today: date):
    """Để sắp theo cột Cảnh báo: trễ 2, lưu ý 1, không 0 (cùng điều kiện với ô lọc của danh sách đơn)."""
    return case((_warning_filter("late", today), 2), (_warning_filter("notice", today), 1), else_=0)


def scope_filter(db: Session, user, profile: dict, action: str = "read"):
    """Điều kiện phạm vi trên câu đã nối đơn và dòng đơn. `None` = thấy hết; `false()` = không thấy gì."""
    from app.core.scoping import scope_condition

    perms = profile["perms_union"]
    parts = []
    order_action = action if perms.get("production_order", {}).get(action) else None
    request_action = action if perms.get("production_request", {}).get(action) else None
    if order_action:
        cond = scope_condition(ProductionOrder, "production_order", user, profile, order_action)
        if cond is None:
            return None
        parts.append(cond)
    if request_action:
        cond = scope_condition(ProductionRequest, "production_request", user, profile, request_action)
        linked = (select(ProductionOrderLineRequest.order_line_id)
                  .join(ProductionRequestLine, ProductionRequestLine.id == ProductionOrderLineRequest.request_line_id)
                  .join(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
                  .where(ProductionRequest.is_deleted.is_(False)))
        if cond is not None:
            linked = linked.where(cond)
        parts.append(ProductionOrderLine.id.in_(linked))
    if not parts:
        return false()
    return or_(*parts) if len(parts) > 1 else parts[0]


def base_query(db: Session, scope):
    Unit, Company, Employee, Product, ProductBrand, StockDoc, Supplier = _entities()
    today = vn_today()
    columns = {
        "order_id": ProductionOrder.id, "order_code": ProductionOrder.code,
        "request_id": _request_id_col(), "request_code": _request_code_col(),
        "company_name": Company.name, "brand_name": ProductBrand.name, "processor_name": Supplier.name,
        "owner_name": Employee.full_name, "order_date": ProductionOrder.order_date,
        "product_code": ProductionOrderLine.product_code, "product_name": Product.name, "unit_name": Unit.name,
        "qty_ordered": ProductionOrderLine.qty_ordered, "status": ProductionOrder.status,
        "sent_date": ProductionOrder.sent_date, "expected_date": ProductionOrder.expected_date,
        "receipt_id": ProductionReceipt.id, "receipt_kind": ProductionReceipt.kind,
        "stock_doc_code": func.coalesce(StockDoc.doc_no, StockDoc.code), "doc_date": ProductionReceipt.doc_date,
        "receipt_qty": ProductionReceipt.qty, "lot_no": ProductionReceipt.lot_no,
        "lab_result": ProductionReceipt.lab_result, "invoice_no": ProductionReceipt.invoice_no,
        "invoice_date": ProductionReceipt.invoice_date, "lab_sent_date": ProductionReceipt.lab_sent_date,
        "line_qty_produced": ProductionOrderLine.qty_produced,
        "line_qty_received": ProductionOrderLine.qty_received, "receive_state": _receive_state_col(),
        "warning": _warning_rank_col(today), "file_count": _file_count_col(),
    }
    query = (db.query(*[col.label(key) for key, col in columns.items()], ProductionOrderLine.id.label("order_line_id"))
             .select_from(ProductionOrder)
             .join(ProductionOrderLine, ProductionOrderLine.order_id == ProductionOrder.id)
             .outerjoin(ProductionReceipt, and_(ProductionReceipt.order_line_id == ProductionOrderLine.id, _receipt_alive()))
             .outerjoin(StockDoc, StockDoc.id == ProductionReceipt.stock_doc_id)
             .outerjoin(Product, Product.id == ProductionOrderLine.product_id)
             .outerjoin(Unit, Unit.id == ProductionOrderLine.unit_id)
             .outerjoin(ProductBrand, ProductBrand.id == ProductionOrderLine.brand_id)
             .outerjoin(Supplier, Supplier.id == ProductionOrder.processor_id)
             .outerjoin(Company, Company.id == ProductionOrder.company_id)
             .outerjoin(Employee, Employee.id == ProductionOrder.owner_id)
             .filter(ProductionOrder.is_deleted.is_(False)))
    if scope is not None:
        query = query.filter(scope)
    return query, columns


def apply_filters(query, columns: dict, *, q: str = "", company_id: int | None = None, processor_id: int | None = None,
                  statuses: list[int] | None = None, receive_state: str | None = None, date_field: str = "order_date",
                  date_from: date | None = None, date_to: date | None = None):
    """Mọi ô lọc của hàng lọc (phiếu kiểm 8.4), kết hợp được với nhau. Lọc trên bảng đơn đi trước."""
    _Unit, _Company, _Employee, Product, _Brand, StockDoc, Supplier = _entities()
    if company_id:
        query = query.filter(ProductionOrder.company_id == company_id)
    if processor_id:
        query = query.filter(ProductionOrder.processor_id == processor_id)
    if statuses:
        query = query.filter(ProductionOrder.status.in_(statuses))
    day = ProductionReceipt.doc_date if date_field == "doc_date" else ProductionOrder.order_date
    if date_from:
        query = query.filter(day >= date_from)
    if date_to:
        query = query.filter(day <= date_to)
    if receive_state in RECEIVE_STATES:
        query = query.filter(columns["receive_state"] == receive_state)
    text = (q or "").strip()
    if text:
        like, inner = f"{text}%", f"%{text}%"
        request_match = exists().where(
            ProductionOrderLineRequest.order_line_id == ProductionOrderLine.id,
            ProductionRequestLine.id == ProductionOrderLineRequest.request_line_id,
            ProductionRequest.id == ProductionRequestLine.request_id, ProductionRequest.code.like(like))
        query = query.filter(or_(
            ProductionOrder.code.like(like), ProductionOrder.legacy_code.like(like), Supplier.name.like(inner),
            Supplier.code.like(like), ProductionOrderLine.product_code.like(like), Product.name.like(inner),
            StockDoc.doc_no.like(like), StockDoc.code.like(like), request_match))
    return query


def list_progress(db: Session, user, profile: dict, filters: dict, page_info: dict, sort: tuple[str, str]) -> dict:
    """Một trang trong HAI câu (đo H16 trên 1.028.080 lần nhập, 26/12):

    1. Câu khóa: chỉ (dòng đơn, lần nhập) đã lọc, đã sắp, đã cắt trang, kèm `COUNT(*) OVER ()` làm tổng — một lượt nối
       duy nhất, không tính câu con theo dòng (số yêu cầu, số tệp) cho hàng chục nghìn dòng trước khi sắp.
    2. Câu chi tiết: đủ cột cho đúng các dòng đơn của trang (cùng bộ lọc), xếp lại theo thứ tự câu khóa.

    Trang vượt cuối (không còn dòng) thì đếm riêng một câu để vẫn trả đúng tổng.
    """
    from sqlalchemy import over

    scope = scope_filter(db, user, profile)
    query, columns = base_query(db, scope)
    query = apply_filters(query, columns, **filters)
    key_query = apply_filters(_key_base(db, scope, filters, sort), columns, **filters)
    keyed = (_sorted(key_query, columns, sort)
             .with_entities(ProductionOrderLine.id.label("lid"), ProductionReceipt.id.label("rid"),
                            over(func.count()).label("total"))
             .offset(page_info["offset"]).limit(page_info["limit"]).all())
    total = int(keyed[0].total) if keyed else _count(key_query)
    items = []
    if keyed:
        line_ids = sorted({k.lid for k in keyed})
        detail = (query.filter(ProductionOrderLine.id.in_(line_ids)).all())
        by_key = {(row.order_line_id, row.receipt_id): row for row in detail}
        items = [_row_out(by_key[(k.lid, k.rid)]) for k in keyed if (k.lid, k.rid) in by_key]
    #  Kinh doanh không có `production_order.read`: không trả id đơn, để màn hiện số đơn dạng chữ thay vì liên kết dẫn tới 403
    #  (Agent 6 thử 26/12).
    if not profile["perms_union"].get("production_order", {}).get("read"):
        for item in items:
            item["order_id"] = None
    return {"total": total, "items": items}


#  Cột sắp theo tên -> bảng phải nối thêm ở câu khóa.
_SORT_NEEDS = {"company_name": "company", "brand_name": "brand", "processor_name": "supplier", "owner_name": "employee",
               "product_name": "product", "unit_name": "unit", "stock_doc_code": "stock_doc"}


def _key_base(db: Session, scope, filters: dict, sort: tuple[str, str]):
    """Câu khóa gọn: đơn, dòng đơn, lần nhập; bảng tên chỉ nối khi ô tìm (nơi gia công, sản phẩm, số phiếu) hay cột sắp cần.
    Mỗi phép nối thêm là một lần tra khóa chính cho MỌI dòng đã lọc (hàng chục nghìn ở dữ liệu lớn), không chỉ 20 dòng."""
    Unit, Company, Employee, Product, ProductBrand, StockDoc, Supplier = _entities()
    needs = set()
    if (filters.get("q") or "").strip():
        needs |= {"supplier", "product", "stock_doc"}
    if sort[0] in _SORT_NEEDS:
        needs.add(_SORT_NEEDS[sort[0]])
    query = (db.query(ProductionOrderLine.id).select_from(ProductionOrder)
             .join(ProductionOrderLine, ProductionOrderLine.order_id == ProductionOrder.id)
             .outerjoin(ProductionReceipt, and_(ProductionReceipt.order_line_id == ProductionOrderLine.id, _receipt_alive()))
             .filter(ProductionOrder.is_deleted.is_(False)))
    joins = (("stock_doc", StockDoc, StockDoc.id == ProductionReceipt.stock_doc_id),
             ("product", Product, Product.id == ProductionOrderLine.product_id),
             ("unit", Unit, Unit.id == ProductionOrderLine.unit_id),
             ("brand", ProductBrand, ProductBrand.id == ProductionOrderLine.brand_id),
             ("supplier", Supplier, Supplier.id == ProductionOrder.processor_id),
             ("company", Company, Company.id == ProductionOrder.company_id),
             ("employee", Employee, Employee.id == ProductionOrder.owner_id))
    for key, entity, cond in joins:
        if key in needs:
            query = query.outerjoin(entity, cond)
    if scope is not None:
        query = query.filter(scope)
    return query


def export_rows(db: Session, user, profile: dict, filters: dict, sort: tuple[str, str], limit: int) -> list[dict]:
    query, columns = base_query(db, scope_filter(db, user, profile, "export"))
    query = apply_filters(query, columns, **filters)
    return [_row_out(row, for_export=True) for row in _sorted(query, columns, sort).limit(limit).all()]


def count_rows(db: Session, user, profile: dict, filters: dict) -> int:
    query, columns = base_query(db, scope_filter(db, user, profile, "export"))
    return _count(apply_filters(query, columns, **filters))


def _count(query) -> int:
    """`count(*)` thẳng trên các phép nối: `Query.count()` bọc cả câu (kể cả câu con theo dòng của cột tên yêu cầu, số tệp)
    thành bảng tạm, ở 1.000.000 lần nhập là đọc cả bảng tạm chỉ để đếm."""
    return int(query.with_entities(func.count()).order_by(None).scalar() or 0)


def _sorted(query, columns: dict, sort: tuple[str, str]):
    from .common import order_by

    key, direction = sort
    if key == "status_label":
        key = "status"
    if key in columns:
        primary = order_by(columns[key], direction, ProductionOrderLine.id)
    else:
        primary = order_by(ProductionOrder.order_date, "desc", ProductionOrderLine.id)
    #  Bằng nhau thì theo dòng đơn rồi lần nhập, để trang sau không lặp dòng (một dòng đơn có nhiều lần nhập).
    return query.order_by(*primary, ProductionReceipt.id.desc())


def _row_out(row, for_export: bool = False) -> dict:
    data = dict(row._mapping)
    #  Cảnh báo tính trong câu SQL bằng đúng điều kiện ô lọc *Cảnh báo* của danh sách đơn (`order_query._warning_filter`).
    warning = {2: "late", 1: "notice"}.get(int(data.pop("warning") or 0))
    out = {
        **data,
        "status_label": status_label(data["status"]),
        "receipt_kind_label": kind_label(data["receipt_kind"]) if data["receipt_kind"] else "",
        #  Đã ghi kết quả thì hiện kết quả dù chưa ghi ngày gửi (Agent 6 báo); chưa có kết quả mà đã gửi thì *Chờ kết quả*.
        "lab_result_label": (_lab_label(data["lab_result"]) if int(data["lab_result"] or 0)
                             else ("Chờ kết quả" if data["lab_sent_date"] else "")),
        "receive_state_label": RECEIVE_STATE_LABELS.get(data["receive_state"], ""),
        "warning": warning,
        "warning_label": WARNING_LABELS.get(warning, ""),
        "request_code": data["request_code"] or "",
        "stock_doc_code": data["stock_doc_code"] or "",
        "lot_no": data["lot_no"] or "",
        "invoice_no": data["invoice_no"] or "",
        "company_name": data["company_name"] or "", "brand_name": data["brand_name"] or "",
        "processor_name": data["processor_name"] or "", "owner_name": data["owner_name"] or "",
        "product_name": data["product_name"] or "", "unit_name": data["unit_name"] or "",
        "file_count": int(data["file_count"] or 0),
    }
    if not for_export:
        for key in ("qty_ordered", "receipt_qty", "line_qty_produced", "line_qty_received"):
            out[key] = dec(out[key])
    return out


def _lab_label(value) -> str:
    for code, label in LAB_RESULT_LABELS.items():
        if int(code) == int(value or 0):
            return label
    return ""


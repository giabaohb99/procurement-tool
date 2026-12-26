"""Màn Tiến độ sản xuất (hop-dong-api mục 7.4, M10): một dòng cho mỗi lần nhập chưa bỏ; dòng đơn chưa có lần nhập vẫn ra một
dòng (các cột của lần nhập để trống).

Câu đọc bắt đầu từ bảng đơn đã lọc phạm vi, nối xuống dòng đơn rồi nối trái sang lần nhập. Tên lấy bằng nối trái theo khóa chính
trong cùng câu. Sắp theo cột của lần nhập thì dòng không có lần nhập nằm cuối (ô trống luôn cuối).
"""
from datetime import date
from decimal import Decimal

from sqlalchemy import and_, case, func, literal, or_
from sqlalchemy.orm import Session, aliased

from app.core.vn_time import vn_today

from .common import dec, order_by
from .model import (ProductionOrder, ProductionOrderLine, ProductionOrderLineRequest, ProductionReceipt,
                    ProductionRequest, ProductionRequestLine)
from .order_query import _warning_filter
from .order_rules import order_warning
from .order_status import status_label
from .receipt_service import kind_label

ZERO = Decimal("0")


def _receive_state():
    """`none`, `partial`, `full` theo số đã nhận về của dòng so với số đặt."""
    return case((func.coalesce(ProductionOrderLine.qty_received, 0) <= 0, literal("none")),
                (ProductionOrderLine.qty_received >= ProductionOrderLine.qty_ordered, literal("full")),
                else_=literal("partial"))


def _warning_rank(today: date):
    return case((_warning_filter("late", today), 2), (_warning_filter("notice", today), 1), else_=0)


def build_query(db: Session, base, filters: dict):
    """Câu dòng của màn: (đơn, dòng đơn, lần nhập hoặc None, các tên, số tệp)."""
    from app.modules.attachment.model import FileLink
    from app.modules.catalog.model import Unit
    from app.modules.company.model import Company
    from app.modules.employee.model import Employee
    from app.modules.product.model import Product, ProductBrand
    from app.modules.stock.model import StockDoc
    from app.modules.supplier.model import Supplier

    order_ids = base.with_entities(ProductionOrder.id)
    files = (db.query(FileLink.entity_id.label("order_id"), func.count(FileLink.id).label("n"))
             .filter(FileLink.entity == "production_order").group_by(FileLink.entity_id).subquery())
    link = (db.query(ProductionOrderLineRequest.order_line_id.label("order_line_id"),
                     func.min(ProductionRequest.id).label("request_id"), func.min(ProductionRequest.code).label("code"))
            .join(ProductionRequestLine, ProductionRequestLine.id == ProductionOrderLineRequest.request_line_id)
            .join(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
            .group_by(ProductionOrderLineRequest.order_line_id).subquery())
    owner = aliased(Employee)
    query = (db.query(ProductionOrder, ProductionOrderLine, ProductionReceipt, Company.name, Supplier.name,
                      owner.full_name, Product.name, Unit.name, ProductBrand.name, link.c.request_id, link.c.code,
                      StockDoc.code, func.coalesce(files.c.n, 0))
             .join(ProductionOrderLine, ProductionOrderLine.order_id == ProductionOrder.id)
             #  Lần nhập chưa bỏ, và lần đã bỏ mà phiếu chưa gỡ được (hàng còn trong sổ kho).
             .outerjoin(ProductionReceipt, and_(ProductionReceipt.order_line_id == ProductionOrderLine.id,
                                                or_(ProductionReceipt.is_cancelled.is_(False),
                                                    ProductionReceipt.posted_qty > 0)))
             .outerjoin(Company, Company.id == ProductionOrder.company_id)
             .outerjoin(Supplier, Supplier.id == ProductionOrder.processor_id)
             .outerjoin(owner, owner.id == ProductionOrder.owner_id)
             .outerjoin(Product, Product.id == ProductionOrderLine.product_id)
             .outerjoin(Unit, Unit.id == ProductionOrderLine.unit_id)
             .outerjoin(ProductBrand, ProductBrand.id == ProductionOrderLine.brand_id)
             .outerjoin(link, link.c.order_line_id == ProductionOrderLine.id)
             .outerjoin(StockDoc, StockDoc.id == ProductionReceipt.stock_doc_id)
             .outerjoin(files, files.c.order_id == ProductionOrder.id)
             .filter(ProductionOrder.id.in_(order_ids)))
    text = (filters.get("q") or "").strip()
    if text:
        like = f"{text}%"
        query = query.filter(or_(ProductionOrder.code.like(like), link.c.code.like(like),
                                 Supplier.code.like(like), Supplier.name.like(f"%{text}%"),
                                 ProductionOrderLine.product_code.like(like), Product.name.like(f"%{text}%"),
                                 StockDoc.code.like(like)))
    if filters.get("company_id"):
        query = query.filter(ProductionOrder.company_id == filters["company_id"])
    if filters.get("processor_id"):
        query = query.filter(ProductionOrder.processor_id == filters["processor_id"])
    if filters.get("statuses"):
        query = query.filter(ProductionOrder.status.in_(filters["statuses"]))
    if filters.get("receive_state") in ("none", "partial", "full"):
        query = query.filter(_receive_state() == filters["receive_state"])
    column = ProductionReceipt.doc_date if filters.get("date_field") == "doc_date" else ProductionOrder.order_date
    if filters.get("date_from"):
        query = query.filter(column >= filters["date_from"])
    if filters.get("date_to"):
        query = query.filter(column <= filters["date_to"])
    names = {"company_name": Company.name, "processor_name": Supplier.name, "owner_name": owner.full_name,
             "product_name": Product.name, "unit_name": Unit.name, "brand_name": ProductBrand.name,
             "request_code": link.c.code, "request_id": link.c.request_id, "stock_doc_code": StockDoc.code,
             "file_count": func.coalesce(files.c.n, 0)}
    return query, names


def _sort_columns(names: dict) -> dict:
    today = vn_today()
    return {
        "order_id": ProductionOrder.id, "order_code": ProductionOrder.code, "order_date": ProductionOrder.order_date,
        "status": ProductionOrder.status, "status_label": ProductionOrder.status, "sent_date": ProductionOrder.sent_date,
        "expected_date": ProductionOrder.expected_date, "product_code": ProductionOrderLine.product_code,
        "qty_ordered": ProductionOrderLine.qty_ordered, "line_qty_produced": ProductionOrderLine.qty_produced,
        "line_qty_received": ProductionOrderLine.qty_received, "order_line_id": ProductionOrderLine.id,
        "receipt_id": ProductionReceipt.id, "receipt_kind": ProductionReceipt.kind, "doc_date": ProductionReceipt.doc_date,
        "receipt_qty": ProductionReceipt.qty, "lot_no": ProductionReceipt.lot_no, "lab_result": ProductionReceipt.lab_result,
        "lab_sent_date": ProductionReceipt.lab_sent_date, "invoice_no": ProductionReceipt.invoice_no,
        "invoice_date": ProductionReceipt.invoice_date, "receive_state": _receive_state(),
        "warning": _warning_rank(today), **names,
    }


def _row(row, today: date) -> dict:
    (order, line, receipt, company, processor, owner, product, unit, brand, request_id, request_code, doc_code,
     file_count) = row
    received = line.qty_received or ZERO
    state = "none" if received <= 0 else ("full" if received >= (line.qty_ordered or ZERO) else "partial")
    return {
        "order_id": order.id, "order_code": order.code, "order_line_id": line.id,
        "request_id": request_id, "request_code": request_code or "", "company_name": company or "",
        "brand_name": brand or "", "processor_name": processor or "", "owner_name": owner or "",
        "order_date": order.order_date, "product_code": line.product_code, "product_name": product or "",
        "unit_name": unit or "", "qty_ordered": dec(line.qty_ordered), "status": order.status,
        "status_label": status_label(order.status), "sent_date": order.sent_date, "expected_date": order.expected_date,
        "receipt_id": receipt.id if receipt else None, "receipt_kind": receipt.kind if receipt else None,
        "receipt_kind_label": kind_label(receipt.kind) if receipt else "", "stock_doc_code": doc_code or "",
        "doc_date": receipt.doc_date if receipt else None, "receipt_qty": dec(receipt.qty) if receipt else None,
        "lot_no": receipt.lot_no if receipt else "", "lab_result": receipt.lab_result if receipt else None,
        "lab_sent_date": receipt.lab_sent_date if receipt else None,
        "invoice_no": receipt.invoice_no if receipt else "", "invoice_date": receipt.invoice_date if receipt else None,
        "line_qty_produced": dec(line.qty_produced), "line_qty_received": dec(line.qty_received),
        "receive_state": state, "warning": order_warning(order, today), "file_count": int(file_count or 0),
    }


def list_progress(db: Session, base, filters: dict, page: dict, sort: tuple[str, str]) -> dict:
    query, names = build_query(db, base, filters)
    total = query.order_by(None).count()
    key, direction = sort
    columns = _sort_columns(names)
    column = columns.get(key)
    if column is None:
        ordering = [ProductionOrder.order_date.desc(), ProductionOrder.id.desc(), ProductionOrderLine.line_no.asc(),
                    ProductionReceipt.id.asc()]
    else:
        ordering = order_by(column, direction, ProductionOrder.id) + [ProductionOrderLine.id.asc(),
                                                                       ProductionReceipt.id.asc()]
    rows = query.order_by(*ordering).offset(page["offset"]).limit(page["limit"]).all()
    today = vn_today()
    return {"total": total, "items": [_row(r, today) for r in rows]}


def export_rows(db: Session, base, filters: dict) -> list[dict]:
    query, _ = build_query(db, base, filters)
    today = vn_today()
    rows = query.order_by(ProductionOrder.order_date.desc(), ProductionOrder.id.desc(), ProductionOrderLine.line_no,
                          ProductionReceipt.id).all()
    numeric = ("qty_ordered", "receipt_qty", "line_qty_produced", "line_qty_received")
    out = []
    for r in rows:
        item = _row(r, today)
        for key in numeric:   # Excel cộng được: số, không phải chữ
            item[key] = Decimal(item[key]) if item[key] is not None else None
        item["warning_label"] = {"notice": "Lưu ý", "late": "Trễ đơn"}.get(item["warning"], "")
        item["receive_state_label"] = {"none": "Chưa nhận", "partial": "Nhận một phần", "full": "Đã nhận đủ"}[
            item["receive_state"]]
        lab = item["lab_result"] or 0
        item["lab_result_label"] = ({1: "Đạt", 2: "Không đạt"}.get(lab, "") if lab
                                    else ("Chờ kết quả" if item["lab_sent_date"] else ""))
        out.append(item)
    return out

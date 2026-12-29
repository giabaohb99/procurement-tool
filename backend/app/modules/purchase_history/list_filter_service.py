"""Bộ lọc, thứ tự và danh sách ô chọn của bảng Lịch sử mua hàng (duoc-CR-897).

Dùng cho hai tab: trang mã (đối tác là nhà cung cấp) và trang nhà cung cấp (đối tác là mặt hàng). Người không có
`supplier.read` không được lọc, xếp hay nhận danh sách theo nhà cung cấp: cả ba đều đủ để dò ra ai bán mã đó.
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import Numeric, case, cast, func, select
from sqlalchemy.orm import Query, Session

from app.core.sort_order import build_blank_last_order, with_stable_tiebreak
from app.modules.purchase_order.model import PurchaseOrder

from .model import PurchaseHistory as H

SOURCE_SYSTEM, SOURCE_LEGACY = "system", "legacy"
SUPPLIER_LABEL = func.coalesce(func.nullif(H.supplier_name, ""), H.supplier_code)
PRODUCT_LABEL = func.coalesce(func.nullif(H.product_name, ""), H.product_code)

#  Mã đơn MISA lấy từ ĐMH đang có, không lấy bản chụp trong `extra`: kế toán nhập lại mã được cả khi đơn đã khóa, lúc đó lần mua đã chốt.
MISA_CODE = select(PurchaseOrder.misa_code).where(PurchaseOrder.id == H.po_id).correlate(H).scalar_subquery()

#  SL đã nhận nằm trong chuỗi JSON `extra`; dòng nạp từ Excel không có nên là NULL, tức không khớp khoảng nào.
QTY_RECEIVED = case((func.json_valid(H.extra) == 1, cast(func.json_extract(H.extra, "$.qty_received"), Numeric(18, 3))))
QTY_COLUMNS = {"order": H.qty_order, "received": QTY_RECEIVED}

SORT_COLUMNS = {
    "order_date": H.order_date, "po_code": H.po_code, "unit": H.unit, "qty_order": H.qty_order,
    "price": H.price, "vat": H.vat, "amount": H.amount, "company_name": H.company_name,
    "misa_code": MISA_CODE,
}


@dataclass(frozen=True)
class HistoryFilter:
    """Các ô lọc của bảng; ô bỏ trống thì không lọc. `partner_code` là mã NCC ở trang mã, mã hàng ở trang NCC."""

    date_from: date | None = None
    date_to: date | None = None
    partner_code: str = ""
    company_name: str = ""
    source: str = ""
    sort_by: str = ""
    sort_dir: str = "desc"
    qty_from: Decimal | None = None
    qty_to: Decimal | None = None
    qty_field: str = "order"


def validate_range(filters: HistoryFilter) -> None:
    """Khoảng ngày hay khoảng số lượng ngược là 422, không trả bảng rỗng im lặng."""
    if filters.date_from and filters.date_to and filters.date_from > filters.date_to:
        raise HTTPException(422, "Khoảng ngày không hợp lệ: ngày bắt đầu sau ngày kết thúc")
    if filters.qty_from is not None and filters.qty_to is not None and filters.qty_from > filters.qty_to:
        raise HTTPException(422, "Khoảng số lượng không hợp lệ: số từ lớn hơn số đến")


def apply_history_filter(query: Query, filters: HistoryFilter, by_product: bool, show_supplier: bool) -> Query:
    """Gắn các ô lọc vào truy vấn. Lọc theo nhà cung cấp bị bỏ qua khi người xem không được xem nhà cung cấp."""
    if filters.date_from:
        query = query.filter(H.order_date >= filters.date_from.isoformat())
    if filters.date_to:
        #  Dòng thiếu ngày đặt là chuỗi rỗng, nhỏ hơn mọi ngày: phải loại ra khi lọc theo ngày.
        query = query.filter(H.order_date != "", H.order_date <= filters.date_to.isoformat())
    qty_column = QTY_COLUMNS[filters.qty_field]
    if filters.qty_from is not None:
        query = query.filter(qty_column >= filters.qty_from)
    if filters.qty_to is not None:
        query = query.filter(qty_column <= filters.qty_to)
    if filters.partner_code and by_product and show_supplier:
        query = query.filter(H.supplier_code == filters.partner_code)
    if filters.partner_code and not by_product:
        query = query.filter(H.product_code == filters.partner_code)
    if filters.company_name:
        query = query.filter(H.company_name == filters.company_name)
    if filters.source:
        query = query.filter(H.source == filters.source)
    return query


def build_history_order(filters: HistoryFilter, by_product: bool, show_supplier: bool) -> list:
    """Thứ tự của bảng; khóa lạ hoặc khóa bị che theo quyền thì về mặc định mới nhất trước."""
    column = SORT_COLUMNS.get(filters.sort_by)
    if filters.sort_by == "partner" and (show_supplier or not by_product):
        column = SUPPLIER_LABEL if by_product else PRODUCT_LABEL
    if column is None:
        return [H.order_date.desc(), H.id.desc()]
    is_text = filters.sort_by not in ("qty_order", "price", "vat", "amount")
    return with_stable_tiebreak(build_blank_last_order(column, filters.sort_dir, is_text=is_text), H.id)


def attach_misa_codes(db: Session, rows: list[dict]) -> None:
    """Gắn `misa_code` (mã đơn trên MISA của ĐMH) cho cả trang bằng một truy vấn; lần mua nhập từ Excel không có đơn nên để trống."""
    po_ids = {r["po_id"] for r in rows if r["po_id"]}
    codes = dict(db.query(PurchaseOrder.id, PurchaseOrder.misa_code).filter(PurchaseOrder.id.in_(po_ids)).all()) if po_ids else {}
    for r in rows:
        r["misa_code"] = (codes.get(r["po_id"]) or "").strip()


def list_filter_options(db: Session, product_code: str = "", supplier_code: str = "", show_supplier: bool = True) -> dict:
    """Giá trị có thật trong lịch sử để đổ vào ô chọn, kèm số lần mua, nhiều nhất trước.

    Công ty gom theo TÊN: cùng một pháp nhân có thể mang hai id, mà bảng chỉ hiện tên.
    """
    by_product = bool(product_code)
    scope = H.product_code == product_code if by_product else H.supplier_code == supplier_code
    count = func.count(H.id)
    partners = []
    if show_supplier or not by_product:
        code, label = (H.supplier_code, SUPPLIER_LABEL) if by_product else (H.product_code, PRODUCT_LABEL)
        partners = (db.query(code, func.max(label), count).filter(scope, code != "")
                    .group_by(code).order_by(count.desc(), code).all())
    companies = (db.query(H.company_name, count).filter(scope, H.company_name != "")
                 .group_by(H.company_name).order_by(count.desc(), H.company_name).all())
    return {
        "partners": [{"value": c, "label": name, "count": n} for c, name, n in partners],
        "companies": [{"value": name, "label": name, "count": n} for name, n in companies],
    }

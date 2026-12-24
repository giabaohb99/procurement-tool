"""Các chỗ seri ở trang chi tiết mã (bao-CR-810, plan `doc/erp/kho/plans/261223-quet-seri-tim-ton/plan.md` bản 0.4 mục 4, 5).

- `has_serials`: mã đã từng có seri trong sổ seri; không thì trang y như cũ.
- S2, S3: seri đang Trong kho theo ô (kho con, thương hiệu, công ty), trùng khóa dòng bảng *Số lượng ở các kho*; seri đã ra.
- S5: seri của từng dòng sổ (qua `StockLedger.doc_line_id`) và các dòng phiếu có một số seri (lọc `serial` ở bảng phiếu).

Mọi câu đều lọc `product_id` trước. Phạm vi sổ seri theo `stock.read` như `serial_lookup`.
"""
from collections import defaultdict

from sqlalchemy import exists, func
from sqlalchemy.orm import Session

from app.core.scoping import apply_scope
from app.core.stock_codes import StockSerialStatus

from .model import StockDocLine, StockSerial, StockSerialLine
from .stock_matrix import column_of
from .warehouse_tree import COUNTED_BUCKETS, balance_bucket
from .serial_lookup import _escape_like
from .serial_service import MAX_SERIAL_LEN, compact_ranges, normalize_serial, serial_key


def brand_cond(column, brand_id: int | None):
    """Điều kiện lọc thương hiệu: `None` là không lọc, 0 là hàng chưa có thương hiệu (cột NULL)."""
    if brand_id is None:
        return None
    return column.is_(None) if brand_id == 0 else column == brand_id


def has_serials(db: Session, product_id: int) -> bool:
    return bool(db.query(exists().where(StockSerial.product_id == product_id)).scalar())


def _scoped(viewer, *columns):
    return apply_scope(viewer.db.query(*columns), StockSerial, "stock", viewer.user, viewer.profile)


def in_stock_by_cell(viewer, tree, product_id: int, warehouse_ids: list[int] | None, company_id: int | None,
                     brand_id: int | None) -> tuple[dict[tuple, list[str]], int]:
    """({(kho con, thương hiệu, công ty): các số seri đang Trong kho}, số seri tính vào ô tồn) theo đúng lọc kho, công ty, thương
    hiệu của trang. Số thứ hai chỉ đếm seri ở các ngăn ô tồn cộng (Dùng được, Chờ kiểm, Lỗi; không Chờ hủy, không giữ hộ), cùng
    luật `balance_bucket` của ô tồn, để tử số không vượt mẫu số (rà máy chủ quét seri, điểm nhỏ 1)."""
    query = _scoped(viewer, StockSerial.warehouse_id, StockSerial.brand_id, StockSerial.company_id, StockSerial.serial_no,
                    StockSerial.condition, StockSerial.owner_type).filter(
        StockSerial.product_id == product_id, StockSerial.status == int(StockSerialStatus.IN_STOCK))
    if warehouse_ids is not None:
        query = query.filter(StockSerial.warehouse_id.in_(warehouse_ids or [0]))
    if company_id is not None:
        query = query.filter(StockSerial.company_id == company_id)
    brand = brand_cond(StockSerial.brand_id, brand_id)
    if brand is not None:
        query = query.filter(brand)
    out: dict[tuple, list[str]] = defaultdict(list)
    counted = 0
    for warehouse_id, brand_key, company, serial_no, condition, owner_type in query:
        out[(warehouse_id, brand_key, company)].append(serial_no)
        located = column_of(tree, warehouse_id)       # cùng cách ô tồn xếp dòng tồn vào cột (kể cả kho cũ chưa xếp)
        if located is not None and balance_bucket(
                tree.by_id[warehouse_id], located[1], int(condition or 1), int(owner_type or 1)) in COUNTED_BUCKETS:
            counted += 1
    return out, counted


def out_count(viewer, product_id: int, company_id: int | None, brand_id: int | None) -> int:
    """Số seri đã ra khỏi kho. Seri đã ra không còn thương hiệu ở sổ (chỗ đứng xóa trống) nên lọc theo dòng phiếu gần nhất."""
    query = _scoped(viewer, func.count(StockSerial.id)).filter(
        StockSerial.product_id == product_id, StockSerial.status == int(StockSerialStatus.OUT))
    if company_id is not None:
        query = query.filter(StockSerial.company_id == company_id)
    brand = brand_cond(StockDocLine.brand_id, brand_id)
    if brand is not None:
        query = query.outerjoin(StockDocLine, StockDocLine.id == StockSerial.last_doc_line_id).filter(brand)
    return int(query.scalar() or 0)


def line_serials(db: Session, line_ids) -> dict[int, dict]:
    """{dòng phiếu: dải gọn các seri của dòng} cho các dòng sổ của trang đang xem. Dòng không có seri thì vắng."""
    line_ids = {i for i in line_ids if i}
    if not line_ids:
        return {}
    found: dict[int, list[str]] = defaultdict(list)
    for line_id, serial_no in db.query(StockSerialLine.doc_line_id, StockSerialLine.serial_no).filter(
            StockSerialLine.doc_line_id.in_(line_ids)):
        found[line_id].append(serial_no)
    return {line_id: compact_ranges(serials) for line_id, serials in found.items()}


def serial_line_ids(db: Session, product_id: int, text: str) -> set[int]:
    """Các dòng phiếu (kể cả phiếu hủy) có đúng số seri `text` của mã này; so như sổ seri (`serial_key`)."""
    text = normalize_serial(text)
    if not text or len(text) > MAX_SERIAL_LEN:
        return set()
    ids = [i for i, serial_no in db.query(StockSerial.id, StockSerial.serial_no).filter(
        StockSerial.product_id == product_id, StockSerial.serial_no.like(_escape_like(text), escape="\\"))
        if serial_key(serial_no) == serial_key(text)]
    if not ids:
        return set()
    return {i for (i,) in db.query(StockSerialLine.doc_line_id).filter(StockSerialLine.serial_id.in_(ids))}

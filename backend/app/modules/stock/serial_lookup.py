"""Tra số seri (bao-CR-810): danh sách sổ seri và lịch sử một số, cho `GET /api/stock/serials` và `/serials/{id}/history`.

Hợp đồng `doc/erp/kho/plans/261221-lo-han-dung-so-seri/hop-dong-api-seri.md` mục 4, 5, 8.7. Chỉ đọc.

Phạm vi: dòng sổ seri theo `stock.read` (pháp nhân của seri; người chỉ giữ *của mình* thì theo kho được giao), giống bảng tồn. Phiếu
nằm ngoài `stock_doc.read` của người xem thì chỉ còn số phiếu, ngày, loại: bỏ tên kho, đối tác, người lập (N6).
"""
from datetime import date

from fastapi import HTTPException
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session, aliased

from app.core.auth import get_perm_profile, user_has_permission
from app.core.scoping import apply_scope
from app.core.stock_codes import STOCK_SERIAL_STATUS_LABELS, StockDocStatus, StockDocType, StockSerialStatus
from app.modules.catalog.model import Warehouse
from app.modules.catalog.warehouse_rules import get_descendant_ids
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .model import StockDoc, StockDocLine, StockLot, StockSerial, StockSerialLine
from .search_text import escape_like
from .serial_service import MAX_SERIAL_LEN, normalize_serial, serial_key
from .warehouse_tree import load_tree

ENTITY = "stock"
MAX_PAGE_SIZE = 200
_STATUS_LABELS = {int(k): v for k, v in STOCK_SERIAL_STATUS_LABELS.items()}


def _scoped(db: Session, user):
    return apply_scope(db.query(StockSerial), StockSerial, ENTITY, user, get_perm_profile(db, user))


def _visible_doc_ids(db: Session, user, doc_ids: set[int]) -> set[int]:
    """Phiếu nằm trong phạm vi `stock_doc.read` của người xem."""
    if not doc_ids or not user_has_permission(db, user, "stock_doc", "read"):
        return set()
    query = db.query(StockDoc.id).filter(StockDoc.id.in_(doc_ids))
    return {i for (i,) in apply_scope(query, StockDoc, "stock_doc", user, get_perm_profile(db, user)).all()}


def _map(db: Session, key, value, ids) -> dict:
    ids = {i for i in ids if i}
    return dict(db.query(key, value).filter(key.in_(ids)).all()) if ids else {}


_escape_like = escape_like      # tên cũ, các tệp seri còn gọi


SERIAL_SORTS = ("serial_no", "lot_no", "last_date")


def list_serials(db: Session, user, *, page: int, page_size: int, q: str = "", warehouse_id: int | None = None,
                 brand_id: int | None = None, lot_id: int | None = None, sort: str = "", date_from: date | None = None,
                 date_to: date | None = None, **equal) -> dict:
    """`q`: đúng số hoặc đầu chuỗi (dùng được chỉ mục). `brand_id`, `lot_id` bằng 0 là dòng chưa có thương hiệu, không lô.
    `warehouse_id` là kho vật lý hay Kho tổng thì gồm mọi kho bên dưới. Seri *Chưa nhập* chỉ hiện khi lọc đúng trạng thái đó.
    Thương hiệu: seri Trong kho so thương hiệu ở sổ seri; seri đã ra hoặc *Chưa nhập* bị xóa trống chỗ đứng nên so thương hiệu
    của dòng phiếu gần nhất (lỗi G1, rà giao diện quét seri), seri không có dòng phiếu thì không khớp thương hiệu nào.
    Màn Lô hàng đợt 1 (plan 261229 bản 0.3 mục 5.4): `sort` là `serial_no` (mặc định), `lot_no`, `last_date` (ngày phiếu của lần
    đi gần nhất), dấu trừ là giảm, ô trống luôn cuối, bằng nhau xếp tiếp theo số seri; `date_from`, `date_to` lọc ngày đó, tính
    cả hai đầu (seri chưa có phiếu nào bị loại khi có một trong hai đầu)."""
    raw = (sort or "serial_no").strip()
    sort_name, desc = (raw[1:], True) if raw.startswith("-") else (raw, False)
    if sort_name not in SERIAL_SORTS:
        raise HTTPException(400, f"Không sắp xếp được theo {sort_name}; dùng một trong: {', '.join(SERIAL_SORTS)}")
    if date_from and date_to and date_to < date_from:
        raise HTTPException(400, "Đến ngày phải sau từ ngày")
    query = _scoped(db, user)
    q = normalize_serial(q)
    if q:
        query = query.filter(StockSerial.serial_no.like(_escape_like(q) + "%", escape="\\"))
    if warehouse_id is not None:
        query = query.filter(StockSerial.warehouse_id.in_(get_descendant_ids(db, warehouse_id)))
    if lot_id is not None:
        query = query.filter(StockSerial.lot_id.is_(None) if lot_id == 0 else StockSerial.lot_id == lot_id)
    if brand_id is not None:
        query = query.outerjoin(StockDocLine, StockDocLine.id == StockSerial.last_doc_line_id).filter(_brand_match(brand_id))
    for name, value in equal.items():
        if value is not None:
            query = query.filter(getattr(StockSerial, name) == value)
    if equal.get("status") is None:
        query = query.filter(StockSerial.status != int(StockSerialStatus.NOT_IN))
    last_doc = aliased(StockDoc)
    if date_from or date_to or sort_name == "last_date":
        query = query.outerjoin(last_doc, last_doc.id == StockSerial.last_doc_id)
        if date_from:
            query = query.filter(last_doc.doc_date >= date_from)
        if date_to:
            query = query.filter(last_doc.doc_date <= date_to)
    total = query.count()
    if sort_name == "serial_no":
        order = [StockSerial.serial_no.desc() if desc else StockSerial.serial_no.asc()]
    else:
        if sort_name == "lot_no":
            query = query.outerjoin(StockLot, StockLot.id == StockSerial.lot_id)
            key = StockLot.lot_no
        else:
            key = last_doc.doc_date
        order = [key.is_(None).asc(), key.desc() if desc else key.asc(), StockSerial.serial_no.asc()]
    rows = query.order_by(*order, StockSerial.id).offset((page - 1) * page_size).limit(page_size).all()
    return {"items": _serialize(db, user, rows), "total": total, "page": page, "page_size": page_size}


def _brand_match(brand_id: int):
    """Điều kiện thương hiệu của `list_serials` (0 là chưa có thương hiệu); cần nối ngoài `StockDocLine` theo `last_doc_line_id`."""
    here = StockSerial.status == int(StockSerialStatus.IN_STOCK)

    def same(column):
        return column.is_(None) if brand_id == 0 else column == brand_id

    return or_(and_(here, same(StockSerial.brand_id)),
               and_(~here, StockDocLine.id.isnot(None), same(StockDocLine.brand_id)))


def matched_items(db: Session, user, text: str, profile=None) -> set[tuple[int, int | None]]:
    """Ô tìm màn Tồn kho, Kho tổng (plan `261223-quet-seri-tim-ton` bản 0.2 mục 2): chuỗi trùng đúng một số seri trong phạm vi
    `stock.read` thì trả các cặp (mã hàng, thương hiệu) của seri đó, để bảng giữ dòng của mã và thương hiệu ấy. So như sổ seri
    (`serial_key`: bỏ khoảng trắng hai đầu, không phân biệt hoa thường). Bỏ số *Chưa nhập*. Seri đã ra khỏi kho không còn
    thương hiệu ở sổ (chỗ đứng xóa trống) nên lấy thương hiệu của dòng phiếu gần nhất. Một câu hỏi sổ seri cho cả lần gọi."""
    text = normalize_serial(text)
    if not text or len(text) > MAX_SERIAL_LEN:
        return set()
    query = apply_scope(db.query(StockSerial), StockSerial, ENTITY, user, profile or get_perm_profile(db, user))
    rows = [r for r in query.filter(StockSerial.serial_no.like(_escape_like(text), escape="\\"),
                                    StockSerial.status != int(StockSerialStatus.NOT_IN)).all()
            if serial_key(r.serial_no) == serial_key(text)]
    gone = {r.last_doc_line_id for r in rows if int(r.status) == int(StockSerialStatus.OUT) and r.last_doc_line_id}
    line_brands = (dict(db.query(StockDocLine.id, StockDocLine.brand_id).filter(StockDocLine.id.in_(gone)).all())
                   if gone else {})
    return {(r.product_id, line_brands.get(r.last_doc_line_id) if r.last_doc_line_id in gone else r.brand_id) for r in rows}


def _partner_names(db: Session, docs) -> dict[int, str]:
    """id phiếu -> tên đối tác: nhà cung cấp của phiếu; phiếu xuất bán nội bộ không có nhà cung cấp thì lấy công ty bên kia
    (rà N25: cột Đối tác trống ở lịch sử seri của phiếu bán nội bộ)."""
    from app.modules.company.model import Company

    docs = list(docs)
    suppliers = _map(db, Supplier.id, Supplier.name, (d.partner_id for d in docs))
    companies = _map(db, Company.id, Company.name, (d.counter_company_id for d in docs if not d.partner_id))
    return {d.id: suppliers.get(d.partner_id) if d.partner_id else companies.get(d.counter_company_id) for d in docs}


def _serialize(db: Session, user, rows: list[StockSerial]) -> list[dict]:
    if not rows:
        return []
    products = _map(db, Product.id, Product.name, (r.product_id for r in rows))
    lots = _map(db, StockLot.id, StockLot.lot_no, (r.lot_id for r in rows))
    warehouses = _map(db, Warehouse.id, Warehouse.name, (r.warehouse_id for r in rows))
    doc_ids = {r.last_doc_id for r in rows if r.last_doc_id}
    docs = {d.id: d for d in db.query(StockDoc).filter(StockDoc.id.in_(doc_ids)).all()} if doc_ids else {}
    visible = _visible_doc_ids(db, user, doc_ids)
    partners = _partner_names(db, docs.values())
    tree = load_tree(db)
    out = []
    for r in rows:
        doc = docs.get(r.last_doc_id)
        site = tree.site_of(r.warehouse_id) if r.warehouse_id else None
        sub = tree.by_id.get(r.warehouse_id) if r.warehouse_id else None
        out.append({
            "id": r.id, "serial_no": r.serial_no, "product_id": r.product_id, "product_code": r.product_code,
            "product_name": products.get(r.product_id, ""), "lot_id": r.lot_id, "lot_no": lots.get(r.lot_id),
            "status": int(r.status), "status_label": _STATUS_LABELS.get(int(r.status), ""), "company_id": r.company_id,
            "warehouse_id": r.warehouse_id, "warehouse_name": warehouses.get(r.warehouse_id),
            "warehouse_kind": int(sub.sub_kind or 0) if sub is not None else None,
            "site_name": site.name if site is not None else None, "last_doc_id": r.last_doc_id,
            "last_doc_code": (doc.doc_no or doc.code) if doc is not None else None,
            "last_doc_date": doc.doc_date if doc is not None else None,
            "last_partner_name": partners.get(r.last_doc_id) if r.last_doc_id in visible else None,
        })
    return out


def serial_history(db: Session, user, serial_id: int) -> dict:
    """Các phiếu đã xác nhận (kể cả đã hủy và phiếu hủy) có số seri này, mới nhất trước. Ngoài phạm vi và không có là một 404."""
    from app.core.audit import resolve_actor
    from app.modules.catalog.warehouse_rules import warehouse_labels

    row = _scoped(db, user).filter(StockSerial.id == serial_id).first()
    if row is None:
        raise HTTPException(404, "Không tìm thấy số seri")
    found = (db.query(StockDoc, StockDocLine).join(StockDocLine, StockDocLine.doc_id == StockDoc.id)
             .join(StockSerialLine, StockSerialLine.doc_line_id == StockDocLine.id)
             .filter(StockSerialLine.serial_id == serial_id, StockDoc.status != int(StockDocStatus.DRAFT))
             .order_by(StockDoc.posted_at.desc(), StockDoc.id.desc(), StockDocLine.line_no.desc()).all())
    visible = _visible_doc_ids(db, user, {d.id for d, _ in found})
    shown = [d for d, _ in found if d.id in visible]
    names = warehouse_labels(db, {w for d in shown for w in (d.warehouse_id, d.to_warehouse_id) if w})
    partners = _partner_names(db, shown)
    people = {uid: resolve_actor(db, uid) for uid in {d.created_by for d in shown}}
    items = []
    for doc, line in found:
        in_scope = doc.id in visible
        source, target = _places(doc, line) if in_scope else (None, None)
        items.append({
            "doc_id": doc.id, "doc_code": doc.doc_no or doc.code, "doc_type": int(doc.doc_type), "doc_date": doc.doc_date,
            "line_id": line.id, "from_warehouse_name": names.get(source), "to_warehouse_name": names.get(target),
            "partner_name": partners.get(doc.id) if in_scope else None,
            "created_by_name": people.get(doc.created_by) if in_scope else None,
            "is_reversal": bool(doc.reverses_doc_id), "cancelled": int(doc.status) == int(StockDocStatus.CANCELLED),
            "in_scope": in_scope,
        })
    return {"serial": _serialize(db, user, [row])[0], "items": items}


def _places(doc: StockDoc, line: StockDocLine) -> tuple[int | None, int | None]:
    """(kho đi, kho đến) của dòng; phiếu hủy thì đi ngược phiếu gốc."""
    doc_type = int(doc.doc_type)
    if doc_type == int(StockDocType.TRANSFER):
        pair = (doc.warehouse_id, doc.to_warehouse_id)
    elif doc_type == int(StockDocType.RECEIPT) or (doc_type == int(StockDocType.ADJUSTMENT) and (line.qty or 0) > 0):
        pair = (None, doc.warehouse_id)
    else:
        pair = (doc.warehouse_id, None)
    return (pair[1], pair[0]) if doc.reverses_doc_id else pair

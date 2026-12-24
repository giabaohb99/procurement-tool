"""Kiểm kê bản nhẹ trên phiếu điều chỉnh (bao-CR-810): lấy tồn sổ của kho vào phiếu, tính lại tồn sổ của dòng đếm.

Giống *Stock Reconciliation* của ERPNext, KHÔNG thêm bảng: dòng đếm là dòng phiếu điều chỉnh có `book_qty` (tồn sổ tại ngày của
phiếu) và `counted_qty` (số đếm); `qty = counted_qty - book_qty`. Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md`
mục 9.

Tệp này chỉ đọc sổ, không ghi sổ. Số ở đây là số TẠM của phiếu nháp (đọc không khóa); lúc xác nhận, `posting_service` tính lại
tồn sổ dưới khóa dòng tồn và chốt vào dòng phiếu.
"""
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.stock_codes import StockDocStatus, StockDocType
from app.modules.product.model import Product

from . import doc_service, lot_service
from .model import StockBalance, StockDoc, StockDocLine, StockLedger
from .schema import MAX_DOC_LINES

ZERO = Decimal("0")
_ADJUSTMENT = int(StockDocType.ADJUSTMENT)


def _key_of(row) -> tuple:
    """Sáu thông tin tách dòng tồn trong một kho của một công ty (dòng tồn, dòng sổ, dòng phiếu đều có đủ sáu cột này)."""
    return (row.product_id, row.brand_id, int(row.condition or 0), row.lot_id, int(row.owner_type or 0), int(row.owner_id or 0))


def sum_ledger_after(db: Session, company_id: int, warehouse_id: int, after, product_ids=None, *,
                     lock: bool = False) -> dict[tuple, Decimal]:
    """Tổng số lượng các dòng sổ có ngày SAU `after`, theo từng dòng tồn (bộ sáu của `_key_of`), ở một kho của một công ty.

    MỘT truy vấn. `product_ids` khoanh vào các mã cần (None là cả kho, rỗng là không đọc gì). `lock`: khóa đọc các dòng sổ đó,
    dùng lúc xác nhận phiếu.
    """
    if product_ids is not None and not product_ids:
        return {}
    query = (db.query(StockLedger.product_id, StockLedger.brand_id, StockLedger.condition, StockLedger.lot_id,
                      StockLedger.owner_type, StockLedger.owner_id, StockLedger.qty)
             .filter(StockLedger.company_id == company_id, StockLedger.warehouse_id == warehouse_id,
                     StockLedger.doc_date > after))
    if product_ids is not None:
        query = query.filter(StockLedger.product_id.in_(set(product_ids)))
    if lock:
        query = query.with_for_update(read=True)
    out: dict[tuple, Decimal] = {}
    for row in query.all():
        key = _key_of(row)
        out[key] = out.get(key, ZERO) + Decimal(str(row.qty or 0))
    return out


def get_book_qty(db: Session, company_id: int, warehouse_id: int, on_date, product_ids=None) -> dict[tuple, Decimal]:
    """Tồn sổ cuối ngày `on_date` của các dòng tồn ở một kho của một công ty: tồn hiện tại trừ các dòng sổ có ngày sau đó.

    Hai truy vấn, không khóa. `product_ids` khoanh vào các mã cần (None là cả kho). Khóa là bộ sáu thông tin của `_key_of`.
    """
    if product_ids is not None and not product_ids:
        return {}
    query = db.query(StockBalance).filter(StockBalance.company_id == company_id, StockBalance.warehouse_id == warehouse_id)
    if product_ids is not None:
        query = query.filter(StockBalance.product_id.in_(set(product_ids)))
    book: dict[tuple, Decimal] = {_key_of(row): Decimal(str(row.qty or 0)) for row in query.all()}
    for key, qty in sum_ledger_after(db, company_id, warehouse_id, on_date, product_ids).items():
        book[key] = book.get(key, ZERO) - qty
    return book


def refresh_count_lines(db: Session, doc: StockDoc) -> None:
    """Tính lại tồn sổ và chênh của mọi dòng đếm trên một phiếu điều chỉnh NHÁP (sau mỗi lần lưu). Không commit."""
    if int(doc.doc_type) != _ADJUSTMENT or int(doc.status) != int(StockDocStatus.DRAFT) or not doc.company_id:
        return
    lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id, StockDocLine.book_qty.isnot(None)).all())
    if not lines:
        return
    book = get_book_qty(db, doc.company_id, doc.warehouse_id, doc.doc_date, {line.product_id for line in lines})
    costs: dict[int, Decimal | None] = {}
    for line in lines:
        line.book_qty = book.get(_key_of(line), ZERO)
        line.qty = Decimal(str(line.counted_qty)) - line.book_qty if line.counted_qty is not None else ZERO
        if line.lot_id is not None and line.book_qty == ZERO and line.unit_cost is None:
            #  Lô lạ (08 mục 3.4, N13): điền sẵn giá bình quân của mã cùng ngăn để dòng tồn lô mới không mang giá trị 0.
            if line.product_id not in costs:
                costs[line.product_id] = lot_service.new_lot_unit_cost(db, doc.company_id, doc.warehouse_id, line.product_id)
            line.unit_cost = costs[line.product_id]
    db.flush()


def fill_count_lines(db: Session, doc: StockDoc, actor_id: int) -> int:
    """Thêm vào phiếu điều chỉnh nháp một dòng đếm cho mỗi dòng tồn đang có hàng ở kho của phiếu, tại ngày của phiếu.

    Dòng tồn đã có dòng trên phiếu (dòng đếm hay dòng gõ chênh tay) thì bỏ qua: bấm hai lần không thêm trùng. Dòng mới để trống
    số đếm. Trả số dòng đã thêm. Nơi gọi tự commit.
    """
    if int(doc.doc_type) != _ADJUSTMENT:
        raise HTTPException(400, "Lấy tồn sổ chỉ dùng cho phiếu điều chỉnh")
    if doc.is_auto or int(doc.status) != int(StockDocStatus.DRAFT):
        raise HTTPException(400, "Chỉ lấy tồn sổ vào phiếu nháp")
    if not doc.company_id:
        raise HTTPException(400, "Phiếu chưa có công ty")
    existing = db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all()
    taken = {_key_of(line) for line in existing}
    book = get_book_qty(db, doc.company_id, doc.warehouse_id, doc.doc_date)
    wanted = [key for key, qty in book.items() if qty > 0 and key not in taken]
    if not wanted:
        return 0
    if len(existing) + len(wanted) > MAX_DOC_LINES:
        raise HTTPException(400, f"Kho có {len(wanted)} dòng tồn, thêm vào phiếu là vượt {MAX_DOC_LINES} dòng; tách phiếu theo mã")
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_({key[0] for key in wanted})).all()}
    wanted.sort(key=lambda k: (products[k[0]].code if k[0] in products else "", k[1] or 0, k[2], k[3] or 0, k[4], k[5]))
    units = doc_service._unit_map(db)
    next_no = max((line.line_no or 0 for line in existing), default=0) + 1
    for offset, key in enumerate(wanted):
        product_id, brand_id, condition, lot_id, owner_type, owner_id = key
        product = products.get(product_id)
        unit = doc_service.resolve_stock_unit(db, product, units) if product else None
        if unit is None:
            code = product.code if product else f"#{product_id}"
            message = doc_service.missing_unit_message(code)
            raise HTTPException(400, f"{message[:1].upper()}{message[1:]} trước khi lấy tồn sổ")
        db.add(StockDocLine(doc_id=doc.id, line_no=next_no + offset, product_id=product_id, product_code=product.code,
                            unit_id=unit.id, brand_id=brand_id, condition=condition, lot_id=lot_id, owner_type=owner_type,
                            owner_id=owner_id, qty=ZERO, book_qty=book[key], counted_qty=None, created_by=actor_id,
                            updated_by=actor_id))
    doc.updated_by = actor_id
    db.flush()
    return len(wanted)

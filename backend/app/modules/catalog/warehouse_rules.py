"""bao-CR-810 — luật của danh mục kho sau khi thêm loại kho, kho tổng và cờ sổ kho mới.

Gắn vào `make_crud_router` của kho qua `before_create` / `before_update`. Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/01-...md`
mục 4.1. SQLite của bộ kiểm không ép khóa ngoài, nên các cột `_id` được kiểm tồn tại ở đây.
"""
from fastapi import HTTPException
from sqlalchemy import event, inspect, or_
from sqlalchemy.orm import Session

from app.core.stock_codes import NON_PURCHASING_WAREHOUSE_TYPES, StockDocStatus, WarehouseType
from app.modules.company.model import Company
from app.modules.supplier.model import Supplier

from .model import Warehouse

#  Cây kho tổng sâu quá mức này là dữ liệu hỏng: chặn, không dò tiếp (dò không thấy vòng lặp KHÔNG phải là không có).
MAX_TREE_DEPTH = 10
_WAREHOUSE_TYPES = frozenset(int(t) for t in WarehouseType)


def _stock_models():
    #  Nạp muộn: `stock.model` không được kéo vào lúc `catalog.model` đang dựng.
    from app.modules.stock.model import StockBalance, StockDoc, StockLedger
    return StockBalance, StockDoc, StockLedger


def _doc_uses_warehouse(StockDoc, warehouse_id: int):
    return or_(StockDoc.warehouse_id == warehouse_id, StockDoc.to_warehouse_id == warehouse_id,
               StockDoc.dest_warehouse_id == warehouse_id)


def has_stock_docs(db: Session, warehouse_id: int) -> bool:
    _, StockDoc, _ = _stock_models()
    return db.query(StockDoc.id).filter(_doc_uses_warehouse(StockDoc, warehouse_id)).first() is not None


def has_draft_docs(db: Session, warehouse_id: int) -> bool:
    _, StockDoc, _ = _stock_models()
    return db.query(StockDoc.id).filter(_doc_uses_warehouse(StockDoc, warehouse_id),
                                        StockDoc.status == int(StockDocStatus.DRAFT)).first() is not None


def has_ledger_rows(db: Session, warehouse_id: int) -> bool:
    _, _, StockLedger = _stock_models()
    return db.query(StockLedger.id).filter(StockLedger.warehouse_id == warehouse_id).first() is not None


def has_stock_on_hand(db: Session, warehouse_id: int) -> bool:
    StockBalance, _, _ = _stock_models()
    return db.query(StockBalance.id).filter(StockBalance.warehouse_id == warehouse_id,
                                            StockBalance.qty != 0).first() is not None


def check_parent(db: Session, warehouse_id: int | None, parent_id: int) -> None:
    """Kho cha phải là kho tổng, và không tạo vòng lặp qua nhiều tầng."""
    if warehouse_id is not None and parent_id == warehouse_id:
        raise HTTPException(400, "Kho không thể là kho tổng của chính nó")
    parent = db.query(Warehouse).filter(Warehouse.id == parent_id).first()
    if not parent:
        raise HTTPException(400, "Kho tổng không tồn tại")
    if not parent.is_group:
        raise HTTPException(400, f"Kho \"{parent.name}\" không phải kho tổng nên không gom được kho khác")
    current, depth = parent, 1
    while current.parent_id is not None:
        if warehouse_id is not None and current.parent_id == warehouse_id:
            raise HTTPException(400, "Không đặt được: kho tổng này đang nằm dưới chính kho đang sửa (vòng lặp)")
        depth += 1
        if depth > MAX_TREE_DEPTH:
            raise HTTPException(400, f"Cây kho tổng sâu quá {MAX_TREE_DEPTH} tầng, kiểm lại kho cha")
        current = db.query(Warehouse).filter(Warehouse.id == current.parent_id).first()
        if current is None:
            break


def validate_warehouse(db: Session, obj: Warehouse | None, values: dict) -> None:
    """Kiểm một lần tạo (`obj` là None) hoặc sửa kho. `values` là các cột gửi lên; cột không gửi lấy theo `obj`."""

    def effective(name: str, default):
        if name in values:
            return values[name]
        return getattr(obj, name) if obj is not None else default

    warehouse_id = obj.id if obj is not None else None
    warehouse_type = effective("warehouse_type", 0)
    if int(warehouse_type or 0) not in _WAREHOUSE_TYPES:
        raise HTTPException(400, "Loại kho không hợp lệ")
    is_group = bool(effective("is_group", False))
    uses_ledger = bool(effective("uses_stock_ledger", False))
    is_active = bool(effective("is_active", True))

    if values.get("company_id") is not None and not db.query(Company.id).filter(Company.id == values["company_id"]).first():
        raise HTTPException(400, "Công ty không tồn tại")
    if values.get("supplier_id") is not None and not db.query(Supplier.id).filter(Supplier.id == values["supplier_id"]).first():
        raise HTTPException(400, "Nơi gia công (nhà cung cấp) không tồn tại")
    if values.get("parent_id") is not None:
        check_parent(db, warehouse_id, values["parent_id"])

    if is_group and uses_ledger:
        raise HTTPException(400, "Kho tổng chỉ để gom kho con, không bật sổ kho sản xuất; bật ở từng kho con")
    if obj is None:
        return

    if "is_group" in values and is_group and not obj.is_group and has_stock_docs(db, obj.id):
        raise HTTPException(400, "Kho đã có phiếu kho nên không chuyển thành kho tổng được")
    if "is_group" in values and not is_group and obj.is_group:
        if db.query(Warehouse.id).filter(Warehouse.parent_id == obj.id).first():
            raise HTTPException(400, "Kho tổng đang có kho con; chuyển các kho con đi trước")
    if "uses_stock_ledger" in values and not uses_ledger and obj.uses_stock_ledger and has_ledger_rows(db, obj.id):
        raise HTTPException(400, "Kho đã có dòng sổ kho nên không tắt sổ kho sản xuất được")
    if "is_active" in values and not is_active and obj.is_active:
        if has_stock_on_hand(db, obj.id):
            raise HTTPException(400, "Kho còn hàng trên sổ kho sản xuất nên chưa ngưng dùng được")
        if has_draft_docs(db, obj.id):
            raise HTTPException(400, "Kho còn phiếu kho nháp; xác nhận hoặc xóa phiếu nháp trước khi ngưng dùng")


def before_create_warehouse(db: Session, data) -> None:
    validate_warehouse(db, None, data.model_dump())


def before_update_warehouse(db: Session, obj: Warehouse, values: dict) -> None:
    validate_warehouse(db, obj, values)


def is_purchasing_warehouse(warehouse: Warehouse) -> bool:
    """Kho chọn được ở yêu cầu mua hàng, đơn mua hàng: không phải kho tổng, không phải kho trung chuyển."""
    return not warehouse.is_group and int(warehouse.warehouse_type or 0) not in NON_PURCHASING_WAREHOUSE_TYPES


def get_descendant_ids(db: Session, warehouse_id: int) -> list[int]:
    """Id của kho đó và mọi kho con bên dưới (mọi tầng). Báo cáo tồn lọc theo kho tổng dùng hàm này."""
    rows = db.query(Warehouse.id, Warehouse.parent_id).all()
    children: dict[int, list[int]] = {}
    for wid, parent_id in rows:
        if parent_id is not None:
            children.setdefault(parent_id, []).append(wid)
    result, queue, seen = [], [warehouse_id], set()
    while queue:
        current = queue.pop()
        if current in seen:      # dữ liệu hỏng có vòng lặp cũng không lặp vô hạn
            continue
        seen.add(current)
        result.append(current)
        queue.extend(children.get(current, []))
    return result


def enrich_warehouse_rows(db: Session, rows: list[dict]) -> None:
    """Gắn nhãn loại kho và tên công ty, nơi gia công, kho tổng vào các dòng trả ra (một truy vấn cho mỗi loại)."""
    from app.core.stock_codes import WAREHOUSE_TYPE_LABELS

    type_labels = {int(k): v for k, v in WAREHOUSE_TYPE_LABELS.items()}
    company_ids = {r["company_id"] for r in rows if r.get("company_id")}
    supplier_ids = {r["supplier_id"] for r in rows if r.get("supplier_id")}
    parent_ids = {r["parent_id"] for r in rows if r.get("parent_id")}
    companies = (dict(db.query(Company.id, Company.name).filter(Company.id.in_(company_ids)).all()) if company_ids else {})
    suppliers = (dict(db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_(supplier_ids)).all()) if supplier_ids else {})
    parents = (dict(db.query(Warehouse.id, Warehouse.name).filter(Warehouse.id.in_(parent_ids)).all()) if parent_ids else {})
    for r in rows:
        r["warehouse_type_label"] = type_labels.get(int(r.get("warehouse_type") or 0), "")
        r["company_name"] = companies.get(r.get("company_id"), "")
        r["supplier_name"] = suppliers.get(r.get("supplier_id"), "")
        r["parent_name"] = parents.get(r.get("parent_id"), "")


@event.listens_for(Session, "before_flush")
def guard_warehouse_deactivation(session: Session, flush_context, instances) -> None:
    """Chốt ở tầng lưu: kho còn hàng hoặc còn phiếu nháp trên sổ kho sản xuất thì không ngưng dùng được, bất kể đường nào ghi.

    Màn (PATCH) đã kiểm ở `validate_warehouse`; chốt này chặn các đường đi vòng như nhập CSV danh mục kho của bản giao diện cũ
    (đường đó không gọi `before_update`, lượt rà 11/12/2026). Phiên không sửa kho nào thì thoát ngay.
    """
    for obj in session.dirty:
        if not isinstance(obj, Warehouse):
            continue
        history = inspect(obj).attrs.is_active.history
        if not history.has_changes() or obj.is_active or True not in (history.deleted or ()):
            continue
        with session.no_autoflush:
            if has_stock_on_hand(session, obj.id):
                raise HTTPException(400, f"Kho \"{obj.name}\" còn hàng trên sổ kho sản xuất nên chưa ngưng dùng được")
            if has_draft_docs(session, obj.id):
                raise HTTPException(400, f"Kho \"{obj.name}\" còn phiếu kho nháp; xác nhận hoặc xóa trước khi ngưng dùng")


# ── Thủ kho được giao kho nào (bao-CR-810, `doc/erp/kho/chuc-nang/03-...md` mục 4.1) ───────────────────

def _children_map(db: Session) -> tuple[dict[int, list[int]], dict[int, Warehouse]]:
    rows = db.query(Warehouse).all()
    children: dict[int, list[int]] = {}
    for w in rows:
        if w.parent_id is not None:
            children.setdefault(w.parent_id, []).append(w.id)
    return children, {w.id: w for w in rows}


def _expand(children: dict[int, list[int]], by_id: dict[int, Warehouse], warehouse_id: int) -> set[int]:
    """Kho đó, mọi kho con, cộng kho lỗi cùng kho tổng với một kho trong tập (kho thường A thì có kho lỗi A')."""
    found, queue = set(), [warehouse_id]
    while queue:
        current = queue.pop()
        if current in found or len(found) > 10_000:
            continue
        found.add(current)
        queue.extend(children.get(current, []))
    parents = {by_id[w].parent_id for w in found if w in by_id and by_id[w].parent_id is not None}
    for parent_id in parents:
        found.update(w for w in children.get(parent_id, []) if by_id[w].is_defect)
    return found


def get_keeper_scopes(db: Session, user_id: int) -> list[tuple[frozenset[int], int | None]]:
    """Mỗi dòng gán của thủ kho: (các id kho mình theo dòng đó, công ty của dòng hoặc None là mọi công ty)."""
    from .model import WarehouseKeeper

    rows = db.query(WarehouseKeeper.warehouse_id, WarehouseKeeper.company_id).filter(WarehouseKeeper.user_id == user_id).all()
    if not rows:
        return []
    children, by_id = _children_map(db)
    return [(frozenset(_expand(children, by_id, wid)), company_id) for wid, company_id in rows]


def get_keeper_warehouse_ids(db: Session, user_id: int, company_id: int | None = None) -> set[int]:
    """*Kho mình* của thủ kho: kho được gán (kể cả kho con) cộng kho lỗi cùng kho tổng.

    `company_id` có giá trị thì chỉ tính dòng gán khớp công ty đó (dòng trống công ty khớp mọi công ty; đơn `company_id = 0`
    chỉ khớp dòng trống công ty).
    """
    out: set[int] = set()
    for ids, row_company in get_keeper_scopes(db, user_id):
        if company_id is None or row_company is None or (company_id and row_company == company_id):
            out |= ids
    return out


def before_delete_warehouse(db: Session, obj: Warehouse) -> None:
    """Xóa kho thì xóa tường minh các dòng gán thủ kho trước (bảng gán không khai vào `reference_guard`)."""
    from .model import WarehouseKeeper

    for row in db.query(WarehouseKeeper).filter(WarehouseKeeper.warehouse_id == obj.id).all():
        db.delete(row)
    db.flush()

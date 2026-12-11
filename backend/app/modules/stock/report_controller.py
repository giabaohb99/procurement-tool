"""Đường API đọc của Kho sản xuất (bao-CR-810): loại nhập xuất và tồn kho hiện tại (KB01, màn M4).

Tồn kho gác hai lớp: `require("stock", "read")` và phạm vi theo pháp nhân của dòng tồn (`apply_scope`). Cột tiền (giá trị, giá
bình quân) chỉ có ở dòng mà người xem giữ `stock_value.read` TRONG PHẠM VI công ty của dòng đó; máy chủ bỏ hẳn, không che ở giao
diện. Báo cáo đầy đủ (KB02 trở đi), xuất Excel làm ở bước L7.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, require_any, user_has_permission
from app.core.base_controller import apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.product_codes import STOCK_CONDITION_LABELS
from app.core.response import success
from app.core.scoping import apply_scope, scope_condition
from app.core.stock_codes import STOCK_DOC_TYPE_LABELS, STOCK_OWNER_LABELS
from app.modules.catalog.model import Unit, Warehouse
from app.modules.catalog.warehouse_rules import get_descendant_ids
from app.modules.company.model import Company
from app.modules.product.model import Product, ProductBrand

from .model import StockBalance, StockLot, StockReason

router = APIRouter(prefix="/api/stock", tags=["stock"])

STOCK_ENTITY = "stock"
VALUE_ENTITY = "stock_value"
_DOC_TYPE_LABELS = {int(k): v for k, v in STOCK_DOC_TYPE_LABELS.items()}
_CONDITION_LABELS = {int(k): v for k, v in STOCK_CONDITION_LABELS.items()}
_OWNER_LABELS = {int(k): v for k, v in STOCK_OWNER_LABELS.items()}
_BALANCE_SORTABLE = {"product_code", "qty", "value", "avg_cost", "last_in_date", "last_out_date", "condition"}


def _int_param(request: Request, key: str) -> int | None:
    raw = (request.query_params.get(key) or "").strip()
    if not raw:
        return None
    if not raw.isdigit():
        raise HTTPException(400, f"Tham số {key} phải là số")
    return int(raw)


@router.get("/reasons")
def list_stock_reasons(request: Request, db: Session = Depends(get_db),
                       user=Depends(require_any(("stock_doc", "read"), ("stock", "read")))):
    """Danh sách loại nhập xuất (cột Phân loại trên sheet), dùng cho ô chọn của phiếu kho và bộ lọc.

    Quyền `stock_doc.read` hoặc `stock.read`. Danh mục dùng chung, không lọc phạm vi. Lọc `doc_type`, `is_active` (1 / 0).
    """
    query = db.query(StockReason)
    doc_type = _int_param(request, "doc_type")
    if doc_type is not None:
        query = query.filter(StockReason.doc_type == doc_type)
    is_active = (request.query_params.get("is_active") or "").strip().lower()
    if is_active in ("1", "true", "0", "false"):
        query = query.filter(StockReason.is_active == (is_active in ("1", "true")))
    rows = query.order_by(StockReason.sort_order, StockReason.id).all()
    items = [{
        "id": r.id, "code": r.code, "name": r.name, "doc_type": r.doc_type,
        "doc_type_label": _DOC_TYPE_LABELS.get(int(r.doc_type), ""), "report_group": r.report_group,
        "is_loss": r.is_loss, "is_zero_cost": r.is_zero_cost, "needs_source": r.needs_source, "is_system": r.is_system,
        "is_active": r.is_active, "sort_order": r.sort_order, "description": r.description,
    } for r in rows]
    return success({"total": len(items), "items": items})


def _names(db: Session, model, ids: set, column: str = "name") -> dict:
    ids = {i for i in ids if i}
    if not ids:
        return {}
    return dict(db.query(model.id, getattr(model, column)).filter(model.id.in_(ids)).all())


@router.get("/balances")
def list_stock_balances(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                        user=Depends(require(STOCK_ENTITY, "read"))):
    """Tồn kho hiện tại theo từng dòng tồn (màn Tồn kho của Kho sản xuất).

    Quyền `stock.read`, phạm vi theo pháp nhân của dòng tồn. Lọc: `warehouse_id` (chọn kho tổng thì gồm mọi kho con),
    `company_id`, `brand_id` (0 là hàng dùng chung), `product_id`, `condition`, `owner_type`, `has_stock=1` (chỉ dòng còn hàng),
    `q` (mã hoặc tên hàng). Cột tiền chỉ có ở dòng người xem giữ `stock_value.read` trong phạm vi công ty của dòng.
    """
    profile = get_perm_profile(db, user)
    query = apply_scope(db.query(StockBalance), StockBalance, STOCK_ENTITY, user, profile)
    warehouse_id = _int_param(request, "warehouse_id")
    if warehouse_id is not None:
        query = query.filter(StockBalance.warehouse_id.in_(get_descendant_ids(db, warehouse_id)))
    for key in ("company_id", "product_id", "condition", "owner_type"):
        value = _int_param(request, key)
        if value is not None:
            query = query.filter(getattr(StockBalance, key) == value)
    brand_id = _int_param(request, "brand_id")
    if brand_id is not None:
        query = query.filter(StockBalance.brand_id.is_(None) if brand_id == 0 else StockBalance.brand_id == brand_id)
    if (request.query_params.get("has_stock") or "").strip() in ("1", "true"):
        query = query.filter(StockBalance.qty > 0)
    keyword = (request.query_params.get("q") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        matched = db.query(Product.id).filter(or_(Product.code.like(like), Product.name.like(like)))
        query = query.filter(or_(StockBalance.product_code.like(like), StockBalance.product_id.in_(matched)))
    total = query.count()
    sort_by = (request.query_params.get("sort_by") or "").strip()
    can_value = user_has_permission(db, user, VALUE_ENTITY, "read")
    if sort_by in ("value", "avg_cost") and not can_value:
        sort_by = ""      # cột bị che theo quyền không cho xếp (luật 8 của quy ước đặt tên)
    if sort_by and sort_by not in _BALANCE_SORTABLE:
        sort_by = ""
    if sort_by:
        query = apply_sort_from_request(query, StockBalance, request)
    else:
        query = query.order_by(StockBalance.warehouse_id, StockBalance.product_code, StockBalance.brand_key,
                               StockBalance.condition, StockBalance.id)
    rows = query.offset(pg["offset"]).limit(pg["limit"]).all()

    value_ids: set[int] = set()
    if can_value and rows:
        value_query = db.query(StockBalance.id).filter(StockBalance.id.in_([r.id for r in rows]))
        cond = scope_condition(StockBalance, VALUE_ENTITY, user, profile, "read")
        if cond is not None:
            value_query = value_query.filter(cond)
        value_ids = {i for (i,) in value_query.all()}
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_({r.product_id for r in rows})).all()} if rows else {}
    units = {u.name.casefold(): u.name for u in db.query(Unit).all() if u.name}
    warehouses = _names(db, Warehouse, {r.warehouse_id for r in rows})
    companies = _names(db, Company, {r.company_id for r in rows})
    brands = _names(db, ProductBrand, {r.brand_id for r in rows})
    lots = _names(db, StockLot, {r.lot_id for r in rows}, "lot_no")
    items = []
    for r in rows:
        product = products.get(r.product_id)
        unit_text = (product.unit or "").strip() if product else ""
        item = {
            "id": r.id, "company_id": r.company_id, "company_name": companies.get(r.company_id, ""),
            "warehouse_id": r.warehouse_id, "warehouse_name": warehouses.get(r.warehouse_id, ""),
            "product_id": r.product_id, "product_code": r.product_code, "product_name": product.name if product else "",
            "unit_name": units.get(unit_text.casefold(), unit_text),
            "brand_id": r.brand_id, "brand_name": brands.get(r.brand_id, "") if r.brand_id else "Dùng chung",
            "condition": r.condition, "condition_label": _CONDITION_LABELS.get(int(r.condition), ""),
            "lot_id": r.lot_id, "lot_no": lots.get(r.lot_id, ""),
            "owner_type": r.owner_type, "owner_type_label": _OWNER_LABELS.get(int(r.owner_type), ""), "owner_id": r.owner_id,
            "qty": r.qty, "last_in_date": r.last_in_date, "last_out_date": r.last_out_date,
            "can_see_value": r.id in value_ids,
        }
        if r.id in value_ids:
            item["value"], item["avg_cost"] = r.value, r.avg_cost
        items.append(item)
    return success({"total": total, "items": items})

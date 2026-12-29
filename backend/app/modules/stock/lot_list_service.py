"""Màn Lô hàng đợt 1 (plan `doc/erp/kho/plans/261229-man-lo-hang-dot-1/plan.md` mục 3.1, 3.2, hợp đồng mục 6): danh sách lô,
chi tiết một lô, phiếu kho của lô. Chỉ đọc, KHÔNG trả tiền.

Cùng phạm vi và cùng cách tính tồn với KB05 (`report_service.build_lots`): tồn lấy ở bảng tồn (`StockBalance`) trong phạm vi
`stock.read`, chọn kho thì gồm mọi kho con của kho đó. Khác KB05 ở chỗ mỗi lô MỘT dòng (cộng các dòng tồn của lô), và đếm, phân
trang ngay trong SQL (không tải hết rồi cắt).
"""
from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import and_, case, func, or_
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, user_has_permission
from app.core.scoping import scope_condition
from app.core.product_codes import STOCK_CONDITION_LABELS
from app.core.stock_codes import StockSerialStatus
from app.core.vn_time import vn_today
from app.modules.product.model import Product, ProductBrand
from app.modules.supplier.model import Supplier

from .model import StockBalance, StockDoc, StockLedger, StockLot, StockReason, StockSerial
from .search_text import contains

EXPIRING_DAYS = 30
PAGE_SIZE_MAX = 100
STATES = ("in_stock", "expiring", "expired", "unusable", "no_expiry")
_CONDITION_LABELS = {int(k): v for k, v in STOCK_CONDITION_LABELS.items()}
#  Cách xếp hợp lệ: tên -> (cột, chiều). Mặc định hạn dùng gần nhất trước, chưa ghi hạn cuối (plan 3.1).
SORTS = ("exp_date", "-exp_date", "lot_no", "-lot_no", "product_code", "-product_code", "qty", "-qty")


def _stock_cond(db: Session, user, model=StockBalance, action: str = "read"):
    return scope_condition(model, "stock", user, get_perm_profile(db, user), action)


def _balance_filters(db: Session, user, warehouse_id: int | None, company_id: int | None,
                     product_id: int | None, model=StockBalance) -> list:
    from app.modules.catalog.warehouse_rules import get_descendant_ids

    conds = [model.lot_id.isnot(None)]
    scope = _stock_cond(db, user, model)
    if scope is not None:
        conds.append(scope)
    if warehouse_id:
        conds.append(model.warehouse_id.in_(get_descendant_ids(db, warehouse_id)))
    if company_id:
        conds.append(model.company_id == company_id)
    if product_id:
        conds.append(model.product_id == product_id)
    return conds


def _order(sort: str, qty_col):
    key = sort if sort in SORTS else "exp_date"
    desc = key.startswith("-")
    name = key.lstrip("-")
    if name == "exp_date":
        col = StockLot.exp_date
        return [StockLot.exp_date.is_(None), col.desc() if desc else col.asc(), StockLot.id]
    col = {"lot_no": StockLot.lot_no, "product_code": StockLot.product_code, "qty": qty_col}[name]
    return [col.desc() if desc else col.asc(), StockLot.id]


def lot_list(db: Session, user, *, q: str = "", warehouse_id: int | None = None, company_id: int | None = None,
             supplier_id: int | None = None, product_id: int | None = None, state: str | None = None,
             include_empty: bool = False, sort: str = "exp_date", page: int = 1, page_size: int = 20) -> dict:
    """`GET /api/stock/lot-list` (hợp đồng mục 6). Bốn ô tổng theo đúng bộ lọc (trừ ô Tình trạng, vì ô tổng chính là các tình
    trạng). Số câu: đếm, bốn ô tổng, trang, dòng tồn của trang, cây kho, seri của trang (6)."""
    from .warehouse_tree import load_tree

    page = max(int(page or 1), 1)
    page_size = min(max(int(page_size or 20), 1), PAGE_SIZE_MAX)
    today = vn_today()
    conds = _balance_filters(db, user, warehouse_id, company_id, product_id)
    agg = (db.query(StockBalance.lot_id.label("lot_id"), func.sum(StockBalance.qty).label("qty"))
           .filter(*conds).group_by(StockBalance.lot_id).subquery())
    qty = agg.c.qty

    def base(query):
        query = query.join(agg, agg.c.lot_id == StockLot.id).join(Product, Product.id == StockLot.product_id)
        text = (q or "").strip()
        if text:
            query = query.filter(or_(contains(StockLot.lot_no, text), contains(StockLot.product_code, text),
                                     contains(Product.name, text)))
        if supplier_id:
            query = query.filter(StockLot.supplier_id == supplier_id)
        return query

    expiring = and_(StockLot.exp_date.isnot(None), StockLot.exp_date >= today,
                    StockLot.exp_date <= today + timedelta(days=EXPIRING_DAYS))
    expired = and_(StockLot.exp_date.isnot(None), StockLot.exp_date < today)
    unusable = StockLot.is_usable.is_(False)
    in_stock = qty > 0
    counts = base(db.query(func.count(StockLot.id), func.sum(case((expiring, 1), else_=0)),
                           func.sum(case((expired, 1), else_=0)), func.sum(case((unusable, 1), else_=0)))
                  .select_from(StockLot)).filter(in_stock).one()
    summary = {"in_stock": int(counts[0] or 0), "expiring": int(counts[1] or 0), "expired": int(counts[2] or 0),
               "unusable": int(counts[3] or 0)}

    listing = base(db.query(StockLot, qty.label("qty"), Product.name, Product.unit).select_from(StockLot))
    if not include_empty:
        listing = listing.filter(in_stock)
    state_cond = {"in_stock": in_stock, "expiring": and_(in_stock, expiring), "expired": and_(in_stock, expired),
                  "unusable": and_(in_stock, unusable), "no_expiry": StockLot.exp_date.is_(None)}.get(state or "")
    if state_cond is not None:
        listing = listing.filter(state_cond)
    total = listing.order_by(None).count()
    rows = (listing.order_by(*_order(sort, qty)).offset((page - 1) * page_size).limit(page_size).all())

    lot_ids = [lot.id for lot, *_ in rows]
    by_lot: dict[int, dict[int, float]] = {}
    if lot_ids:
        tree = load_tree(db)
        for lot_id, wid, part in (db.query(StockBalance.lot_id, StockBalance.warehouse_id, StockBalance.qty)
                                  .filter(*conds, StockBalance.lot_id.in_(lot_ids), StockBalance.qty > 0)):
            site = tree.site_of(wid)
            sid = site.id if site is not None else wid
            bucket = by_lot.setdefault(lot_id, {})
            bucket[sid] = bucket.get(sid, 0) + float(part or 0)
        site_names = {sid: (tree.by_id[sid].name if sid in tree.by_id else "")
                      for sites in by_lot.values() for sid in sites}
        serials = dict(db.query(StockSerial.lot_id, func.count(StockSerial.id))
                       .filter(*_balance_filters(db, user, warehouse_id, company_id, product_id, StockSerial),
                               StockSerial.lot_id.in_(lot_ids), StockSerial.status == int(StockSerialStatus.IN_STOCK))
                       .group_by(StockSerial.lot_id).all())
        suppliers = dict(db.query(Supplier.id, Supplier.name)
                         .filter(Supplier.id.in_({lot.supplier_id for lot, *_ in rows if lot.supplier_id} or {0})).all())
    else:
        site_names, serials, suppliers = {}, {}, {}
    items = []
    for lot, lot_qty, name, unit in rows:
        sites = [{"id": sid, "name": site_names.get(sid, ""), "qty": part}
                 for sid, part in sorted(by_lot.get(lot.id, {}).items(), key=lambda kv: -kv[1])]
        items.append({
            "id": lot.id, "lot_no": lot.lot_no,
            "product": {"id": lot.product_id, "code": lot.product_code, "name": name or "", "unit": unit or ""},
            "supplier": {"id": lot.supplier_id, "name": suppliers.get(lot.supplier_id, "")} if lot.supplier_id else None,
            "mfg_date": lot.mfg_date, "exp_date": lot.exp_date,
            "days_left": (lot.exp_date - today).days if lot.exp_date else None,
            "qty": float(lot_qty or 0), "sites": sites, "site_count": len(sites),
            "serial_count": int(serials.get(lot.id, 0)), "is_usable": bool(lot.is_usable),
        })
    return {"items": items, "total": total, "page": page, "page_size": page_size, "summary": summary}


# ── một lô ─────────────────────────────────────────────────────────────────────────────────────────────


def visible_lot(db: Session, user, lot_id: int) -> StockLot:
    """Lô người xem được mở: có dòng tồn hoặc dòng sổ trong phạm vi `stock.read`, hoặc do chính họ tạo (lô vừa tạo chưa nhập).
    Ngoài phạm vi trả 404 (hợp đồng mục 6), không lộ là lô có tồn tại."""
    lot = db.query(StockLot).filter(StockLot.id == lot_id).first()
    if lot is None:
        raise HTTPException(404, "Không tìm thấy lô")
    if lot.created_by == getattr(user, "id", None):
        return lot
    for model in (StockBalance, StockLedger):
        query = db.query(model.id).filter(model.lot_id == lot_id)
        cond = _stock_cond(db, user, model)
        if cond is not None:
            query = query.filter(cond)
        if query.first() is not None:
            return lot
    raise HTTPException(404, "Không tìm thấy lô")


def lot_detail(db: Session, user, lot: StockLot) -> dict:
    """`GET /api/stock/lots/{id}/detail`: ô của lô, tồn từng chỗ (kho vật lý, ngăn, tình trạng, thương hiệu, công ty), tổng,
    `can_edit` theo đúng luật sửa lô (`stock.write` phủ mọi pháp nhân đang giữ tồn)."""
    from app.modules.company.model import Company

    from .warehouse_tree import load_tree

    conds = _balance_filters(db, user, None, None, None)
    rows = (db.query(StockBalance).filter(*conds, StockBalance.lot_id == lot.id, StockBalance.qty > 0)
            .order_by(StockBalance.warehouse_id, StockBalance.id).all())
    tree = load_tree(db) if rows else None
    brands = dict(db.query(ProductBrand.id, ProductBrand.name)
                  .filter(ProductBrand.id.in_({r.brand_id for r in rows if r.brand_id} or {0})).all())
    companies = dict(db.query(Company.id, Company.name)
                     .filter(Company.id.in_({r.company_id for r in rows if r.company_id} or {0})).all())
    serials: dict[tuple, int] = {}
    if rows:
        for company, wid, brand, condition, n in (
                db.query(StockSerial.company_id, StockSerial.warehouse_id, StockSerial.brand_id, StockSerial.condition,
                         func.count(StockSerial.id))
                .filter(StockSerial.lot_id == lot.id, StockSerial.status == int(StockSerialStatus.IN_STOCK))
                .group_by(StockSerial.company_id, StockSerial.warehouse_id, StockSerial.brand_id, StockSerial.condition)):
            serials[(company, wid, brand, int(condition or 0))] = int(n)
    balances = []
    for r in rows:
        site = tree.site_of(r.warehouse_id) if tree else None
        warehouse = tree.by_id.get(r.warehouse_id) if tree else None
        balances.append({
            "site": {"id": site.id, "name": site.name} if site is not None else None,
            "warehouse": {"id": r.warehouse_id, "name": warehouse.name if warehouse is not None else ""},
            "condition": int(r.condition), "condition_label": _CONDITION_LABELS.get(int(r.condition), ""),
            "brand": {"id": r.brand_id, "name": brands.get(r.brand_id, "")} if r.brand_id else None,
            "company": {"id": r.company_id, "name": companies.get(r.company_id, "")},
            "qty": float(r.qty or 0),
            "serial_count": serials.get((r.company_id, r.warehouse_id, r.brand_id, int(r.condition)), 0),
        })
    product_name = db.query(Product.name).filter(Product.id == lot.product_id).scalar() or ""
    supplier_name = (db.query(Supplier.name).filter(Supplier.id == lot.supplier_id).scalar() or "") if lot.supplier_id else ""
    return {"id": lot.id, "product_id": lot.product_id, "product_code": lot.product_code, "product_name": product_name,
            "lot_no": lot.lot_no, "supplier_id": lot.supplier_id, "supplier_name": supplier_name,
            "mfg_date": lot.mfg_date, "exp_date": lot.exp_date, "cas_no": lot.cas_no, "lab_note": lot.lab_note,
            "is_usable": bool(lot.is_usable), "note": lot.note,
            "qty_total": float(sum(b["qty"] for b in balances)), "balances": balances,
            "can_edit": _can_edit(db, user, lot.id)}


def _can_edit(db: Session, user, lot_id: int) -> bool:
    """Cùng luật `PATCH /lots/{id}` (N9): có `stock.write` và phạm vi ghi phủ mọi pháp nhân đang giữ tồn của lô."""
    from sqlalchemy import not_

    if not user_has_permission(db, user, "stock", "write"):
        return False
    cond = _stock_cond(db, user, StockBalance, "write")
    if cond is None:
        return True
    return (db.query(StockBalance.id).filter(StockBalance.lot_id == lot_id, StockBalance.qty != 0, not_(cond))
            .first()) is None


def lot_moves(db: Session, user, lot: StockLot, *, page: int = 1, page_size: int = 10) -> dict:
    """`GET /api/stock/lots/{id}/moves`: dòng sổ kho của lô trong phạm vi, mới nhất trước, phân trang ở máy chủ. `balance_after`
    là tồn của CẢ LÔ (mọi chỗ người xem thấy) sau dòng đó, đúng ở mọi trang: tồn sau = tổng mọi dòng − tổng các dòng mới hơn.
    Ba câu cho một trang (tổng, các dòng của trang, phần mới hơn trang), không đọc hết sổ."""
    from .warehouse_tree import load_tree

    page = max(int(page or 1), 1)
    page_size = min(max(int(page_size or 10), 1), PAGE_SIZE_MAX)
    conds = [StockLedger.lot_id == lot.id]
    scope = _stock_cond(db, user, StockLedger)
    if scope is not None:
        conds.append(scope)
    total, total_qty = db.query(func.count(StockLedger.id), func.coalesce(func.sum(StockLedger.qty), 0)).filter(*conds).one()
    rows = (db.query(StockLedger, func.coalesce(StockDoc.doc_no, StockDoc.code), StockReason.name)
            .outerjoin(StockDoc, StockDoc.id == StockLedger.doc_id)
            .outerjoin(StockReason, StockReason.id == StockLedger.reason_id)
            .filter(*conds).order_by(StockLedger.doc_date.desc(), StockLedger.id.desc())
            .offset((page - 1) * page_size).limit(page_size).all())
    items = []
    if rows:
        first = rows[0][0]
        newer = (db.query(func.coalesce(func.sum(StockLedger.qty), 0)).filter(
            *conds, or_(StockLedger.doc_date > first.doc_date,
                        and_(StockLedger.doc_date == first.doc_date, StockLedger.id > first.id))).scalar())
        running = float(total_qty or 0) - float(newer or 0)
        tree = load_tree(db)
        for led, code, reason in rows:
            qty = float(led.qty or 0)
            warehouse = tree.by_id.get(led.warehouse_id)
            site = tree.site_of(led.warehouse_id)
            name = warehouse.name if warehouse is not None else ""
            if site is not None and warehouse is not None and site.id != warehouse.id:
                name = f"{site.name} › {warehouse.name}"
            items.append({"doc_id": led.doc_id, "doc_code": code or "", "doc_date": led.doc_date,
                          "reason": reason or "", "warehouse": {"id": led.warehouse_id, "name": name},
                          "qty_in": qty if qty > 0 else 0.0, "qty_out": -qty if qty < 0 else 0.0,
                          "balance_after": running})
            running -= qty
    return {"items": items, "total": int(total or 0), "page": page, "page_size": page_size}


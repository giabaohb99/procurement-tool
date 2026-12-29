"""Màn Lô hàng đợt 1 (plan `doc/erp/kho/plans/261229-man-lo-hang-dot-1/plan.md` mục 3.1, 3.2, 5, 6, 9): danh sách lô, chi
tiết một lô, phiếu kho của lô. Chỉ đọc, KHÔNG trả tiền.

Tồn của lô tính đúng như tồn của mã ở *Chi tiết một mã* (plan mục 9 chốt 2, `item_lots`): chỉ các ngăn cộng vào tồn
(`COUNTED_BUCKETS`: Dùng được, Chờ kiểm, Lỗi), KHÔNG gồm Chờ hủy, Giữ hộ. Lô chỉ còn hàng ở hai ngăn đó coi là hết hàng. Luật ngăn
viết thành điều kiện SQL (`_counted_cond`) để đếm, cộng, phân trang ngay trong SQL trên 50.000 lô, không tải hết rồi cắt.
Phạm vi `stock.read` như KB05; chọn kho vật lý thì gồm mọi ngăn.
"""
from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy import and_, case, func, literal, or_
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, user_has_permission
from app.core.product_codes import STOCK_CONDITION_LABELS
from app.core.scoping import scope_condition
from app.core.stock_codes import StockOwner, StockSerialStatus, SubWarehouseKind
from app.core.vn_time import vn_today
from app.modules.product.model import Product, ProductBrand
from app.modules.supplier.model import Supplier

from .model import StockBalance, StockDoc, StockLedger, StockLot, StockReason, StockSerial
from .search_text import contains

EXPIRING_DAYS = 30
PAGE_SIZE_MAX = 100
STATES = ("in_stock", "expiring", "expired", "unusable", "no_expiry")
_CONDITION_LABELS = {int(k): v for k, v in STOCK_CONDITION_LABELS.items()}
LIST_SORTS = ("exp_date", "mfg_date", "lot_no", "product_code", "qty")          # plan 0.3 mục 5.2, mục 9 chốt 10
MOVE_SORTS = ("doc_date", "doc_code", "qty_in", "qty_out")
_NOT_COUNTED_KINDS = (int(SubWarehouseKind.HELD), int(SubWarehouseKind.SCRAP))


def _stock_cond(db: Session, user, model=StockBalance, action: str = "read"):
    return scope_condition(model, "stock", user, get_perm_profile(db, user), action)


def _sort_key(raw, allowed: tuple[str, ...], default: str) -> tuple[str, bool]:
    raw = str(raw or default).strip()
    name = raw[1:] if raw.startswith("-") else raw          # chỉ nhận `tên` hoặc `-tên`; `--qty` là sai (phiếu kiểm S07)
    if name not in allowed:
        raise HTTPException(400, f"Không sắp xếp được theo {name}; dùng một trong: {', '.join(allowed)}")
    return name, raw.startswith("-")


def counted_warehouse_ids(tree) -> set[int]:
    """Kho có tồn mà dòng tồn của chủ hàng mình (`owner_type` OWN) thì cộng vào tồn: cùng luật `balance_bucket` + `COUNTED_BUCKETS`
    (Đang vận chuyển và kho con chưa xếp loại theo tình trạng: luôn cộng khi là hàng mình; kho con loại Giữ hộ, Chờ hủy: không).
    Kho tổng và kho không xếp được vào cột nào: không cộng."""
    from .stock_matrix import column_of

    out = set()
    for wid, warehouse in tree.by_id.items():
        located = column_of(tree, wid)
        if located is None:
            continue
        kind = int(warehouse.sub_kind or 0)
        if located[1] == "transit" or kind == int(SubWarehouseKind.NONE) or kind not in _NOT_COUNTED_KINDS:
            out.add(wid)
    return out


def _counted_cond(model, counted_ids: set[int]):
    return and_(model.warehouse_id.in_(counted_ids or {0}), func.coalesce(model.owner_type, int(StockOwner.OWN)) ==
                int(StockOwner.OWN))


def _descendant_ids(tree, warehouse_id: int) -> list[int]:
    """Kho đó và mọi kho bên dưới, như `get_descendant_ids` nhưng đọc cây đã nạp (khỏi thêm câu truy vấn)."""
    children: dict[int, list[int]] = {}
    for wid, warehouse in tree.by_id.items():
        if warehouse.parent_id is not None:
            children.setdefault(warehouse.parent_id, []).append(wid)
    result, queue, seen = [], [warehouse_id], set()
    while queue:
        current = queue.pop()
        if current in seen:
            continue
        seen.add(current)
        result.append(current)
        queue.extend(children.get(current, []))
    return result


def _balance_filters(db: Session, user, warehouse_ids: list[int] | None, company_id: int | None,
                     product_id: int | None, model=StockBalance) -> list:
    conds = [model.lot_id.isnot(None)]
    scope = _stock_cond(db, user, model)
    if scope is not None:
        conds.append(scope)
    if warehouse_ids is not None:
        conds.append(model.warehouse_id.in_(warehouse_ids))
    if company_id:
        conds.append(model.company_id == company_id)
    if product_id:
        conds.append(model.product_id == product_id)
    return conds


def lot_list(db: Session, user, *, q: str = "", warehouse_id: int | None = None, company_id: int | None = None,
             supplier_id: int | None = None, product_id: int | None = None, state: str | None = None,
             include_empty: bool = False, sort: str = "exp_date", page: int = 1, page_size: int = 20,
             exp_from: date | None = None, exp_to: date | None = None, mfg_from: date | None = None,
             mfg_to: date | None = None) -> dict:
    """`GET /api/stock/lot-list` (hợp đồng mục 6). Bốn ô tổng theo mọi bộ lọc trừ *Tình trạng* và *Gồm lô đã hết hàng* (mục 9
    chốt 5). Khoảng ngày tính cả hai đầu. Số câu: cây kho, bốn ô tổng, đếm (bỏ khi bốn ô đã có số), id của trang, lô của trang, dòng tồn
    của trang, seri, nơi làm ra (tối đa 8)."""
    from .warehouse_tree import load_tree

    sort_name, sort_desc = _sort_key(sort, LIST_SORTS, "exp_date")
    page = max(int(page or 1), 1)
    page_size = min(max(int(page_size or 20), 1), PAGE_SIZE_MAX)
    today = vn_today()
    tree = load_tree(db)
    counted = _counted_cond(StockBalance, counted_warehouse_ids(tree))
    wids = _descendant_ids(tree, warehouse_id) if warehouse_id else None
    conds = _balance_filters(db, user, wids, company_id, product_id)
    #  Một dòng mỗi lô: tồn = cộng các dòng tồn được tính; lô có dòng tồn trong phạm vi mà không còn số được tính thì qty = 0
    #  (chỉ hiện khi tick *Gồm lô đã hết hàng*).
    agg = (db.query(StockBalance.lot_id.label("lot_id"),
                    func.sum(case((counted, StockBalance.qty), else_=0)).label("qty"))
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
        for col, lo, hi in ((StockLot.exp_date, exp_from, exp_to), (StockLot.mfg_date, mfg_from, mfg_to)):
            if lo is not None:
                query = query.filter(col >= lo)
            if hi is not None:
                query = query.filter(col <= hi)
        return query

    expiring = and_(StockLot.exp_date.isnot(None), StockLot.exp_date >= today,
                    StockLot.exp_date <= today + timedelta(days=EXPIRING_DAYS))
    expired = and_(StockLot.exp_date.isnot(None), StockLot.exp_date < today)
    unusable = StockLot.is_usable.is_(False)
    in_stock = qty > 0
    tallies = (func.count(StockLot.id), func.sum(case((expiring, 1), else_=0)), func.sum(case((expired, 1), else_=0)),
               func.sum(case((unusable, 1), else_=0)))

    def as_summary(values) -> dict:
        return {key: int(v or 0) for key, v in zip(("in_stock", "expiring", "expired", "unusable"), values)}

    summary = as_summary(base(db.query(*tallies).select_from(StockLot)).filter(in_stock).one())
    listing = base(db.query(StockLot.id, qty.label("qty")).select_from(StockLot))   # hẹp: sắp 50.000 dòng chỉ hai cột
    if not include_empty:
        listing = listing.filter(in_stock)
    state_cond = {"in_stock": in_stock, "expiring": and_(in_stock, expiring), "expired": and_(in_stock, expired),
                  "unusable": and_(in_stock, unusable), "no_expiry": StockLot.exp_date.is_(None)}.get(state or "")
    if state_cond is not None:
        listing = listing.filter(state_cond)
    column = {"exp_date": StockLot.exp_date, "mfg_date": StockLot.mfg_date, "lot_no": StockLot.lot_no,
              "product_code": StockLot.product_code, "qty": qty}[sort_name]
    #  Trống luôn nằm cuối, bằng nhau xếp tiếp theo id (mục 5.2).
    order = [column.is_(None), column.desc() if sort_desc else column.asc(), StockLot.id]
    page_rows = listing.order_by(*order).offset((page - 1) * page_size).limit(page_size).all()
    loaded = {lot.id: (lot, name, unit) for lot, name, unit in (
        db.query(StockLot, Product.name, Product.unit).join(Product, Product.id == StockLot.product_id)
        .filter(StockLot.id.in_([r.id for r in page_rows]))).all()} if page_rows else {}
    rows = [(loaded[r.id][0], r.qty, loaded[r.id][1], loaded[r.id][2]) for r in page_rows]
    #  Lô còn hàng theo một tình trạng đã có trong bốn ô tổng (cùng bộ lọc): khỏi đếm lại.
    known = {"in_stock": summary["in_stock"], "expiring": summary["expiring"], "expired": summary["expired"],
             "unusable": summary["unusable"]}
    key = state or ("in_stock" if not include_empty else None)
    total = known[key] if key in known else listing.order_by(None).count()

    lot_ids = [lot.id for lot, *_ in rows]
    by_lot: dict[int, dict[int, float]] = {}
    site_names, serials, suppliers = {}, {}, {}
    if lot_ids:
        for lot_id, wid, part in (db.query(StockBalance.lot_id, StockBalance.warehouse_id, StockBalance.qty)
                                  .filter(*conds, counted, StockBalance.lot_id.in_(lot_ids), StockBalance.qty > 0)):
            site = tree.site_of(wid)
            sid = site.id if site is not None else wid
            bucket = by_lot.setdefault(lot_id, {})
            bucket[sid] = bucket.get(sid, 0) + float(part or 0)
        site_names = {sid: (tree.by_id[sid].name if sid in tree.by_id else "")
                      for sites in by_lot.values() for sid in sites}
        serials = dict(db.query(StockSerial.lot_id, func.count(StockSerial.id))
                       .filter(*_balance_filters(db, user, wids, company_id, product_id, StockSerial),
                               StockSerial.lot_id.in_(lot_ids), StockSerial.status == int(StockSerialStatus.IN_STOCK))
                       .group_by(StockSerial.lot_id).all())
        supplier_ids = {lot.supplier_id for lot, *_ in rows if lot.supplier_id}
        if supplier_ids:
            suppliers = dict(db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_(supplier_ids)).all())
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
    """Lô người xem được mở (plan mục 9 chốt 4): có dòng tồn hoặc dòng sổ trong phạm vi `stock.read`. Riêng lô CHƯA có dòng sổ
    nào thì người tạo ra nó vẫn mở được, như `GET /lots`; người có phạm vi toàn hệ mở được mọi lô. Ngoài phạm vi trả 404, không
    lộ lô có tồn tại."""
    lot = db.query(StockLot).filter(StockLot.id == lot_id).first()
    if lot is None:
        raise HTTPException(404, "Không tìm thấy lô")
    for model in (StockBalance, StockLedger):
        cond = _stock_cond(db, user, model)
        if cond is None:                                     # phạm vi toàn hệ: thấy mọi lô, kể cả lô chưa có sổ
            return lot
        if db.query(model.id).filter(model.lot_id == lot_id, cond).first() is not None:
            return lot
    if lot.created_by == getattr(user, "id", None) and \
            db.query(StockLedger.id).filter(StockLedger.lot_id == lot_id).first() is None:
        return lot
    raise HTTPException(404, "Không tìm thấy lô")


def lot_detail(db: Session, user, lot: StockLot) -> dict:
    """`GET /api/stock/lots/{id}/detail`: ô của lô, tồn từng chỗ (kho vật lý, ngăn, tình trạng, thương hiệu, công ty). Thẻ *Đang ở
    đâu* liệt kê MỌI ngăn, dòng Chờ hủy / Giữ hộ mang `counted: false` (*không tính vào tồn*); `qty_total` chỉ cộng dòng được tính
    (mục 9 chốt 2), bằng cột Tồn của danh sách. `can_edit` theo đúng luật sửa lô."""
    from app.modules.company.model import Company

    from .warehouse_tree import load_tree

    conds = _balance_filters(db, user, None, None, None)
    rows = (db.query(StockBalance).filter(*conds, StockBalance.lot_id == lot.id, StockBalance.qty > 0)
            .order_by(StockBalance.warehouse_id, StockBalance.id).all())
    tree = load_tree(db) if rows else None
    counted_ids = counted_warehouse_ids(tree) if tree else set()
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
        is_counted = r.warehouse_id in counted_ids and int(r.owner_type or int(StockOwner.OWN)) == int(StockOwner.OWN)
        balances.append({
            "site": {"id": site.id, "name": site.name} if site is not None else None,
            "warehouse": {"id": r.warehouse_id, "name": warehouse.name if warehouse is not None else ""},
            "condition": int(r.condition), "condition_label": _CONDITION_LABELS.get(int(r.condition), ""),
            "brand": {"id": r.brand_id, "name": brands.get(r.brand_id, "")} if r.brand_id else None,
            "company": {"id": r.company_id, "name": companies.get(r.company_id, "")},
            "qty": float(r.qty or 0), "counted": is_counted,
            "serial_count": serials.get((r.company_id, r.warehouse_id, r.brand_id, int(r.condition)), 0),
        })
    product_name = db.query(Product.name).filter(Product.id == lot.product_id).scalar() or ""
    supplier_name = (db.query(Supplier.name).filter(Supplier.id == lot.supplier_id).scalar() or "") if lot.supplier_id else ""
    return {"id": lot.id, "product_id": lot.product_id, "product_code": lot.product_code, "product_name": product_name,
            "lot_no": lot.lot_no, "supplier_id": lot.supplier_id, "supplier_name": supplier_name,
            "mfg_date": lot.mfg_date, "exp_date": lot.exp_date, "cas_no": lot.cas_no, "lab_note": lot.lab_note,
            "is_usable": bool(lot.is_usable), "note": lot.note,
            "qty_total": float(sum(b["qty"] for b in balances if b["counted"])), "balances": balances,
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


def lot_moves(db: Session, user, lot: StockLot, *, page: int = 1, page_size: int = 10, sort: str = "-doc_date",
              date_from: date | None = None, date_to: date | None = None) -> dict:
    """`GET /api/stock/lots/{id}/moves`: dòng sổ kho của lô trong phạm vi (mục 9 chốt 7: cùng luật *Phiếu kho của mã này*, mọi
    ngăn; phiếu chuyển giữa hai kho hiện hai dòng), mặc định mới nhất trước, phân trang ở máy chủ.

    `balance_after` là tồn của lô (mọi chỗ người xem thấy) ngay sau dòng đó theo THỨ TỰ THỜI GIAN (ngày, lúc ghi sổ, id), tính bằng tổng
    chạy trong SQL trên mọi dòng của lô; nên đúng ở mọi trang, và giữ nguyên số khi lọc khoảng ngày hay sắp theo cột khác
    (mục 5.2). `sort`: doc_date, doc_code, qty_in, qty_out, dấu trừ là giảm. Khoảng ngày tính cả hai đầu."""
    from .warehouse_tree import load_tree

    sort_name, sort_desc = _sort_key(sort, MOVE_SORTS, "-doc_date")
    page = max(int(page or 1), 1)
    page_size = min(max(int(page_size or 10), 1), PAGE_SIZE_MAX)
    conds = [StockLedger.lot_id == lot.id]
    scope = _stock_cond(db, user, StockLedger)
    if scope is not None:
        conds.append(scope)
    #  Cùng khóa thứ tự với *Phiếu kho của mã này* (ngày, lúc ghi sổ, id) để Tồn sau hai trang khớp nhau.
    running = func.sum(StockLedger.qty).over(order_by=(StockLedger.doc_date, StockLedger.posted_at, StockLedger.id))
    ranked = (db.query(StockLedger.id.label("id"), StockLedger.doc_id.label("doc_id"), StockLedger.doc_date.label("doc_date"),
                       StockLedger.warehouse_id.label("warehouse_id"), StockLedger.qty.label("qty"),
                       StockLedger.reason_id.label("reason_id"), running.label("balance_after"))
              .filter(*conds).subquery())
    code = func.coalesce(StockDoc.doc_no, StockDoc.code, literal(""))
    query = (db.query(ranked, code.label("doc_code"), StockReason.name.label("reason_name"))
             .outerjoin(StockDoc, StockDoc.id == ranked.c.doc_id)
             .outerjoin(StockReason, StockReason.id == ranked.c.reason_id))
    if date_from is not None:
        query = query.filter(ranked.c.doc_date >= date_from)
    if date_to is not None:
        query = query.filter(ranked.c.doc_date <= date_to)
    total = query.order_by(None).count()
    qty_in = case((ranked.c.qty > 0, ranked.c.qty), else_=0)
    qty_out = case((ranked.c.qty < 0, -ranked.c.qty), else_=0)
    column = {"doc_date": ranked.c.doc_date, "doc_code": code, "qty_in": qty_in, "qty_out": qty_out}[sort_name]
    order = [column.desc() if sort_desc else column.asc()]
    if sort_name != "doc_date":
        order.append(ranked.c.doc_date.desc())
    order.append(ranked.c.id.desc() if (sort_desc or sort_name != "doc_date") else ranked.c.id.asc())
    rows = query.order_by(*order).offset((page - 1) * page_size).limit(page_size).all()
    items = []
    if rows:
        tree = load_tree(db)
        for r in rows:
            qty = float(r.qty or 0)
            warehouse = tree.by_id.get(r.warehouse_id)
            site = tree.site_of(r.warehouse_id)
            name = warehouse.name if warehouse is not None else ""
            if site is not None and warehouse is not None and site.id != warehouse.id:
                name = f"{site.name} › {warehouse.name}"
            items.append({"id": r.id, "doc_id": r.doc_id, "doc_code": r.doc_code or "", "doc_date": r.doc_date,
                          "reason": r.reason_name or "", "warehouse": {"id": r.warehouse_id, "name": name},
                          "qty_in": qty if qty > 0 else 0.0, "qty_out": -qty if qty < 0 else 0.0,
                          "balance_after": float(r.balance_after or 0)})
    return {"items": items, "total": int(total or 0), "page": page, "page_size": page_size}

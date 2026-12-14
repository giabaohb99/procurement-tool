"""Đường API tồn kho thành phẩm theo lô và phương án dùng tồn kho (14/12/2026).

`/api/finished-lots`: khóa `finished_lot` — xem tồn từng lô theo kho, tổng theo mã, khai lô tồn đầu, sửa số lô / HSD.
`/api/stock-plans`: khóa `stock_plan` — Điều phối sản xuất duyệt / trả lại (`approve`), luân chuyển và xuất kho (`write`).
Cả hai lọc theo công ty sở hữu hàng.
"""
from datetime import date, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import case, func, or_
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped, has_global_scope
from app.core.sort_order import build_blank_last_order
from app.core.stock_codes import STOCK_PLAN_STATUS_RANK, LotExpiryState

from . import lots, plans
from .model import FinishedLot, StockPlan, StockPlanLine
from .schema import FinishedLotCreate, FinishedLotUpdate, StockPlanApproveIn, StockPlanReasonIn

lot_router = APIRouter(prefix="/api/finished-lots", tags=["finished_stock"])
plan_router = APIRouter(prefix="/api/stock-plans", tags=["finished_stock"])

LOT, PLAN = "finished_lot", "stock_plan"


# ── Lô thành phẩm ─────────────────────────────────────────────────────────────

def _lot_rows_query(db: Session, request: Request, user):
    """Mỗi dòng = một lô ở một kho, kèm tồn và số đang giữ cho đơn hàng."""
    bal, held = lots.balance_subquery(db), lots.held_subquery(db)
    kept = func.coalesce(held.c.qty, 0)
    q = (db.query(FinishedLot, bal.c.warehouse_code, bal.c.qty, kept)
         .join(bal, bal.c.lot_id == FinishedLot.id)
         .outerjoin(held, (held.c.lot_id == bal.c.lot_id) & (held.c.warehouse_code == bal.c.warehouse_code)))
    q = apply_scope(q, FinishedLot, LOT, user, get_perm_profile(db, user))
    p = request.query_params
    if p.get("in_stock", "1") != "0":
        q = q.filter(bal.c.qty > 0)
    if p.get("search"):
        like = f"%{p['search'].strip()}%"
        q = q.filter(or_(*[c.like(like) for c in (FinishedLot.product_code, FinishedLot.product_name, FinishedLot.lot_no,
                                                  FinishedLot.outsource_order_code, FinishedLot.production_order_code,
                                                  FinishedLot.receipt_code)]))
    if (p.get("company_id") or "").isdigit():
        q = q.filter(FinishedLot.company_id == int(p["company_id"]))
    if p.get("product_code"):
        q = q.filter(FinishedLot.product_code == p["product_code"])
    if p.get("warehouse_code"):
        q = q.filter(bal.c.warehouse_code == p["warehouse_code"])
    today, exp = date.today(), FinishedLot.expiry_date
    near = today + timedelta(days=lots.NEAR_EXPIRY_DAYS)
    state = {str(int(LotExpiryState.VALID)): exp > near, str(int(LotExpiryState.NEAR_EXPIRY)): exp.between(today, near),
             str(int(LotExpiryState.EXPIRED)): exp < today, str(int(LotExpiryState.UNKNOWN)): exp.is_(None)}
    if p.get("expiry_state") in state:
        q = q.filter(state[p["expiry_state"]])
    return q, {"product_code": FinishedLot.product_code, "lot_no": FinishedLot.lot_no, "mfg_date": FinishedLot.mfg_date,
               "expiry_date": exp, "warehouse_code": bal.c.warehouse_code, "qty": bal.c.qty, "held": kept,
               "free": bal.c.qty - kept, "producer_name": FinishedLot.producer_name,
               "outsource_order_code": FinishedLot.outsource_order_code}, bal


@lot_router.get("")
def list_finished_lots(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                       user=Depends(require(LOT, "read"))):
    """Tồn thành phẩm theo lô, mỗi lô ở mỗi kho một dòng: số lô, lệnh sản xuất, ngày SX, HSD, đơn vị sản xuất, kho, tồn, đang
    giữ cho đơn hàng, khả dụng. Mặc định chỉ lô còn hàng (`in_stock=0` xem cả lô đã hết); xếp hạn gần nhất trước."""
    q, sorts, bal = _lot_rows_query(db, request, user)
    total = q.count()
    key = request.query_params.get("sort_by") or ""
    order = (build_blank_last_order(sorts[key], request.query_params.get("sort_dir") or "asc") if key in sorts
             else build_blank_last_order(FinishedLot.expiry_date, "asc"))
    rows = (q.order_by(*order, FinishedLot.id.desc(), bal.c.warehouse_code).offset(pg["offset"]).limit(pg["limit"]).all())
    names = lots.company_names(db, {lot.company_id for lot, *_ in rows})
    return success({"total": total, "items": [
        {**lots.lot_dict(lot, names), "row_key": f"{lot.id}:{wh}", "warehouse_code": wh, "qty": float(qty or 0),
         "held": float(held or 0), "free": max(float(qty or 0) - float(held or 0), 0.0)} for lot, wh, qty, held in rows]})


@lot_router.get("/summary")
def summarize_finished_stock(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                             user=Depends(require(LOT, "read"))):
    """Tồn gộp theo công ty × mã thành phẩm: tồn, đang giữ, khả dụng, hết hạn, chưa khai lô, đang sản xuất, mức tối thiểu."""
    from app.modules.inventory.model import Inventory
    from app.modules.production_order.material_plan import finished_stock_lookup
    from app.modules.product.model import Product

    base = apply_scope(db.query(FinishedLot.id), FinishedLot, LOT, user, get_perm_profile(db, user))
    allowed = {c for (c,) in base.with_entities(FinishedLot.company_id).distinct()}
    q = (db.query(Inventory.company_id, Inventory.product_code, func.max(Inventory.product_name).label("name"),
                  func.max(Inventory.unit).label("unit"), func.sum(Inventory.qty).label("qty"))
         .filter(_finished_filter(db, Inventory.product_code)))
    if not has_global_scope(get_perm_profile(db, user), LOT, "read"):
        q = q.filter(Inventory.company_id.in_(allowed or {-1}))
    p = request.query_params
    if p.get("search"):
        like = f"%{p['search'].strip()}%"
        q = q.filter(or_(Inventory.product_code.like(like), Inventory.product_name.like(like)))
    if (p.get("company_id") or "").isdigit():
        q = q.filter(Inventory.company_id == int(p["company_id"]))
    q = q.group_by(Inventory.company_id, Inventory.product_code).having(func.sum(Inventory.qty) > 0)
    total = q.count()
    rows = q.order_by(Inventory.product_code, Inventory.company_id).offset(pg["offset"]).limit(pg["limit"]).all()
    codes = {r.product_code for r in rows}
    names = lots.company_names(db, {r.company_id for r in rows})
    mins = dict(db.query(Product.code, Product.min_stock).filter(Product.code.in_(codes)).all()) if codes else {}
    wip = {r["product_code"]: r["in_production"] for r in finished_stock_lookup(db, sorted(codes))}
    slots = {cid: lots.slots_of(db, cid, {r.product_code for r in rows if r.company_id == cid})
             for cid in {r.company_id for r in rows}}
    items = []
    for r in rows:
        mine = slots[r.company_id].get(r.product_code, [])
        free = sum((s.free for s in mine), Decimal(0))
        floor = mins.get(r.product_code)
        items.append({"row_key": f"{r.company_id}:{r.product_code}", "company_id": r.company_id,
                      "company_name": names.get(r.company_id, ""), "product_code": r.product_code, "product_name": r.name,
                      "unit": r.unit, "qty": float(r.qty or 0), "held": float(sum((s.held for s in mine), Decimal(0))),
                      "free": float(free), "expired": float(sum((s.on_hand for s in mine if s.expired), Decimal(0))),
                      "unassigned": float(sum((s.on_hand for s in mine if s.lot is None), Decimal(0))),
                      "lot_count": len({s.lot_id for s in mine if s.lot}),
                      "warehouse_codes": sorted({s.warehouse_code for s in mine}),
                      "in_production": wip.get(r.product_code, 0.0), "min_stock": float(floor) if floor is not None else None,
                      "below_min": bool(floor and free < Decimal(floor))})
    return success({"total": total, "items": items})


def _finished_filter(db: Session, column):
    """Mã là thành phẩm: loại mã `HH`, hoặc mã cũ chưa xếp loại nhưng bắt đầu bằng HH."""
    from app.modules.item_master.model import ItemCodeType
    from app.modules.product.model import Product

    hh = db.query(ItemCodeType.id).filter(ItemCodeType.code == "HH").scalar_subquery()
    return or_(column.like("HH%"), column.in_(db.query(Product.code).filter(Product.code_type_id == hh)))


@lot_router.get("/pick-options")
def get_finished_lot_pick_options(db: Session = Depends(get_db), user=Depends(require(LOT, "read"))):
    """Công ty chọn được khi khai lô: mọi công ty nếu phạm vi Tất cả, không thì chỉ công ty của mình; kèm công ty mặc định."""
    from app.modules.company.model import Company

    prof = get_perm_profile(db, user)
    mine = prof.get("company_id") or 0
    q = db.query(Company.id, Company.code, Company.name).filter(Company.is_active.is_(True))
    if not has_global_scope(prof, LOT, "create"):
        q = q.filter(Company.id == mine)
    return success({"company_id": mine, "companies": [{"id": c.id, "code": c.code, "name": c.name}
                                                      for c in q.order_by(Company.code)]})


@lot_router.get("/unassigned")
def list_unassigned_stock(db: Session = Depends(get_db), user=Depends(require(LOT, "read"))):
    """Hàng thành phẩm đang có trong sổ mà chưa khai số lô, theo công ty × kho × mã — để khai lô."""
    from app.modules.inventory.model import Inventory

    q = (db.query(Inventory.company_id, Inventory.product_code)
         .filter(_finished_filter(db, Inventory.product_code), Inventory.qty > 0).distinct())
    q = apply_scope(q, Inventory, "inventory", user, get_perm_profile(db, user))
    by_company: dict[int, set[str]] = {}
    for cid, code in q.limit(500):
        by_company.setdefault(cid, set()).add(code)
    names = lots.company_names(db, set(by_company))
    out = []
    for cid, codes in by_company.items():
        for code, slots in lots.slots_of(db, cid, codes).items():
            out += [{"company_id": cid, "company_name": names.get(cid, ""), "product_code": code,
                     "warehouse_code": s.warehouse_code, "qty": float(s.on_hand)} for s in slots if s.lot is None]
    return success(sorted(out, key=lambda r: (r["product_code"], r["warehouse_code"])))


def _load_lot(db: Session, lot_id: int, user, action: str = "read") -> FinishedLot:
    lot = get_scoped(db, FinishedLot, LOT, lot_id, user, get_perm_profile(db, user), action)
    if lot is None:
        raise HTTPException(404, "Không tìm thấy lô hàng")
    return lot


def _lot_detail(db: Session, lot: FinishedLot) -> dict:
    bal, held = lots.balance_subquery(db), lots.held_subquery(db)
    kept = {wh: float(q or 0) for wh, q in db.query(held.c.warehouse_code, held.c.qty).filter(held.c.lot_id == lot.id)}
    stock = [{"warehouse_code": wh, "qty": float(q or 0), "held": kept.get(wh, 0.0),
              "free": max(float(q or 0) - kept.get(wh, 0.0), 0.0)}
             for wh, q in db.query(bal.c.warehouse_code, bal.c.qty).filter(bal.c.lot_id == lot.id) if q]
    used = (db.query(StockPlan).join(StockPlanLine, StockPlanLine.plan_id == StockPlan.id)
            .filter(StockPlanLine.lot_id == lot.id).distinct().order_by(StockPlan.id.desc()).limit(50).all())
    return {**lots.lot_dict(lot, lots.company_names(db, {lot.company_id})), "stock": stock, "moves": lots.moves_of(db, lot.id),
            "plans": [{k: r[k] for k in ("id", "code", "sales_order_id", "sales_order_code", "customer_name", "status",
                                         "status_label")} for r in plans.serialize(db, used)]}


@lot_router.get("/{lot_id}")
def get_finished_lot(lot_id: int, db: Session = Depends(get_db), user=Depends(require(LOT, "read"))):
    """Một lô: nguồn gốc, tồn từng kho, sổ nhập / xuất, các đơn hàng đang giữ hoặc đã lấy. 404 khi ngoài phạm vi."""
    return success(_lot_detail(db, _load_lot(db, lot_id, user)))


@lot_router.post("")
def create_finished_lot(body: FinishedLotCreate, db: Session = Depends(get_db), user=Depends(require(LOT, "create"))):
    """Khai lô cho hàng tồn: nhập thêm tồn đầu, hoặc `from_unassigned` gắn số lô cho hàng đang có mà chưa khai lô. 409 khi lô
    trùng hay số gắn vượt số chưa khai lô; 403 khi công ty ngoài phạm vi."""
    prof = get_perm_profile(db, user)
    mine = prof.get("company_id") or 0
    company_id = body.company_id or mine
    if not company_id:
        raise HTTPException(422, "Chọn công ty sở hữu hàng")
    if company_id != mine and not has_global_scope(prof, LOT, "create"):
        raise HTTPException(403, "Công ty ngoài phạm vi của bạn")
    lot = lots.create_opening(db, body, company_id, user)
    record(db, user.id, LOT, lot.id, "create", f"Khai lô {lot.lot_no} mã {lot.product_code}, {lots.fmt(body.qty)} {lot.unit} "
                                               f"kho {body.warehouse_code}", doc_code=lot.lot_no, commit=False)
    db.commit()
    return success(_lot_detail(db, lot), "Đã khai lô")


@lot_router.patch("/{lot_id}")
def update_finished_lot(lot_id: int, body: FinishedLotUpdate, db: Session = Depends(get_db),
                        user=Depends(require(LOT, "write"))):
    """Sửa số lô, ngày sản xuất, hạn sử dụng, ghi chú. 422 khi hạn trước ngày sản xuất."""
    lot = _load_lot(db, lot_id, user, "write")
    lots.update_lot(db, lot, body, user)
    record(db, user.id, LOT, lot.id, "update", f"Sửa thông tin lô {lot.lot_no or lot.receipt_code} mã {lot.product_code}",
           doc_code=lot.lot_no or lot.receipt_code, commit=False)
    db.commit()
    return success(_lot_detail(db, lot), "Đã lưu lô")


# ── Phương án dùng tồn kho ────────────────────────────────────────────────────

def _load_plan(db: Session, plan_id: int, user, action: str = "read") -> StockPlan:
    plan = get_scoped(db, StockPlan, PLAN, plan_id, user, get_perm_profile(db, user), action)
    if plan is None:
        raise HTTPException(404, "Không tìm thấy phương án dùng tồn kho")
    return plan


def _done(db: Session, plan: StockPlan, user, action: str, text: str, message: str):
    record(db, user.id, PLAN, plan.id, action, text, doc_code=plan.code, commit=False)
    db.commit()
    return success(plans.serialize(db, [plan], user, with_lines=True)[0], message)


@plan_router.get("")
def list_stock_plans(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                     user=Depends(require(PLAN, "read"))):
    """Phương án dùng tồn kho của các đơn hàng, chờ duyệt trước. Lọc `status`, `company_id`, `search` (mã phương án, mã đơn,
    khách, mã hàng)."""
    q = apply_scope(db.query(StockPlan), StockPlan, PLAN, user, get_perm_profile(db, user))
    p = request.query_params
    for k in ("status", "company_id"):
        if (p.get(k) or "").isdigit():
            q = q.filter(getattr(StockPlan, k) == int(p[k]))
    if p.get("search"):
        like = f"%{p['search'].strip()}%"
        q = q.filter(or_(StockPlan.code.like(like), StockPlan.sales_order_code.like(like), StockPlan.customer_name.like(like),
                         StockPlan.id.in_(db.query(StockPlanLine.plan_id).filter(StockPlanLine.product_code.like(like)))))
    total = q.count()
    rank = case(*[(StockPlan.status == int(k), i) for k, i in STOCK_PLAN_STATUS_RANK.items()], else_=99)
    sorts = {"code": StockPlan.code, "sales_order_code": StockPlan.sales_order_code, "customer_name": StockPlan.customer_name,
             "status": rank, "requested_at": StockPlan.requested_at, "decided_at": StockPlan.decided_at}
    key = p.get("sort_by") or ""
    order = build_blank_last_order(sorts[key], p.get("sort_dir") or "asc") if key in sorts else [rank.asc()]
    rows = q.order_by(*order, StockPlan.id.desc()).offset(pg["offset"]).limit(pg["limit"]).all()
    return success({"total": total, "items": plans.serialize(db, rows, user)})


@plan_router.get("/{plan_id}")
def get_stock_plan(plan_id: int, db: Session = Depends(get_db), user=Depends(require(PLAN, "read"))):
    """Một phương án kèm các lô lấy hàng và `problems` (lô hết hạn, kho không còn đủ). 404 khi ngoài phạm vi."""
    return success(plans.serialize(db, [_load_plan(db, plan_id, user)], user, with_lines=True)[0])


@plan_router.get("/{plan_id}/pick-options")
def get_stock_plan_pick_options(plan_id: int, db: Session = Depends(get_db), user=Depends(require(PLAN, "approve"))):
    """Các lô / kho điều phối chọn thay được cho từng mã của phương án."""
    return success(plans.list_pick_options(db, _load_plan(db, plan_id, user, "approve")))


@plan_router.get("/{plan_id}/decisions")
def get_stock_plan_decisions(plan_id: int, db: Session = Depends(get_db), user=Depends(require(PLAN, "read"))):
    """Sổ vết quyết định: gửi, duyệt, trả lại kèm lý do, xuất kho."""
    from app.modules.decision_log.service import list_decisions

    plan = _load_plan(db, plan_id, user)
    return success(list_decisions(db, PLAN, plan.id))


@plan_router.post("/{plan_id}/approve")
def approve_stock_plan(plan_id: int, body: StockPlanApproveIn, db: Session = Depends(get_db),
                       user=Depends(require(PLAN, "approve"))):
    """Điều phối sản xuất duyệt, kèm đổi lô / kho giao nếu cần. 403 khi tự duyệt phương án mình gửi; 409 khi lô hết hạn hoặc
    kho không còn đủ; 422 khi tổng các lô khác số Kinh doanh đã chọn."""
    plan = _load_plan(db, plan_id, user, "approve")
    plans.approve(db, plan, body, user)
    return _done(db, plan, user, "approve", f"Duyệt phương án {plan.code} cho đơn {plan.sales_order_code}", "Đã duyệt phương án")


@plan_router.post("/{plan_id}/return")
def return_stock_plan(plan_id: int, body: StockPlanReasonIn, db: Session = Depends(get_db),
                      user=Depends(require(PLAN, "approve"))):
    """Trả lại Kinh doanh chọn lại, kể cả khi đã duyệt (chưa xuất kho). Nhả hàng đang giữ. 409 khi đã xuất kho."""
    plan = _load_plan(db, plan_id, user, "approve")
    plans.return_to_sales(db, plan, body.reason, user)
    return _done(db, plan, user, "return", f"Trả lại phương án {plan.code}: {body.reason}", "Đã trả lại Kinh doanh")


@plan_router.post("/{plan_id}/transfer")
def transfer_stock_plan(plan_id: int, db: Session = Depends(get_db), user=Depends(require(PLAN, "write"))):
    """Luân chuyển hàng về kho giao (phương án đã duyệt). Hàng vẫn giữ cho đơn ở kho mới."""
    plan = _load_plan(db, plan_id, user, "write")
    moved = plans.transfer(db, plan, user)
    return _done(db, plan, user, "transfer_stock", f"Luân chuyển {moved} dòng về kho giao theo {plan.code}",
                 "Đã luân chuyển về kho giao")


@plan_router.post("/{plan_id}/issue")
def issue_stock_plan(plan_id: int, db: Session = Depends(get_db), user=Depends(require(PLAN, "write"))):
    """Xuất kho giao khách: trừ tồn đúng lô, cộng SL đã giao lên đơn hàng. 409 khi chưa luân chuyển về kho giao."""
    plan = _load_plan(db, plan_id, user, "write")
    plans.issue(db, plan, user)
    return _done(db, plan, user, "issue_stock", f"Xuất kho theo {plan.code} cho đơn {plan.sales_order_code}", "Đã xuất kho")

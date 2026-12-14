"""Báo cáo của Kho sản xuất (bao-CR-810, bước L7) — thiết kế ở `doc/erp/kho/tai-lieu-ky-thuat/02-bao-cao-va-bo-loc.md`.

Mỗi báo cáo khai một `ReportDef`: mã, tên, các ô lọc (giao diện dựng ô lọc theo đây) và một hàm dựng dữ liệu trả về các cột và
các dòng. Đường API chung (`report_controller.py`) lo phân quyền, che tiền, xếp, phân trang và xuất Excel, nên mọi báo cáo theo cùng
một luật:

- Phạm vi theo pháp nhân của khóa `stock` (dòng nào ngoài phạm vi thì không có mặt).
- Cột tiền (`money=True`) chỉ có khi người xem giữ `stock_value.read`; dòng của công ty ngoài phạm vi `stock_value` thì ô tiền để
  trống.
- Ô lọc Kho chọn được kho tổng: báo cáo cộng mọi kho con. Thương hiệu `0` là hàng chưa có thương hiệu.

Báo cáo đã có màn riêng: KB01 (Tồn kho), KB04 (Danh sách phiếu). Đợt sau: KB09 (giữ hàng), KB10 (hao hụt), KB11 (đối chiếu).
"""
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from typing import Callable

from fastapi import HTTPException
from sqlalchemy import case, func, or_
from sqlalchemy.orm import Session

from app.core import app_settings
from app.core.product_codes import STOCK_CONDITION_LABELS, StockCondition
from app.core.scoping import scope_condition
from app.core.stock_codes import STOCK_DOC_TYPE_LABELS, StockDocStatus, StockReportGroup, WarehouseType
from app.core.vn_time import vn_today
from app.modules.catalog.model import Warehouse
from app.modules.catalog.warehouse_rules import get_descendant_ids
from app.modules.company.model import Company
from app.modules.product.model import Product, ProductBrand
from app.modules.supplier.model import Supplier

from .model import StockBalance, StockDoc, StockDocLine, StockLedger, StockLevel, StockLot, StockReason
from .reason_seed import REASON_OPENING, REASON_PURCHASE
from .receipt_brand import NO_BRAND_LABEL

ZERO = Decimal("0")
MAX_REPORT_ROWS = 50000
_CONDITION_LABELS = {int(k): v for k, v in STOCK_CONDITION_LABELS.items()}
_DOC_TYPE_LABELS = {int(k): v for k, v in STOCK_DOC_TYPE_LABELS.items()}
PURCHASE_REASONS = (REASON_PURCHASE, "NHAP_MUA_NB")
PRODUCTION_ISSUE_REASONS = ("XUAT_SX",)


# ── Khai báo ─────────────────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Filter:
    key: str
    label: str
    type: str                     # date_from · date_to · warehouse · warehouse_group · brand · product · company · supplier · condition · doc_type
    required: bool = False        # · reason · item_group · select · bool · number · text
    default: object = None
    options: tuple = ()           # ((giá trị, nhãn), ...) cho kiểu select

    def as_dict(self) -> dict:
        out = {"key": self.key, "label": self.label, "type": self.type, "required": self.required}
        if self.default is not None:
            out["default"] = self.default() if callable(self.default) else self.default
        if self.options:
            out["options"] = [{"value": v, "label": lb} for v, lb in self.options]
        return out


@dataclass(frozen=True)
class Column:
    key: str
    label: str
    kind: str = "text"            # text · qty · money · price · int · date · percent · bool · doc · days · breakdown
    sortable: bool = True
    money: bool = False           # cột tiền: chỉ người có stock_value.read

    def as_dict(self) -> dict:
        return {"key": self.key, "label": self.label, "kind": self.kind, "sortable": self.sortable and self.kind != "breakdown"}


@dataclass
class ReportResult:
    columns: list[Column]
    rows: list[dict]
    summary: dict | None = None
    notes: list[str] = field(default_factory=list)
    default_sort: tuple[str, str] | None = None     # (cột, asc|desc) khi người xem chưa bấm xếp


@dataclass(frozen=True)
class ReportDef:
    code: str
    title: str
    description: str
    filters: tuple[Filter, ...]
    build: Callable[["ReportContext"], ReportResult]

    def as_dict(self) -> dict:
        return {"code": self.code, "title": self.title, "description": self.description,
                "filters": [f.as_dict() for f in self.filters]}


@dataclass
class ReportContext:
    db: Session
    user: object
    profile: dict
    params: dict                  # giá trị lọc đã đọc theo kiểu
    can_value: bool               # có stock_value.read ở ít nhất một công ty

    def stock_cond(self, model):
        return scope_condition(model, "stock", self.user, self.profile, "read")

    def value_companies(self, model) -> set[int] | None:
        """Công ty mà người xem được thấy tiền, đo trên bảng `model`. None là mọi công ty."""
        if not self.can_value:
            return set()
        cond = scope_condition(model, "stock_value", self.user, self.profile, "read")
        if cond is None:
            return None
        return {c for (c,) in self.db.query(model.company_id).filter(cond).distinct().all()}


def _first_of_month() -> str:
    return vn_today().replace(day=1).isoformat()


def _today() -> str:
    return vn_today().isoformat()


def _only_own_like(profile: dict, entity: str) -> bool:
    """Mọi grant đọc `entity` đều tính như *của mình* (kho được giao làm thủ kho)."""
    from app.modules.catalog.warehouse_rules import OWN_LIKE_SCOPES

    scopes = {g["perms"][entity].get("scope", "all") for g in profile.get("grants", [])
              if (g["perms"].get(entity) or {}).get("read")}
    return bool(scopes) and scopes <= OWN_LIKE_SCOPES


def _scoped(query, ctx: ReportContext, model):
    cond = ctx.stock_cond(model)
    return query if cond is None else query.filter(cond)


def _mask(rows: list[dict], allowed: set[int] | None, money_keys: tuple[str, ...]) -> None:
    """Bỏ trống ô tiền của dòng thuộc công ty ngoài phạm vi stock_value."""
    if allowed is None:
        return
    for row in rows:
        if row.get("company_id") not in allowed:
            for key in money_keys:
                row[key] = None


def _names(db: Session, model, ids, column: str = "name") -> dict:
    ids = {i for i in ids if i}
    if not ids:
        return {}
    return dict(db.query(model.id, getattr(model, column)).filter(model.id.in_(ids)).all())


def _products(db: Session, ids) -> dict[int, Product]:
    ids = {i for i in ids if i}
    return {p.id: p for p in db.query(Product).filter(Product.id.in_(ids)).all()} if ids else {}


def _warehouse_ids(ctx: ReportContext) -> list[int] | None:
    wid = ctx.params.get("warehouse_id")
    return get_descendant_ids(ctx.db, wid) if wid else None


def _key_filters(ctx: ReportContext, model) -> list:
    """Lọc theo kho (gồm kho con), mã, thương hiệu, tình trạng: các thông tin tách dòng tồn."""
    out = []
    wids = _warehouse_ids(ctx)
    if wids is not None:
        out.append(model.warehouse_id.in_(wids))
    if ctx.params.get("product_id"):
        out.append(model.product_id == ctx.params["product_id"])
    brand = ctx.params.get("brand_id")
    if brand is not None:
        out.append(model.brand_id.is_(None) if brand == 0 else model.brand_id == brand)
    if ctx.params.get("item_group"):
        out.append(model.product_id.in_(ctx.db.query(Product.id).filter(Product.item_group == ctx.params["item_group"])))
    return out


def _date_range(ctx: ReportContext) -> tuple[date, date]:
    start, end = ctx.params.get("date_from"), ctx.params.get("date_to") or vn_today()
    if start and end < start:
        raise HTTPException(400, "Đến ngày phải sau từ ngày")
    return start, end


def _brand_label(brand_names: dict, brand_id) -> str:
    return brand_names.get(brand_id, "") if brand_id else NO_BRAND_LABEL


# ── KB02 Sổ giao dịch ────────────────────────────────────────────────────────────────────────────────

def build_ledger(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    start, end = _date_range(ctx)
    keys = _key_filters(ctx, StockLedger)
    if ctx.params.get("condition"):
        keys.append(StockLedger.condition == ctx.params["condition"])
    base = _scoped(db.query(StockLedger), ctx, StockLedger).filter(*keys)
    key_cols = (StockLedger.company_id, StockLedger.warehouse_id, StockLedger.product_id, StockLedger.brand_id,
                StockLedger.condition, StockLedger.lot_id, StockLedger.owner_type, StockLedger.owner_id)
    opening = {tuple(r[:8]): Decimal(str(r[8] or 0)) for r in
               base.with_entities(*key_cols, func.sum(StockLedger.qty)).filter(StockLedger.doc_date < start)
               .group_by(*key_cols).all()}
    rows = (base.filter(StockLedger.doc_date >= start, StockLedger.doc_date <= end)
            .order_by(StockLedger.doc_date, StockLedger.posted_at, StockLedger.id).all())
    if len(rows) > MAX_REPORT_ROWS:
        raise HTTPException(400, f"Khoảng xem có {len(rows)} dòng sổ, quá {MAX_REPORT_ROWS}: lọc hẹp lại (kho, mã, ngày)")
    docs = {d.id: d for d in db.query(StockDoc).filter(StockDoc.id.in_({r.doc_id for r in rows})).all()} if rows else {}
    reasons = _names(db, StockReason, {r.reason_id for r in rows})
    warehouses = _names(db, Warehouse, {r.warehouse_id for r in rows})
    brands = _names(db, ProductBrand, {r.brand_id for r in rows})
    lots = _names(db, StockLot, {r.lot_id for r in rows}, "lot_no")
    products = _products(db, {r.product_id for r in rows})
    from .doc_service import _user_names
    people = _user_names(db, {d.posted_by for d in docs.values()})
    running = dict(opening)
    keyword = (ctx.params.get("q") or "").strip().casefold()
    out = []
    for r in rows:
        key = (r.company_id, r.warehouse_id, r.product_id, r.brand_id, r.condition, r.lot_id, r.owner_type, r.owner_id)
        running[key] = running.get(key, ZERO) + Decimal(str(r.qty))
        doc = docs.get(r.doc_id)
        if ctx.params.get("doc_type") and r.doc_type != ctx.params["doc_type"]:
            continue
        if ctx.params.get("reason_id") and r.reason_id != ctx.params["reason_id"]:
            continue
        doc_no = (doc.doc_no or doc.code) if doc else ""
        if keyword and keyword not in doc_no.casefold() and keyword not in ((doc.source_code if doc else "") or "").casefold():
            continue
        product = products.get(r.product_id)
        out.append({
            "id": r.id, "company_id": r.company_id, "doc_id": r.doc_id, "doc_date": r.doc_date, "doc_no": doc_no,
            "doc_type_label": _DOC_TYPE_LABELS.get(int(r.doc_type), "") + (" (phiếu hủy)" if r.is_reversal else ""),
            "is_reversal": bool(r.is_reversal),
            "reason_name": reasons.get(r.reason_id, ""), "warehouse_name": warehouses.get(r.warehouse_id, ""),
            "brand_name": _brand_label(brands, r.brand_id), "product_code": r.product_code,
            "product_name": product.name if product else "", "condition_label": _CONDITION_LABELS.get(int(r.condition), ""),
            "lot_no": lots.get(r.lot_id, ""), "qty": r.qty, "balance_after": running[key], "unit_cost": r.unit_cost,
            "amount": r.amount, "source_code": doc.source_code if doc else "",
            "posted_by_name": people.get(doc.posted_by, "") if doc and doc.posted_by else "",
        })
    _mask(out, ctx.value_companies(StockLedger), ("unit_cost", "amount"))
    columns = [Column("doc_date", "Ngày", "date"), Column("doc_no", "Số phiếu", "doc"), Column("doc_type_label", "Loại phiếu"),
               Column("reason_name", "Loại nhập xuất"), Column("warehouse_name", "Kho"), Column("brand_name", "Thương hiệu"),
               Column("product_code", "Mã"), Column("product_name", "Tên hàng"), Column("condition_label", "Tình trạng"),
               Column("lot_no", "Lô"), Column("qty", "Số lượng (+ vào, − ra)", "qty"),
               Column("balance_after", "Tồn sau giao dịch", "qty", sortable=False), Column("unit_cost", "Đơn giá", "price", money=True),
               Column("amount", "Thành tiền", "money", money=True), Column("source_code", "Chứng từ gốc"),
               Column("posted_by_name", "Người xác nhận")]
    return ReportResult(columns, out, notes=["Tồn sau giao dịch tính riêng cho từng dòng tồn (kho, thương hiệu, mã, tình trạng, lô)."])


# ── KB03 Xuất nhập tồn theo kỳ ───────────────────────────────────────────────────────────────────────

_XNT_PARTS = ("opening", "in_purchase", "in_other", "out_production", "out_other", "loss", "transfer_in", "transfer_out",
              "adjust", "closing")


def build_movement(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    start, end = _date_range(ctx)
    by_product = ctx.params.get("group_by") == "product"
    condition = ctx.params.get("condition_view") or "1"
    keys = _key_filters(ctx, StockLedger)
    if condition != "all":
        keys.append(StockLedger.condition == int(condition))
    reasons = {r.id: r for r in db.query(StockReason).all()}
    period = case((StockLedger.doc_date < start, "before"), else_="in")
    group_cols = [StockLedger.company_id, StockLedger.warehouse_id, StockLedger.brand_id, StockLedger.product_id,
                  StockLedger.condition, StockLedger.reason_id, StockLedger.is_transfer_leg, period,
                  case((StockLedger.qty > 0, 1), (StockLedger.qty < 0, -1), else_=0)]
    agg = (_scoped(db.query(*group_cols, func.sum(StockLedger.qty), func.sum(StockLedger.amount)), ctx, StockLedger)
           .filter(*keys, StockLedger.doc_date <= end).group_by(*group_cols).all())
    allowed = ctx.value_companies(StockLedger)
    table: dict[tuple, dict] = {}
    for company, wid, brand, pid, cond, rid, is_transfer, per, sign, qty, amount in agg:
        key = (pid, brand if not by_product else None, wid if not by_product else None,
               cond if condition == "all" else None)
        row = table.setdefault(key, {"qty": defaultdict(lambda: ZERO), "value": defaultdict(lambda: ZERO), "companies": set()})
        row["companies"].add(company)
        qty, amount = Decimal(str(qty or 0)), Decimal(str(amount or 0))
        reason = reasons.get(rid)
        code = reason.code if reason else ""
        group = int(reason.report_group) if reason else 0
        if per == "before" or code == REASON_OPENING:
            part = "opening"
        elif is_transfer:
            part = "transfer_in" if sign > 0 else "transfer_out"
        elif group == int(StockReportGroup.RECEIPT):
            part = "in_purchase" if code in PURCHASE_REASONS else "in_other"
        elif group == int(StockReportGroup.ISSUE):
            part = "out_production" if code in PRODUCTION_ISSUE_REASONS else "out_other"
            if reason is not None and reason.is_loss:
                row["qty"]["loss"] -= qty
                row["value"]["loss"] -= amount
        else:
            part = "adjust"
        sign_out = -1 if part in ("out_production", "out_other", "transfer_out") else 1
        row["qty"][part] += qty * sign_out
        row["value"][part] += amount * sign_out
    products = _products(db, {k[0] for k in table})
    warehouses = _names(db, Warehouse, {k[2] for k in table})
    brands = _names(db, ProductBrand, {k[1] for k in table})
    out = []
    for (pid, brand, wid, cond), data in table.items():
        q, v = data["qty"], data["value"]
        for side in (q, v):
            side["closing"] = (side["opening"] + side["in_purchase"] + side["in_other"] - side["out_production"]
                               - side["out_other"] + side["transfer_in"] - side["transfer_out"] + side["adjust"])
        if all(q[p] == 0 for p in _XNT_PARTS) and all(v[p] == 0 for p in _XNT_PARTS):
            continue
        product = products.get(pid)
        row = {"product_code": product.code if product else "", "product_name": product.name if product else "",
               "item_group": product.item_group if product else "", "warehouse_name": warehouses.get(wid, "") if wid else "",
               "brand_name": "" if by_product else _brand_label(brands, brand),
               "condition_label": _CONDITION_LABELS.get(int(cond), "") if cond else "",
               "company_id": next(iter(data["companies"])) if len(data["companies"]) == 1 else None}
        for part in _XNT_PARTS:
            row[f"{part}_qty"] = q[part]
            row[f"{part}_value"] = v[part]
        out.append(row)
    #  Dòng gộp nhiều công ty (company_id None) mà người xem không thấy giá mọi công ty: để trống tiền cả dòng.
    _mask(out, allowed, tuple(f"{p}_value" for p in _XNT_PARTS))
    labels = {"opening": "Đầu kỳ", "in_purchase": "Nhập mua", "in_other": "Nhập khác", "out_production": "Xuất cho sản xuất",
              "out_other": "Xuất khác", "loss": "Trong đó hao hụt", "transfer_in": "Chuyển đến", "transfer_out": "Chuyển đi",
              "adjust": "Điều chỉnh", "closing": "Cuối kỳ"}
    columns = [Column("product_code", "Mã"), Column("product_name", "Tên hàng"), Column("item_group", "Phân loại")]
    if not by_product:
        columns += [Column("warehouse_name", "Kho"), Column("brand_name", "Thương hiệu")]
    if condition == "all":
        columns.append(Column("condition_label", "Tình trạng"))
    for part in _XNT_PARTS:
        columns.append(Column(f"{part}_qty", f"{labels[part]} (SL)", "qty"))
        columns.append(Column(f"{part}_value", f"{labels[part]} (giá trị)", "money", money=True))
    notes = ["Phiếu nhập tồn ban đầu có ngày trong kỳ tính vào cột đầu kỳ.",
             "Giá trị theo kỳ có thể lệch nhẹ khi có phiếu ghi lùi ngày; số lượng luôn đúng."]
    if by_product:
        notes.append("Xem gộp theo mã: chuyển giữa các kho trong phạm vi xem ra vào bằng nhau.")
    return ReportResult(columns, out, notes=notes, default_sort=("product_code", "asc"))


# ── KB05 Tồn theo lô và hạn dùng ─────────────────────────────────────────────────────────────────────

def build_lots(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    query = (_scoped(db.query(StockBalance, StockLot).join(StockLot, StockLot.id == StockBalance.lot_id), ctx, StockBalance)
             .filter(*_key_filters(ctx, StockBalance), StockBalance.qty > 0))
    today = vn_today()
    if ctx.params.get("expiring_days") is not None:
        query = query.filter(StockLot.exp_date.isnot(None), StockLot.exp_date <= today + timedelta(days=ctx.params["expiring_days"]))
    if ctx.params.get("expired"):
        query = query.filter(StockLot.exp_date.isnot(None), StockLot.exp_date < today)
    if ctx.params.get("unusable"):
        query = query.filter(StockLot.is_usable.is_(False))
    pairs = query.all()
    products = _products(db, {b.product_id for b, _ in pairs})
    warehouses = _names(db, Warehouse, {b.warehouse_id for b, _ in pairs})
    brands = _names(db, ProductBrand, {b.brand_id for b, _ in pairs})
    suppliers = _names(db, Supplier, {lot.supplier_id for _, lot in pairs})
    out = []
    for b, lot in pairs:
        product = products.get(b.product_id)
        out.append({"company_id": b.company_id, "product_code": b.product_code, "product_name": product.name if product else "",
                    "lot_no": lot.lot_no, "maker": suppliers.get(lot.supplier_id, ""), "mfg_date": lot.mfg_date,
                    "exp_date": lot.exp_date, "days_left": (lot.exp_date - today).days if lot.exp_date else None,
                    "warehouse_name": warehouses.get(b.warehouse_id, ""), "brand_name": _brand_label(brands, b.brand_id),
                    "condition_label": _CONDITION_LABELS.get(int(b.condition), ""), "qty": b.qty, "value": b.value,
                    "is_usable": lot.is_usable})
    _mask(out, ctx.value_companies(StockBalance), ("value",))
    columns = [Column("product_code", "Mã"), Column("product_name", "Tên hàng"), Column("lot_no", "Số lô"),
               Column("maker", "Nơi làm"), Column("mfg_date", "Ngày sản xuất", "date"), Column("exp_date", "Hạn dùng", "date"),
               Column("days_left", "Còn bao nhiêu ngày", "days"), Column("warehouse_name", "Kho"), Column("brand_name", "Thương hiệu"),
               Column("condition_label", "Tình trạng"), Column("qty", "Tồn", "qty"), Column("value", "Giá trị", "money", money=True),
               Column("is_usable", "Lô dùng được", "bool")]
    notes = [] if out else ["Chưa có hàng theo lô. Vật tư bao bì không theo lô; báo cáo này dùng cho nguyên liệu, bán thành phẩm."]
    return ReportResult(columns, out, notes=notes, default_sort=("exp_date", "asc"))


# ── KB06 Tồn dưới mức tối thiểu và đề xuất đặt ───────────────────────────────────────────────────────

def _on_order(db: Session, pairs: set[tuple[str, str]]) -> dict[tuple[str, str], Decimal]:
    """Số chưa nhận của các dòng đơn mua hàng còn hiệu lực, theo (mã kho, mã hàng)."""
    from app.modules.purchase_order.model import POItem, PurchaseOrder

    if not pairs:
        return {}
    codes = {c for _, c in pairs}
    rows = (db.query(POItem.warehouse_code, POItem.product_code, func.sum(POItem.qty_remaining))
            .join(PurchaseOrder, PurchaseOrder.id == POItem.po_id)
            .filter(POItem.product_code.in_(codes), POItem.qty_remaining > 0,
                    PurchaseOrder.status.notin_(("draft", "cancelled", "completed", "rejected")),
                    POItem.progress_status.notin_(("cancelled", "completed", "paused")))
            .group_by(POItem.warehouse_code, POItem.product_code).all())
    return {(w or "", c): Decimal(str(q or 0)) for w, c, q in rows}


def build_reorder(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    levels = db.query(StockLevel).filter(*_key_filters(ctx, StockLevel))
    if _only_own_like(ctx.profile, "stock"):
        #  Bản rà cụm b lượt 2 N1: người chỉ có phạm vi *của mình* chỉ thấy mức tối thiểu của kho mình (bảng mức không có công ty).
        from app.modules.catalog.warehouse_rules import keeper_scope_cond

        levels = levels.filter(keeper_scope_cond(StockLevel, ctx.user.id, db=db))
    if ctx.params.get("supplier_id"):
        levels = levels.filter(StockLevel.supplier_id == ctx.params["supplier_id"])
    levels = levels.all()
    if not levels:
        return ReportResult(_reorder_columns(), [], notes=["Chưa khai mức tồn tối thiểu cho kho, mã nào."])
    stock = defaultdict(lambda: ZERO)
    stock_query = _scoped(db.query(StockBalance.warehouse_id, StockBalance.product_id, StockBalance.brand_id,
                                   func.sum(StockBalance.qty)), ctx, StockBalance)
    for wid, pid, brand, qty in (stock_query.filter(StockBalance.condition == int(StockCondition.NORMAL),
                                                    StockBalance.owner_type == 1,
                                                    StockBalance.product_id.in_({lv.product_id for lv in levels}))
                                 .group_by(StockBalance.warehouse_id, StockBalance.product_id, StockBalance.brand_id).all()):
        stock[(wid, pid, brand)] += Decimal(str(qty or 0))
    warehouses = {w.id: w for w in db.query(Warehouse).filter(Warehouse.id.in_({lv.warehouse_id for lv in levels})).all()}
    on_order = _on_order(db, {(warehouses[lv.warehouse_id].code, lv.product_code) for lv in levels if lv.warehouse_id in warehouses})
    branded = {(lv.warehouse_id, lv.product_id) for lv in levels if lv.brand_id is not None}
    products = _products(db, {lv.product_id for lv in levels})
    brands = _names(db, ProductBrand, {lv.brand_id for lv in levels})
    suppliers = _names(db, Supplier, {lv.supplier_id for lv in levels})
    out = []
    for lv in levels:
        if lv.brand_id is not None:
            have = stock.get((lv.warehouse_id, lv.product_id, lv.brand_id), ZERO)
        else:
            #  Mức chung: cộng mọi thương hiệu trừ các thương hiệu đã có mức riêng ở kho + mã này (quy ước 14).
            own = {lv2.brand_id for lv2 in levels if (lv2.warehouse_id, lv2.product_id) == (lv.warehouse_id, lv.product_id)
                   and lv2.brand_id is not None}
            have = sum((q for (w, p, b), q in stock.items() if w == lv.warehouse_id and p == lv.product_id and b not in own), ZERO)
        warehouse = warehouses.get(lv.warehouse_id)
        ordering = on_order.get((warehouse.code if warehouse else "", lv.product_code), ZERO) \
            if (lv.warehouse_id, lv.product_id) not in branded or lv.brand_id is None else ZERO
        gap = Decimal(str(lv.min_qty)) - have - ordering
        moq = Decimal(str(lv.moq or 0))
        if gap <= 0:
            suggest = ZERO
        elif moq > 0:
            suggest = (-(-gap // moq)) * moq
        else:
            suggest = gap
        if ctx.params.get("only_need", True) and suggest <= 0:
            continue
        product = products.get(lv.product_id)
        if ctx.params.get("item_group") and (not product or product.item_group != ctx.params["item_group"]):
            continue
        out.append({"warehouse_name": warehouse.name if warehouse else "", "product_code": lv.product_code,
                    "product_name": product.name if product else "", "brand_name": brands.get(lv.brand_id, "Mọi thương hiệu")
                    if lv.brand_id else "Mọi thương hiệu", "stock_qty": have, "on_order": ordering, "min_qty": lv.min_qty,
                    "moq": lv.moq, "suggest": suggest, "supplier_name": suppliers.get(lv.supplier_id, "")})
    return ReportResult(_reorder_columns(), out, default_sort=("suggest", "desc"),
                        notes=["Đề xuất đặt = làm tròn lên (mức tối thiểu − tồn dùng được − đang đặt chưa về) theo lượng đặt tối thiểu."])


def _reorder_columns() -> list[Column]:
    return [Column("warehouse_name", "Kho"), Column("product_code", "Mã"), Column("product_name", "Tên hàng"),
            Column("brand_name", "Thương hiệu"), Column("stock_qty", "Tồn dùng được", "qty"),
            Column("on_order", "Đang đặt chưa về", "qty"), Column("min_qty", "Mức tối thiểu", "qty"),
            Column("moq", "Lượng đặt tối thiểu", "qty"), Column("suggest", "Đề xuất đặt", "qty"),
            Column("supplier_name", "Nhà cung cấp phụ trách")]


# ── KB07 Tuổi tồn và chi phí lưu kho ─────────────────────────────────────────────────────────────────

AGE_GROUPS = (("moving", "Đang luân chuyển"), ("slow", "Chậm"), ("dead", "Không động"))


def build_aging(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    slow_days = int(app_settings.get("stock_age_slow_days") or 90)
    dead_days = int(app_settings.get("stock_age_dead_days") or 180)
    try:
        pct = Decimal(str(app_settings.get("stock_storage_cost_pct") or "0").replace(",", "."))
    except ArithmeticError:
        pct = ZERO
    rows = (_scoped(db.query(StockBalance), ctx, StockBalance)
            .filter(*_key_filters(ctx, StockBalance), StockBalance.qty > 0).all())
    today = vn_today()
    products = _products(db, {b.product_id for b in rows})
    warehouses = _names(db, Warehouse, {b.warehouse_id for b in rows})
    brands = _names(db, ProductBrand, {b.brand_id for b in rows})
    labels = dict(AGE_GROUPS)
    out = []
    for b in rows:
        days_in = (today - b.last_in_date).days if b.last_in_date else None
        days_out = (today - b.last_out_date).days if b.last_out_date else None
        idle = min(d for d in (days_in, days_out) if d is not None) if (days_in is not None or days_out is not None) else None
        group = "moving" if idle is None or idle < slow_days else "slow" if idle < dead_days else "dead"
        if ctx.params.get("age_group") and ctx.params["age_group"] != group:
            continue
        months = Decimal(days_in or 0) / Decimal(30)
        out.append({"company_id": b.company_id, "warehouse_name": warehouses.get(b.warehouse_id, ""),
                    "brand_name": _brand_label(brands, b.brand_id), "product_code": b.product_code,
                    "product_name": products[b.product_id].name if b.product_id in products else "",
                    "condition_label": _CONDITION_LABELS.get(int(b.condition), ""), "qty": b.qty, "value": b.value,
                    "days_since_in": days_in, "days_since_out": days_out, "age_group": labels[group],
                    "storage_cost": (Decimal(str(b.value)) * pct / 100 * months).quantize(Decimal("0.01"))})
    _mask(out, ctx.value_companies(StockBalance), ("value", "storage_cost"))
    columns = [Column("warehouse_name", "Kho"), Column("brand_name", "Thương hiệu"), Column("product_code", "Mã"),
               Column("product_name", "Tên hàng"), Column("condition_label", "Tình trạng"), Column("qty", "Tồn", "qty"),
               Column("value", "Giá trị", "money", money=True), Column("days_since_in", "Ngày từ lần nhập cuối", "days"),
               Column("days_since_out", "Ngày từ lần xuất cuối", "days"), Column("age_group", "Nhóm"),
               Column("storage_cost", "Chi phí lưu kho ước tính", "money", money=True)]
    notes = [f"Chậm: không nhập, xuất từ {slow_days} ngày; không động: từ {dead_days} ngày (đổi ở cấu hình hệ thống).",
             f"Chi phí lưu kho ước tính = giá trị × {pct}% mỗi tháng × số tháng từ lần nhập cuối; chỉ để xem, không trừ vào giá trị tồn."]
    return ReportResult(columns, out, notes=notes, default_sort=("days_since_in", "desc"))


# ── KB08 Tồn tại nơi gia công ────────────────────────────────────────────────────────────────────────

def build_processor_stock(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    wh_query = db.query(Warehouse).filter(Warehouse.warehouse_type == int(WarehouseType.PROCESSOR))
    if ctx.params.get("supplier_id"):
        wh_query = wh_query.filter(Warehouse.supplier_id == ctx.params["supplier_id"])
    warehouses = {w.id: w for w in wh_query.all()}
    query = (_scoped(db.query(StockBalance), ctx, StockBalance)
             .filter(*_key_filters(ctx, StockBalance), StockBalance.warehouse_id.in_(set(warehouses) or {0}), StockBalance.qty > 0))
    if ctx.params.get("owner_type"):
        query = query.filter(StockBalance.owner_type == ctx.params["owner_type"])
    by_product = ctx.params.get("group_by") == "product"
    suppliers = _names(db, Supplier, {w.supplier_id for w in warehouses.values()})
    table: dict[tuple, dict] = {}
    for b in query.all():
        wh = warehouses[b.warehouse_id]
        key = (b.product_id, b.brand_id) if by_product else (wh.id, b.product_id, b.brand_id)
        row = table.setdefault(key, {"normal": ZERO, "pending": ZERO, "defect": ZERO, "value": ZERO, "where": defaultdict(lambda: ZERO),
                                     "companies": set(), "warehouse": wh, "product_id": b.product_id, "brand_id": b.brand_id})
        qty = Decimal(str(b.qty))
        cond = int(b.condition)
        if cond == int(StockCondition.NORMAL):
            row["normal"] += qty
        elif cond == int(StockCondition.PENDING_QC):
            row["pending"] += qty
        else:
            row["defect"] += qty
        row["value"] += Decimal(str(b.value))
        row["where"][suppliers.get(wh.supplier_id) or wh.name] += qty
        row["companies"].add(b.company_id)
    products = _products(db, {r["product_id"] for r in table.values()})
    brands = _names(db, ProductBrand, {r["brand_id"] for r in table.values()})
    out = []
    for row in table.values():
        product = products.get(row["product_id"])
        wh = row["warehouse"]
        out.append({"company_id": next(iter(row["companies"])) if len(row["companies"]) == 1 else None,
                    "processor": "" if by_product else suppliers.get(wh.supplier_id, ""),
                    "warehouse_name": "" if by_product else wh.name, "brand_name": _brand_label(brands, row["brand_id"]),
                    "product_code": product.code if product else "", "product_name": product.name if product else "",
                    "normal": row["normal"], "pending": row["pending"], "defect": row["defect"], "value": row["value"],
                    "breakdown": dict(row["where"]) if by_product else None})
    _mask(out, ctx.value_companies(StockBalance), ("value",))
    columns = [] if by_product else [Column("processor", "Nơi gia công"), Column("warehouse_name", "Kho")]
    columns += [Column("brand_name", "Thương hiệu"), Column("product_code", "Mã"), Column("product_name", "Tên hàng"),
                Column("normal", "Dùng được", "qty"), Column("pending", "Chờ kiểm", "qty"), Column("defect", "Lỗi, thu hồi", "qty"),
                Column("value", "Giá trị", "money", money=True)]
    if by_product:
        columns.append(Column("breakdown", "Đang nằm ở", "breakdown"))
    return ReportResult(columns, out, default_sort=("product_code", "asc"))


# ── KB12 So phiếu nhập kho với đơn mua hàng ──────────────────────────────────────────────────────────

GAP_KINDS = (("missing", "Chưa có phiếu nhập"), ("qty", "Số lượng khác"), ("price", "Giá khác"), ("deleted", "Lần giao đã bị xóa"))


def build_po_gap(ctx: ReportContext) -> ReportResult:
    from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder

    db = ctx.db
    start, end = ctx.params.get("date_from"), ctx.params.get("date_to")
    ledger_wh = {w.code: w for w in db.query(Warehouse).filter(Warehouse.uses_stock_ledger.is_(True)).all()}
    wids = _warehouse_ids(ctx)
    if wids is not None:
        ledger_wh = {c: w for c, w in ledger_wh.items() if w.id in wids}
    purchase_reason = db.query(StockReason.id).filter(StockReason.code == REASON_PURCHASE).scalar()
    lines = (_scoped(db.query(StockDocLine, StockDoc).join(StockDoc, StockDoc.id == StockDocLine.doc_id), ctx, StockDoc)
             .filter(StockDoc.reason_id == purchase_reason, StockDoc.status == int(StockDocStatus.POSTED),
                     StockDoc.reverses_doc_id.is_(None), StockDocLine.source_line_id > 0).all())
    by_delivery: dict[int, list] = defaultdict(list)
    for line, doc in lines:
        by_delivery[line.source_line_id].append((line, doc))
    deliveries = db.query(PODelivery).filter(or_(PODelivery.warehouse_code.in_(set(ledger_wh) or {""}),
                                                 PODelivery.id.in_(set(by_delivery) or {0}))).all()
    #  Hàng nhận TRƯỚC ngày tồn ban đầu của kho đã nằm trong tồn ban đầu: không coi là thiếu phiếu nhập. Kho chưa có phiếu tồn
    #  ban đầu đã xác nhận thì chưa bắt đầu dùng sổ mới, cũng bỏ qua.
    opening_reason = db.query(StockReason.id).filter(StockReason.code == REASON_OPENING).scalar()
    starts = dict(db.query(StockDoc.warehouse_id, func.min(StockDoc.doc_date))
                  .filter(StockDoc.reason_id == opening_reason, StockDoc.status == int(StockDocStatus.POSTED),
                          StockDoc.reverses_doc_id.is_(None)).group_by(StockDoc.warehouse_id).all())
    #  received_date của lần giao là chuỗi "YYYY-MM-DD" (hoặc rỗng) nên so bằng chuỗi ISO.
    start_by_code = {code: starts[w.id].isoformat() for code, w in ledger_wh.items() if starts.get(w.id)}
    deliveries = [d for d in deliveries if d.id in by_delivery or (
        start_by_code.get(d.warehouse_code) and d.received_date and d.received_date >= start_by_code[d.warehouse_code])]
    if start:
        deliveries = [d for d in deliveries if not d.received_date or d.received_date >= start.isoformat()]
    if end:
        deliveries = [d for d in deliveries if not d.received_date or d.received_date <= end.isoformat()]
    items = {i.id: i for i in db.query(POItem).filter(POItem.id.in_({d.po_item_id for d in deliveries} or {0})).all()}
    orders = {o.id: o for o in db.query(PurchaseOrder).filter(PurchaseOrder.id.in_({i.po_id for i in items.values()} or {0})).all()}
    kinds_wanted = {ctx.params["gap_kind"]} if ctx.params.get("gap_kind") else {k for k, _ in GAP_KINDS}
    labels = dict(GAP_KINDS)
    out = []
    seen = set()
    for d in deliveries:
        seen.add(d.id)
        item = items.get(d.po_item_id)
        order = orders.get(item.po_id) if item else None
        posted = by_delivery.get(d.id, [])
        if not posted and Decimal(str(d.received_qty or 0)) <= 0:
            continue
        stocked = sum((Decimal(str(ln.qty)) for ln, _ in posted), ZERO)
        received = Decimal(str(d.received_qty or 0))
        rate = Decimal(str((item.exchange_rate if item else 1) or 1))
        po_price = (Decimal(str(item.price or 0)) * rate).quantize(Decimal("0.0001")) if item else None
        doc_prices = {Decimal(str(ln.unit_cost)) for ln, _ in posted if ln.unit_cost is not None}
        kinds = []
        if not posted:
            kinds.append("missing")
        elif stocked != received:
            kinds.append("qty")
        if posted and po_price is not None and any(abs(p - po_price) > Decimal("0.5") for p in doc_prices):
            kinds.append("price")
        for kind in kinds:
            if kind not in kinds_wanted:
                continue
            out.append({"company_id": order.company_id if order else None, "po_code": order.code if order else "",
                        "product_code": item.product_code if item else "", "received_date": d.received_date,
                        "warehouse_code": d.warehouse_code, "received_qty": received, "stocked_qty": stocked,
                        "diff": received - stocked, "po_price": po_price, "doc_price": max(doc_prices) if doc_prices else None,
                        "doc_no": ", ".join(sorted({doc.doc_no or doc.code for _, doc in posted})),
                        "doc_id": posted[0][1].id if posted else None, "gap_label": labels[kind]})
    if "deleted" in kinds_wanted:
        alive = {i for (i,) in db.query(PODelivery.id).filter(PODelivery.id.in_(set(by_delivery) or {0})).all()}
        for delivery_id, posted in by_delivery.items():
            if delivery_id in alive:
                continue
            doc = posted[0][1]
            out.append({"company_id": doc.company_id, "po_code": doc.source_code, "product_code": posted[0][0].product_code,
                        "received_date": None, "warehouse_code": "", "received_qty": None,
                        "stocked_qty": sum((Decimal(str(ln.qty)) for ln, _ in posted), ZERO), "diff": None, "po_price": None,
                        "doc_price": posted[0][0].unit_cost, "doc_no": ", ".join(sorted({d.doc_no or d.code for _, d in posted})),
                        "doc_id": doc.id, "gap_label": labels["deleted"]})
    _mask(out, ctx.value_companies(StockDoc), ("po_price", "doc_price"))
    columns = [Column("gap_label", "Loại lệch"), Column("po_code", "Số đơn mua hàng"), Column("product_code", "Mã"),
               Column("received_date", "Ngày giao", "date"), Column("warehouse_code", "Kho trên đơn"),
               Column("received_qty", "Đã nhận theo đơn", "qty"), Column("stocked_qty", "Đã nhập kho", "qty"),
               Column("diff", "Lệch", "qty"), Column("po_price", "Giá theo đơn (chưa VAT)", "price", money=True),
               Column("doc_price", "Giá trên phiếu", "price", money=True), Column("doc_no", "Phiếu nhập", "doc")]
    return ReportResult(columns, out, default_sort=("received_date", "desc"),
                        notes=["Chỉ xét lần giao vào kho đã bật sổ kho sản xuất, nhận từ ngày tồn ban đầu của kho đó trở đi; hàng nhận "
                               "trước ngày đó đã nằm trong tồn ban đầu. Phiếu nhập tính loại Nhập mua đã xác nhận, chưa hủy."])


# ── KB13 Sổ tổng theo kho tổng ───────────────────────────────────────────────────────────────────────

def build_group_book(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    group_id = ctx.params.get("warehouse_id")
    if not group_id:
        raise HTTPException(400, "Chọn một kho tổng")
    group = db.query(Warehouse).filter(Warehouse.id == group_id).first()
    if group is None or not group.is_group:
        raise HTTPException(400, "Kho đã chọn không phải kho tổng")
    ids = get_descendant_ids(db, group_id)
    children = {w.id: w for w in db.query(Warehouse).filter(Warehouse.id.in_(ids), Warehouse.is_group.is_(False)).all()}
    transit = {wid for wid, w in children.items() if int(w.warehouse_type or 0) == int(WarehouseType.TRANSIT)}
    ctx_params = dict(ctx.params)
    ctx_params.pop("warehouse_id", None)
    sub = ReportContext(ctx.db, ctx.user, ctx.profile, ctx_params, ctx.can_value)
    balances = (_scoped(db.query(StockBalance), sub, StockBalance)
                .filter(*_key_filters(sub, StockBalance), StockBalance.warehouse_id.in_(set(children) or {0}),
                        StockBalance.qty != 0).all())
    today = vn_today()
    table: dict[tuple, dict] = {}
    for b in balances:
        row = table.setdefault((b.product_id, b.brand_id), {"total": ZERO, "value": ZERO, "transit": ZERO, "transit_since": None,
                                                            "where": defaultdict(lambda: ZERO), "companies": set()})
        qty = Decimal(str(b.qty))
        row["total"] += qty
        row["value"] += Decimal(str(b.value))
        row["where"][children[b.warehouse_id].name] += qty
        row["companies"].add(b.company_id)
        if b.warehouse_id in transit:
            row["transit"] += qty
            if b.last_in_date and (row["transit_since"] is None or b.last_in_date < row["transit_since"]):
                row["transit_since"] = b.last_in_date
    if ctx.params.get("only_transit"):
        table = {k: v for k, v in table.items() if v["transit"] > 0}
    products = _products(db, {k[0] for k in table})
    brands = _names(db, ProductBrand, {k[1] for k in table})
    out = []
    for (pid, brand), row in table.items():
        product = products.get(pid)
        out.append({"company_id": next(iter(row["companies"])) if len(row["companies"]) == 1 else None,
                    "group_name": group.name, "brand_name": _brand_label(brands, brand),
                    "product_code": product.code if product else "", "product_name": product.name if product else "",
                    "total": row["total"], "value": row["value"], "breakdown": dict(row["where"]), "transit": row["transit"],
                    "transit_days": (today - row["transit_since"]).days if row["transit_since"] else None})
    _mask(out, ctx.value_companies(StockBalance), ("value",))
    #  Dòng kiểm: mọi phiếu chuyển giữa các kho con trong khoảng xem phải vào bằng ra (tổng số lượng và tổng tiền bằng 0).
    start, end = ctx.params.get("date_from") or vn_today().replace(day=1), ctx.params.get("date_to") or vn_today()
    inside = db.query(StockDoc.id).filter(StockDoc.warehouse_id.in_(ids), StockDoc.to_warehouse_id.in_(ids))
    check_qty, check_amount = (db.query(func.coalesce(func.sum(StockLedger.qty), 0), func.coalesce(func.sum(StockLedger.amount), 0))
                               .filter(StockLedger.is_transfer_leg.is_(True), StockLedger.doc_id.in_(inside),
                                       StockLedger.doc_date >= start, StockLedger.doc_date <= end).one())
    ok = Decimal(str(check_qty)) == 0 and Decimal(str(check_amount)) == 0
    summary = {"label": f"Kiểm chuyển kho từ {start:%d/%m/%Y} đến {end:%d/%m/%Y}",
               "items": [{"label": "Tổng số lượng của mọi phiếu chuyển trong kho tổng (phải bằng 0)", "value": check_qty, "kind": "qty"},
                         {"label": "Kết quả", "value": "Khớp: vào bằng ra" if ok else "LỆCH: báo quản trị (lỗi phần mềm)", "kind": "text"}]}
    if ctx.can_value:
        summary["items"].insert(1, {"label": "Tổng tiền của mọi phiếu chuyển (phải bằng 0)", "value": check_amount, "kind": "money"})
    columns = [Column("group_name", "Kho tổng"), Column("brand_name", "Thương hiệu"), Column("product_code", "Mã"),
               Column("product_name", "Tên hàng"), Column("total", "Tổng", "qty"), Column("value", "Giá trị", "money", money=True),
               Column("breakdown", "Chia theo kho con", "breakdown"), Column("transit", "Đang đi đường", "qty"),
               Column("transit_days", "Số ngày ở kho trung chuyển", "days")]
    return ReportResult(columns, out, summary=summary, default_sort=("product_code", "asc"))


# ── KB14 Bảng kê gửi kế toán ─────────────────────────────────────────────────────────────────────────

def build_accounting(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    start, end = _date_range(ctx)
    query = (_scoped(db.query(StockDocLine, StockDoc).join(StockDoc, StockDoc.id == StockDocLine.doc_id), ctx, StockDoc)
             .filter(StockDoc.status.in_((int(StockDocStatus.POSTED), int(StockDocStatus.CANCELLED))),
                     StockDoc.doc_date >= start, StockDoc.doc_date <= end))
    if ctx.params.get("company_id"):
        query = query.filter(StockDoc.company_id == ctx.params["company_id"])
    wids = _warehouse_ids(ctx)
    if wids is not None:
        query = query.filter(or_(StockDoc.warehouse_id.in_(wids), StockDoc.to_warehouse_id.in_(wids)))
    if ctx.params.get("doc_type"):
        query = query.filter(StockDoc.doc_type == ctx.params["doc_type"])
    pairs = query.order_by(StockDoc.doc_date, StockDoc.doc_no, StockDocLine.line_no).all()
    if len(pairs) > MAX_REPORT_ROWS:
        raise HTTPException(400, f"Khoảng xem có {len(pairs)} dòng, quá {MAX_REPORT_ROWS}: lọc hẹp lại")
    reasons = {r.id: r for r in db.query(StockReason).all()}
    warehouses = _names(db, Warehouse, {w for _, d in pairs for w in (d.warehouse_id, d.to_warehouse_id)})
    companies = _names(db, Company, {c for _, d in pairs for c in (d.company_id, d.counter_company_id)})
    partners = _names(db, Supplier, {d.partner_id for _, d in pairs})
    products = _products(db, {ln.product_id for ln, _ in pairs})
    from app.modules.catalog.model import Unit
    units = _names(db, Unit, {ln.unit_id for ln, _ in pairs})
    origins = _names(db, StockDoc, {d.reverses_doc_id for _, d in pairs}, "doc_no")
    out = []
    for ln, d in pairs:
        reason = reasons.get(d.reason_id)
        product = products.get(ln.product_id)
        sign = -1 if d.reverses_doc_id else 1
        out.append({"company_id": d.company_id, "doc_id": d.id, "doc_date": d.doc_date, "doc_no": d.doc_no or d.code,
                    "company_name": companies.get(d.company_id, ""),
                    "doc_type_label": _DOC_TYPE_LABELS.get(int(d.doc_type), ""),
                    "reason_name": reason.name if reason else "", "account_hint": reason.account_hint if reason else "",
                    "warehouse_name": warehouses.get(d.warehouse_id, ""), "to_warehouse_name": warehouses.get(d.to_warehouse_id, ""),
                    "partner_name": partners.get(d.partner_id, ""), "counter_company": companies.get(d.counter_company_id, ""),
                    "product_code": ln.product_code, "product_name": product.name if product else "",
                    "unit_name": units.get(ln.unit_id, ""), "qty": Decimal(str(ln.qty)) * sign, "unit_cost": ln.unit_cost,
                    "amount": (Decimal(str(ln.amount)) * sign) if ln.amount is not None else None,
                    "invoice_no": d.invoice_no, "source_code": d.source_code,
                    "is_reversal": bool(d.reverses_doc_id),
                    "note": (f"Phiếu hủy của {origins.get(d.reverses_doc_id, '')}" if d.reverses_doc_id
                             else "Đã hủy" if int(d.status) == int(StockDocStatus.CANCELLED) else "")})
    _mask(out, ctx.value_companies(StockDoc), ("unit_cost", "amount"))
    columns = [Column("doc_date", "Ngày", "date"), Column("doc_no", "Số phiếu", "doc"), Column("company_name", "Công ty"),
               Column("doc_type_label", "Loại phiếu"), Column("reason_name", "Loại nhập xuất"),
               Column("account_hint", "Tài khoản gợi ý"), Column("warehouse_name", "Kho"), Column("to_warehouse_name", "Kho nhận"),
               Column("partner_name", "Nhà cung cấp, nơi gia công"), Column("counter_company", "Công ty bên kia"),
               Column("product_code", "Mã"), Column("product_name", "Tên hàng"), Column("unit_name", "Đơn vị"),
               Column("qty", "Số lượng", "qty"), Column("unit_cost", "Đơn giá", "price", money=True),
               Column("amount", "Thành tiền", "money", money=True), Column("invoice_no", "Số hóa đơn"),
               Column("source_code", "Chứng từ gốc"), Column("note", "Ghi chú")]
    return ReportResult(columns, out, default_sort=("doc_date", "asc"),
                        notes=["Phiếu hủy ghi số âm, đứng cạnh phiếu gốc đã hủy, để kế toán đối chiếu. ERP không tự ghi sổ kế toán."])


# ── Danh mục báo cáo ─────────────────────────────────────────────────────────────────────────────────

F_FROM = Filter("date_from", "Từ ngày", "date_from", required=True, default=_first_of_month)
F_FROM_OPT = Filter("date_from", "Từ ngày", "date_from")
F_TO = Filter("date_to", "Đến ngày", "date_to", default=_today)
F_TO_OPT = Filter("date_to", "Đến ngày", "date_to")
F_WH = Filter("warehouse_id", "Kho (chọn kho tổng là gộp kho con)", "warehouse")
F_BRAND = Filter("brand_id", "Thương hiệu", "brand")
F_PRODUCT = Filter("product_id", "Mã hàng", "product")
F_GROUP = Filter("item_group", "Phân loại", "item_group")
F_SUPPLIER = Filter("supplier_id", "Nhà cung cấp, nơi gia công", "supplier")

REPORTS: tuple[ReportDef, ...] = (
    ReportDef("KB02", "Sổ giao dịch", "Một mã ở một kho đã vào, ra những lần nào, mỗi lần xong còn bao nhiêu.",
              (F_FROM, F_TO, F_WH, F_PRODUCT, F_BRAND, Filter("condition", "Tình trạng", "condition"),
               Filter("doc_type", "Loại phiếu", "doc_type"), Filter("reason_id", "Loại nhập xuất", "reason"),
               Filter("q", "Số phiếu, chứng từ gốc", "text")), build_ledger),
    ReportDef("KB03", "Xuất nhập tồn theo kỳ", "Đầu kỳ, nhập, xuất, chuyển, điều chỉnh, cuối kỳ của từng mã; số lượng và giá trị.",
              (F_FROM, F_TO, F_WH, F_BRAND, F_GROUP, F_PRODUCT,
               Filter("condition_view", "Tình trạng hàng", "select", default="1",
                      options=(("1", "Dùng được"), ("4", "Chờ kiểm"), ("2", "Lỗi"), ("3", "Thu hồi"), ("all", "Tất cả, tách riêng"))),
               Filter("group_by", "Một dòng là", "select", default="detail",
                      options=(("detail", "Kho + thương hiệu + mã"), ("product", "Gộp theo mã")))), build_movement),
    ReportDef("KB05", "Tồn theo lô và hạn dùng", "Lô còn hàng, hạn dùng, lô sắp hết hạn.",
              (F_WH, F_PRODUCT, F_BRAND, Filter("expiring_days", "Hết hạn trong số ngày tới", "number"),
               Filter("expired", "Chỉ lô đã hết hạn", "bool"), Filter("unusable", "Chỉ lô không dùng được", "bool")), build_lots),
    ReportDef("KB06", "Tồn dưới mức tối thiểu và đề xuất đặt", "Mã nào dưới mức tối thiểu và nên đặt bao nhiêu.",
              (F_WH, F_SUPPLIER, F_GROUP, Filter("only_need", "Chỉ dòng cần đặt", "bool", default=True)), build_reorder),
    ReportDef("KB07", "Tuổi tồn và chi phí lưu kho", "Hàng nằm kho bao lâu, hàng chậm luân chuyển, chi phí lưu kho ước tính.",
              (F_WH, F_BRAND, F_GROUP, Filter("age_group", "Nhóm", "select", options=AGE_GROUPS)), build_aging),
    ReportDef("KB08", "Tồn tại nơi gia công", "Hàng của mình đang nằm ở các nơi gia công, theo thương hiệu.",
              (F_SUPPLIER, F_BRAND, F_PRODUCT,
               Filter("owner_type", "Chủ hàng", "select", options=((1, "Của mình"), (2, "Của khách"), (3, "Của nơi gia công"))),
               Filter("group_by", "Cách xem", "select", default="processor",
                      options=(("processor", "Theo nơi gia công"), ("product", "Theo mã")))), build_processor_stock),
    ReportDef("KB12", "So phiếu nhập kho với đơn mua hàng", "Hàng Thu mua đã nhận có được nhập đủ vào kho sản xuất chưa.",
              (Filter("gap_kind", "Loại lệch", "select", options=GAP_KINDS), F_WH, F_FROM_OPT, F_TO_OPT), build_po_gap),
    ReportDef("KB13", "Sổ tổng theo kho tổng", "Tổng các kho con, hàng đang đi đường, và dòng kiểm chuyển kho vào bằng ra.",
              (Filter("warehouse_id", "Kho tổng", "warehouse_group", required=True), F_BRAND, F_PRODUCT,
               Filter("only_transit", "Chỉ hàng đang đi đường", "bool"), F_FROM_OPT, F_TO_OPT), build_group_book),
    ReportDef("KB14", "Bảng kê gửi kế toán", "Phiếu đã xác nhận theo công ty và khoảng ngày, kèm tài khoản gợi ý; xuất Excel gửi kế toán.",
              (F_FROM, F_TO, Filter("company_id", "Công ty", "company"), F_WH, Filter("doc_type", "Loại phiếu", "doc_type")),
              build_accounting),
)
REPORTS_BY_CODE = {r.code: r for r in REPORTS}

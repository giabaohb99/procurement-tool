"""Báo cáo của Kho sản xuất (bao-CR-810, bước L7) — thiết kế ở `doc/erp/kho/tai-lieu-ky-thuat/02-bao-cao-va-bo-loc.md`.

Mỗi báo cáo khai một `ReportDef`: mã, tên, các ô lọc (giao diện dựng ô lọc theo đây) và một hàm dựng dữ liệu trả về các cột và
các dòng. Đường API chung (`report_controller.py`) lo phân quyền, che tiền, xếp, phân trang và xuất Excel, nên mọi báo cáo theo cùng
một luật:

- Phạm vi theo pháp nhân của khóa `stock` (dòng nào ngoài phạm vi thì không có mặt).
- Cột tiền (`money=True`) chỉ có khi người xem giữ `stock_value.read`; dòng của công ty ngoài phạm vi `stock_value` thì ô tiền để
  trống.
- Ô lọc Kho chọn được kho tổng: báo cáo cộng mọi kho con. Thương hiệu `0` là hàng chưa có thương hiệu.

Báo cáo đã có màn riêng: KB01 (Tồn kho), KB04 (Danh sách phiếu). Đợt sau: KB09 (giữ hàng), KB10 (hao hụt), KB11 (đối chiếu).
KB06 (Cần đặt thêm), KB15, KB16 dựng trên bảng tồn của bộ màn kho ba cấp (`stock_matrix`) để cùng số với màn Kho vật lý / Kho
tổng (plan `doc/erp/kho/plans/261216-nhap-tu-xep-kho-con-va-bao-cao/plan.md` mục 3, mục 7).
"""
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import ROUND_CEILING, Decimal
from typing import Callable

from fastapi import HTTPException
from sqlalchemy import and_, case, func, or_
from sqlalchemy.orm import Session

from app.core import app_settings
from app.core.product_codes import ITEM_ROLE_LABELS, STOCK_CONDITION_LABELS, ItemRole, StockCondition
from app.core.scoping import scope_condition
from app.core.stock_codes import (STOCK_DOC_TYPE_LABELS, StockDocStatus, StockOwner, StockReportGroup, SubWarehouseKind,
                                  WarehouseLevel, WarehouseType)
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
    hidden: bool = False          # ô ẩn: không lên khung lọc, chỉ nhận qua đường dẫn (vd lot_id từ nút G2)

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
    tiles: list[dict] = field(default_factory=list)  # ô số của khối tóm tắt (`report_charts`)
    chart: dict | None = None                        # tối đa một biểu đồ của khối tóm tắt


@dataclass(frozen=True)
class ReportDef:
    code: str
    title: str
    description: str
    filters: tuple[Filter, ...]
    build: Callable[["ReportContext"], ReportResult]
    needs_value: bool = False       # chỉ liệt kê cho người giữ `stock_value.read` (KB16)
    group: str = ""                 # nhóm trong ô chọn mẫu báo cáo, một khóa của REPORT_GROUPS
    keywords: tuple[str, ...] = ()  # chữ thêm để tìm (ô chọn mẫu tìm cả tên, mã, mô tả)

    def as_dict(self) -> dict:
        return {"code": self.code, "title": self.title, "description": self.description, "group": self.group,
                "keywords": list(self.keywords), "filters": [f.as_dict() for f in self.filters if not f.hidden]}


#  Nhóm theo mục đích của ô chọn mẫu báo cáo (plan 261219 mục 4.1), theo thứ tự hiện.
REPORT_GROUPS = (("stock", "Tồn"), ("movement", "Nhập xuất"), ("value", "Tiền"), ("control", "Kiểm soát"),
                 ("accounting", "Gửi kế toán"))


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
    if ctx.params.get("company_id") and hasattr(model, "company_id"):
        #  U3 (biên bản 261221 đánh giá bộ lọc): một kho chứa hàng nhiều công ty nên lọc theo kho không thay được lọc công ty.
        #  Chỉ thu hẹp thêm; phạm vi `stock` của người xem vẫn áp ở `_scoped`.
        out.append(model.company_id == ctx.params["company_id"])
    if ctx.params.get("product_id"):
        out.append(model.product_id == ctx.params["product_id"])
    brand = ctx.params.get("brand_id")
    if brand is not None:
        out.append(model.brand_id.is_(None) if brand == 0 else model.brand_id == brand)
    if ctx.params.get("item_group"):
        out.append(model.product_id.in_(ctx.db.query(Product.id).filter(Product.item_group == ctx.params["item_group"])))
    if ctx.params.get("item_role") is not None:
        #  Plan 261216 rút gọn kho con mục 3.6: lọc Loại mã (0 là chưa phân loại).
        out.append(model.product_id.in_(ctx.db.query(Product.id).filter(Product.item_role == int(ctx.params["item_role"]))))
    return out


def _lot_no_filter(ctx: ReportContext, model):
    """Ô *Số lô* của KB02, KB05 (hợp đồng quản theo lô đợt 1 M1): khớp một phần, không phân biệt hoa thường, `%` và `_` là chữ
    thường. Lọc trong SQL theo `lot_id`, nên hàng không lô tự rơi khỏi kết quả. Ô trống: None."""
    from .serial_lookup import _escape_like

    conds = []
    if ctx.params.get("lot_id") is not None:
        conds.append(model.lot_id == ctx.params["lot_id"])      # ô ẩn lot_id của KB02: khớp đúng một lô (nút G2)
    text = (ctx.params.get("lot_no") or "").strip()
    if text:
        pattern = f"%{_escape_like(text.casefold())}%"
        conds.append(model.lot_id.in_(ctx.db.query(StockLot.id).filter(func.lower(StockLot.lot_no).like(pattern, escape="\\"))))
    return and_(*conds) if conds else None


def item_role_label(product) -> str:
    """Nhãn Loại mã của một mã hàng (cột *Loại mã* của báo cáo); không có mã thì chuỗi rỗng."""
    return _role_label_of(product.item_role) if product is not None else ""


def _date_range(ctx: ReportContext) -> tuple[date, date]:
    start, end = ctx.params.get("date_from"), ctx.params.get("date_to") or vn_today()
    if start and end < start:
        raise HTTPException(400, "Đến ngày phải sau từ ngày")
    return start, end


def _warehouse_labels(db: Session, ids) -> dict[int, str]:
    """Tên kho để hiện: kho con của kho vật lý ghi kèm tên kho vật lý (*Dego Cần Thơ › Lỗi*), vì các kho vật lý dùng chung
    tên kho con theo mẫu. Ngăn Dùng được của kho vật lý thường ghi tên kho vật lý (*Dego Cần Thơ*), cùng luật
    `warehouse_rules.warehouse_labels` (plan 261216 rút gọn kho con mục 3.4, 3.6)."""
    from .warehouse_tree import load_tree

    ids = {i for i in ids if i}
    if not ids:
        return {}
    tree = load_tree(db)
    return {wid: _label_in_tree(tree, wid) for wid in ids if wid in tree.by_id}


def _label_in_tree(tree, wid: int) -> str:
    """Tên một kho theo luật của `_warehouse_labels`, dùng khi đã có cây kho."""
    from app.core.stock_codes import SYSTEM_SITE_TYPES

    warehouse, site = tree.by_id[wid], tree.site_of(wid)
    if site is None or site.id == wid:
        return warehouse.name
    if int(warehouse.sub_kind or 0) == int(SubWarehouseKind.USABLE) and int(site.warehouse_type or 0) not in SYSTEM_SITE_TYPES:
        return site.name
    if len(tree.sub_ids(site.id)) <= 1:
        #  Kho chỉ có một ngăn (Đang vận chuyển chỉ có Hàng đang đi đường): ghi tên kho, không ghép tên ngăn cho gọn
        #  (soát báo cáo kho 21/12: ô dài tràn cột).
        return site.name
    return f"{site.name} › {warehouse.name}"


def _site_map(db: Session, ids) -> dict[int, int]:
    """id kho → id kho vật lý chứa nó (chính nó nếu là kho vật lý). Kho tổng, kho cũ chưa xếp ba cấp: không có.

    Dòng báo cáo mang id kho để giao diện bấm tên kho mở màn kho (việc Kho số 6+8, A1 chốt 19/12/2026): bấm mở KHO VẬT LÝ, kể cả
    ngăn Dùng được ẩn, Lỗi, Chờ hủy, Giữ hộ."""
    from .warehouse_tree import load_tree

    ids = {i for i in ids if i}
    if not ids:
        return {}
    tree = load_tree(db)
    out = {}
    for wid in ids:
        site = tree.site_of(wid)
        if site is not None:
            out[wid] = site.id
    return out


def _place_ids(sites: dict[int, int], warehouse_id, prefix: str = "") -> dict:
    """Khóa id kho thêm vào dòng (không thành cột): `<prefix>warehouse_id` là kho thật, `<prefix>site_id` là kho vật lý để mở."""
    return {f"{prefix}warehouse_id": warehouse_id or None, f"{prefix}site_id": sites.get(warehouse_id) if warehouse_id else None}


def _brand_label(brand_names: dict, brand_id) -> str:
    return brand_names.get(brand_id, "") if brand_id else NO_BRAND_LABEL


# ── KB02 Sổ giao dịch ────────────────────────────────────────────────────────────────────────────────

def build_ledger(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    start, end = _date_range(ctx)
    keys = _key_filters(ctx, StockLedger)
    if ctx.params.get("condition"):
        keys.append(StockLedger.condition == ctx.params["condition"])
    if (lot_cond := _lot_no_filter(ctx, StockLedger)) is not None:
        keys.append(lot_cond)          # vào `keys` trước khi tính đầu kỳ: Tồn sau giao dịch đi theo lô (M1)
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
    warehouses = _warehouse_labels(db, {r.warehouse_id for r in rows})
    sites = _site_map(db, {r.warehouse_id for r in rows})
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
            **_place_ids(sites, r.warehouse_id),
            "brand_name": _brand_label(brands, r.brand_id), "product_code": r.product_code,
            "product_name": product.name if product else "", "condition_label": _CONDITION_LABELS.get(int(r.condition), ""),
            "lot_no": lots.get(r.lot_id, ""), "qty": r.qty, "balance_after": running[key], "unit_cost": r.unit_cost,
            "amount": r.amount, "source_code": doc.source_code if doc else "",
            "posted_by_name": people.get(doc.posted_by, "") if doc and doc.posted_by else "",
        })
    _mask(out, ctx.value_companies(StockLedger), ("unit_cost", "amount"))
    columns = [Column("doc_date", "Ngày", "date"), Column("doc_no", "Số phiếu", "doc"), Column("doc_type_label", "Loại phiếu"),
               Column("reason_name", "Loại nhập xuất"), Column("warehouse_name", "Kho"), Column("brand_name", "Thương hiệu"),
               Column("product_code", "Mã"), Column("product_name", "Tên hàng"), Column("condition_label", "Tình trạng hàng"),
               Column("lot_no", "Lô"), Column("qty", "Số lượng (+ vào, − ra)", "qty"),
               Column("balance_after", "Tồn sau giao dịch", "qty", sortable=False), Column("unit_cost", "Đơn giá", "price", money=True),
               Column("amount", "Thành tiền", "money", money=True), Column("source_code", "Chứng từ gốc"),
               Column("posted_by_name", "Người xác nhận")]
    return ReportResult(columns, out, notes=["Tồn sau giao dịch tính riêng cho từng dòng tồn (kho, thương hiệu, mã, tình trạng hàng, lô)."])


# ── KB03 Xuất nhập tồn theo kỳ ───────────────────────────────────────────────────────────────────────

_XNT_PARTS = ("opening", "in_purchase", "in_other", "out_production", "out_other", "loss", "transfer_in", "transfer_out",
              "adjust", "closing")
#  Cách gộp *Một dòng là* (plan 261216 mục 3.2, mục 7 điểm 13): `site` và `misa` không tách tình trạng và tự trừ chuyển đến với
#  chuyển đi của phiếu chuyển nằm gọn trong một nhóm.
_MERGED_MODES = ("site", "misa")


def _movement_group_of(tree, mode: str):
    """Hàm đổi id kho của dòng sổ ra (khóa nhóm, nhãn) theo cách gộp `site` / `misa`."""
    from .misa_code import effective_misa_code, misa_group_key
    from .stock_matrix import column_of

    cache: dict[int | None, tuple] = {}

    def group_of(warehouse_id: int | None) -> tuple:
        if warehouse_id in cache:
            return cache[warehouse_id]
        warehouse = tree.by_id.get(warehouse_id) if warehouse_id else None
        name = _label_in_tree(tree, warehouse_id) if warehouse is not None else ""
        if mode == "site":
            located = column_of(tree, warehouse_id) if warehouse is not None else None
            out = (("site", located[0].id), located[0].name) if located else (("warehouse", warehouse_id), name)
        else:
            key = misa_group_key(warehouse_id, tree)
            out = (key, effective_misa_code(warehouse, tree) if key[0] == "misa" else f"{name} (chưa có mã Misa)")
        cache[warehouse_id] = out
        return out

    return group_of


def _internal_transfer_docs(ctx: ReportContext, group_of, start: date, end: date) -> set[int]:
    """Phiếu chuyển trong kỳ có kho đi và kho nhận cùng một nhóm gộp (sổ không lưu kho bên kia nên đọc ở đầu phiếu)."""
    db = ctx.db
    in_period = (db.query(StockLedger.doc_id).filter(StockLedger.is_transfer_leg.is_(True), StockLedger.doc_date >= start,
                                                     StockLedger.doc_date <= end).distinct())
    docs = db.query(StockDoc.id, StockDoc.warehouse_id, StockDoc.to_warehouse_id).filter(StockDoc.id.in_(in_period)).all()
    return {doc_id for doc_id, src, dst in docs if src and dst and group_of(src)[0] == group_of(dst)[0]}


def _movement_place_ids(place, merged: bool, sites: dict[int, int]) -> dict:
    """Id kho của một dòng KB03. Gộp theo kho vật lý: khóa nhóm `("site", id)`; gộp theo mã Misa và gộp theo mã: không có kho
    để mở."""
    if not merged:
        return _place_ids(sites, place) if place else {"warehouse_id": None, "site_id": None}
    kind, value = place
    if kind == "site":
        return {"warehouse_id": None, "site_id": value}
    if kind == "warehouse" and value:
        return {"warehouse_id": value, "site_id": None}
    return {"warehouse_id": None, "site_id": None}


def build_movement(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    start, end = _date_range(ctx)
    mode = ctx.params.get("group_by") or "detail"
    by_product = mode == "product"
    merged = mode in _MERGED_MODES
    #  Mặc định mọi tình trạng (plan 261216 mục 3.2). Gộp theo kho vật lý / mã Misa: lấy mọi tình trạng, không tách.
    condition = "all" if merged else (ctx.params.get("condition_view") or "all")
    split_condition = condition == "all" and not merged
    keys = _key_filters(ctx, StockLedger)
    if condition != "all":
        keys.append(StockLedger.condition == int(condition))
    reasons = {r.id: r for r in db.query(StockReason).all()}
    from .warehouse_tree import load_tree

    tree = load_tree(db)
    #  Kho hệ thống (Đang vận chuyển, Kho cảng) cùng ngăn của chúng: hàng chỉ đi ngang trong kỳ thì ẩn dòng (soát 21/12).
    system_ids = {w.id for site in tree.system_sites for w in [site, *tree.subs_of.get(site.id, [])]}
    group_of, internal = None, set()
    if merged:
        group_of = _movement_group_of(tree, mode)
        internal = _internal_transfer_docs(ctx, group_of, start, end)
    period = case((StockLedger.doc_date < start, "before"), else_="in")
    group_cols = [StockLedger.company_id, StockLedger.warehouse_id, StockLedger.brand_id, StockLedger.product_id,
                  StockLedger.condition, StockLedger.reason_id, StockLedger.is_transfer_leg, period,
                  case((StockLedger.qty > 0, 1), (StockLedger.qty < 0, -1), else_=0)]
    if internal:      # không gộp theo hằng số: MySQL đọc GROUP BY 0 là số thứ tự cột
        group_cols.append(case((StockLedger.doc_id.in_(internal), 1), else_=0))
    agg = (_scoped(db.query(*group_cols, func.sum(StockLedger.qty), func.sum(StockLedger.amount)), ctx, StockLedger)
           .filter(*keys, StockLedger.doc_date <= end).group_by(*group_cols).all())
    allowed = ctx.value_companies(StockLedger)
    table: dict[tuple, dict] = {}
    labels_of_group: dict[tuple, str] = {}
    for record in agg:
        company, wid, brand, pid, cond, rid, is_transfer, per, sign = record[:9]
        inside = record[9] if internal else 0
        qty, amount = record[-2], record[-1]
        if merged:
            group_key, label = group_of(wid)
            labels_of_group[group_key] = label
            key = (pid, None if mode == "misa" else brand, group_key, None)
        else:
            key = (pid, brand if not by_product else None, wid if not by_product else None,
                   cond if split_condition else None)
        row = table.setdefault(key, {"qty": defaultdict(lambda: ZERO), "value": defaultdict(lambda: ZERO), "companies": set(),
                                     "system": True})
        row["companies"].add(company)
        row["system"] = row["system"] and wid in system_ids
        qty, amount = Decimal(str(qty or 0)), Decimal(str(amount or 0))
        reason = reasons.get(rid)
        code = reason.code if reason else ""
        group = int(reason.report_group) if reason else 0
        if per == "before" or code == REASON_OPENING:
            part = "opening"
        elif is_transfer and inside:
            #  Chuyển giữa hai kho con cùng nhóm: để riêng, cuối cùng tự trừ chuyển đến với chuyển đi.
            row["qty"]["_internal"] += qty
            row["value"]["_internal"] += amount
            continue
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
    for data in table.values():
        for side in (data["qty"], data["value"]):
            net = side.pop("_internal", ZERO)
            if net > 0:
                side["transfer_in"] += net
            elif net < 0:
                side["transfer_out"] -= net
    products = _products(db, {k[0] for k in table})
    warehouses = {} if merged else _warehouse_labels(db, {k[2] for k in table})
    sites = {} if merged else _site_map(db, {k[2] for k in table})
    brands = _names(db, ProductBrand, {k[1] for k in table})
    out = []
    passed_through = 0
    for (pid, brand, place, cond), data in table.items():
        q, v = data["qty"], data["value"]
        for side in (q, v):
            side["closing"] = (side["opening"] + side["in_purchase"] + side["in_other"] - side["out_production"]
                               - side["out_other"] + side["transfer_in"] - side["transfer_out"] + side["adjust"])
        if all(q[p] == 0 for p in _XNT_PARTS) and all(v[p] == 0 for p in _XNT_PARTS):
            continue
        #  Chỉ ẩn dòng thật sự đi ngang: ngoài chuyển đến / chuyển đi mọi phần bằng 0. Hao hụt trên đường là phiếu xuất XUAT_HAO ở
        #  Đang vận chuyển: dòng đó đầu, cuối bằng 0 nhưng phải hiện, kẻo mất số hao hụt và ô Xuất lệch biểu đồ (N15, 21/12).
        if data["system"] and all(side[p] == 0 for side in (q, v) for p in _XNT_PARTS
                                  if p not in ("transfer_in", "transfer_out")):
            passed_through += 1
            continue
        product = products.get(pid)
        place_name = labels_of_group.get(place, "") if merged else (warehouses.get(place, "") if place else "")
        row = {"product_code": product.code if product else "", "product_name": product.name if product else "",
               "item_group": product.item_group if product else "", "item_role_label": item_role_label(product),
               "warehouse_name": place_name, **_movement_place_ids(place, merged, sites),
               "brand_name": "" if by_product or mode == "misa" else _brand_label(brands, brand),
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
    columns = [Column("product_code", "Mã"), Column("product_name", "Tên hàng"), Column("item_group", "Phân loại hàng")]
    if mode in ("detail", "product"):
        columns.insert(2, Column("item_role_label", "Loại mã"))
    if mode == "detail":
        columns += [Column("warehouse_name", "Kho"), Column("brand_name", "Thương hiệu")]
    elif mode == "site":
        columns += [Column("warehouse_name", "Kho vật lý"), Column("brand_name", "Thương hiệu")]
    elif mode == "misa":
        columns.append(Column("warehouse_name", "Mã kho Misa"))
    if split_condition:
        columns.append(Column("condition_label", "Tình trạng hàng"))
    for part in _XNT_PARTS:
        columns.append(Column(f"{part}_qty", f"{labels[part]} (SL)", "qty"))
        columns.append(Column(f"{part}_value", f"{labels[part]} (giá trị)", "money", money=True))
    notes = ["Phiếu nhập tồn ban đầu có ngày trong kỳ tính vào cột đầu kỳ.",
             "Giá trị sổ sách gồm cả hàng ở ngăn Chờ hủy (chờ tiêu hủy). Chuyển hàng sang ngăn Chờ hủy là phiếu chuyển, không phải "
             "xuất; chỉ phiếu xuất hủy mới là xuất (cột Xuất khác, trong đó hao hụt).",
             "Giá trị theo kỳ có thể lệch nhẹ khi có phiếu ghi lùi ngày; số lượng luôn đúng."]
    if passed_through:
        notes.append(f"Đã ẩn {passed_through} dòng hàng chỉ đi ngang kho Đang vận chuyển hoặc Kho cảng trong kỳ (đầu kỳ và cuối "
                     "kỳ bằng 0, chuyển đến bằng chuyển đi).")
    if by_product:
        notes.append("Xem gộp theo mã: chuyển giữa các kho trong phạm vi xem ra vào bằng nhau.")
    if merged:
        notes.append("Gộp theo kho vật lý hoặc mã kho Misa: lấy mọi tình trạng hàng, không tách; phiếu chuyển giữa hai ngăn cùng nhóm "
                     "tự trừ chuyển đến với chuyển đi, nên chuyển sang Chờ hủy trong cùng kho không hiện là chuyển đi hay xuất.")
    if mode == "misa":
        notes.append("Kho chưa có mã Misa đứng riêng từng kho (hai mã trống không coi là trùng). Gộp theo mã Misa không tách "
                     "thương hiệu.")
    return ReportResult(columns, out, notes=notes, default_sort=("product_code", "asc"))


def movement_flow_by_date(ctx: ReportContext) -> dict[date, tuple[Decimal, Decimal]]:
    """Giá trị nhập, xuất từng ngày trong kỳ của KB03 (biểu đồ cột Nhập / Xuất, soát Báo cáo kho 21/12/2026).

    Cùng ô lọc, cùng phạm vi và cùng cách xếp phần như bảng: nhập là nhóm nhập (trừ tồn ban đầu), xuất là nhóm xuất; phiếu chuyển
    và điều chỉnh không tính. Chỉ cộng công ty người xem được thấy tiền. Một truy vấn gom theo ngày và loại nhập xuất.
    """
    start, end = _date_range(ctx)
    keys = _key_filters(ctx, StockLedger)
    condition = ctx.params.get("condition_view") or "all"
    if (ctx.params.get("group_by") or "detail") not in _MERGED_MODES and condition != "all":
        keys.append(StockLedger.condition == int(condition))
    allowed = ctx.value_companies(StockLedger)
    if allowed is not None:
        keys.append(StockLedger.company_id.in_(allowed or [-1]))
    reasons = {r.id: r for r in ctx.db.query(StockReason).all()}
    agg = (_scoped(ctx.db.query(StockLedger.doc_date, StockLedger.reason_id, func.sum(StockLedger.amount)), ctx, StockLedger)
           .filter(*keys, StockLedger.is_transfer_leg.is_(False), StockLedger.doc_date >= start, StockLedger.doc_date <= end)
           .group_by(StockLedger.doc_date, StockLedger.reason_id).all())
    out: dict[date, list[Decimal]] = defaultdict(lambda: [ZERO, ZERO])
    for day, rid, amount in agg:
        reason = reasons.get(rid)
        if reason is None or reason.code == REASON_OPENING:
            continue
        amount = Decimal(str(amount or 0))
        if int(reason.report_group) == int(StockReportGroup.RECEIPT):
            out[day][0] += amount
        elif int(reason.report_group) == int(StockReportGroup.ISSUE):
            out[day][1] -= amount
    return {day: (pair[0], pair[1]) for day, pair in out.items()}


# ── KB05 Tồn theo lô và hạn dùng ─────────────────────────────────────────────────────────────────────

NO_LOT_LABEL = "(không lô)"


def build_lots(ctx: ReportContext) -> ReportResult:
    db = ctx.db
    #  Thiết kế lô 08 mục 3.5: *Gồm hàng không lô* (tắt sẵn) nối ngoài để thấy cả dòng tồn không lô; *Chưa có hạn dùng* lọc lô
    #  chưa ghi hạn. Mỗi dòng có `lot_id` để màn mở chi tiết lô.
    with_no_lot = bool(ctx.params.get("include_no_lot"))
    base = db.query(StockBalance, StockLot)
    base = (base.outerjoin(StockLot, StockLot.id == StockBalance.lot_id) if with_no_lot
            else base.join(StockLot, StockLot.id == StockBalance.lot_id))
    query = _scoped(base, ctx, StockBalance).filter(*_key_filters(ctx, StockBalance), StockBalance.qty > 0)
    if (lot_cond := _lot_no_filter(ctx, StockBalance)) is not None:
        query = query.filter(lot_cond)     # M1: có số lô thì dòng Không lô không hiện, dù bật Gồm hàng không lô
    today = vn_today()
    if ctx.params.get("no_expiry"):
        query = query.filter(StockBalance.lot_id.isnot(None), StockLot.exp_date.is_(None))
    if ctx.params.get("expiring_days") is not None:
        query = query.filter(StockLot.exp_date.isnot(None), StockLot.exp_date <= today + timedelta(days=ctx.params["expiring_days"]))
    if ctx.params.get("expired"):
        query = query.filter(StockLot.exp_date.isnot(None), StockLot.exp_date < today)
    if ctx.params.get("unusable"):
        query = query.filter(StockLot.is_usable.is_(False))
    pairs = query.all()
    products = _products(db, {b.product_id for b, _ in pairs})
    warehouses = _warehouse_labels(db, {b.warehouse_id for b, _ in pairs})
    sites = _site_map(db, {b.warehouse_id for b, _ in pairs})
    brands = _names(db, ProductBrand, {b.brand_id for b, _ in pairs})
    suppliers = _names(db, Supplier, {lot.supplier_id for _, lot in pairs if lot is not None})
    out = []
    for b, lot in pairs:
        product = products.get(b.product_id)
        exp = lot.exp_date if lot is not None else None
        out.append({"company_id": b.company_id, "product_code": b.product_code, "product_name": product.name if product else "",
                    "lot_id": b.lot_id, "lot_no": lot.lot_no if lot is not None else NO_LOT_LABEL,
                    "maker": suppliers.get(lot.supplier_id, "") if lot is not None else "",
                    "mfg_date": lot.mfg_date if lot is not None else None,
                    "exp_date": exp, "days_left": (exp - today).days if exp else None,
                    "warehouse_name": warehouses.get(b.warehouse_id, ""), **_place_ids(sites, b.warehouse_id),
                    "brand_name": _brand_label(brands, b.brand_id),
                    "condition_label": _CONDITION_LABELS.get(int(b.condition), ""), "qty": b.qty, "value": b.value,
                    "is_usable": lot.is_usable if lot is not None else True})
    _mask(out, ctx.value_companies(StockBalance), ("value",))
    columns = [Column("product_code", "Mã"), Column("product_name", "Tên hàng"), Column("lot_no", "Số lô"),
               Column("maker", "Nơi làm"), Column("mfg_date", "Ngày sản xuất", "date"), Column("exp_date", "Hạn dùng", "date"),
               Column("days_left", "Còn bao nhiêu ngày", "days"), Column("warehouse_name", "Kho"), Column("brand_name", "Thương hiệu"),
               Column("condition_label", "Tình trạng hàng"), Column("qty", "Tồn", "qty"), Column("value", "Giá trị", "money", money=True),
               Column("is_usable", "Lô dùng được", "bool")]
    notes = [] if out else ["Chưa có hàng theo lô. Vật tư bao bì không theo lô; báo cáo này dùng cho nguyên liệu, bán thành phẩm."]
    return ReportResult(columns, out, notes=notes, default_sort=("exp_date", "asc"))


# ── KB06 Cần đặt thêm ───────────────────────────────────────────────────────────────────────────────

def _reorder_level_places(ctx: ReportContext, tree) -> tuple[dict[int, set[tuple]], int]:
    """Mức tối thiểu người xem được thấy, theo nơi đặt mức: {kho vật lý hoặc Kho tổng: {(mã, thương hiệu)}}, kèm số mức đặt ở chỗ
    khác (kho con, kho cũ chưa xếp) không tính."""
    db = ctx.db
    params = dict(ctx.params)
    chosen = tree.by_id.get(params.get("warehouse_id")) if params.get("warehouse_id") else None
    site = tree.site_of(chosen.id) if chosen is not None else None
    if site is not None:      # chọn một kho con thì xem mức của kho vật lý chứa nó
        params["warehouse_id"] = site.id
    brand = params.pop("brand_id", None)
    query = db.query(StockLevel.warehouse_id, StockLevel.product_id, StockLevel.brand_id).filter(
        *_key_filters(ReportContext(db, ctx.user, ctx.profile, params, ctx.can_value), StockLevel))
    if _only_own_like(ctx.profile, "stock"):
        #  Bản rà cụm b lượt 2 N1: người chỉ có phạm vi *của mình* chỉ thấy mức tối thiểu của kho mình (bảng mức không có công ty).
        from app.modules.catalog.warehouse_rules import keeper_scope_cond

        query = query.filter(keeper_scope_cond(StockLevel, ctx.user.id, db=db))
    if ctx.params.get("supplier_id"):
        query = query.filter(StockLevel.supplier_id == ctx.params["supplier_id"])
    if brand is not None:
        #  Soát Báo cáo kho cụm 3: mức chung (không gắn thương hiệu) áp cho mọi thương hiệu nên luôn giữ; chọn *Chưa có thương
        #  hiệu* (0) thì chỉ còn mức chung.
        query = query.filter(or_(StockLevel.brand_id.is_(None), StockLevel.brand_id == brand) if brand else
                             StockLevel.brand_id.is_(None))
    places = {s.id for s in tree.all_sites()} | ({tree.total.id} if tree.total is not None else set())
    by_place: dict[int, set[tuple]] = defaultdict(set)
    elsewhere = 0
    for wid, pid, brand in query.all():
        if wid in places:
            by_place[wid].add((pid, brand))
        else:
            elsewhere += 1
    return by_place, elsewhere


def _round_up(qty: Decimal, step: Decimal) -> Decimal:
    """Làm tròn lên theo bội của `step` (Decimal `//` cắt về 0 nên không dùng mẹo âm của số nguyên)."""
    if qty <= 0 or step <= 0:
        return qty
    return (qty / step).to_integral_value(rounding=ROUND_CEILING) * step


def build_reorder(ctx: ReportContext) -> ReportResult:
    """Cần đặt thêm (plan 261216 mục 3.1, mục 7 điểm 11): dựng trên bảng tồn của màn Kho vật lý / Kho tổng (`stock_matrix`), nên
    cùng số với hai màn đó. Thiếu so với mức = mức − (dùng được + đang tới); cần đặt thêm = thiếu − ĐMH đang về (nhỏ hơn 0 thì 0)."""
    from .stock_matrix import Viewer, _levels_many, _total_rows, site_rows
    from .warehouse_tree import load_tree

    db = ctx.db
    tree = load_tree(db)
    by_place, elsewhere = _reorder_level_places(ctx, tree)
    notes = []
    if elsewhere:
        notes.append(f"{elsewhere} mức tối thiểu đặt ở ngăn hoặc kho cũ chưa xếp không tính; khai lại mức ở kho vật lý.")
    if not by_place:
        notes.insert(0, "Chưa khai mức tồn tối thiểu cho kho, mã nào.")
        return ReportResult(_reorder_columns(), [], notes=notes)
    details = _levels_many(db, list(by_place), {p for keys in by_place.values() for p, _ in keys}, detail=True)
    viewer = Viewer.of(db, ctx.user, ctx.profile)
    supplier_ids = {lv["supplier_id"] for levels in details.values() for lv in levels.values()}
    suppliers = _names(db, Supplier, supplier_ids)
    out = []
    for place_id, wanted in by_place.items():
        product_ids = {p for p, _ in wanted}
        place = tree.by_id[place_id]
        if tree.total is not None and place_id == tree.total.id:
            rows = _total_rows(viewer, {}, product_ids=product_ids, tree=tree)[0]
        else:
            rows = site_rows(viewer, place, {}, tree=tree, product_ids=product_ids)[0]
        by_product: dict[int, list[dict]] = defaultdict(list)
        for r in rows:
            by_product[r["product_id"]].append(r)
        for r in rows:
            if r["min_qty"] is None:
                continue
            key = (r["product_id"], None if r["level_common"] else r["brand_id"])
            level = details.get(place_id, {}).get(key)
            if key not in wanted or level is None:
                continue
            peers = by_product[r["product_id"]]
            #  Mức chung so với tổng các dòng chưa có mức riêng (cùng luật `_short` của màn); ĐMH không tách thương hiệu nên
            #  cả phần ĐMH của mã tính cho dòng mức chung, dòng mức riêng của mã đó không trừ nữa.
            counted = [x for x in peers if x is r or x["min_qty"] is None] if r["level_common"] else [r]
            usable = sum((x["usable_qty"] for x in counted), ZERO)
            arriving = sum((x["arriving_qty"] for x in counted), ZERO)
            short = r["short_qty"] or ZERO
            if not viewer.can_incoming:
                incoming = None
            elif r["level_common"]:
                incoming = sum((x["incoming_qty"] or ZERO for x in peers), ZERO)
            elif any(x["level_common"] for x in peers):
                incoming = ZERO
            else:
                incoming = r["incoming_qty"] or ZERO
            holders = peers if r["level_common"] else ([] if any(x["level_common"] for x in peers) else [r])
            other = ", ".join(f"{u['qty'].normalize():f} {u['unit_name'] or '(chưa ghi đơn vị)'}"
                              for x in holders for u in x["incoming_unconverted"])
            reorder = max(ZERO, short - (incoming or ZERO))
            if ctx.params.get("only_need", True) and reorder <= 0:
                continue
            moq = level["moq"]
            out.append({"warehouse_name": place.name, "warehouse_id": place.id,
                        "site_id": place.id if int(place.level or 0) == int(WarehouseLevel.SITE) else None,
                        "product_id": r["product_id"], "product_code": r["product_code"],
                        "product_name": r["product_name"], "unit_name": r["unit_name"],
                        "item_role_label": _role_label_of(r["item_role"]),
                        "brand_name": "Mọi thương hiệu" if r["level_common"] else (r["brand_name"] or NO_BRAND_LABEL),
                        "min_qty": r["min_qty"], "usable_qty": usable, "arriving_qty": arriving, "short_qty": short,
                        "incoming_qty": incoming, "incoming_unconverted": other, "reorder_qty": reorder, "moq": moq,
                        "order_by_moq": _round_up(reorder, moq),
                        "supplier_name": suppliers.get(level["supplier_id"], "")})
    notes.insert(0, "Thiếu so với mức = mức tối thiểu − (dùng được + đang tới); cần đặt thêm = thiếu so với mức − ĐMH đang về. "
                    "Số cùng luật màn Kho vật lý và Kho tổng.")
    notes.append("Đặt theo lượng tối thiểu: làm tròn lên cần đặt thêm theo lượng đặt tối thiểu của nhà cung cấp (gợi ý).")
    if not viewer.can_incoming:
        notes.append("Chưa có quyền xem đơn mua hàng: cột ĐMH đang về trống, cần đặt thêm chưa trừ hàng đã đặt.")
    has_other = any(r["incoming_unconverted"] for r in out)
    if has_other:
        notes.append("ĐMH chưa quy đổi: đặt theo đơn vị khác đơn vị tồn mà mã chưa từng nhận theo đơn vị đó, nên chưa trừ vào cần "
                     "đặt thêm.")
    return ReportResult(_reorder_columns(has_other), out, notes=notes, default_sort=("reorder_qty", "desc"))


def _role_label_of(role) -> str:
    try:
        return ITEM_ROLE_LABELS.get(ItemRole(int(role or 0)), "")
    except ValueError:
        return ""


def _reorder_columns(has_other: bool = False) -> list[Column]:
    other = [Column("incoming_unconverted", "ĐMH chưa quy đổi")] if has_other else []
    return [Column("warehouse_name", "Kho"), Column("product_code", "Mã"), Column("product_name", "Tên hàng"),
            Column("item_role_label", "Loại mã"), Column("unit_name", "ĐVT"), Column("brand_name", "Thương hiệu"), Column("min_qty", "Mức tối thiểu", "qty"),
            Column("usable_qty", "Dùng được", "qty"), Column("arriving_qty", "Đang tới", "qty"),
            Column("short_qty", "Thiếu so với mức", "qty"), Column("incoming_qty", "ĐMH đang về", "qty"),
            *other, Column("reorder_qty", "Cần đặt thêm", "qty"), Column("moq", "Lượng đặt tối thiểu", "qty"),
            Column("order_by_moq", "Đặt theo lượng tối thiểu", "qty"), Column("supplier_name", "Nhà cung cấp phụ trách")]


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
    warehouses = _warehouse_labels(db, {b.warehouse_id for b in rows})
    sites = _site_map(db, {b.warehouse_id for b in rows})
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
                    **_place_ids(sites, b.warehouse_id),
                    "brand_name": _brand_label(brands, b.brand_id), "product_code": b.product_code,
                    "product_name": products[b.product_id].name if b.product_id in products else "",
                    "condition_label": _CONDITION_LABELS.get(int(b.condition), ""), "qty": b.qty, "value": b.value,
                    "days_since_in": days_in, "days_since_out": days_out, "age_group": labels[group],
                    "storage_cost": (Decimal(str(b.value)) * pct / 100 * months).quantize(Decimal("0.01"))})
    _mask(out, ctx.value_companies(StockBalance), ("value", "storage_cost"))
    columns = [Column("warehouse_name", "Kho"), Column("brand_name", "Thương hiệu"), Column("product_code", "Mã"),
               Column("product_name", "Tên hàng"), Column("condition_label", "Tình trạng hàng"), Column("qty", "Tồn", "qty"),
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
    balances = query.all()
    labels = _warehouse_labels(db, {b.warehouse_id for b in balances})
    table: dict[tuple, dict] = {}
    for b in balances:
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
        row["where"][suppliers.get(wh.supplier_id) or labels.get(wh.id, wh.name)] += qty
        row["companies"].add(b.company_id)
    products = _products(db, {r["product_id"] for r in table.values()})
    brands = _names(db, ProductBrand, {r["brand_id"] for r in table.values()})
    sites = {} if by_product else _site_map(db, {r["warehouse"].id for r in table.values()})
    out = []
    for row in table.values():
        product = products.get(row["product_id"])
        wh = row["warehouse"]
        out.append({"company_id": next(iter(row["companies"])) if len(row["companies"]) == 1 else None,
                    "processor": "" if by_product else suppliers.get(wh.supplier_id, ""),
                    "warehouse_name": "" if by_product else labels.get(wh.id, wh.name), **_place_ids(sites, None if by_product else wh.id),
                    "brand_name": _brand_label(brands, row["brand_id"]),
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


def _price_in_po_unit(line: StockDocLine, po_qty: Decimal) -> Decimal:
    """Đơn giá trên phiếu theo đơn vị của đơn: phiếu ghi 200 đồng một Gram thì là 200.000 đồng một Kg."""
    cost, qty = Decimal(str(line.unit_cost)), Decimal(str(line.qty))
    if qty == po_qty or not po_qty:
        return cost
    total = Decimal(str(line.amount)) if line.entry_qty is not None and line.amount is not None else cost * qty
    return (total / po_qty).quantize(Decimal("0.0001"))


def build_po_gap(ctx: ReportContext) -> ReportResult:
    from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder

    from .po_receipt_sync import _units_by_id, line_qty_in_po_unit, po_unit_of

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
    units = _units_by_id(db, {u for ln, _ in lines for u in (ln.unit_id, ln.entry_unit_id)})
    kinds_wanted = {ctx.params["gap_kind"]} if ctx.params.get("gap_kind") else {k for k, _ in GAP_KINDS}
    labels = dict(GAP_KINDS)
    out = []
    seen = set()
    company = ctx.params.get("company_id")
    supplier_code = (db.query(Supplier.code).filter(Supplier.id == ctx.params["supplier_id"]).scalar() or "-"
                     if ctx.params.get("supplier_id") else None)
    for d in deliveries:
        seen.add(d.id)
        item = items.get(d.po_item_id)
        order = orders.get(item.po_id) if item else None
        if company and (order is None or order.company_id != company):
            continue
        if supplier_code is not None and (order is None or order.supplier_code != supplier_code):
            continue
        posted = by_delivery.get(d.id, [])
        if not posted and Decimal(str(d.received_qty or 0)) <= 0:
            continue
        #  So với đơn theo đơn vị của đơn: 4.000 Gram đã nhập là 4 Kg. Dòng không đổi được đơn vị thì giữ số vào kho như cũ.
        po_unit = po_unit_of(item)
        in_po = [(ln, line_qty_in_po_unit(ln, None, po_unit, units)) for ln, _ in posted]
        if any(qty is None for _, qty in in_po):
            in_po = [(ln, Decimal(str(ln.qty))) for ln, _ in posted]
        stocked = sum((qty for _, qty in in_po), ZERO)
        received = Decimal(str(d.received_qty or 0))
        rate = Decimal(str((item.exchange_rate if item else 1) or 1))
        po_price = (Decimal(str(item.price or 0)) * rate).quantize(Decimal("0.0001")) if item else None
        doc_prices = {_price_in_po_unit(ln, qty) for ln, qty in in_po if ln.unit_cost is not None}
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
                        "product_code": item.product_code if item else "", "unit_name": po_unit, "received_date": d.received_date,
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
            if (company and doc.company_id != company) or (supplier_code is not None and doc.partner_id != ctx.params["supplier_id"]):
                continue
            out.append({"company_id": doc.company_id, "po_code": doc.source_code, "product_code": posted[0][0].product_code,
                        "unit_name": units[posted[0][0].unit_id].name if posted[0][0].unit_id in units else "",
                        "received_date": None, "warehouse_code": "", "received_qty": None,
                        "stocked_qty": sum((Decimal(str(ln.qty)) for ln, _ in posted), ZERO), "diff": None, "po_price": None,
                        "doc_price": posted[0][0].unit_cost, "doc_no": ", ".join(sorted({d.doc_no or d.code for _, d in posted})),
                        "doc_id": doc.id, "gap_label": labels["deleted"]})
    _mask(out, ctx.value_companies(StockDoc), ("po_price", "doc_price"))
    columns = [Column("gap_label", "Loại lệch"), Column("po_code", "Số đơn mua hàng"), Column("product_code", "Mã"), Column("unit_name", "ĐVT"),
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
        raise HTTPException(400, "Chọn một kho vật lý hoặc Kho tổng")
    group = db.query(Warehouse).filter(Warehouse.id == group_id).first()
    if group is None or not group.is_group:
        raise HTTPException(400, "Kho đã chọn là một ngăn: chọn kho vật lý hoặc Kho tổng")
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
                    "group_name": group.name, "group_id": group.id,
                    "site_id": group.id if int(group.level or 0) == int(WarehouseLevel.SITE) else None,
                    "brand_name": _brand_label(brands, brand),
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
    columns = [Column("group_name", "Kho"), Column("brand_name", "Thương hiệu"), Column("product_code", "Mã"),
               Column("product_name", "Tên hàng"), Column("total", "Tổng", "qty"), Column("value", "Giá trị", "money", money=True),
               Column("breakdown", "Chia theo ngăn", "breakdown"), Column("transit", "Đang đi đường", "qty"),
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
    if ctx.params.get("reason_id"):
        query = query.filter(StockDoc.reason_id == ctx.params["reason_id"])
    pairs = query.order_by(StockDoc.doc_date, StockDoc.doc_no, StockDocLine.line_no).all()
    if len(pairs) > MAX_REPORT_ROWS:
        raise HTTPException(400, f"Khoảng xem có {len(pairs)} dòng, quá {MAX_REPORT_ROWS}: lọc hẹp lại")
    #  Plan 261216 rút gọn kho con mục 3.6: mặc định bỏ phiếu chuyển có kho đi và kho nhận CÙNG MỘT KHO VẬT LÝ (chuyển sang Lỗi,
    #  Hủy trong cùng kho: bên Misa không đổi kho), kể cả khi kho chưa có mã Misa. Thay luật *cùng mã Misa* cũ. Ô lọc giữ khóa
    #  `show_same_misa` để màn cũ khỏi sửa. Mã Misa đọc ở kho vật lý (`misa_code.effective_misa_code`).
    from .misa_code import effective_misa_code
    from .stock_matrix import column_of
    from .warehouse_tree import load_tree

    tree = load_tree(db)
    misa = {w: effective_misa_code(tree.by_id.get(w), tree) for _, d in pairs for w in (d.warehouse_id, d.to_warehouse_id) if w}
    hidden_docs: set[int] = set()

    def same_site(src: int | None, dst: int | None) -> bool:
        first = column_of(tree, src) if src else None
        second = column_of(tree, dst) if dst else None
        return first is not None and second is not None and first[0].id == second[0].id

    if not ctx.params.get("show_same_misa"):
        kept = []
        for ln, d in pairs:
            if d.to_warehouse_id and same_site(d.warehouse_id, d.to_warehouse_id):
                hidden_docs.add(d.id)
                continue
            kept.append((ln, d))
        pairs = kept
    reasons = {r.id: r for r in db.query(StockReason).all()}
    warehouses = _warehouse_labels(db, {w for _, d in pairs for w in (d.warehouse_id, d.to_warehouse_id)})
    sites = _site_map(db, {w for _, d in pairs for w in (d.warehouse_id, d.to_warehouse_id)})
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
                    **_place_ids(sites, d.warehouse_id), **_place_ids(sites, d.to_warehouse_id, "to_"),
                    "misa_code": misa.get(d.warehouse_id, ""), "to_misa_code": misa.get(d.to_warehouse_id, "") if d.to_warehouse_id else "",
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
               Column("account_hint", "Tài khoản gợi ý"), Column("warehouse_name", "Kho"), Column("misa_code", "Mã kho Misa"),
               Column("to_warehouse_name", "Kho nhận"), Column("to_misa_code", "Mã kho Misa kho nhận"),
               Column("partner_name", "Nhà cung cấp, nơi gia công"), Column("counter_company", "Công ty bên kia"),
               Column("product_code", "Mã"), Column("product_name", "Tên hàng"), Column("unit_name", "Đơn vị"),
               Column("qty", "Số lượng", "qty"), Column("unit_cost", "Đơn giá", "price", money=True),
               Column("amount", "Thành tiền", "money", money=True), Column("invoice_no", "Số hóa đơn"),
               Column("source_code", "Chứng từ gốc"), Column("note", "Ghi chú")]
    notes = ["Phiếu hủy ghi số âm, đứng cạnh phiếu gốc đã hủy, để kế toán đối chiếu. ERP không tự ghi sổ kế toán.",
             "Mã kho Misa: mã của kho vật lý chứa kho đó (một mã cho một kho vật lý)."]
    if hidden_docs:
        notes.append(f"Đã bỏ {len(hidden_docs)} phiếu chuyển trong cùng một kho vật lý (bên kế toán không đổi kho); tích ô "
                     f"Hiện cả chuyển trong cùng kho vật lý để xem.")
    return ReportResult(columns, out, default_sort=("doc_date", "asc"), notes=notes)


# ── KB15 Hàng lỗi và chờ tiêu hủy, KB16 Giá trị tồn theo kho ──────────────────────────────────────────

DEFECT_SCRAP_KINDS = ((str(int(SubWarehouseKind.DEFECT)), "Lỗi"), (str(int(SubWarehouseKind.SCRAP)), "Chờ hủy"))
_KIND_BUCKET = {int(SubWarehouseKind.USABLE): "usable", int(SubWarehouseKind.PENDING_QC): "pending",
                int(SubWarehouseKind.DEFECT): "defect", int(SubWarehouseKind.SCRAP): "scrap", int(SubWarehouseKind.HELD): "held"}
_CONDITION_BUCKET = {int(StockCondition.NORMAL): "usable", int(StockCondition.DEFECT): "defect"}


def _stock_lines(ctx: ReportContext, **extra) -> tuple[object, list[dict]]:
    """Dòng tồn theo kho con, tách theo khóa dòng tồn (công ty, tình trạng, lô, chủ hàng), cùng phạm vi và luật tiền với màn Kho
    tổng (`stock_matrix.sub_rows`, plan 261216 mục 7 điểm 12). Lọc Phân loại ngay ở đây."""
    from .stock_matrix import Viewer, sub_rows

    viewer = Viewer.of(ctx.db, ctx.user, ctx.profile)
    params = {"by_stock_line": "1", **extra}
    rows = sub_rows(viewer, params)
    group = ctx.params.get("item_group")
    if group:
        rows = [r for r in rows if r["group_name"] == group]
    return viewer, rows


def _company_extra(ctx: ReportContext) -> dict:
    """Tham số lọc công ty chuyển sang `stock_matrix.sub_rows` (KB15, KB16); không chọn thì rỗng."""
    return {"company_id": ctx.params["company_id"]} if ctx.params.get("company_id") else {}


def _line_bucket(row: dict) -> str:
    """Ngăn của một dòng tồn theo luật màn Kho tổng: hàng của người khác là Giữ hộ; kho con chưa xếp loại và Đang vận chuyển theo
    tình trạng; còn lại theo loại kho con."""
    if int(row["owner_type"] or 1) != int(StockOwner.OWN):
        return "held"
    kind = int(row["sub_kind"] or 0)
    if row["site_kind"] == "transit" or kind == int(SubWarehouseKind.NONE):
        return _CONDITION_BUCKET.get(int(row["condition"] or 1), "pending")
    return _KIND_BUCKET.get(kind, "usable")


def build_defect_scrap(ctx: ReportContext) -> ReportResult:
    """KB15: tồn ở kho con Lỗi và Hủy, gộp theo kho vật lý, loại kho con, mã, thương hiệu (plan 261216 mục 3.2)."""
    _, rows = _stock_lines(ctx, **_company_extra(ctx))
    wids = _warehouse_ids(ctx)
    wids = set(wids) if wids is not None else None
    wanted = {int(ctx.params["sub_kind"])} if ctx.params.get("sub_kind") else {int(k) for k, _ in DEFECT_SCRAP_KINDS}
    labels = {int(k): v for k, v in DEFECT_SCRAP_KINDS}
    brand = ctx.params.get("brand_id")
    table: dict[tuple, dict] = {}
    for r in rows:
        kind = int(r["sub_kind"] or 0)
        if kind not in wanted or r["site_kind"] == "transit" or _line_bucket(r) == "held":
            continue
        if brand is not None and (r["brand_id"] or 0) != brand:
            continue
        if wids is not None and r["sub_id"] not in wids:
            continue
        key = (r["site_id"], kind, r["product_id"], r["brand_id"])
        row = table.setdefault(key, {"site_name": r["site_name"], "site_id": r["site_id"], "subs": [], "kind_label": labels[kind],
                                     "product_code": r["product_code"], "product_name": r["product_name"],
                                     "unit_name": r["unit_name"], "brand_name": r["brand_name"] or NO_BRAND_LABEL,
                                     "qty": ZERO, "value": ZERO, "last_in_date": None, "companies": set()})
        if r["sub_name"] not in row["subs"]:
            row["subs"].append(r["sub_name"])
        row["qty"] += Decimal(str(r["qty"]))
        row["value"] = None if row["value"] is None or r["value"] is None else row["value"] + Decimal(str(r["value"]))
        row["companies"].add(r["company_id"])
        if r["last_in_date"] and (row["last_in_date"] is None or r["last_in_date"] > row["last_in_date"]):
            row["last_in_date"] = r["last_in_date"]
    today = vn_today()
    out = []
    for row in table.values():
        if row["qty"] == 0:
            continue
        companies = row.pop("companies")
        row["company_id"] = next(iter(companies)) if len(companies) == 1 else None
        row["sub_name"] = ", ".join(row.pop("subs"))
        row["days_in"] = (today - row["last_in_date"]).days if row["last_in_date"] else None
        out.append(row)
    #  Soát dev 21/12 (A1 duyệt): bỏ cột *Loại ngăn*, trùng chữ với cột *Ngăn* (cùng ghi Lỗi / Chờ hủy). Dòng vẫn mang
    #  `kind_label` cho ô số và biểu đồ.
    columns = [Column("site_name", "Kho vật lý"), Column("sub_name", "Ngăn"),
               Column("product_code", "Mã"), Column("product_name", "Tên hàng"), Column("unit_name", "ĐVT"),
               Column("brand_name", "Thương hiệu"), Column("qty", "Số lượng", "qty"),
               Column("value", "Giá trị", "money", money=True), Column("last_in_date", "Vào ngăn ngày", "date"),
               Column("days_in", "Số ngày nằm", "days")]
    notes = ["Lỗi: hàng ở ngăn Lỗi (còn tính vào tồn, không dùng được). Chờ hủy: hàng ở ngăn Chờ hủy, chờ phiếu xuất hủy; "
             "không tính vào tồn nhưng vẫn nằm trong giá trị sổ sách.",
             "Số ngày nằm tính từ lần nhập gần nhất vào ngăn đó. Hàng giữ hộ người khác không có ở đây."]
    return ReportResult(columns, out, notes=notes, default_sort=("days_in", "desc"))


_VALUE_PARTS = (("usable", "Dùng được"), ("pending", "Chờ kiểm"), ("defect", "Lỗi"), ("scrap", "Chờ hủy"))


def build_stock_value(ctx: ReportContext) -> ReportResult:
    """KB16: giá trị tồn theo kho vật lý và loại kho con; dòng cuối Kho tổng (plan 261216 mục 3.2). Cần `stock_value.read`."""
    if not ctx.can_value:
        raise HTTPException(403, "Báo cáo này cần quyền xem giá trị tồn kho")
    from .stock_matrix import column_of
    from .warehouse_tree import load_tree

    _, rows = _stock_lines(ctx, **_company_extra(ctx))
    tree = load_tree(ctx.db)
    order = {s.id: i for i, s in enumerate(tree.all_sites())}
    wids = _warehouse_ids(ctx)
    if wids is not None:
        wids = set(wids)
        rows = [r for r in rows if r["sub_id"] in wids]

    def empty(name: str) -> dict:
        return {"site_name": name, **{f"{p}_value": ZERO for p, _ in _VALUE_PARTS}, "held": set(), "hidden": False}

    sites: dict[int, dict] = {}
    total = empty("Kho tổng")
    as_of = ctx.params.get("date_to")
    for site_id, site_name, bucket, amount, hidden in _value_moves_after(ctx, as_of, tree, column_of) if as_of else ():
        #  Tính đến ngày (soát Báo cáo kho cụm 3): giá trị hôm nay trừ mọi biến động có ngày phiếu sau ngày chọn. Phiếu lùi
        #  ngày xác nhận hôm nay mà ngày phiếu trước ngày chọn thì đã nằm trong số của ngày chọn.
        for entry in (sites.setdefault(site_id, empty(site_name)), total):
            entry[f"{bucket}_value"] -= amount
            entry["hidden"] = entry["hidden"] or hidden
    for r in rows:
        site = sites.setdefault(r["site_id"], empty(r["site_name"]))
        bucket = _line_bucket(r)
        if bucket == "held":
            site["held"].add(r["product_id"])
            total["held"].add(r["product_id"])
            continue
        for entry in (site, total):
            if r["value"] is None:
                entry["hidden"] = True
            else:
                entry[f"{bucket}_value"] += Decimal(str(r["value"]))
    out = []
    ordered = sorted(sites.items(), key=lambda kv: (order.get(kv[0], len(order)), kv[1]["site_name"]))
    for site_id, entry in [*ordered, (None, total)]:
        if site_id is not None and not entry["held"] and not entry["hidden"] and not any(entry[f"{p}_value"] for p, _ in _VALUE_PARTS):
            continue      # kho chưa có hàng vào ngày chọn (hàng vào sau đó): không hiện dòng toàn số 0
        hidden = entry.pop("hidden")
        held = entry.pop("held")
        values = {f"{p}_value": (None if hidden else entry[f"{p}_value"]) for p, _ in _VALUE_PARTS}
        book = None if hidden else sum((entry[f"{p}_value"] for p, _ in _VALUE_PARTS), ZERO)
        out.append({"site_name": entry["site_name"], "site_id": site_id, **values, "book_value": book, "held_items": len(held)})
    columns = [Column("site_name", "Kho", sortable=False)]
    columns += [Column(f"{p}_value", label, "money", sortable=False, money=True) for p, label in _VALUE_PARTS]
    columns += [Column("book_value", "Tổng sổ sách (gồm Chờ hủy)", "money", sortable=False, money=True),
                Column("held_items", "Giữ hộ (số mã)", "int", sortable=False)]
    notes = ["Tổng sổ sách = Dùng được + Chờ kiểm + Lỗi + Chờ hủy. Màn Kho tổng không cộng Chờ hủy vào giá trị tồn: giá trị tồn "
             "của màn đó bằng tổng sổ sách trừ cột Chờ hủy.",
             "Giữ hộ là hàng của người khác: chỉ đếm số mã, không có giá trị, không cộng vào tổng.",
             "Ô trống: kho có hàng của công ty mà người xem không được xem giá."]
    if as_of and as_of < vn_today():
        notes.insert(0, f"Giá trị tính đến hết ngày {as_of:%d/%m/%Y} theo ngày phiếu. Cột Giữ hộ vẫn đếm theo tồn hôm nay.")
    return ReportResult(columns, out, notes=notes)


def _value_moves_after(ctx: ReportContext, as_of: date, tree, column_of) -> list[tuple]:
    """Biến động tiền của sổ kho có ngày phiếu SAU `as_of`, gom theo kho vật lý và phần (Dùng được, Chờ kiểm, Lỗi, Chờ hủy).

    Một truy vấn gom theo kho, công ty, tình trạng hàng, chủ hàng; cùng ô lọc và phạm vi `stock` với bảng. Trả
    (id kho vật lý, tên, phần, tiền, có bị che). Hàng giữ hộ không có giá trị nên bỏ."""
    keys = _key_filters(ctx, StockLedger)
    agg = (_scoped(ctx.db.query(StockLedger.warehouse_id, StockLedger.company_id, StockLedger.condition, StockLedger.owner_type,
                                func.sum(StockLedger.amount)), ctx, StockLedger)
           .filter(*keys, StockLedger.doc_date > as_of)
           .group_by(StockLedger.warehouse_id, StockLedger.company_id, StockLedger.condition, StockLedger.owner_type).all())
    allowed = ctx.value_companies(StockLedger) if agg else None
    out = []
    for warehouse_id, company_id, condition, owner_type, amount in agg:
        located = column_of(tree, warehouse_id)
        if located is None or not amount:
            continue
        site, kind = located
        sub = tree.by_id[warehouse_id]
        bucket = _line_bucket({"owner_type": owner_type, "condition": condition, "site_kind": kind,
                               "sub_kind": None if kind == "transit" else (int(sub.sub_kind or 0) or None)})
        if bucket == "held":
            continue
        out.append((site.id, site.name, bucket, Decimal(str(amount)), allowed is not None and company_id not in allowed))
    return out


# ── Danh mục báo cáo ─────────────────────────────────────────────────────────────────────────────────

F_FROM = Filter("date_from", "Từ ngày", "date_from", required=True, default=_first_of_month)
F_FROM_OPT = Filter("date_from", "Từ ngày", "date_from")
F_TO = Filter("date_to", "Đến ngày", "date_to", default=_today)
F_TO_OPT = Filter("date_to", "Đến ngày", "date_to")
F_WH = Filter("warehouse_id", "Kho (chọn kho tổng là gộp mọi ngăn)", "warehouse")
F_BRAND = Filter("brand_id", "Thương hiệu", "brand")
F_PRODUCT = Filter("product_id", "Mã hàng", "product")
F_GROUP = Filter("item_group", "Phân loại hàng", "item_group")
F_ROLE = Filter("item_role", "Loại mã", "select", options=tuple((int(k), v) for k, v in ITEM_ROLE_LABELS.items()))
F_SUPPLIER = Filter("supplier_id", "Nhà cung cấp, nơi gia công", "supplier")
F_COMPANY = Filter("company_id", "Công ty", "company")
#  Kho vật lý (cả Kho tổng): ô chọn chỉ liệt kê kho gom ngăn, không liệt kê ngăn (soát Báo cáo kho cụm 3, từ ngữ U5).
F_SITE = Filter("warehouse_id", "Kho vật lý", "warehouse_group")
F_LOT_NO = Filter("lot_no", "Số lô", "text")     # quản theo lô đợt 1 M1: KB02, KB05
F_LOT_ID = Filter("lot_id", "Lô", "lot", hidden=True)     # KB02: khớp đúng một lô, nút G2 ở chi tiết lô gửi kèm

REPORTS: tuple[ReportDef, ...] = (
    ReportDef("KB02", "Sổ giao dịch", "Một mã ở một kho đã vào, ra những lần nào, mỗi lần xong còn bao nhiêu.",
              (F_FROM, F_TO, F_COMPANY, F_WH, F_PRODUCT, F_BRAND, F_GROUP, F_LOT_NO, F_LOT_ID, Filter("condition", "Tình trạng hàng", "condition"),
               Filter("doc_type", "Loại phiếu", "doc_type"), Filter("reason_id", "Loại nhập xuất", "reason"),
               Filter("q", "Số phiếu, chứng từ gốc", "text")), build_ledger,
              group="movement", keywords=("sổ kho", "thẻ kho", "lịch sử", "giao dịch", "phiếu")),
    ReportDef("KB03", "Xuất nhập tồn theo kỳ", "Đầu kỳ, nhập, xuất, chuyển, điều chỉnh, cuối kỳ của từng mã; số lượng và giá trị.",
              (F_FROM, F_TO, F_COMPANY, F_WH, F_BRAND, F_ROLE, F_GROUP, F_PRODUCT,
               Filter("condition_view", "Tình trạng hàng", "select", default="all",
                      options=(("all", "Tất cả, tách riêng"), ("1", "Dùng được"), ("4", "Chờ kiểm"), ("2", "Lỗi"), ("3", "Thu hồi"))),
               Filter("group_by", "Một dòng là", "select", default="detail",
                      options=(("detail", "Kho + thương hiệu + mã"), ("product", "Gộp theo mã"),
                               ("site", "Gộp theo kho vật lý"), ("misa", "Gộp theo mã kho Misa")))), build_movement,
              group="movement", keywords=("xnt", "nhập xuất tồn", "đầu kỳ", "cuối kỳ", "misa")),
    ReportDef("KB05", "Tồn theo lô và hạn dùng", "Lô còn hàng, hạn dùng, lô sắp hết hạn.",
              (F_COMPANY, F_WH, F_PRODUCT, F_LOT_NO, F_BRAND, F_GROUP, Filter("expiring_days", "Hết hạn trong số ngày tới", "number"),
               Filter("expired", "Chỉ lô đã hết hạn", "bool"), Filter("unusable", "Chỉ lô không dùng được", "bool"),
               Filter("no_expiry", "Chưa có hạn dùng", "bool"), Filter("include_no_lot", "Gồm hàng không lô", "bool")), build_lots,
              group="stock", keywords=("hết hạn", "date", "lô", "hạn sử dụng")),
    ReportDef("KB06", "Cần đặt thêm", "Mã nào thiếu so với mức tối thiểu sau khi tính hàng đang tới và ĐMH đang về; nên đặt thêm "
              "bao nhiêu.",
              (F_WH, F_BRAND, F_PRODUCT, F_SUPPLIER, F_ROLE, F_GROUP, Filter("only_need", "Chỉ dòng cần đặt thêm", "bool", default=True)),
              build_reorder, group="control", keywords=("mức tối thiểu", "thiếu hàng", "đặt hàng", "mua thêm")),
    ReportDef("KB07", "Tuổi tồn và chi phí lưu kho", "Hàng nằm kho bao lâu, hàng chậm luân chuyển, chi phí lưu kho ước tính.",
              (F_COMPANY, F_WH, F_BRAND, F_ROLE, F_GROUP, Filter("age_group", "Nhóm", "select", options=AGE_GROUPS)), build_aging,
              group="stock", keywords=("tồn lâu", "chậm luân chuyển", "không động", "lưu kho")),
    ReportDef("KB08", "Tồn tại nơi gia công", "Hàng của mình đang nằm ở các nơi gia công, theo thương hiệu.",
              (F_COMPANY, F_SUPPLIER, F_BRAND, F_PRODUCT,
               Filter("owner_type", "Chủ hàng", "select", options=((1, "Của mình"), (2, "Của khách"), (3, "Của nơi gia công"))),
               Filter("group_by", "Cách xem", "select", default="processor",
                      options=(("processor", "Theo nơi gia công"), ("product", "Theo mã")))), build_processor_stock,
              group="stock", keywords=("gia công", "nhà máy ngoài", "giữ hộ")),
    ReportDef("KB12", "So phiếu nhập kho với đơn mua hàng", "Hàng Thu mua đã nhận có được nhập đủ vào kho sản xuất chưa.",
              (Filter("gap_kind", "Loại lệch", "select", options=GAP_KINDS), F_COMPANY, F_WH,
               Filter("supplier_id", "Nhà cung cấp", "supplier"), F_FROM_OPT, F_TO_OPT), build_po_gap,
              group="control", keywords=("đơn mua hàng", "đmh", "thu mua", "lệch", "nhận hàng")),
    ReportDef("KB13", "Sổ tổng theo kho tổng", "Tổng các ngăn, hàng đang đi đường, và dòng kiểm chuyển kho vào bằng ra.",
              (Filter("warehouse_id", "Kho vật lý hoặc Kho tổng", "warehouse_group", required=True), F_BRAND, F_PRODUCT,
               Filter("only_transit", "Chỉ hàng đang đi đường", "bool"), F_FROM_OPT, F_TO_OPT), build_group_book,
              group="control", keywords=("đi đường", "chuyển kho", "vận chuyển", "kiểm")),
    ReportDef("KB14", "Bảng kê gửi kế toán", "Phiếu đã xác nhận theo công ty và khoảng ngày, kèm tài khoản gợi ý; xuất Excel gửi kế toán.",
              (F_FROM, F_TO, F_COMPANY, F_WH, Filter("doc_type", "Loại phiếu", "doc_type"),
               Filter("reason_id", "Loại nhập xuất", "reason"), Filter("show_same_misa", "Hiện cả chuyển trong cùng kho vật lý", "bool")),
              build_accounting, group="accounting", keywords=("kế toán", "misa", "tài khoản", "hóa đơn")),
    ReportDef("KB15", "Hàng lỗi và chờ tiêu hủy", "Hàng đang nằm ở ngăn Lỗi và ngăn Chờ hủy, giá trị và số ngày nằm.",
              (F_COMPANY, F_WH, Filter("sub_kind", "Ngăn", "select", options=DEFECT_SCRAP_KINDS), F_BRAND, F_GROUP), build_defect_scrap,
              group="control", keywords=("hàng lỗi", "hủy", "tiêu hủy", "hỏng")),
    ReportDef("KB16", "Giá trị tồn theo kho", "Giá trị tồn của từng kho vật lý theo ngăn; tổng sổ sách gồm hàng chờ hủy.",
              (Filter("date_to", "Tính đến ngày", "date_to", default=_today), F_COMPANY, F_SITE, F_GROUP), build_stock_value,
              needs_value=True,
              group="value", keywords=("giá trị", "tiền", "sổ sách")),
)
REPORTS_BY_CODE = {r.code: r for r in REPORTS}

"""Bảng tồn của bộ màn kho ba cấp (bao-CR-810 phần A): màn 1 cây kho, màn 2 một kho vật lý, màn 3 Kho tổng, màn 8 tra tồn.

Luật số: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md` mục 3. Dạng trả về: `warehouse_schema.py`.
- Tồn (kho vật lý) = Dùng được + Chờ kiểm + Lỗi. Hủy và Giữ hộ đứng riêng, không cộng.
- Kho tổng = tồn mọi kho vật lý + tồn Kho cảng + hàng ở Đang vận chuyển (trừ hàng giữ hộ).
- Dùng được chỉ ở kho vật lý thường. *Đang tới* chỉ hàng thường của mình. Thiếu so với mức = mức − (dùng được + đang tới).
- *ĐMH đang về* đọc từ phần còn phải nhận của dòng ĐMH; không cộng vào tồn nào.
- Tiền của một dòng gộp chỉ có khi người xem được xem tiền MỌI công ty trong dòng (mục 3.2).

Kho cũ chưa xếp vào cây mới (cấp 2, không có cha cấp 1) vẫn hiện ở Kho tổng: mỗi nhóm theo kho tổng cũ một cột, ngăn theo tình
trạng hàng, để màn có số trước khi script chuyển dữ liệu chạy.
"""
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from app.core.auth import user_has_permission
from app.core.scoping import scope_condition
from app.core.product_codes import StockCondition
from app.core.stock_codes import StockOwner, SubWarehouseKind, WarehouseLevel
from app.modules.catalog.model import Warehouse
from app.modules.catalog.warehouse_rules import keeper_scope_message
from app.modules.product.model import Product, ProductBrand

from .incoming_split import (Incoming, delivers_to, load_deliveries, normalize_code, normalized, split_remaining, stock_factors,
                             unconverted_rows)
from .model import StockBalance, StockLevel
from .owner_names import list_owner_names
from .transit_service import OpenTransit, open_transits
from .warehouse_tree import (COUNTED_BUCKETS, DEFECT, HELD, PENDING_QC, SCRAP, USABLE, WarehouseTree, balance_bucket,
                             load_tree, site_kind, sub_counted)

ZERO = Decimal("0")
MONEY_KEYS = ("avg_cost", "value", "scrap_value", "total_value", "defect_value")
PO_OPEN_EXCLUDE = ("draft", "cancelled", "completed", "rejected")
LINE_OPEN_EXCLUDE = ("cancelled", "completed", "paused")


# ════════════════════════════ Người xem: phạm vi và quyền xem tiền ════════════════════════════

@dataclass
class Viewer:
    db: Session
    user: object
    profile: dict
    can_value: bool = False
    value_companies: set[int] | None = field(default_factory=set)   # None = mọi công ty
    can_stock: bool = True               # có `stock.read` (màn 1 mở bằng `warehouse.read` cũng được)
    can_incoming: bool = True            # có `purchase_order.read`: thấy *ĐMH đang về*, *Cần đặt thêm* (N2-5)
    scope_message: str | None = None     # *Chưa được giao kho nào*: phạm vi `stock` chỉ là *của mình* mà chưa gán kho (D13)

    @classmethod
    def of(cls, db: Session, user, profile: dict) -> "Viewer":
        viewer = cls(db, user, profile, can_value=user_has_permission(db, user, "stock_value", "read"),
                     can_stock=user_has_permission(db, user, "stock", "read"),
                     can_incoming=user_has_permission(db, user, "purchase_order", "read"))
        viewer.scope_message = keeper_scope_message(db, user, profile, "stock")
        if viewer.can_value:
            cond = scope_condition(StockBalance, "stock_value", user, profile, "read")
            viewer.value_companies = None if cond is None else {
                c for (c,) in db.query(StockBalance.company_id).filter(cond).distinct().all()}
        return viewer

    def scope(self, model, entity: str = "stock"):
        """Điều kiện phạm vi đọc của người xem trên `model` (None = thấy hết)."""
        return scope_condition(model, entity, self.user, self.profile, "read")

    def sees_money(self, companies: set[int]) -> bool:
        if not self.can_value:
            return False
        return self.value_companies is None or companies <= self.value_companies


def _dec(value) -> Decimal:
    return Decimal(str(value or 0))


def _balance_rows(viewer: Viewer, warehouse_ids: list[int] | None, *, company_id: int | None = None,
                  product_ids: set[int] | None = None) -> list[StockBalance]:
    query = viewer.db.query(StockBalance).filter(StockBalance.qty != 0)
    cond = viewer.scope(StockBalance)
    if cond is not None:
        query = query.filter(cond)
    if warehouse_ids is not None:
        if not warehouse_ids:
            return []
        query = query.filter(StockBalance.warehouse_id.in_(warehouse_ids))
    if company_id is not None:
        query = query.filter(StockBalance.company_id == company_id)
    if product_ids is not None:
        if not product_ids:
            return []
        query = query.filter(StockBalance.product_id.in_(product_ids))
    return query.order_by(StockBalance.id).all()


# ════════════════════════════ Cột của Kho tổng (kể cả kho cũ chưa xếp) ════════════════════════════

def _legacy_root(tree: WarehouseTree, warehouse: Warehouse) -> Warehouse:
    current, seen = warehouse, set()
    while current.parent_id and current.parent_id in tree.by_id and current.id not in seen:
        seen.add(current.id)
        current = tree.by_id[current.parent_id]
    return current


def column_of(tree: WarehouseTree, warehouse_id: int) -> tuple[Warehouse, str] | None:
    """(cột, kind) chứa một kho có tồn: kho vật lý / kho hệ thống; kho cũ chưa xếp thì kho gốc của nhánh cũ."""
    warehouse = tree.by_id.get(warehouse_id)
    if warehouse is None:
        return None
    site = tree.site_of(warehouse_id)
    if site is not None:
        return site, site_kind(site)
    root = _legacy_root(tree, warehouse)
    if int(root.level or 0) == int(WarehouseLevel.TOTAL):
        return None
    return root, "site"


# ════════════════════════════ Dòng gộp theo mã + thương hiệu ════════════════════════════

@dataclass
class Acc:
    product_id: int
    brand_id: int | None
    cells: dict[str, Decimal] = field(default_factory=lambda: defaultdict(lambda: ZERO))
    qty: dict[str, Decimal] = field(default_factory=lambda: defaultdict(lambda: ZERO))     # theo ngăn
    value: dict[str, Decimal] = field(default_factory=lambda: defaultdict(lambda: ZERO))
    transit_qty: Decimal = ZERO          # Đang vận chuyển, trừ giữ hộ
    transit_value: Decimal = ZERO
    port_qty: Decimal = ZERO             # tồn Kho cảng
    port_value: Decimal = ZERO
    port_usable: Decimal = ZERO          # Kho cảng › Hàng về cảng (bù cho thiếu)
    transit_usable: Decimal = ZERO       # hàng thường của mình ở Đang vận chuyển (bù cho thiếu)
    defect_all: Decimal = ZERO           # lỗi ở mọi nơi (kho vật lý, cảng, đang đi)
    defect_all_value: Decimal = ZERO
    pending_all: Decimal = ZERO
    arriving: Decimal = ZERO
    incoming: Incoming = field(default_factory=Incoming)     # ĐMH đang về
    held: Decimal = ZERO                 # hàng giữ hộ (không cộng, không giá trị); chỉ để lọc Giữ hộ ở Kho tổng
    min_qty: Decimal | None = None
    level_common: bool = False           # mức chung của mã (không thương hiệu): so với tổng các dòng chưa có mức riêng
    companies: set[int] = field(default_factory=set)

    @property
    def on_hand(self) -> Decimal:
        return sum((self.qty[b] for b in COUNTED_BUCKETS), ZERO)

    @property
    def on_hand_value(self) -> Decimal:
        return sum((self.value[b] for b in COUNTED_BUCKETS), ZERO)


def _acc(accs: dict, product_id: int, brand_id: int | None) -> Acc:
    key = (product_id, brand_id)
    if key not in accs:
        accs[key] = Acc(product_id, brand_id)
    return accs[key]


def _products(db: Session, ids) -> dict[int, Product]:
    ids = {i for i in ids if i}
    return {p.id: p for p in db.query(Product).filter(Product.id.in_(ids)).all()} if ids else {}


def _brands(db: Session, ids) -> dict[int, str]:
    ids = {i for i in ids if i}
    return dict(db.query(ProductBrand.id, ProductBrand.name).filter(ProductBrand.id.in_(ids)).all()) if ids else {}


def _product_cols(acc: Acc, products: dict[int, Product], brands: dict[int, str]) -> dict:
    product = products.get(acc.product_id)
    return {"product_id": acc.product_id, "product_code": product.code if product else "",
            "product_name": product.name if product else "", "brand_id": acc.brand_id,
            "brand_name": brands.get(acc.brand_id, "") if acc.brand_id else "", "unit_name": product.unit if product and product.stock_unit_id else "",
            "group_name": product.item_group if product else "", "item_role": int(product.item_role or 0) if product else 0}


def open_po_line():
    """Điều kiện *dòng ĐMH còn về*: còn phải nhận, đơn và dòng chưa đóng. Dùng chung cho mọi số *ĐMH đang về* và cột *Còn về* ở chi
    tiết mã, để cộng cột luôn ra đúng số trên thẻ."""
    from app.modules.purchase_order.model import POItem, PurchaseOrder

    return and_(POItem.qty_remaining > 0, PurchaseOrder.status.notin_(PO_OPEN_EXCLUDE),
                POItem.progress_status.notin_(LINE_OPEN_EXCLUDE))


def _incoming(viewer: Viewer, codes_by_column: dict[str, int] | None, product_codes: set[str] | None = None, *,
              company_id: int | None = None) -> dict[tuple, Incoming]:
    """Phần còn phải nhận của dòng ĐMH còn hiệu lực, đổi sang đơn vị tồn (đơn đặt Kg, mã tồn theo Gram); đơn vị chưa đổi được thì để
    riêng (`Incoming.other`): {(column_id hoặc None, mã hàng đã `normalize_code`): Incoming}. `codes_by_column` đổi
    mã kho (kho vật lý hoặc kho con) ra cột, một dòng giao nhiều kho thì chia theo `split_remaining`; None là cộng mọi kho. Chỉ ĐMH
    trong phạm vi `purchase_order.read` của người xem và đúng `company_id` gửi lên (bản rà cụm a, C4); người không có quyền xem ĐMH: rỗng, và các dòng trả `incoming_qty` null (N2-5)."""
    from app.core.scoping import apply_scope
    from app.modules.purchase_order.model import POItem, PurchaseOrder

    if not viewer.can_incoming:
        return {}
    query = (viewer.db.query(POItem).join(PurchaseOrder, PurchaseOrder.id == POItem.po_id).filter(open_po_line()))
    query = apply_scope(query, PurchaseOrder, "purchase_order", viewer.user, viewer.profile, "read")
    if company_id is not None:
        query = query.filter(PurchaseOrder.company_id == company_id)
    if product_codes is not None:
        if not product_codes:
            return {}
        query = query.filter(normalized(POItem.product_code).in_({normalize_code(c) for c in product_codes}))
    out: dict = defaultdict(Incoming)
    parts: list[tuple] = []          # (cột, mã hàng, đơn vị ĐMH, mã nhà cung cấp, số)
    if codes_by_column is None:
        for pcode, unit, supplier, qty in (query.with_entities(POItem.product_code, POItem.unit, PurchaseOrder.supplier_code,
                                                               func.sum(POItem.qty_remaining))
                                           .group_by(POItem.product_code, POItem.unit, PurchaseOrder.supplier_code)):
            parts.append((None, pcode, unit, supplier, _dec(qty)))
        return _in_stock_unit(viewer.db, parts, out)
    columns = {normalize_code(code): col for code, col in codes_by_column.items()}
    query = query.filter(delivers_to(set(columns)))
    deliveries = load_deliveries(viewer.db, query.with_entities(POItem.id))
    for item_id, wcode, pcode, unit, supplier, qty in query.with_entities(POItem.id, POItem.warehouse_code, POItem.product_code,
                                                                          POItem.unit, PurchaseOrder.supplier_code,
                                                                          POItem.qty_remaining):
        for code, part in split_remaining(_dec(qty), wcode, deliveries.get(item_id, ())).items():
            if code in columns:
                parts.append((columns[code], pcode, unit, supplier, part))
    return _in_stock_unit(viewer.db, parts, out)


def _in_stock_unit(db: Session, parts: list[tuple], out: dict[tuple, Incoming]) -> dict[tuple, Incoming]:
    factors = stock_factors(db, {(pcode, unit, supplier) for _, pcode, unit, supplier, _ in parts})
    for col, pcode, unit, supplier, qty in parts:
        code = normalize_code(pcode)
        out[(col, code)].add(qty, unit, factors[(code, normalize_code(unit), (supplier or "").strip())])
    return out


def _levels_many(db: Session, warehouse_ids: list[int], product_ids: set[int] | None = None, *,
                 detail: bool = False) -> dict[int, dict]:
    """{kho: {(mã, thương hiệu): mức}} cho nhiều kho trong một truy vấn (bản rà cụm a, N-e).

    `detail=True` (báo cáo *Cần đặt thêm*, plan 261216 mục 7 điểm 11): giá trị là `{"min_qty", "moq", "supplier_id"}` thay vì
    chỉ mức."""
    if not warehouse_ids:
        return {}
    query = db.query(StockLevel).filter(StockLevel.warehouse_id.in_(warehouse_ids))
    if product_ids is not None:
        query = query.filter(StockLevel.product_id.in_(product_ids or {0}))
    out: dict[int, dict] = defaultdict(dict)
    for lv in query.order_by(StockLevel.id).all():
        key = (lv.product_id, lv.brand_id)
        out[lv.warehouse_id][key] = ({"min_qty": _dec(lv.min_qty), "moq": _dec(lv.moq), "supplier_id": lv.supplier_id}
                                     if detail else _dec(lv.min_qty))
    return out


def _levels(db: Session, warehouse_id: int, product_ids: set[int] | None = None) -> dict[tuple[int, int | None], Decimal]:
    return _levels_many(db, [warehouse_id], product_ids).get(warehouse_id, {})


def _host(accs: dict, product_id: int) -> Acc:
    """Dòng mang số không tách thương hiệu (ĐMH đang về) của một mã: dòng dùng chung, không có thì dòng đầu (tạo dòng trống nếu
    mã chưa có dòng nào)."""
    rows = sorted((a for (p, _), a in accs.items() if p == product_id), key=lambda a: (a.brand_id is not None, a.brand_id or 0))
    return rows[0] if rows else _acc(accs, product_id, None)


def _held_only(acc: Acc) -> bool:
    """Dòng chỉ có hàng giữ hộ (hàng của người khác): không tính vào tồn, không mang mức chung (bản rà vòng 3, G3-2)."""
    has_held = acc.held > 0 or acc.qty.get(HELD, ZERO) > 0
    return has_held and not (acc.on_hand or acc.transit_qty or acc.port_qty or acc.arriving or acc.qty.get(SCRAP, ZERO))


def _attach_levels(accs: dict, levels: dict[tuple[int, int | None], Decimal]) -> None:
    """Mức có thương hiệu gắn đúng dòng đó (trước). Mức chung (A1 chốt N2-1, N3-1): có hiệu lực khi mã còn ít nhất một dòng tồn
    chưa có mức riêng (gắn vào dòng đầu, cờ `level_common`), hoặc mã chưa có dòng tồn nào (gắn vào dòng không thương hiệu, tạo
    nếu chưa có). Mọi dòng tồn đã có mức riêng thì bỏ qua, không sinh dòng ma. Dòng chỉ có hàng giữ hộ không tính là dòng tồn."""
    stocked = {key for key, acc in accs.items() if not _held_only(acc)}
    for (product_id, brand_id), min_qty in sorted(levels.items(), key=lambda kv: kv[0][1] is None):
        if brand_id is not None:
            _acc(accs, product_id, brand_id).min_qty = min_qty
            continue
        rows = sorted((accs[k] for k in stocked if k[0] == product_id), key=lambda a: (a.brand_id is not None, a.brand_id or 0))
        free = [a for a in rows if a.min_qty is None]
        if rows and not free:
            continue
        target = free[0] if free else _acc(accs, product_id, None)
        target.min_qty = min_qty
        target.level_common = True


def _attach_levels_and_incoming(db: Session, accs: dict, level_wid: int, incoming: dict[str, Incoming], *,
                                product_ids: set[int] | None = None) -> None:
    """Gắn mức và ĐMH đang về theo mã. ĐMH (không tách thương hiệu) gắn vào dòng dùng chung, không có thì dòng đầu của mã."""
    _attach_levels(accs, _levels(db, level_wid, product_ids))
    code_to_id = {normalize_code(p.code): p.id for p in _products(db, {p for p, _ in accs}).values()}
    missing_codes = set(incoming) - set(code_to_id)
    if missing_codes:
        for code, product_id in db.query(Product.code, Product.id).filter(normalized(Product.code).in_(missing_codes)):
            code_to_id[normalize_code(code)] = product_id
    for code, more in incoming.items():
        if code in code_to_id and (product_ids is None or code_to_id[code] in product_ids):
            _host(accs, code_to_id[code]).incoming.merge(more)


def _short(acc: Acc, accs_of_product: list[Acc], usable_getter) -> Decimal | None:
    """Thiếu so với mức = mức − (dùng được + đang tới). Mức chung so với tổng mọi dòng của mã chưa có mức riêng (C2): IDA 30,
    ABA 50, mức chung 60 thì không thiếu. Mức của một thương hiệu chỉ so với dòng đó."""
    if acc.min_qty is None:
        return None
    if acc.level_common:
        have = sum((usable_getter(a) for a in accs_of_product if a is acc or a.min_qty is None), ZERO)
    else:
        have = usable_getter(acc)
    return max(ZERO, acc.min_qty - have)


def _transits(viewer: Viewer, tree: WarehouseTree, **kwargs) -> list[OpenTransit]:
    """Phiếu đang vận chuyển trong phạm vi `stock.read` của người xem (bản rà cụm a, C3)."""
    from .model import StockDoc

    return open_transits(viewer.db, tree, scope=viewer.scope(StockDoc), **kwargs)


# ════════════════════════════ Bộ lọc, xếp, phân trang chung ════════════════════════════

def param_int(params: dict, key: str) -> int | None:
    raw = str(params.get(key) or "").strip()
    if not raw:
        return None
    if not raw.lstrip("-").isdigit():
        raise HTTPException(400, f"Tham số {key} phải là số")
    return int(raw)


def _flag(params: dict, key: str) -> bool:
    return str(params.get(key) or "").strip().lower() in ("1", "true")


def with_serial_hits(viewer: Viewer, params: dict) -> dict:
    """Thêm khóa `_serial_hits` (các cặp mã hàng, thương hiệu của số seri trùng đúng `q`) để `_match_product` dùng; hỏi sổ seri
    một lần mỗi lần gọi, đã có khóa thì giữ (plan `261223-quet-seri-tim-ton` bản 0.2)."""
    if "_serial_hits" in params:
        return params
    from .serial_lookup import matched_items

    hits = matched_items(viewer.db, viewer.user, str(params.get("q") or ""), viewer.profile) if params.get("q") else set()
    return {**params, "_serial_hits": hits}


def _match_product(row: dict, params: dict) -> bool:
    """Lọc dòng theo ô tìm và bộ lọc mã. Dòng giữ lại nhờ số seri (mã, thương hiệu của seri trùng `q`) có `matched_serial` đúng;
    `_serial_hits` đến từ `with_serial_hits`, vắng là không tra seri."""
    keyword = str(params.get("q") or "").strip().lower()
    row["matched_serial"] = (row["product_id"], row["brand_id"]) in params.get("_serial_hits", ())
    if (keyword and not row["matched_serial"] and keyword not in row["product_code"].lower()
            and keyword not in row["product_name"].lower()):
        return False
    #  Plan 261216 rút gọn kho con mục 3.5: `item_role` là số Loại mã (nhận cả 0 *Chưa phân loại*), `item_group` là chữ Phân loại
    #  (không phân biệt hoa thường, bỏ khoảng trắng đầu cuối). Thay tham số `product_group` cũ.
    role = param_int(params, "item_role")
    if role is not None and int(row["item_role"] or 0) != role:
        return False
    group = str(params.get("item_group") or "").strip().casefold()
    if group and (row["group_name"] or "").strip().casefold() != group:
        return False
    brand = param_int(params, "brand_id")      # 0 là hàng dùng chung
    if brand == 0 and row["brand_id"] is not None:
        return False
    if brand and row["brand_id"] != brand:
        return False
    return True


#  Khóa phụ của dòng gộp (thay `id` của `with_stable_tiebreak`): đủ để hai dòng khác nhau không bao giờ bằng nhau.
_TIEBREAK_KEYS = ("product_id", "brand_id", "site_id", "sub_id", "condition", "lot_code", "owner_type", "id")


def _tiebreak(row: dict) -> tuple:
    out = []
    for key in _TIEBREAK_KEYS:
        value = row.get(key)
        out.append((False, value or "") if key == "lot_code" else (value is None, value if value is not None else 0))
    return tuple(out)


def _is_blank(value, is_text: bool) -> bool:
    return value is None or (is_text and not str(value).strip())


def _sort_page(rows: list[dict], params: dict, can_value: bool, default: tuple[str, str], *,
               applied: dict | None = None) -> tuple[list[dict], int]:
    """Xếp, cắt trang các dòng đã gộp trong bộ nhớ, cùng luật với `core/sort_order.py` (bản rà phần C mục 3):
    ô trống luôn xuống cuối cả hai chiều; khóa phụ cố định (giảm dần như `with_stable_tiebreak`) để trang sau không lặp dòng."""
    sort_by = str(params.get("sort_by") or "").strip() or default[0]
    direction = str(params.get("sort_dir") or "").strip().lower() or default[1]
    if sort_by in MONEY_KEYS and not can_value:
        sort_by = default[0]
    #  Cột một kho vật lý ở Kho tổng (plan 261229 bản 0.3 mục 5.2): `site_<id>` đọc ô `by_site[id]`; kho không có hàng là ô trống.
    #  A1 chốt 29/12: tên cột lạ, kho lạ, kho đang trống hay vừa mất quyền thì về cách xếp mặc định, không 400; `applied` nhận
    #  cách xếp thật đang dùng để màn vẽ đúng mũi tên ở tiêu đề cột.
    site_key = (sort_by if sort_by.startswith("site_") and rows and "by_site" in rows[0]
                and any(sort_by[5:] in r["by_site"] for r in rows) else None)
    if site_key:
        for r in rows:
            r[site_key] = r["by_site"].get(sort_by[5:])
    if not rows or sort_by not in rows[0]:     # bảng rỗng thì không biết cột có thật không: báo cách xếp mặc định
        sort_by = default[0]
    direction = direction if direction in ("asc", "desc") else default[1]
    if sort_by == default[0] and str(params.get("sort_by") or "").strip() not in ("", default[0]):
        direction = default[1]      # đã về mặc định thì chiều cũng của mặc định
    if applied is not None:
        applied.update(sort_by=sort_by, sort_dir=direction)
    sample = next((r.get(sort_by) for r in rows if r.get(sort_by) is not None), None)
    is_text = sample is not None and not isinstance(sample, (int, float, Decimal))
    rows.sort(key=_tiebreak, reverse=True)
    filled = [r for r in rows if not _is_blank(r.get(sort_by), is_text)]
    blank = [r for r in rows if _is_blank(r.get(sort_by), is_text)]
    value = (lambda r: str(r[sort_by])) if is_text else (lambda r: r[sort_by])
    filled.sort(key=value, reverse=direction == "desc")   # sort ổn định: dòng bằng nhau giữ thứ tự khóa phụ
    rows[:] = filled + blank
    total = len(rows)
    if site_key:
        for r in rows:
            r.pop(site_key, None)
    page = max(1, param_int(params, "page") or 1)
    size = min(5000, max(1, param_int(params, "page_size") or 50))
    return rows[(page - 1) * size: page * size], total


def _avg(value: Decimal, qty: Decimal) -> Decimal | None:
    return (value / qty).quantize(Decimal("0.0001")) if qty > 0 else None


# ════════════════════════════ Màn 1: cây kho ════════════════════════════

def _stock_map(balances) -> dict[int, set[int]]:
    """{kho con: các mã đang có tồn khác 0}: `has_stock` và `item_count` của `SubOut`."""
    out: dict[int, set[int]] = defaultdict(set)
    for b in balances:
        if _dec(b.qty) != 0:
            out[b.warehouse_id].add(b.product_id)
    return dict(out)


def _site_short_accs(viewer: Viewer, tree: WarehouseTree, balances: list[StockBalance],
                     transits: list[OpenTransit] | None) -> dict[int, list[Acc]]:
    """{kho vật lý: các dòng (mã, thương hiệu) thiếu so với mức}, cùng luật màn 2 (`_short`, dùng được + đang tới). Mức của mọi
    kho đọc một truy vấn (N-e). Dùng cho số mã thiếu ở màn 1 (N-c) và lọc *Chỉ mã thiếu* ở màn 8 cách xem kho con."""
    accs_of: dict[int, dict] = defaultdict(dict)
    for b in balances:
        site = tree.site_of(b.warehouse_id)
        if site is not None and balance_bucket(tree.by_id[b.warehouse_id], site_kind(site), b.condition, b.owner_type) == USABLE:
            _acc(accs_of[site.id], b.product_id, b.brand_id).qty[USABLE] += _dec(b.qty)
    for (sid, product_id, brand_id), qty in _arriving_by_site(transits or []).items():
        _acc(accs_of[sid], product_id, brand_id).arriving += qty
    sites = tree.all_sites()
    levels = _levels_many(viewer.db, [s.id for s in sites])
    out: dict[int, list[Acc]] = {}
    for site in sites:
        accs = accs_of[site.id]
        _attach_levels(accs, levels.get(site.id, {}))
        by_product: dict[int, list[Acc]] = defaultdict(list)
        for acc in accs.values():
            by_product[acc.product_id].append(acc)
        out[site.id] = [acc for acc in accs.values()
                        if (_short(acc, by_product[acc.product_id], lambda a: a.qty[USABLE] + a.arriving) or 0) > 0]
    return out


def _site_summary(viewer: Viewer, tree: WarehouseTree, balances: list[StockBalance],
                  transits: list[OpenTransit] | None = None) -> dict[int, dict]:
    """Số mã còn hàng, số mã thiếu, giá trị theo từng kho vật lý; tồn theo kho con. Số mã thiếu cùng luật màn 2 (N-c) và `None`
    khi người xem không có `stock.read` (G3)."""
    per_site: dict[int, dict] = defaultdict(lambda: {"items": defaultdict(lambda: ZERO), "value": ZERO, "companies": set()})
    sub_stock = _stock_map(balances)
    for b in balances:
        site = tree.site_of(b.warehouse_id)
        if site is None:
            continue
        bucket = balance_bucket(tree.by_id[b.warehouse_id], site_kind(site), b.condition, b.owner_type)
        if bucket in COUNTED_BUCKETS:
            entry = per_site[site.id]
            entry["items"][b.product_id] += _dec(b.qty)
            entry["value"] += _dec(b.value)
            entry["companies"].add(b.company_id)
    shorts = _site_short_accs(viewer, tree, balances, transits) if viewer.can_stock else None
    out = {}
    for site in tree.all_sites():
        entry = per_site.get(site.id) or {"items": {}, "value": ZERO, "companies": set()}
        out[site.id] = {"item_count": sum(1 for q in entry["items"].values() if q > 0),
                        "short_count": len(shorts.get(site.id, [])) if shorts is not None else None,
                        "value": entry["value"] if viewer.sees_money(entry["companies"]) else None}
    out["_sub_stock"] = sub_stock
    return out


def serialize_sub(db: Session, sub: Warehouse, *, has_stock: bool, has_docs: bool, groups: dict[int, list[tuple[int, str]]],
                  item_count: int = 0) -> dict:
    from .warehouse_tree import sub_kind_label

    pairs = groups.get(sub.id, [])
    return {"id": sub.id, "code": sub.code, "name": sub.name, "sub_kind": int(sub.sub_kind or 0),
            "sub_kind_label": sub_kind_label(sub.sub_kind), "sort_order": int(sub.sort_order or 0), "is_active": bool(sub.is_active),
            "counted": sub_counted(sub), "misa_code": sub.misa_code or "", "alias": sub.alias or "",
            "item_group_ids": [i for i, _ in pairs], "item_group_names": [n for _, n in pairs],
            "uses_stock_ledger": bool(sub.uses_stock_ledger), "has_stock": has_stock, "has_docs": has_docs,
            "item_count": item_count}


def item_groups_of(db: Session, sub_ids: list[int]) -> dict[int, list[tuple[int, str]]]:
    from app.modules.catalog.model import ItemGroup, WarehouseItemGroup

    if not sub_ids:
        return {}
    out: dict[int, list[tuple[int, str]]] = defaultdict(list)
    for wid, gid, name in (db.query(WarehouseItemGroup.warehouse_id, ItemGroup.id, ItemGroup.name)
                           .join(ItemGroup, ItemGroup.id == WarehouseItemGroup.item_group_id)
                           .filter(WarehouseItemGroup.warehouse_id.in_(sub_ids)).order_by(ItemGroup.name)):
        out[wid].append((gid, name))
    return out


def used_warehouse_ids(db: Session, ids: list[int]) -> set[int]:
    """Kho đã có phiếu hoặc dòng sổ (một truy vấn mỗi bảng)."""
    from .model import StockDoc, StockLedger

    if not ids:
        return set()
    used = {w for (w,) in db.query(StockLedger.warehouse_id).filter(StockLedger.warehouse_id.in_(ids)).distinct()}
    for column in (StockDoc.warehouse_id, StockDoc.to_warehouse_id, StockDoc.dest_warehouse_id):
        used |= {w for (w,) in db.query(column).filter(column.in_(ids)).distinct()}
    return used


def serialize_site(db: Session, site: Warehouse, tree: WarehouseTree, *, summary: dict | None, sub_stock: dict[int, set[int]],
                   used: set[int], groups: dict, names: dict) -> dict:
    from .warehouse_tree import warehouse_type_label

    kind = site_kind(site)
    subs = tree.subs_of.get(site.id, []) if kind != "total" else []
    summary = summary or {"item_count": 0, "short_count": 0, "value": None}
    return {"id": site.id, "code": site.code, "name": site.name, "warehouse_type": int(site.warehouse_type or 0),
            "warehouse_type_label": warehouse_type_label(site.warehouse_type) if kind != "total" else "Kho tổng",
            "kind": kind, "is_system": kind != "site", "is_active": bool(site.is_active), "company_id": site.company_id,
            "company_name": names["company"].get(site.company_id, ""), "supplier_id": site.supplier_id,
            "supplier_name": names["supplier"].get(site.supplier_id, ""), "misa_code": site.misa_code or "",
            "alias": site.alias or "", "address": site.address or "", "ward": site.ward or "", "province": site.province or "",
            "contact_name": site.contact_name or "", "contact_phone": site.contact_phone or "",
            "contact_email": site.contact_email or "", "receiving_hours": site.receiving_hours or "", "note": site.note or "",
            "subs": [serialize_sub(db, s, has_stock=s.id in sub_stock, has_docs=s.id in used, groups=groups,
                                   item_count=len(sub_stock.get(s.id, ()))) for s in subs],
            "item_count": summary["item_count"], "short_count": summary["short_count"], "value": summary["value"]}


def _names_for(db: Session, sites: list[Warehouse]) -> dict:
    from app.modules.company.model import Company
    from app.modules.supplier.model import Supplier

    company_ids = {s.company_id for s in sites if s.company_id}
    supplier_ids = {s.supplier_id for s in sites if s.supplier_id}
    return {"company": dict(db.query(Company.id, Company.name).filter(Company.id.in_(company_ids)).all()) if company_ids else {},
            "supplier": dict(db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_(supplier_ids)).all())
            if supplier_ids else {}}


def build_tree(viewer: Viewer) -> dict:
    db = viewer.db
    tree = load_tree(db)
    if tree.total is None:
        raise HTTPException(500, "Hệ thống thiếu dòng Kho tổng; báo quản trị hệ thống")
    all_sub_ids = [s.id for subs in tree.subs_of.values() for s in subs]
    balances = _balance_rows(viewer, all_sub_ids)
    summary = _site_summary(viewer, tree, balances, _transits(viewer, tree))
    sub_stock = summary.pop("_sub_stock")
    used = used_warehouse_ids(db, all_sub_ids)
    groups: dict = {}            # bảng phân loại hàng của kho con không đọc nữa (plan 261216 rút gọn kho con mục 3.5)
    names = _names_for(db, tree.all_sites())
    total_summary = build_total_matrix(viewer, {"page_size": 1})["kpi"]
    total = serialize_site(db, tree.total, tree, summary={"item_count": total_summary["items_in_stock"],
                                                          "short_count": total_summary["short_items"] if viewer.can_stock else None,
                                                          "value": total_summary["total_value"]},
                           sub_stock=sub_stock, used=used, groups=groups, names=names)
    ser = lambda s: serialize_site(db, s, tree, summary=summary.get(s.id), sub_stock=sub_stock, used=used, groups=groups,  # noqa: E731
                                   names=names)
    return {"total": total, "sites": [ser(s) for s in tree.sites], "system_sites": [ser(s) for s in tree.system_sites]}


def site_out(viewer: Viewer, site: Warehouse) -> dict:
    """Một kho vật lý theo dạng `SiteOut` (trả về sau khi tạo, sửa)."""
    db = viewer.db
    tree = load_tree(db)
    sub_ids = tree.sub_ids(site.id)
    balances = _balance_rows(viewer, sub_ids)
    summary = _site_summary(viewer, tree, balances, _transits(viewer, tree))
    sub_stock = summary.pop("_sub_stock")
    return serialize_site(db, site, tree, summary=summary.get(site.id), sub_stock=sub_stock,
                          used=used_warehouse_ids(db, sub_ids), groups={}, names=_names_for(db, [site]))


def sub_out(viewer: Viewer, sub: Warehouse) -> dict:
    db = viewer.db
    item_count = (db.query(func.count(func.distinct(StockBalance.product_id)))
                  .filter(StockBalance.warehouse_id == sub.id, StockBalance.qty != 0).scalar() or 0)
    return serialize_sub(db, sub, has_stock=item_count > 0, has_docs=sub.id in used_warehouse_ids(db, [sub.id]),
                         groups={}, item_count=int(item_count))


# ════════════════════════════ Màn 2: một kho vật lý ════════════════════════════

def _arriving_by_site(transits: list[OpenTransit]) -> dict[tuple[int, int, int | None], Decimal]:
    """{(site_id, product_id, brand_id): qty} hàng thường của mình đang tới."""
    out: dict = defaultdict(lambda: ZERO)
    for t in transits:
        if t.to_site_id is None:
            continue
        for ln in t.lines:
            if ln.condition == int(StockCondition.NORMAL) and ln.owner_type == int(StockOwner.OWN):
                out[(t.to_site_id, ln.product_id, ln.brand_id)] += ln.qty
    return out


def build_site_matrix(viewer: Viewer, site: Warehouse, params: dict) -> dict:
    db = viewer.db
    params = with_serial_hits(viewer, params)
    tree = load_tree(db)
    subs = tree.subs_of.get(site.id, [])
    sub_id = param_int(params, "sub_id")
    names = _names_for(db, [site])
    used = used_warehouse_ids(db, [s.id for s in subs])
    groups: dict = {}            # bảng phân loại hàng của kho con không đọc nữa (plan 261216 rút gọn kho con mục 3.5)
    #  Cột ngăn: bỏ ngăn đã tắt không còn tồn (ngăn thừa sau lần gộp); ngăn còn lại trả đủ, có `sub_kind` để màn đổi cột ngăn Dùng
    #  được thành *Tồn*.
    stocked = _stocked_sub_ids(db, [s.id for s in subs if not s.is_active])
    columns = [{"id": s.id, "code": s.code, "name": s.name, "kind": "sub", "sub_kind": int(s.sub_kind or 0),
                "counted": sub_counted(s)} for s in subs if s.is_active or s.id in stocked]
    if sub_id is not None:
        if sub_id not in {s.id for s in subs}:
            raise HTTPException(404, "Ngăn không thuộc kho vật lý này")
        return _sub_stock(viewer, site, tree, sub_id, params, columns, names, used, groups)

    rows, balances, transits = site_rows(viewer, site, params, tree=tree)
    kpi = {"items_in_stock": sum(1 for r in rows if r["on_hand_qty"] > 0),
           "value": _sum_money(viewer, rows, "value"),
           "defect_items": sum(1 for r in rows if r["defect_qty"] > 0),
           "pending_qc_items": sum(1 for r in rows if r["pending_qc_qty"] > 0),
           "short_items": sum(1 for r in rows if (r["short_qty"] or 0) > 0),
           "arriving_docs": sum(1 for t in transits if t.to_site_id == site.id)}
    role_summary = build_role_summary(rows)
    page, total = _sort_page(rows, params, viewer.can_value, ("product_code", "asc"))
    for r in page:
        r.pop("_companies", None)
    return {"site": serialize_site(db, site, tree, summary=None, sub_stock=_stock_map(balances), used=used,
                                   groups=groups, names=names),
            "subs": columns, "items": page, "total": total, "kpi": kpi, "role_summary": role_summary,
            "can_see_value": viewer.can_value, "scope_message": viewer.scope_message,
            "can_see_incoming": viewer.can_incoming}


def _stocked_sub_ids(db: Session, sub_ids: list[int]) -> set[int]:
    """Các kho con trong `sub_ids` còn dòng tồn số lượng hoặc giá trị khác 0."""
    if not sub_ids:
        return set()
    return {w for (w,) in db.query(StockBalance.warehouse_id).filter(
        StockBalance.warehouse_id.in_(sub_ids), (StockBalance.qty != 0) | (StockBalance.value != 0)).distinct()}


def _unit_totals(totals: dict[str, Decimal]) -> list[dict]:
    return [{"unit_name": unit, "qty": qty} for unit, qty in sorted(totals.items(), key=lambda kv: kv[0].casefold())]


def build_role_summary(rows: list[dict]) -> list[dict]:
    """Dòng gom đầu màn kho vật lý (plan 261216 rút gọn kho con mục 3.5, 7.2): mỗi Loại mã một mục, cộng tồn **Dùng được** theo
    đơn vị (khác đơn vị thì tách, ví dụ *1.200 cái · 30 cuộn*), kèm danh sách Phân loại cũng cộng theo đơn vị. Tính trên dòng đã
    lọc; dòng Dùng được bằng 0 không tính. Thứ tự Loại mã theo số, Phân loại theo chữ (trống xuống cuối)."""
    from app.core.product_codes import ITEM_ROLE_LABELS, ItemRole

    roles: dict[int, dict] = {}
    for row in rows:
        qty = _dec(row.get("usable_qty"))
        if qty == 0:
            continue
        role = int(row.get("item_role") or 0)
        unit = (row.get("unit_name") or "").strip()
        group = (row.get("group_name") or "").strip()
        entry = roles.setdefault(role, {"totals": defaultdict(lambda: ZERO), "groups": {}})
        entry["totals"][unit] += qty
        group_entry = entry["groups"].setdefault(group.casefold(), {"name": group, "totals": defaultdict(lambda: ZERO),
                                                                    "items": 0})
        group_entry["totals"][unit] += qty
        group_entry["items"] += 1
    out = []
    for role in sorted(roles):
        entry = roles[role]
        try:
            label = ITEM_ROLE_LABELS.get(ItemRole(role), "")
        except ValueError:
            label = ""
        groups = sorted(entry["groups"].values(), key=lambda g: (g["name"] == "", g["name"].casefold()))
        out.append({"item_role": role, "item_role_label": label, "totals": _unit_totals(entry["totals"]),
                    "item_count": sum(g["items"] for g in groups),
                    "groups": [{"item_group": g["name"], "totals": _unit_totals(g["totals"]), "item_count": g["items"]}
                               for g in groups]})
    return out


def site_rows(viewer: Viewer, site: Warehouse, params: dict, *, tree: WarehouseTree | None = None,
              product_ids: set[int] | None = None) -> tuple[list[dict], list[StockBalance], list[OpenTransit]]:
    """Mỗi (mã, thương hiệu) của một kho vật lý một dòng (màn 2), đã lọc theo `params`, chưa xếp, chưa cắt trang; dòng còn khóa
    `_companies`. Trả (dòng, dòng tồn, phiếu đang vận chuyển). `product_ids`: chỉ các mã này (báo cáo *Cần đặt thêm* KB06 đọc
    cùng số với màn 2, plan 261216 mục 3.1)."""
    db = viewer.db
    tree = tree or load_tree(db)
    kind = site_kind(site)
    subs = tree.subs_of.get(site.id, [])
    company_id = param_int(params, "company_id")
    balances = _balance_rows(viewer, [s.id for s in subs], company_id=company_id, product_ids=product_ids)
    accs: dict = {}
    for b in balances:
        sub = tree.by_id[b.warehouse_id]
        bucket = balance_bucket(sub, kind, b.condition, b.owner_type)
        acc = _acc(accs, b.product_id, b.brand_id)
        acc.cells[str(sub.id)] += _dec(b.qty)
        acc.qty[bucket] += _dec(b.qty)
        if bucket != HELD:
            acc.value[bucket] += _dec(b.value)
        acc.companies.add(b.company_id)
    transits = _transits(viewer, tree, company_id=company_id)
    for (sid, product_id, brand_id), qty in _arriving_by_site(transits).items():
        if sid == site.id and (product_ids is None or product_id in product_ids):
            _acc(accs, product_id, brand_id).arriving += qty
    codes = {w.code: site.id for w in [site, *subs]}
    product_codes = None if product_ids is None else {p.code for p in _products(db, product_ids).values()}
    incoming = {pcode: q for (col, pcode), q in _incoming(viewer, codes, product_codes, company_id=company_id).items()
                if col == site.id}
    _attach_levels_and_incoming(db, accs, site.id, incoming, product_ids=product_ids)

    products = _products(db, {p for p, _ in accs})
    brands = _brands(db, {b for _, b in accs})
    by_product: dict[int, list[Acc]] = defaultdict(list)
    for acc in accs.values():
        by_product[acc.product_id].append(acc)
    rows = []
    for acc in accs.values():
        money = viewer.sees_money(acc.companies)
        short = _short(acc, by_product[acc.product_id], lambda a: a.qty[USABLE] + a.arriving)
        row = {**_product_cols(acc, products, brands), "by_sub": dict(acc.cells), "on_hand_qty": acc.on_hand,
               "usable_qty": acc.qty[USABLE], "pending_qc_qty": acc.qty[PENDING_QC], "defect_qty": acc.qty[DEFECT],
               "scrap_qty": acc.qty[SCRAP], "held_qty": acc.qty[HELD], "arriving_qty": acc.arriving,
               **_incoming_cols(viewer, acc), "min_qty": acc.min_qty,
               "level_common": acc.level_common, "short_qty": short,
               "avg_cost": _avg(acc.on_hand_value, acc.on_hand) if money else None,
               "value": acc.on_hand_value if money else None, "scrap_value": acc.value[SCRAP] if money else None,
               "_companies": acc.companies}
        rows.append(row)
    rows = [r for r in rows if _match_product(r, params) and _site_flags(r, params)]
    return rows, balances, transits


def _incoming_cols(viewer: Viewer, acc: Acc) -> dict:
    return {"incoming_qty": acc.incoming.qty if viewer.can_incoming else None,
            "incoming_unconverted": unconverted_rows(acc.incoming.other)}


def _site_flags(row: dict, params: dict) -> bool:
    if _flag(params, "short") and not (row.get("short_qty") or 0) > 0:
        return False
    if _flag(params, "defect") and not row.get("defect_qty", 0) > 0:
        return False
    if _flag(params, "pending_qc") and not row.get("pending_qc_qty", 0) > 0:
        return False
    if (_flag(params, "incoming") and row.get("incoming_qty") is not None        # thiếu quyền ĐMH: bỏ qua lọc
            and not row["incoming_qty"] > 0 and not row["incoming_unconverted"]):
        return False
    return True


def _sum_money(viewer: Viewer, rows: list[dict], key: str) -> Decimal | None:
    """Tổng tiền của cả bảng: chỉ có khi người xem thấy tiền mọi công ty của mọi dòng."""
    companies = set().union(*(r.get("_companies", set()) for r in rows)) if rows else set()
    if not viewer.sees_money(companies):
        return None
    return sum((r[key] or ZERO for r in rows), ZERO)


def _lot_rows(db: Session, lot_ids: set) -> list:
    """(id, số lô, hạn dùng) của các lô; hạn dùng hiện cạnh cột Lô (thiết kế lô 08 mục 3.3)."""
    from app.modules.stock.model import StockLot

    if not lot_ids:
        return []
    return db.query(StockLot.id, StockLot.lot_no, StockLot.exp_date).filter(StockLot.id.in_(lot_ids)).all()


def _sub_stock(viewer: Viewer, site: Warehouse, tree: WarehouseTree, sub_id: int, params: dict, columns: list,
               names: dict, used: set, groups: dict) -> dict:
    db = viewer.db
    balances = _balance_rows(viewer, [sub_id], company_id=param_int(params, "company_id"))
    products = _products(db, {b.product_id for b in balances})
    brands = _brands(db, {b.brand_id for b in balances})
    lot_ids = {b.lot_id for b in balances if b.lot_id}
    lot_rows = _lot_rows(db, lot_ids)
    lots, expiry = {i: no for i, no, _ in lot_rows}, {i: exp for i, _, exp in lot_rows}
    held = int(tree.by_id[sub_id].sub_kind or 0) == int(SubWarehouseKind.HELD)
    last_in = _last_in_by_balance(db, sub_id)
    owner_names = list_owner_names(db, {_owner_key(b) for b in balances})
    rows = []
    for b in balances:
        product = products.get(b.product_id)
        money = viewer.sees_money({b.company_id}) and not held and int(b.owner_type or 1) == int(StockOwner.OWN)
        rows.append({"product_id": b.product_id, "product_code": product.code if product else b.product_code,
                     "product_name": product.name if product else "", "brand_id": b.brand_id,
                     "brand_name": brands.get(b.brand_id, "") if b.brand_id else "", "unit_name": product.unit if product and product.stock_unit_id else "",
                     "group_name": product.item_group if product else "", "item_role": int(product.item_role or 0) if product else 0,
                     "condition": int(b.condition or 1),
                     "company_id": b.company_id, "lot_id": b.lot_id, "owner_id": int(b.owner_id or 0),
                     "lot_code": lots.get(b.lot_id, ""), "exp_date": expiry.get(b.lot_id), "owner_type": int(b.owner_type or 1),
                     "owner_name": owner_names.get(_owner_key(b), ""), "qty": _dec(b.qty),
                     "avg_cost": _avg(_dec(b.value), _dec(b.qty)) if money else None, "value": _dec(b.value) if money else None,
                     "last_in_date": b.last_in_date, "last_out_date": b.last_out_date, "_companies": {b.company_id},
                     **last_in.get(_balance_key(b), {"last_in_doc_id": None, "last_in_doc_code": "", "last_in_reason": ""})})
    rows = [r for r in rows if _match_product(r, params)]
    sub_kind = int(tree.by_id[sub_id].sub_kind or 0)
    if _flag(params, "defect"):
        rows = [r for r in rows if sub_kind == int(SubWarehouseKind.DEFECT) or r["condition"] == int(StockCondition.DEFECT)]
    if _flag(params, "pending_qc"):
        rows = [r for r in rows if sub_kind == int(SubWarehouseKind.PENDING_QC)
                or r["condition"] in (int(StockCondition.PENDING_QC), int(StockCondition.RECOVERED))]
    if _flag(params, "short"):   # mã thiếu so với mức của cả kho vật lý
        site_params = {k: v for k, v in params.items() if k not in ("sub_id", "page", "sort_by", "sort_dir", "defect", "pending_qc")}
        short = build_site_matrix(viewer, site, {**site_params, "short": "1", "page_size": "5000"})["items"]
        short_ids = {r["product_id"] for r in short}
        rows = [r for r in rows if r["product_id"] in short_ids]
    kpi = {"items_in_stock": len({r["product_id"] for r in rows if r["qty"] > 0}), "value": _sum_money(viewer, rows, "value"),
           "defect_items": 0, "pending_qc_items": 0, "short_items": 0, "arriving_docs": 0}
    page, total = _sort_page(rows, params, viewer.can_value, ("product_code", "asc"))
    for r in page:
        r.pop("_companies", None)
    return {"site": serialize_site(db, site, tree, summary=None, sub_stock=_stock_map(balances), used=used,
                                   groups=groups, names=names),
            "subs": columns, "items": page, "total": total, "kpi": kpi, "can_see_value": viewer.can_value, "scope_message": viewer.scope_message,
            "can_see_incoming": viewer.can_incoming}


# ════════════════════════════ Màn 3 và màn 8: Kho tổng ════════════════════════════

def _total_accs(viewer: Viewer, tree: WarehouseTree, params: dict, *, product_ids: set[int] | None = None) -> tuple[dict, list]:
    """Gộp mọi dòng tồn theo (mã, thương hiệu) theo luật Kho tổng. Trả (accs, columns)."""
    db = viewer.db
    company_id = param_int(params, "company_id")
    balances = _balance_rows(viewer, None, company_id=company_id, product_ids=product_ids)
    accs: dict = {}
    columns: dict[int, dict] = {}
    for b in balances:
        located = column_of(tree, b.warehouse_id)
        if located is None:
            continue
        col, kind = located
        bucket = balance_bucket(tree.by_id[b.warehouse_id], kind, b.condition, b.owner_type)
        qty, value = _dec(b.qty), _dec(b.value)
        acc = _acc(accs, b.product_id, b.brand_id)
        if bucket == HELD:
            acc.held += qty
            continue
        acc.companies.add(b.company_id)
        columns.setdefault(col.id, {"id": col.id, "code": col.code, "name": col.name, "kind": kind, "sub_kind": None,
                                    "counted": True, "_sort": (0 if kind == "site" else 1, int(col.sort_order or 0), col.code)})
        if bucket == SCRAP:
            if kind == "site":
                acc.qty[SCRAP] += qty
                acc.value[SCRAP] += value
            continue
        if bucket == DEFECT:
            acc.defect_all += qty
            acc.defect_all_value += value
        if bucket == PENDING_QC:
            acc.pending_all += qty
        if kind == "transit":
            acc.transit_qty += qty
            acc.transit_value += value
            if bucket == USABLE:
                acc.transit_usable += qty
        elif kind == "port":
            acc.port_qty += qty
            acc.port_value += value
            if bucket == USABLE:
                acc.port_usable += qty
        else:
            acc.cells[str(col.id)] += qty
            acc.qty[bucket] += qty
            acc.value[bucket] += value
    for site in tree.all_sites():   # cột kho vật lý chưa có hàng vẫn hiện
        kind = site_kind(site)
        columns.setdefault(site.id, {"id": site.id, "code": site.code, "name": site.name, "kind": kind, "sub_kind": None,
                                     "counted": True, "_sort": (0 if kind == "site" else 1, int(site.sort_order or 0), site.code)})
    for acc in accs.values():
        acc.arriving = acc.transit_usable + acc.port_usable
    codes = None if product_ids is None else {p.code for p in _products(db, product_ids).values()}
    incoming = {pcode: q for (_, pcode), q in _incoming(viewer, None, codes, company_id=company_id).items()}
    _attach_levels_and_incoming(db, accs, tree.total.id, incoming, product_ids=product_ids)
    ordered = sorted(columns.values(), key=lambda c: c.pop("_sort"))
    return accs, ordered


def _total_row(viewer: Viewer, acc: Acc, accs_of_product: list[Acc], products, brands) -> dict:
    money = viewer.sees_money(acc.companies)
    on_sites = acc.on_hand
    total_qty = on_sites + acc.transit_qty + acc.port_qty
    total_value = acc.on_hand_value + acc.transit_value + acc.port_value
    short = _short(acc, accs_of_product, lambda a: a.qty[USABLE] + a.arriving)
    reorder = max(ZERO, short - acc.incoming.qty) if short is not None and viewer.can_incoming else None
    return {**_product_cols(acc, products, brands), "by_site": dict(acc.cells), "transit_qty": acc.transit_qty,
            "port_qty": acc.port_qty, "total_qty": total_qty, "total_value": total_value if money else None,
            "usable_qty": acc.qty[USABLE], "pending_qc_qty": acc.pending_all, "defect_qty": acc.defect_all,
            "defect_value": acc.defect_all_value if money else None, "scrap_qty": acc.qty[SCRAP],
            "arriving_qty": acc.arriving, **_incoming_cols(viewer, acc),
            "min_qty": acc.min_qty, "level_common": acc.level_common, "short_qty": short,
            "reorder_qty": reorder, "held_qty": acc.held, "avg_cost": _avg(total_value, total_qty) if money else None,
            "value": total_value if money else None, "scrap_value": acc.value[SCRAP] if money else None,
            "_companies": acc.companies}


def _total_rows(viewer: Viewer, params: dict, *, product_ids: set[int] | None = None,
                tree: WarehouseTree | None = None) -> tuple[list[dict], list[dict], WarehouseTree]:
    tree = tree or load_tree(viewer.db)
    if tree.total is None:
        raise HTTPException(500, "Hệ thống thiếu dòng Kho tổng; báo quản trị hệ thống")
    accs, columns = _total_accs(viewer, tree, params, product_ids=product_ids)
    products = _products(viewer.db, {p for p, _ in accs})
    brands = _brands(viewer.db, {b for _, b in accs})
    by_product: dict[int, list[Acc]] = defaultdict(list)
    for acc in accs.values():
        by_product[acc.product_id].append(acc)
    rows = [_total_row(viewer, acc, by_product[acc.product_id], products, brands) for acc in accs.values()]
    kinds = {c["id"]: c["kind"] for c in columns}
    rows = [r for r in rows if _match_product(r, params) and _total_flags(r, params, kinds)]
    if param_int(params, "sub_kind") != int(SubWarehouseKind.HELD):   # mã chỉ có hàng giữ hộ: không hiện, trừ khi lọc Giữ hộ
        rows = [r for r in rows if not (r["held_qty"] > 0 and r["total_qty"] == 0 and r["scrap_qty"] == 0
                                        and r["min_qty"] is None and not r["incoming_qty"] and not r["incoming_unconverted"])]
    return rows, columns, tree


def _total_flags(row: dict, params: dict, kinds: dict[int, str]) -> bool:
    site_id = param_int(params, "site_id")
    if site_id is not None:
        have = {"transit": row["transit_qty"], "port": row["port_qty"]}.get(kinds.get(site_id, "site"),
                                                                            row["by_site"].get(str(site_id), ZERO))
        if not have > 0:
            return False
    kind = param_int(params, "sub_kind")
    if kind == 2 and not row["pending_qc_qty"] > 0:
        return False
    if kind == 3 and not row["defect_qty"] > 0:
        return False
    if kind == 5 and not row["scrap_qty"] > 0:
        return False
    if kind == 1 and not row["usable_qty"] > 0:
        return False
    if kind == 4 and not row["held_qty"] > 0:
        return False
    return _site_flags(row, params)


def build_total_matrix(viewer: Viewer, params: dict, *, late_days: int = 7) -> dict:
    params = with_serial_hits(viewer, params)
    rows, columns, tree = _total_rows(viewer, params)
    transits = _transits(viewer, tree, company_id=param_int(params, "company_id"))
    late = param_int(params, "late_days")
    late = late if late is not None else late_days
    kpi = {"items_in_stock": sum(1 for r in rows if r["total_qty"] > 0),
           "total_value": _sum_money(viewer, rows, "total_value"), "defect_value": _sum_money(viewer, rows, "defect_value"),
           "defect_items": sum(1 for r in rows if r["defect_qty"] > 0),
           "short_items": sum(1 for r in rows if (r["short_qty"] or 0) > 0),
           "transit_docs": len(transits), "transit_late_docs": sum(1 for t in transits if t.days > late)}
    applied: dict = {}
    page, total = _sort_page(rows, params, viewer.can_value, ("product_code", "asc"), applied=applied)
    for r in page:
        r.pop("_companies", None)
    return {"sites": columns, "items": page, "total": total, **applied, "kpi": kpi, "can_see_value": viewer.can_value, "scope_message": viewer.scope_message,
            "can_see_incoming": viewer.can_incoming}


def _in_last_in_range(rows: list[dict], params: dict) -> list[dict]:
    """Ô *Nhập gần nhất* của Tồn kho (plan 261229 bản 0.3 mục 5.3): `last_in_from`, `last_in_to` (yyyy-mm-dd, tính cả hai đầu)
    lọc theo ngày vào gần nhất của dòng; dòng chưa có ngày vào bị loại khi có một trong hai đầu."""
    bounds = []
    for key in ("last_in_from", "last_in_to"):
        raw = str(params.get(key) or "").strip()
        try:
            bounds.append(date.fromisoformat(raw) if raw else None)
        except ValueError:
            raise HTTPException(400, f"Ngày không hợp lệ: {raw}") from None
    start, end = bounds
    if start is None and end is None:
        return rows
    if start and end and end < start:
        raise HTTPException(400, "Đến ngày phải sau từ ngày")
    return [r for r in rows if r.get("last_in_date") and (start is None or r["last_in_date"] >= start)
            and (end is None or r["last_in_date"] <= end)]


def _last_in_by_item(viewer: Viewer, params: dict) -> dict[tuple, date]:
    """Ngày vào gần nhất của mỗi (mã, thương hiệu) trên các dòng tồn người xem thấy, cùng lọc công ty, chỉ các ngăn cộng vào
    tồn (`COUNTED_BUCKETS`, như cột Tổng; chuyển vào Chờ hủy hay giữ hộ không làm mã trông như mới về): ô lọc *Nhập gần nhất*
    ở cách xem mỗi mã."""
    tree = load_tree(viewer.db)
    out: dict[tuple, date] = {}
    for b in _balance_rows(viewer, None, company_id=param_int(params, "company_id")):
        located = column_of(tree, b.warehouse_id)
        if located is None or balance_bucket(tree.by_id[b.warehouse_id], located[1], b.condition,
                                             b.owner_type) not in COUNTED_BUCKETS:
            continue
        key = (b.product_id, b.brand_id)
        if b.last_in_date and (key not in out or b.last_in_date > out[key]):
            out[key] = b.last_in_date
    return out


def build_lookup(viewer: Viewer, params: dict) -> dict:
    mode = str(params.get("mode") or "item").strip()
    if mode not in ("item", "sub"):
        raise HTTPException(400, "mode phải là item hoặc sub")
    params = with_serial_hits(viewer, params)
    if mode == "item":
        rows, columns, _ = _total_rows(viewer, params)
        keep = ("product_id", "product_code", "product_name", "brand_id", "brand_name", "unit_name", "group_name", "item_role", "usable_qty", "held_qty",
                "defect_qty", "pending_qc_qty", "transit_qty", "port_qty", "total_qty", "scrap_qty", "incoming_qty",
                "incoming_unconverted",
                "arriving_qty", "avg_cost", "value", "min_qty", "level_common", "short_qty", "reorder_qty", "_companies", "scrap_value",
                "defect_value", "matched_serial")
        rows = [{k: r[k] for k in keep} for r in rows]
        if params.get("last_in_from") or params.get("last_in_to"):     # chỉ đọc lại dòng tồn khi có lọc
            last_in = _last_in_by_item(viewer, params)
            rows = _in_last_in_range([{**r, "last_in_date": last_in.get((r["product_id"], r["brand_id"]))} for r in rows],
                                     params)
            for r in rows:
                r.pop("last_in_date", None)
        kpi = {"items_in_stock": sum(1 for r in rows if r["total_qty"] > 0), "total_value": _sum_money(viewer, rows, "value"),
               "defect_value": _sum_money(viewer, rows, "defect_value"), "scrap_value": _sum_money(viewer, rows, "scrap_value"),
               "short_items": sum(1 for r in rows if (r["short_qty"] or 0) > 0)}
        applied: dict = {}
        page, total = _sort_page(rows, params, viewer.can_value, ("product_code", "asc"), applied=applied)
        for r in page:
            for k in ("_companies", "scrap_value", "defect_value"):
                r.pop(k, None)
        return {"mode": mode, "sites": columns, "items": page, "total": total, **applied, "kpi": kpi, "can_see_value": viewer.can_value, "scope_message": viewer.scope_message,
            "can_see_incoming": viewer.can_incoming}
    rows = sub_rows(viewer, params)
    site_id, kind = param_int(params, "site_id"), param_int(params, "sub_kind")
    rows = [r for r in rows if (site_id is None or r["site_id"] == site_id) and (kind is None or r["sub_kind"] == kind)]
    if _flag(params, "defect"):
        rows = [r for r in rows if r["_defect"] > 0]
    if _flag(params, "pending_qc"):
        rows = [r for r in rows if r["_pending"] > 0]
    rows = _in_last_in_range(rows, params)
    #  Mã thiếu so với mức của kho vật lý chứa dòng (cùng luật màn 2).
    tree = load_tree(viewer.db)
    company_id = param_int(params, "company_id")
    balances = _balance_rows(viewer, [i for subs in tree.subs_of.values() for i in (s.id for s in subs)], company_id=company_id)
    short_pairs = {(sid, acc.product_id) for sid, accs in _site_short_accs(
        viewer, tree, balances, _transits(viewer, tree, company_id=company_id)).items() for acc in accs}
    if _flag(params, "short"):
        rows = [r for r in rows if (r["site_id"], r["product_id"]) in short_pairs]
    kpi = {"items_in_stock": len({r["product_id"] for r in rows if r["qty"] > 0}),
           "total_value": _sum_money(viewer, [r for r in rows if r["sub_kind"] != int(SubWarehouseKind.SCRAP)], "value"),   # Hủy riêng (N-f)
           "defect_value": _sum_money(viewer, [r for r in rows if r["sub_kind"] == 3], "value"),
           "scrap_value": _sum_money(viewer, [r for r in rows if r["sub_kind"] == 5], "value"),
           "short_items": len({(r["site_id"], r["product_id"]) for r in rows} & short_pairs)}
    applied: dict = {}
    page, total = _sort_page(rows, params, viewer.can_value, ("product_code", "asc"), applied=applied)
    for r in page:
        for k in ("_companies", "_defect", "_pending"):
            r.pop(k, None)
    columns = [{"id": s.id, "code": s.code, "name": s.name, "kind": site_kind(s), "sub_kind": None, "counted": True}
               for s in tree.all_sites()]
    return {"mode": mode, "sites": columns, "items": page, "total": total, **applied, "kpi": kpi, "can_see_value": viewer.can_value, "scope_message": viewer.scope_message,
            "can_see_incoming": viewer.can_incoming}


def sub_rows(viewer: Viewer, params: dict, *, product_ids: set[int] | None = None, site_id: int | None = None,
             by_company: bool = False) -> list[dict]:
    """Mỗi mã, thương hiệu, kho con một dòng (có cả Giữ hộ, Hủy, kho hệ thống, kho cũ chưa xếp).

    `by_stock_line=1`: tách tiếp theo khóa dòng tồn (công ty, tình trạng, lô, chủ hàng), mỗi dòng mang đủ khóa để chọn nhiều dòng
    chuyển hủy (phase-02 mục 11.1, `ScrapDraftIn`); mặc định các ô khóa đó là null. `by_company`: chỉ tách thêm theo công ty
    (màn 7, A1 19/12: tồn tính riêng từng công ty nên bảng phải nêu công ty), các ô khóa khác vẫn null."""
    db = viewer.db
    tree = load_tree(db)
    split = _flag(params, "by_stock_line")
    wids = None
    if site_id is not None:
        wids = tree.sub_ids(site_id)
    balances = _balance_rows(viewer, wids, company_id=param_int(params, "company_id"), product_ids=product_ids)
    groups: dict[tuple, dict] = {}
    for b in balances:
        located = column_of(tree, b.warehouse_id)
        if located is None:
            continue
        col, kind = located
        sub = tree.by_id[b.warehouse_id]
        if split:
            line_key = (b.company_id, int(b.condition or 1), b.lot_id, int(b.owner_type or 1), int(b.owner_id or 0))
        else:
            line_key = (b.company_id if by_company else None, None, None, None, None)
        key = (b.product_id, b.brand_id, sub.id, *line_key)
        row = groups.setdefault(key, {"product_id": b.product_id, "brand_id": b.brand_id, "site": col, "kind": kind, "sub": sub,
                                      "qty": ZERO, "value": ZERO, "held": ZERO, "defect": ZERO, "pending": ZERO,
                                      "last_in_date": None, "companies": set()})
        bucket = balance_bucket(sub, kind, b.condition, b.owner_type)
        row["qty"] += _dec(b.qty)
        if bucket == DEFECT:
            row["defect"] += _dec(b.qty)
        elif bucket == PENDING_QC:
            row["pending"] += _dec(b.qty)
        if bucket != HELD:
            row["value"] += _dec(b.value)
        else:
            row["held"] += _dec(b.qty)
        row["companies"].add(b.company_id)
        if b.last_in_date and (row["last_in_date"] is None or b.last_in_date > row["last_in_date"]):
            row["last_in_date"] = b.last_in_date
    products = _products(db, {k[0] for k in groups})
    brands = _brands(db, {k[1] for k in groups})
    last_docs = _last_in_docs(viewer, {k[:3] for k in groups}, company_id=param_int(params, "company_id"),
                              by_company=by_company and not split)
    lot_ids = {k[5] for k in groups if k[5]}
    lot_rows = _lot_rows(db, lot_ids)
    lots, expiry = {i: no for i, no, _ in lot_rows}, {i: exp for i, _, exp in lot_rows}
    #  Tên chủ hàng như `SubStockRow.owner_name` (A1 15/12): kho không gắn công ty thì màn không còn phải tự ghép *Công ty <id>*.
    owners = list_owner_names(db, {(k[6], k[7], k[3]) for k in groups}) if split else {}
    out = []
    for (product_id, brand_id, sub_id, company_id, condition, lot_id, owner_type, owner_id), g in groups.items():
        acc = Acc(product_id, brand_id)
        held_only = g["held"] == g["qty"]
        money = viewer.sees_money(g["companies"]) and not held_only
        sub = g["sub"]
        system = g["kind"] in ("transit", "port")
        doc = last_docs.get((product_id, brand_id, sub_id, company_id) if by_company and not split
                            else (product_id, brand_id, sub_id))
        out.append({**_product_cols(acc, products, brands), "site_id": g["site"].id, "site_name": g["site"].name,
                    "sub_id": sub_id, "sub_name": sub.name,
                    "sub_kind": None if g["kind"] == "transit" else (int(sub.sub_kind or 0) or None),
                    "site_kind": g["kind"] if system else "site", "qty": g["qty"],
                    "avg_cost": _avg(g["value"], g["qty"] - g["held"]) if money else None,
                    "value": g["value"] if money else None, "last_in_date": g["last_in_date"],
                    "last_in_doc_id": doc[0] if doc else None, "last_in_doc_code": doc[1] if doc else "",
                    "company_id": company_id, "condition": condition, "lot_id": lot_id,
                    "lot_code": lots.get(lot_id, "") if lot_id else "",
                    "exp_date": expiry.get(lot_id) if lot_id else None, "owner_type": owner_type, "owner_id": owner_id,
                    "owner_name": owners.get((owner_type, owner_id, company_id), "") if split else "",
                    "_companies": g["companies"], "_defect": g["defect"], "_pending": g["pending"]})
    return [r for r in out if _match_product(r, params)]


def _owner_key(row) -> tuple:
    return (int(row.owner_type or StockOwner.OWN), int(row.owner_id or 0), row.company_id)


def _balance_key(row) -> tuple:
    return (row.company_id, row.product_id, row.brand_id, row.lot_id, int(row.condition or 1), int(row.owner_type or 1),
            int(row.owner_id or 0))


def _last_in_by_balance(db: Session, sub_id: int) -> dict[tuple, dict]:
    """Lần vào gần nhất (dòng sổ dương) của mỗi dòng tồn ở một kho con: số phiếu, lý do (05-man-hinh D6). Một truy vấn gộp lấy id
    dòng sổ lớn nhất theo khóa dòng tồn, rồi đọc phiếu và lý do của các dòng đó."""
    from .model import StockDoc, StockLedger, StockReason

    cols = (StockLedger.company_id, StockLedger.product_id, StockLedger.brand_id, StockLedger.lot_id, StockLedger.condition,
            StockLedger.owner_type, StockLedger.owner_id)
    ids = [i for (i,) in db.query(func.max(StockLedger.id)).filter(StockLedger.warehouse_id == sub_id, StockLedger.qty > 0,
                                                                     StockLedger.is_reversal.is_(False))   # G2-3: không tính phiếu hủy
           .group_by(*cols).all()]
    if not ids:
        return {}
    ledgers = db.query(StockLedger).filter(StockLedger.id.in_(ids)).all()
    docs = {d.id: d for d in db.query(StockDoc).filter(StockDoc.id.in_({lg.doc_id for lg in ledgers})).all()}
    reason_ids = {lg.reason_id for lg in ledgers if lg.reason_id}
    reasons = dict(db.query(StockReason.id, StockReason.name).filter(StockReason.id.in_(reason_ids)).all()) if reason_ids else {}
    out = {}
    for lg in ledgers:
        doc = docs.get(lg.doc_id)
        out[_balance_key(lg)] = {"last_in_doc_id": lg.doc_id, "last_in_doc_code": (doc.doc_no or doc.code) if doc else "",
                                 "last_in_reason": reasons.get(lg.reason_id, "")}
    return out


def _last_in_docs(viewer: Viewer, keys: set[tuple[int, int | None, int]], *, company_id: int | None = None,
                  by_company: bool = False) -> dict[tuple, tuple[int, str]]:
    """Phiếu vào gần nhất (dòng sổ dương, không tính phiếu hủy) của mỗi (mã, thương hiệu, kho con). Chỉ dòng sổ trong phạm vi
    `stock` của người xem và đúng `company_id` gửi lên (C6 bản rà vòng 2: kho con hệ thống chứa hàng nhiều công ty).
    `by_company`: tách thêm theo công ty, khóa trả về là (mã, thương hiệu, kho con, công ty) (màn 7, A1 19/12)."""
    from .model import StockDoc, StockLedger

    if not keys:
        return {}
    group = [StockLedger.product_id, StockLedger.brand_id, StockLedger.warehouse_id]
    if by_company:
        group.append(StockLedger.company_id)
    query = (viewer.db.query(*group, func.max(StockLedger.id))
             .filter(StockLedger.product_id.in_({p for p, _, _ in keys}), StockLedger.warehouse_id.in_({w for _, _, w in keys}),
                     StockLedger.qty > 0, StockLedger.is_reversal.is_(False)))
    cond = viewer.scope(StockLedger)
    if cond is not None:
        query = query.filter(cond)
    if company_id is not None:
        query = query.filter(StockLedger.company_id == company_id)
    latest = query.group_by(*group).all()
    ledger_ids = {lid for *_, lid in latest}
    if not ledger_ids:
        return {}
    docs = dict(viewer.db.query(StockLedger.id, StockLedger.doc_id).filter(StockLedger.id.in_(ledger_ids)).all())
    codes = {d.id: d.doc_no or d.code for d in viewer.db.query(StockDoc).filter(StockDoc.id.in_(set(docs.values()))).all()}
    return {tuple(key): (docs[lid], codes.get(docs[lid], "")) for *key, lid in latest if tuple(key[:3]) in keys}


def build_expand(viewer: Viewer, product: Product, brand_id: int | None, params: dict) -> dict:
    db = viewer.db
    tree = load_tree(db)
    rows = sub_rows(viewer, params, product_ids={product.id})
    if brand_id is not None:
        rows = [r for r in rows if (r["brand_id"] or 0) == brand_id]
    subs = [{k: r[k] for k in ("site_id", "site_name", "sub_id", "sub_name", "sub_kind", "site_kind", "brand_id", "brand_name",
                               "qty", "value", "last_in_date", "last_in_doc_id", "last_in_doc_code")} for r in rows]
    return {"subs": subs, "transit": transit_lines(viewer, tree, product.id, brand_id, param_int(params, "company_id"))}


def _direction(t: OpenTransit, site_id: int | None) -> str | None:
    """`out` khi kho đang xem là kho đi, `in` khi là kho đến; `None` ở Kho tổng (không có `site_id`)."""
    if site_id is None:
        return None
    if t.from_site_id == site_id:
        return "out"
    return "in" if t.to_site_id == site_id else None


def _site_ref(tree: WarehouseTree, site_id: int | None) -> dict:
    return {"id": site_id, "name": tree.by_id[site_id].name if site_id else ""}


def transit_lines(viewer: Viewer, tree: WarehouseTree, product_id: int, brand_id: int | None, company_id: int | None,
                  site_id: int | None = None) -> list[dict]:
    """Phiếu chuyển còn hàng của một mã. Có `site_id` thì chỉ phiếu đi hoặc đến kho vật lý đó (so theo id, không theo tên),
    kèm `direction`."""
    out = []
    for t in _transits(viewer, tree, product_id=product_id, company_id=company_id):
        if site_id is not None and site_id not in (t.from_site_id, t.to_site_id):
            continue
        qty = sum((ln.qty for ln in t.lines if brand_id is None or (ln.brand_id or 0) == brand_id), ZERO)
        if qty <= 0:
            continue
        src, dst = _site_ref(tree, t.from_site_id), _site_ref(tree, t.to_site_id)
        out.append({"doc_id": t.doc.id, "doc_code": t.doc.doc_no or t.doc.code, "from_site_id": src["id"],
                    "from_name": src["name"], "to_site_id": dst["id"], "to_name": dst["name"], "shipped_at": t.doc.doc_date,
                    "qty": qty, "direction": _direction(t, site_id)})
    return out


def build_transit_docs(viewer: Viewer, params: dict) -> dict:
    tree = load_tree(viewer.db)
    late = param_int(params, "late_days")
    late = 7 if late is None else late
    site_id = param_int(params, "site_id")
    rows = []
    for t in _transits(viewer, tree, company_id=param_int(params, "company_id")):
        is_late = t.days > late
        if _flag(params, "only_late") and not is_late:
            continue
        if site_id is not None and site_id not in (t.from_site_id, t.to_site_id):
            continue
        src, dst = _site_ref(tree, t.from_site_id), _site_ref(tree, t.to_site_id)
        rows.append({"id": t.doc.id, "code": t.doc.doc_no or t.doc.code, "from_site_id": src["id"], "from_name": src["name"],
                     "to_site_id": dst["id"], "to_name": dst["name"], "shipped_at": t.doc.doc_date,
                     "item_count": len({ln.product_id for ln in t.lines}), "days": t.days, "is_late": is_late,
                     "direction": _direction(t, site_id)})
    page, total = _sort_page(rows, params, False, ("days", "desc"))
    return {"items": page, "total": total}

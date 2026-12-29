"""Thẻ *Các lô của mã này* ở Chi tiết một mã (màn Lô hàng đợt 1, plan `doc/erp/kho/plans/261229-man-lo-hang-dot-1` mục 3.3, 6).

`GET /api/stock/items/{product_code}/lots?warehouse_id&company_id&brand_id&page&page_size=10`: mỗi lô mỗi kho vật lý một dòng
(cột Kho), hạn dùng gần nhất trước, chưa ghi hạn nằm cuối. `no_lot_qty` là phần tồn không gắn lô (dòng *Chưa ghi lô*),
`total_qty` là tổng tồn của mã cùng bộ lọc, để tổng của thẻ bằng tồn của mã: `Σ qty các lô + no_lot_qty == total_qty`.

Tồn tính đúng luật ô *Tồn tại kho* / *Kho tổng* (`kpi.qty` của chi tiết mã): chỉ các ngăn cộng vào tồn (`COUNTED_BUCKETS` theo
`balance_bucket`: Dùng được, Chờ kiểm, Lỗi), KHÔNG gồm Chờ hủy, Giữ hộ (kể cả giữ hộ ở Đang vận chuyển); lô chỉ còn hàng ở hai
ngăn đó coi là hết hàng, không hiện dòng (plan bản 0.2 mục 9 chốt 2; Agent 4 rà 29/12). Phạm vi `stock.read`, không trả
tiền. `warehouse_id` là kho vật lý (gồm mọi ngăn) hoặc một ngăn; `site_id` (tên của trang chi tiết mã) cũng nhận.
"""
from collections import defaultdict
from decimal import Decimal

from fastapi import HTTPException

from app.core.vn_time import vn_today
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .item_serials import brand_cond
from .model import StockBalance, StockLot
from .stock_matrix import ZERO, Viewer, column_of, param_int
from .warehouse_tree import COUNTED_BUCKETS, balance_bucket, load_tree

PAGE_SIZE = 10
PAGE_SIZE_MAX = 100


def _warehouse_ids(tree, warehouse_id: int | None) -> list[int] | None:
    """Kho vật lý thì mọi ngăn của nó; một ngăn (hay kho cũ chưa xếp) thì chính nó; trống là mọi kho."""
    if warehouse_id is None:
        return None
    if warehouse_id not in tree.by_id:
        raise HTTPException(404, "Không thấy kho")
    subs = tree.sub_ids(warehouse_id)
    return list(subs) if subs else [warehouse_id]


def _page(params: dict) -> tuple[int, int]:
    page = max(1, param_int(params, "page") or 1)
    size = param_int(params, "page_size") or PAGE_SIZE
    return page, max(1, min(size, PAGE_SIZE_MAX))


SORTS = ("lot_no", "supplier", "exp_date", "warehouse", "qty")


def _sort(keys: list, raw, lots: dict, suppliers: dict, sites: dict, qty: dict) -> None:
    """`sort` (plan 0.3 mục 5.2): tên cột, dấu trừ là giảm; mặc định `exp_date`. Giá trị trống luôn nằm cuối, bằng nhau thì
    xếp tiếp theo lô rồi kho để trang không nhảy dòng. Tên ngoài danh sách: 400."""
    raw = str(raw or "exp_date").strip()
    desc = raw.startswith("-")
    name = raw[1:] if raw.startswith("-") else raw     # chỉ nhận `tên` hoặc `-tên`; `--tên` là 400
    if name not in SORTS:
        raise HTTPException(400, f"Không sắp xếp được theo {name}; dùng một trong: {', '.join(SORTS)}")

    def value(key):
        lot = lots.get(key[0])
        if name == "lot_no":
            return (lot.lot_no or "").lower() if lot is not None else None
        if name == "supplier":
            return (suppliers.get(lot.supplier_id) or "").lower() if lot is not None and lot.supplier_id else None
        if name == "exp_date":
            return lot.exp_date if lot is not None else None
        if name == "warehouse":
            return (sites[key[1]].name or "").lower()
        return qty[key]

    #  Nền ổn định khi bằng nhau: số lô, tên kho, rồi id (trang không nhảy dòng).
    keys.sort(key=lambda k: ((lots[k[0]].lot_no or "").lower() if k[0] in lots else "", sites[k[1]].name or "", k))
    present = sorted((k for k in keys if value(k) is not None), key=value, reverse=desc)
    keys[:] = present + [k for k in keys if value(k) is None]        # trống luôn cuối


def build_item_lots(viewer: Viewer, product_code: str, params: dict) -> dict:
    db = viewer.db
    product = db.query(Product).filter(Product.code == product_code).first()
    if product is None:
        raise HTTPException(404, "Không thấy mã hàng")
    tree = load_tree(db)
    warehouse_id = param_int(params, "warehouse_id")
    if warehouse_id is None:
        warehouse_id = param_int(params, "site_id")
    wids = _warehouse_ids(tree, warehouse_id)

    query = db.query(StockBalance.warehouse_id, StockBalance.lot_id, StockBalance.qty, StockBalance.condition,
                     StockBalance.owner_type).filter(
        StockBalance.product_id == product.id, StockBalance.qty != 0)
    cond = viewer.scope(StockBalance)
    if cond is not None:
        query = query.filter(cond)
    if wids is not None:
        query = query.filter(StockBalance.warehouse_id.in_(wids or [0]))
    company_id = param_int(params, "company_id")
    if company_id is not None:
        query = query.filter(StockBalance.company_id == company_id)
    brand = brand_cond(StockBalance.brand_id, param_int(params, "brand_id"))
    if brand is not None:
        query = query.filter(brand)

    per_lot_site: dict[tuple[int, int], Decimal] = defaultdict(lambda: ZERO)
    sites: dict[int, object] = {}
    total = no_lot = ZERO
    for wid, lot_id, qty, condition, owner_type in query:
        located = column_of(tree, wid)      # cùng cách ô tồn xếp dòng tồn vào kho
        if located is None or balance_bucket(tree.by_id[wid], located[1], condition, owner_type) not in COUNTED_BUCKETS:
            continue
        qty = Decimal(qty or 0)
        total += qty
        if lot_id is None:
            no_lot += qty
            continue
        site = located[0]
        sites[site.id] = site
        per_lot_site[(int(lot_id), site.id)] += qty

    keys = [k for k, q in per_lot_site.items() if q != 0]
    lot_ids = {lot_id for lot_id, _site in keys}
    lots = {lot.id: lot for lot in db.query(StockLot).filter(StockLot.id.in_(lot_ids or {0}))}
    supplier_ids = {lot.supplier_id for lot in lots.values() if lot.supplier_id}
    suppliers = dict(db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_(supplier_ids or {0})).all())
    today = vn_today()

    _sort(keys, params.get("sort"), lots, suppliers, sites, per_lot_site)
    page, size = _page(params)
    items = []
    for lot_id, site_id in keys[(page - 1) * size: page * size]:
        lot = lots.get(lot_id)
        exp = lot.exp_date if lot is not None else None
        items.append({
            "lot_id": lot_id, "lot_no": lot.lot_no if lot is not None else "",
            "supplier": ({"id": lot.supplier_id, "name": suppliers.get(lot.supplier_id, "")}
                         if lot is not None and lot.supplier_id else None),
            "exp_date": exp, "days_left": (exp - today).days if exp else None,
            "warehouse": {"id": site_id, "name": sites[site_id].name},
            "qty": per_lot_site[(lot_id, site_id)],
        })
    return {"items": items, "total": len(keys), "page": page, "page_size": size,
            "lot_count": len({lot_id for lot_id, _site in keys if per_lot_site[(lot_id, _site)] > 0}),
            "no_lot_qty": no_lot, "total_qty": total}

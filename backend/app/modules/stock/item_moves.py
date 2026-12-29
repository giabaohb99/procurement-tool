"""Bảng phiếu và bảng ĐMH của Chi tiết một mã có trang, lọc, xếp ở máy chủ (màn Lô hàng đợt 1, plan
`doc/erp/kho/plans/261229-man-lo-hang-dot-1` bản 0.3 mục 5).

`GET /api/stock/items/{product_code}/moves?site_id&company_id&brand_id&date_from&date_to&serial&sort&page&page_size`:
- mỗi dòng giống một dòng `moves` của `GET items/{code}` (cùng khóa, tiền theo quyền như cũ);
- `sort`: `date`, `doc_code`, `in_qty`, `out_qty`, dấu trừ là giảm; mặc định `-date` (mới nhất trước, cùng ngày thì ghi sổ sau
  trước, rồi id giảm); `sort=date` ngược lại hoàn toàn. Các cột khác bằng nhau thì xếp tiếp mới nhất trước;
- `balance_qty`, `balance_value` (*Tồn sau*) luôn theo thứ tự thời gian trên mọi dòng sổ của mã trong phạm vi và bộ lọc
  (kể cả trước kỳ), không theo `sort`, chỉ cộng các ngăn tính vào tồn (không Chờ hủy, Giữ hộ; dòng chỉ chạm hai ngăn đó vẫn liệt
  kê, `counted` false, Tồn sau không đổi), nên Tồn sau của dòng mới nhất bằng ô tồn cùng bộ lọc: một câu cộng nhóm theo dòng của trang (`_balances`), không nạp cả sổ lên bộ nhớ;
- `opening_qty`, `opening_value`: tồn ngay trước dòng cũ nhất của trang khi xếp theo ngày; trang rỗng là tồn đầu kỳ;
  `null` khi lọc `serial` hoặc xếp theo cột khác. Lọc `serial` là lịch sử vào ra của một cái, bỏ giới hạn kỳ (R7);
- trống kỳ là từ đầu tháng tới hôm nay, như đường chi tiết.

`GET /api/stock/items/{product_code}/purchase-orders?site_id&company_id&date_from&date_to&sort&page&page_size`: mọi dòng ĐMH
của mã có Ngày đặt trong kỳ (trống là không giới hạn), dòng giống `purchase_orders` của đường chi tiết; `sort`: `order_date`,
`po_code`, `remaining_qty`, mặc định `-order_date`. Người không đủ quyền (xem tiền, ĐMH, yêu cầu thanh toán) nhận 200
`{items: [], total: 0, visible: false}` để màn ẩn thẻ.
"""
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import and_, case, func, or_

from app.core.vn_time import vn_today
from app.modules.product.model import Product

from . import item_serials
from .item_detail import (_ledger_query, _parse_date, can_see_orders, doc_describer, internal_doc_ids, move_dict, po_lines,
                          po_rows)
from .counted_rows import counted_cond, counted_warehouse_ids, is_counted
from .model import StockDoc, StockLedger
from .stock_matrix import ZERO, Viewer, param_int
from .warehouse_admin import load_site
from .warehouse_tree import load_tree

PAGE_SIZE = 10
PAGE_SIZE_MAX = 100
MOVE_SORTS = ("date", "doc_code", "in_qty", "out_qty")
ORDER_SORTS = ("order_date", "po_code", "remaining_qty")
_QTY, _MONEY = Decimal("0.001"), Decimal("0.01")


def _page(params: dict) -> tuple[int, int]:
    page = max(1, param_int(params, "page") or 1)
    size = param_int(params, "page_size") or PAGE_SIZE
    return page, max(1, min(size, PAGE_SIZE_MAX))


def _sort_param(raw, default: str, allowed: tuple) -> tuple[str, bool]:
    raw = str(raw or default).strip()
    name = raw[1:] if raw.startswith("-") else raw     # chỉ nhận `tên` hoặc `-tên`; `--tên` là 400
    if name not in allowed:
        raise HTTPException(400, f"Không sắp xếp được theo {name}; dùng một trong: {', '.join(allowed)}")
    return name, raw.startswith("-")


def _load(viewer: Viewer, product_code: str, params: dict):
    product = viewer.db.query(Product).filter(Product.code == product_code).first()
    if product is None:
        raise HTTPException(404, "Không thấy mã hàng")
    tree = load_tree(viewer.db)
    site_id = param_int(params, "site_id")
    site = load_site(viewer.db, site_id) if site_id is not None else None
    return product, tree, site


def _dec(value, step: Decimal) -> Decimal:
    return Decimal(str(value or 0)).quantize(step)


def _sees_money(viewer: Viewer, base) -> bool:
    """Như đường chi tiết: xem tiền khi được xem tiền mọi công ty có sổ kho của mã mà người xem thấy. Người xem tiền mọi công ty
    thì khỏi đọc danh sách công ty (câu này quét cả sổ của mã)."""
    if not viewer.can_value or viewer.value_companies is None:
        return viewer.can_value
    return viewer.sees_money({c for (c,) in base.with_entities(StockLedger.company_id).distinct()})


def _key(row) -> tuple:
    return row.doc_date, row.posted_at, row.id


def _up_to(row):
    """Dòng sổ ghi trước hoặc chính là `row` theo thứ tự thời gian (ngày, giờ ghi sổ, id)."""
    return or_(StockLedger.doc_date < row.doc_date,
               and_(StockLedger.doc_date == row.doc_date,
                    or_(StockLedger.posted_at < row.posted_at,
                        and_(StockLedger.posted_at == row.posted_at, StockLedger.id <= row.id))))


def _balances(base, rows, counted) -> dict[int, tuple[Decimal, Decimal]]:
    """*Tồn sau* (số, tiền) của từng dòng trong trang theo thứ tự thời gian trên mọi dòng sổ của `base`, không nạp cả sổ:
    một câu cộng các dòng sổ tới dòng mới nhất của trang, chia nhóm theo dòng trang đứng ngay sau (nhóm j là các dòng sau dòng
    j-1 tới hết dòng j), rồi cộng dồn các nhóm. Trang đổi thứ tự xếp vẫn ra cùng số. Chỉ cộng dòng sổ `counted` (ngăn cộng
    vào tồn, `counted_rows`): L-4, A1 chốt 29/12, Tồn sau không gồm Chờ hủy, Giữ hộ, khớp ô tồn của trang."""
    if not rows:
        return {}
    ordered = sorted(rows, key=_key)
    bucket = case(*[(_up_to(r), i) for i, r in enumerate(ordered)], else_=len(ordered))
    last = ordered[-1]
    sums = {int(b): (q, v) for b, q, v in base.filter(StockLedger.doc_date <= last.doc_date, _up_to(last))
            .with_entities(bucket.label("bucket"), func.sum(case((counted, StockLedger.qty), else_=0)),
                           func.sum(case((counted, StockLedger.amount), else_=0)))
            .group_by("bucket")}
    out, qty, value = {}, ZERO, ZERO
    for i, r in enumerate(ordered):
        q, v = sums.get(i, (0, 0))
        qty, value = qty + _dec(q, _QTY), value + _dec(v, _MONEY)
        out[r.id] = (qty, value)
    return out


def build_item_moves(viewer: Viewer, product_code: str, params: dict) -> dict:
    db = viewer.db
    product, tree, site = _load(viewer, product_code, params)
    warehouse_ids = tree.sub_ids(site.id) if site is not None else None
    today = vn_today()
    date_from = _parse_date(params.get("date_from"), today.replace(day=1))
    date_to = _parse_date(params.get("date_to"), today)
    if date_to < date_from:
        raise HTTPException(400, "Đến ngày phải sau từ ngày")
    sort, desc = _sort_param(params.get("sort"), "-date", MOVE_SORTS)
    page, size = _page(params)
    base = _ledger_query(viewer, product, warehouse_ids, param_int(params, "company_id"), param_int(params, "brand_id"))
    money = _sees_money(viewer, base)

    chrono = (StockLedger.doc_date, StockLedger.posted_at, StockLedger.id)
    query = base
    counted_ids = counted_warehouse_ids(tree)
    counted = counted_cond(StockLedger, counted_ids)

    serial = str(params.get("serial") or "").strip()
    if serial:
        keep = item_serials.serial_line_ids(db, product.id, serial)
        cond = [StockLedger.doc_line_id.in_(keep or {0})]
    else:
        cond = [StockLedger.doc_date >= date_from, StockLedger.doc_date <= date_to]
    total = base.filter(*cond).count()

    newest = [c.desc() for c in chrono]
    if sort == "date":
        order = newest if desc else [c.asc() for c in chrono]
    else:
        if sort == "doc_code":
            query = query.join(StockDoc, StockDoc.id == StockLedger.doc_id)
            key = func.coalesce(func.nullif(StockDoc.doc_no, ""), StockDoc.code)
        elif sort == "in_qty":
            key = case((StockLedger.qty > 0, StockLedger.qty), else_=0)
        else:
            key = case((StockLedger.qty < 0, -StockLedger.qty), else_=0)
        order = [key.desc() if desc else key.asc(), *newest]
    ledger = query.filter(*cond).order_by(*order).offset((page - 1) * size).limit(size).all()
    balances = _balances(base, ledger, counted)
    doc_ids = {r.doc_id for r in ledger}
    #  Chuyển nội bộ chỉ xét các chân cộng vào tồn: chuyển Dùng được sang Chờ hủy là một lần xuất khỏi tồn (L-4).
    internal = internal_doc_ids(base.filter(StockLedger.doc_id.in_(doc_ids or {0}), StockLedger.is_transfer_leg.is_(True),
                                            counted).all())
    describe = doc_describer(db, ledger)
    serials = (item_serials.line_serials(db, {r.doc_line_id for r in ledger})
               if ledger and item_serials.has_serials(db, product.id) else {})
    items = []
    for r in ledger:
        move = move_dict(viewer, tree, r, describe, *balances[r.id], money, internal)
        move["counted"] = is_counted(r.warehouse_id, r.owner_type, counted_ids)   # false: dòng chỉ chạm Chờ hủy, Giữ hộ
        move["serial_ranges"] = serials.get(r.doc_line_id)
        items.append(move)

    opening_qty = opening_value = None
    if not serial and sort == "date":
        if ledger:
            oldest = min(ledger, key=_key)
            own = is_counted(oldest.warehouse_id, oldest.owner_type, counted_ids)
            opening_qty = balances[oldest.id][0] - (_dec(oldest.qty, _QTY) if own else ZERO)
            opening_value = balances[oldest.id][1] - (_dec(oldest.amount, _MONEY) if own else ZERO)
        else:   # kỳ không có phiếu, hoặc trang quá cuối: tồn đầu kỳ
            q, v = base.filter(StockLedger.doc_date < date_from, counted).with_entities(
                func.coalesce(func.sum(StockLedger.qty), 0), func.coalesce(func.sum(StockLedger.amount), 0)).one()
            opening_qty, opening_value = _dec(q, _QTY), _dec(v, _MONEY)
        if not money:
            opening_value = None
    return {"items": items, "total": total, "page": page, "page_size": size,
            "opening_qty": opening_qty, "opening_value": opening_value}


def build_item_purchase_orders(viewer: Viewer, product_code: str, params: dict) -> dict:
    product, tree, site = _load(viewer, product_code, params)
    warehouse_ids = tree.sub_ids(site.id) if site is not None else None
    company_id = param_int(params, "company_id")
    sort, desc = _sort_param(params.get("sort"), "-order_date", ORDER_SORTS)
    page, size = _page(params)
    raw_from, raw_to = str(params.get("date_from") or "").strip(), str(params.get("date_to") or "").strip()
    date_from = _parse_date(raw_from, None) if raw_from else None
    date_to = _parse_date(raw_to, None) if raw_to else None
    if date_from and date_to and date_to < date_from:
        raise HTTPException(400, "Đến ngày phải sau từ ngày")
    #  Cùng luật thẻ ĐMH của đường chi tiết: xem tiền theo các công ty có sổ kho của mã mà người xem thấy (G5).
    money = _sees_money(viewer, _ledger_query(viewer, product, warehouse_ids, company_id))
    if not can_see_orders(viewer, money):
        return {"items": [], "total": 0, "page": page, "page_size": size, "visible": False}
    codes = [w.code for w in [site, *tree.subs_of.get(site.id, [])]] if site is not None else None
    lines = po_lines(viewer, product, company_id, codes, date_from, date_to, recent_only=False)   # mới nhất trước

    def value(line):
        item, po, remaining, _ = line
        if sort == "order_date":
            return po.order_date or None
        if sort == "po_code":
            return (po.code or "").casefold() or None
        return remaining

    present = [x for x in lines if value(x) is not None]
    present.sort(key=value, reverse=desc)       # sort ổn định: bằng nhau thì giữ mới nhất trước
    lines = present + [x for x in lines if value(x) is None]
    return {"items": po_rows(viewer, product, lines[(page - 1) * size: page * size]), "total": len(lines),
            "page": page, "page_size": size, "visible": True}


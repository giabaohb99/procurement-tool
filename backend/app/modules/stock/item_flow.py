"""Biểu đồ *Hàng vào ra* ở chi tiết một mã (bao-CR-810, plan `doc/erp/kho/plans/261219-bieu-do-va-bao-cao-kho/plan.md` mục 3).

Mỗi cột là một tuần (khoảng tới 92 ngày) hoặc một tháng: lượng nhập, lượng xuất, tồn cuối cột, số phiếu. Đọc thẳng sổ kho của mã
(chỉ mục `ix_tab_stock_ledger_product_date`), cùng phạm vi và bộ lọc với màn chi tiết mã (`item_detail._ledger_query`).

- Chỉ hàng của mình (giữ hộ người khác không tính), mọi tình trạng, mọi kho con của kho đang xem.
- Phiếu chuyển mà mọi chân người xem thấy cộng lại bằng 0 là chuyển nội bộ (hai đầu cùng trong kho đang xem): không vẽ thành
  nhập, xuất; tồn không đổi.
- Phiếu hủy trừ vào đúng chiều của phiếu gốc: hủy phiếu nhập làm giảm cột nhập, không thành xuất.
"""
from bisect import bisect_right
from datetime import date, timedelta
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func

from app.core.vn_time import vn_today
from app.modules.product.model import Product

from .counted_rows import counted_cond, counted_warehouse_ids
from .item_detail import _ledger_query, _parse_date, internal_doc_ids
from .model import StockLedger
from .stock_matrix import ZERO, Viewer, param_int
from .warehouse_admin import load_site
from .warehouse_tree import load_tree

DEFAULT_DAYS = 90            # Q1 đã chốt: 90 ngày gần nhất
WEEK_LIMIT_DAYS = 92         # khoảng tới đây vẽ theo tuần, dài hơn theo tháng
MAX_DAYS = 3 * 366


def spans(start: date, end: date, bucket: str) -> list[tuple[date, date]]:
    """Chia [start, end] thành cột tuần (thứ Hai đến Chủ nhật) hoặc tháng lịch; cột đầu và cột cuối bị cắt theo khoảng."""
    out = []
    cur = start
    while cur <= end:
        if bucket == "week":
            stop = cur + timedelta(days=6 - cur.weekday())
        else:
            stop = (cur.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        stop = min(stop, end)
        out.append((cur, stop))
        cur = stop + timedelta(days=1)
    return out


def read_range(params: dict) -> tuple[date, date, str]:
    """Khoảng ngày và kiểu cột từ tham số; mặc định 90 ngày tới hôm nay, cột tự chọn theo độ dài."""
    end = _parse_date(params.get("date_to"), vn_today())
    start = _parse_date(params.get("date_from"), end - timedelta(days=DEFAULT_DAYS - 1))
    if start > end:
        raise HTTPException(400, "Từ ngày phải trước đến ngày")
    if (end - start).days > MAX_DAYS:
        raise HTTPException(400, "Khoảng xem tối đa 3 năm")
    bucket = str(params.get("bucket") or "auto").strip()
    if bucket not in ("auto", "week", "month"):
        raise HTTPException(400, "Kiểu cột chỉ nhận auto, week, month")
    if bucket == "auto":
        bucket = "week" if (end - start).days + 1 <= WEEK_LIMIT_DAYS else "month"
    return start, end, bucket


def build_item_flow(viewer: Viewer, product_code: str, params: dict) -> dict:
    db = viewer.db
    product = db.query(Product).filter(Product.code == product_code).first()
    if product is None:
        raise HTTPException(404, "Không thấy mã hàng")
    start, end, bucket = read_range(params)
    site_id = param_int(params, "site_id")
    site = load_site(db, site_id) if site_id is not None else None
    tree = load_tree(db)
    warehouse_ids = tree.sub_ids(site.id) if site is not None else None
    #  L-4 (A1 chốt 29/12): một cách tính cho cả trang chi tiết mã: chỉ các ngăn cộng vào tồn (không Chờ hủy, Giữ hộ), như ô
    #  tồn và Tồn sau; chuyển Dùng được sang Chờ hủy là một lần xuất.
    base = (_ledger_query(viewer, product, warehouse_ids, param_int(params, "company_id"), param_int(params, "brand_id"))
            .filter(counted_cond(StockLedger, counted_warehouse_ids(tree))))
    opening = Decimal(str(base.filter(StockLedger.doc_date < start)
                          .with_entities(func.coalesce(func.sum(StockLedger.qty), 0)).scalar() or 0))
    rows = (base.filter(StockLedger.doc_date >= start, StockLedger.doc_date <= end)
            .with_entities(StockLedger.doc_id, StockLedger.doc_date, StockLedger.qty, StockLedger.is_transfer_leg,
                           StockLedger.is_reversal).all())
    internal = internal_doc_ids(rows)
    cols = spans(start, end, bucket)
    starts = [a for a, _ in cols]
    acc = [{"in": ZERO, "out": ZERO, "net": ZERO, "docs": set()} for _ in cols]
    for r in rows:
        qty = Decimal(str(r.qty))
        cell = acc[bisect_right(starts, r.doc_date) - 1]
        cell["net"] += qty
        if qty == 0 or (r.is_transfer_leg and r.doc_id in internal):
            continue
        cell["docs"].add(r.doc_id)
        if not r.is_reversal:
            if qty > 0:
                cell["in"] += qty
            else:
                cell["out"] -= qty
        elif qty < 0:          # hủy phiếu nhập: trừ vào cột nhập
            cell["in"] += qty
        else:                  # hủy phiếu xuất: trừ vào cột xuất
            cell["out"] -= qty
    points, running = [], opening
    for (a, b), cell in zip(cols, acc, strict=True):
        running += cell["net"]
        points.append({"start": a, "end": b, "in_qty": cell["in"], "out_qty": cell["out"], "end_qty": running,
                       "doc_count": len(cell["docs"])})
    return {"product_code": product.code, "unit_name": product.unit if product.stock_unit_id else "", "site_id": site.id if site is not None else None,
            "date_from": start, "date_to": end, "bucket": bucket, "opening_qty": opening, "points": points,
            "total_in": sum((p["in_qty"] for p in points), ZERO), "total_out": sum((p["out_qty"] for p in points), ZERO),
            "closing_qty": running}

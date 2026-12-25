"""Trang tổng quan của màn Báo cáo kho khi chưa chọn báo cáo (bao-CR-810, plan
`doc/erp/kho/plans/261219-bieu-do-va-bao-cao-kho/plan.md` mục 4.1): năm ô số và ba biểu đồ, cùng phạm vi kho với các báo cáo.

Ô và hình tiền chỉ có khi người xem giữ `stock_value.read`; không có thì hình đếm số mã, số dòng. Mỗi ô, mỗi hình kèm `report` để
giao diện mở báo cáo chi tiết tương ứng.

Ô *Lô sắp hết hạn* (25/12/2026, đối chiếu vòng 2 mục B11) đứng sau ô *Cần đặt thêm*, kèm `filter` để mở KB05 lọc sẵn 30 ngày.
"""
from collections import defaultdict
from dataclasses import replace
from datetime import timedelta

from sqlalchemy import func

from app.core.vn_time import vn_today

from .item_flow import spans
from .model import StockDoc, StockLedger
from .report_charts import ZERO, _num, tile

FLOW_DAYS = 90
#  Ô *Lô sắp hết hạn* (đối chiếu vòng 2 mục B11): cùng luật KB05 với ô *Hết hạn trong số ngày tới* = 30, gồm cả lô đã quá hạn
#  còn hàng. 30 ngày khớp mốc chữ cam của cột Hạn dùng ở giao diện (`EXPIRY_SOON_DAYS`).
EXPIRING_SOON_DAYS = 30


def _doc_weeks(ctx) -> tuple[list[dict], int, int]:
    """Số phiếu nhập, phiếu xuất mỗi tuần trong 90 ngày. Không tính phiếu chuyển, phiếu hủy và phiếu đã bị hủy; phiếu là nhập
    khi tổng số lượng người xem thấy dương, xuất khi âm."""
    from .report_service import _scoped

    end = vn_today()
    start = end - timedelta(days=FLOW_DAYS - 1)
    reversed_ids = ctx.db.query(StockDoc.reverses_doc_id).filter(StockDoc.reverses_doc_id.isnot(None))
    docs = (_scoped(ctx.db.query(StockLedger.doc_id, StockLedger.doc_date, func.sum(StockLedger.qty)), ctx, StockLedger)
            .filter(StockLedger.doc_date >= start, StockLedger.doc_date <= end, StockLedger.is_transfer_leg.is_(False),
                    StockLedger.is_reversal.is_(False), StockLedger.doc_id.notin_(reversed_ids))
            .group_by(StockLedger.doc_id, StockLedger.doc_date).all())
    weeks = [{"start": a, "end": b, "in_docs": 0, "out_docs": 0} for a, b in spans(start, end, "week")]
    total_in = total_out = 0
    for _, doc_date, qty in docs:
        net = _num(qty)
        if net == 0:
            continue
        week = next(w for w in weeks if w["start"] <= doc_date <= w["end"])
        if net > 0:
            week["in_docs"] += 1
            total_in += 1
        else:
            week["out_docs"] += 1
            total_out += 1
    return weeks, total_in, total_out


def build_overview(ctx) -> dict:
    from .report_service import DEFECT_SCRAP_KINDS, _line_bucket, _stock_lines, build_defect_scrap, build_lots, build_reorder

    money = ctx.can_value
    _, lines = _stock_lines(ctx)
    by_site: dict[str, dict] = {}
    codes: set[int] = set()
    for r in lines:
        if _line_bucket(r) in ("held", "scrap") or _num(r["qty"]) <= 0:
            continue
        codes.add(r["product_id"])
        if r["site_kind"] == "transit":
            #  Đang vận chuyển không phải kho vật lý (soát dev 21/12): mã vẫn tính ở ô số, không thành một thanh của hình.
            continue
        site = by_site.setdefault(str(r["site_id"] or r["site_name"]), {
            "key": str(r["site_id"] or r["site_name"]), "label": r["site_name"], "site_id": r["site_id"], "codes": set(),
            "value": ZERO})
        site["codes"].add(r["product_id"])
        site["value"] += _num(r.get("value"))
    stock_items = sorted(({"key": s["key"], "label": s["label"], "site_id": s["site_id"],
                           "values": {"stock": s["value"] if money else len(s["codes"])}} for s in by_site.values()),
                         key=lambda i: -i["values"]["stock"])

    reorder = build_reorder(replace(ctx, params={"only_need": True})).rows
    empty = sum(1 for r in reorder if _num(r.get("usable_qty")) <= 0)
    bad = build_defect_scrap(replace(ctx, params={})).rows
    bad_codes = len({r["product_code"] for r in bad})
    labels = dict(DEFECT_SCRAP_KINDS)
    key_of = {label: key for key, label in DEFECT_SCRAP_KINDS}
    bad_sites: dict[str, dict] = {}
    for r in bad:
        item = bad_sites.setdefault(str(r["site_id"] or r["site_name"]), {
            "key": str(r["site_id"] or r["site_name"]), "label": r["site_name"], "site_id": r["site_id"],
            "values": defaultdict(lambda: ZERO)})
        item["values"][key_of[r["kind_label"]]] += _num(r.get("value")) if money else 1
    weeks, docs_in, docs_out = _doc_weeks(ctx)
    expiring = build_lots(replace(ctx, params={"expiring_days": EXPIRING_SOON_DAYS})).rows
    expiring_lots = {r["lot_id"] for r in expiring}
    expired_lots = {r["lot_id"] for r in expiring if r["days_left"] is not None and r["days_left"] < 0}

    tiles = [tile("items_in_stock", "Mã đang tồn", len(codes), hint=f"ở {len(by_site)} kho vật lý"),
             {**tile("reorder", "Cần đặt thêm", len(reorder), tone="warning" if reorder else None,
                     hint=f"{empty} dòng đã hết hàng dùng được" if empty else None), "report": "KB06"},
             {**tile("expiring_lots", "Lô sắp hết hạn", len(expiring_lots), tone="warning" if expiring_lots else None,
                     hint=f"trong {EXPIRING_SOON_DAYS} ngày tới" + (f", {len(expired_lots)} lô đã hết hạn" if expired_lots else "")
                     #  Ô đếm LÔ; KB05 liệt kê lô × kho × nhãn, một lô ở nhiều kho thành nhiều dòng (Agent 4 rà mục 14 điểm c).
                     + (f"; báo cáo hiện {len(expiring)} dòng vì một lô có thể nằm ở nhiều kho" if len(expiring) != len(expiring_lots)
                        else ""),
                     filter={"expiring_days": EXPIRING_SOON_DAYS}), "report": "KB05"},
             {**(tile("defect_scrap", "Lỗi và chờ hủy", sum((_num(r.get("value")) for r in bad), ZERO), "money",
                      hint=f"{bad_codes} mã") if money else tile("defect_scrap", "Mã lỗi và chờ hủy", bad_codes)),
              "report": "KB15"},
             {**tile("docs", f"Phiếu {FLOW_DAYS} ngày", docs_in + docs_out, hint=f"nhập {docs_in}, xuất {docs_out}"),
              "report": "KB14"}]
    charts = [
        {"key": "stock_by_site", "kind": "bar_h", "report": "KB16" if money else "KB07",
         "title": "Tồn theo kho vật lý", "unit": "money" if money else "count",
         "hint": ("Giá trị tồn, không gồm hàng chờ hủy, hàng giữ hộ và hàng đang vận chuyển" if money
                 else "Số mã đang tồn, không gồm hàng đang vận chuyển"),
         "series": [{"key": "stock", "label": "Giá trị tồn" if money else "Số mã"}], "items": stock_items},
        {"key": "doc_flow", "kind": "columns", "report": "KB03", "title": f"Nhập xuất {FLOW_DAYS} ngày", "unit": "count",
         "hint": "Số phiếu nhập, phiếu xuất mỗi tuần (không tính phiếu chuyển kho)",
         "series": [{"key": "in_docs", "label": "Nhập"}, {"key": "out_docs", "label": "Xuất"}], "points": weeks},
        {"key": "defect_scrap", "kind": "bar_h", "report": "KB15", "title": "Hàng lỗi và chờ hủy",
         "unit": "money" if money else "count", "hint": "Giá trị theo kho" if money else "Số dòng theo kho",
         "series": [{"key": key, "label": labels[key]} for key, _ in DEFECT_SCRAP_KINDS],
         "items": [{**i, "values": {key: i["values"][key] for key, _ in DEFECT_SCRAP_KINDS}} for i in bad_sites.values()]},
    ]
    return {"tiles": tiles, "charts": charts, "flow_days": FLOW_DAYS, "date_from": weeks[0]["start"],
            "date_to": weeks[-1]["end"], "can_see_value": money}


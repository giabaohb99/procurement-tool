"""Khối tóm tắt trên từng báo cáo kho: ô số (`tiles`) và tối đa một biểu đồ (`chart`) (bao-CR-810, plan
`doc/erp/kho/plans/261219-bieu-do-va-bao-cao-kho/plan.md` mục 5).

Tính trên toàn bộ dòng sau lọc, không chỉ trang đang xem. Ô tiền chỉ cộng ô người xem được thấy (ô bị che là None, không cộng);
controller bỏ hẳn ô tiền và hình tiền khi người xem không có `stock_value.read`.

Dạng trả:

- ô số: `{key, label, value, kind (money · int · days), hint?, tone? (warning), filter? {ô lọc: giá trị}}`;
- hình: `{kind, title, unit (money · count), filter_key?}` cộng
  - `stack_100`: `parts [{key, label, value, hint?}]`, bấm một phần đặt ô lọc `filter_key` bằng `key`;
  - `bar_h`: `series [{key, label}]`, `items [{key, label, site_id?, values {series: số}}]` xếp tổng lớn tới nhỏ, tối đa
    `MAX_BARS` thanh, còn lại gom một thanh *Khác*; bấm một đoạn đặt `filter_key` bằng khóa dãy;
  - `columns`: `series [{key, label}]`, `points [{start, end, <dãy>: số}]`, `bucket` (day · week · month): cột đôi theo thời gian.

Luật hình (soát Báo cáo kho 21/12/2026): chỉ vẽ khi hình cho thấy điều ô số chưa cho thấy; không thác nước, không cột lơ lửng.
"""
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

ZERO = Decimal(0)
MAX_BARS = 10
#  Kỳ tới 14 ngày vẽ theo ngày, tới 92 ngày theo tuần, dài hơn theo tháng (kỳ một tuần vẫn ra bảy cột, không một cột).
DAY_BUCKET_MAX_DAYS = 14
WEEK_BUCKET_MAX_DAYS = 92


def _num(value) -> Decimal:
    return Decimal(str(value)) if value not in (None, "") else ZERO


def _sum(rows: list[dict], key: str) -> Decimal:
    return sum((_num(r.get(key)) for r in rows), ZERO)


def tile(key: str, label: str, value, kind: str = "int", *, hint: str | None = None, tone: str | None = None,
         filter: dict | None = None) -> dict:  # noqa: A002 — tên khóa hợp đồng
    out = {"key": key, "label": label, "value": value, "kind": kind}
    if hint:
        out["hint"] = hint
    if tone:
        out["tone"] = tone
    if filter:
        out["filter"] = filter
    return out


def _top_items(items: list[dict], series: list[str]) -> list[dict]:
    """Thanh ngang: xếp tổng lớn tới nhỏ, giữ `MAX_BARS - 1` thanh đầu, phần còn lại gom một thanh *Khác* (không mở được kho)."""
    ranked = sorted(items, key=lambda i: sum((_num(i["values"].get(k)) for k in series), ZERO), reverse=True)
    if len(ranked) <= MAX_BARS:
        return ranked
    head, rest = ranked[:MAX_BARS - 1], ranked[MAX_BARS - 1:]
    other = {"key": "_other", "label": f"Khác ({len(rest)} kho)", "site_id": None,
             "values": {k: sum((_num(i["values"].get(k)) for i in rest), ZERO) for k in series}}
    return [*head, other]


def _buckets(start: date, end: date) -> tuple[str, list[tuple[date, date]]]:
    """Chia kỳ thành các khoảng liền nhau (ngày, tuần bảy ngày tính từ ngày đầu kỳ, hoặc tháng), cắt theo kỳ."""
    days = (end - start).days + 1
    if days <= DAY_BUCKET_MAX_DAYS:
        return "day", [(start + timedelta(i), start + timedelta(i)) for i in range(days)]
    if days <= WEEK_BUCKET_MAX_DAYS:
        return "week", [(start + timedelta(i), min(start + timedelta(i + 6), end)) for i in range(0, days, 7)]
    out, cursor = [], start
    while cursor <= end:
        next_month = (cursor.replace(day=1) + timedelta(days=32)).replace(day=1)
        out.append((cursor, min(next_month - timedelta(days=1), end)))
        cursor = next_month
    return "month", out


def _age_hints(ctx) -> dict[str, str]:
    """Mốc ngày của từng nhóm tuổi tồn, ghi ở chú giải (A1 21/12/2026)."""
    from app.core import app_settings
    from app.core.vn_time import vn_today

    slow = int(app_settings.get("stock_age_slow_days") or 90)
    dead = int(app_settings.get("stock_age_dead_days") or 180)
    today = vn_today()

    def day(n: int) -> str:
        return (today - timedelta(days=n)).strftime("%d/%m/%Y")

    return {"moving": f"nhập hoặc xuất dưới {slow} ngày (sau {day(slow)})",
            "slow": f"lần cuối {slow} tới dưới {dead} ngày (từ {day(dead - 1)} tới {day(slow)})",
            "dead": f"không nhập, xuất từ {dead} ngày (từ {day(dead)} trở về trước)"}


def _aging(ctx, result):
    from .report_service import AGE_GROUPS, build_aging

    rows = result.rows
    #  Hình luôn đủ ba nhóm để bấm qua lại; đang lọc một nhóm thì dựng lại không lọc.
    every = rows if not ctx.params.get("age_group") else build_aging(
        replace(ctx, params={k: v for k, v in ctx.params.items() if k != "age_group"})).rows
    key_of = {label: key for key, label in AGE_GROUPS}
    dead = sum(1 for r in rows if key_of.get(r["age_group"]) == "dead")
    tiles = [tile("value", "Tổng giá trị tồn", _sum(rows, "value"), "money"),
             tile("storage_cost", "Chi phí lưu kho ước tính", _sum(rows, "storage_cost"), "money"),
             tile("dead", "Dòng không động", dead, tone="warning" if dead else None, filter={"age_group": "dead"})]
    money = ctx.can_value
    hints = _age_hints(ctx)
    parts = []
    for key, label in AGE_GROUPS:
        group = [r for r in every if key_of.get(r["age_group"]) == key]
        parts.append({"key": key, "label": label, "value": _sum(group, "value") if money else len(group), "hint": hints[key]})
    chart = {"kind": "stack_100", "title": "Giá trị tồn theo tuổi" if money else "Số dòng tồn theo tuổi",
             "unit": "money" if money else "count", "filter_key": "age_group", "parts": parts}
    return tiles, chart


def _movement(ctx, result):
    from .report_service import _date_range, movement_flow_by_date

    rows = result.rows
    tiles = [tile("codes", "Số mã có số trong kỳ", len({r["product_code"] for r in rows}))]
    if not ctx.can_value:
        return tiles, None

    def value(*parts):
        return sum((_sum(rows, f"{p}_value") for p in parts), ZERO)

    opening, inflow = value("opening"), value("in_purchase", "in_other")
    outflow, closing = value("out_production", "out_other"), value("closing")
    tiles += [tile("opening", "Đầu kỳ", opening, "money"), tile("in", "Nhập", inflow, "money"),
              tile("out", "Xuất", outflow, "money"), tile("closing", "Cuối kỳ", closing, "money")]
    #  Thác nước cũ (đầu kỳ, nhập, xuất, chuyển, điều chỉnh, cuối kỳ) chỉ nhắc lại bốn ô số và khó đọc (chủ dự án chê 21/12):
    #  thay bằng cột đôi Nhập / Xuất theo thời gian trong kỳ.
    flow = movement_flow_by_date(ctx)
    if not any(a or b for a, b in flow.values()):
        return tiles, None
    start, end = _date_range(ctx)
    bucket, spans = _buckets(start, end)
    points = []
    for first, last in spans:
        inside = [pair for day, pair in flow.items() if first <= day <= last]
        points.append({"start": first.isoformat(), "end": last.isoformat(),
                       "in": sum((a for a, _ in inside), ZERO), "out": sum((b for _, b in inside), ZERO)})
    unit_word = {"day": "ngày", "week": "tuần", "month": "tháng"}[bucket]
    return tiles, {"kind": "columns", "title": f"Giá trị nhập và xuất theo {unit_word}", "unit": "money", "bucket": bucket,
                   "series": [{"key": "in", "label": "Nhập"}, {"key": "out", "label": "Xuất"}], "points": points}


def _stock_value(ctx, result):
    from .report_service import _VALUE_PARTS

    if not result.rows:
        return [], None
    *sites, total = result.rows
    tiles = [tile("book", "Tổng sổ sách", total["book_value"], "money"),
             tile("usable", "Dùng được", total["usable_value"], "money"),
             tile("pending", "Chờ kiểm", total["pending_value"], "money"),
             tile("defect", "Lỗi", total["defect_value"], "money"),
             tile("scrap", "Chờ hủy", total["scrap_value"], "money", hint="còn trong sổ sách, chờ phiếu xuất hủy")]
    items = [{"key": str(r["site_id"] or r["site_name"]), "label": r["site_name"], "site_id": r["site_id"],
              "values": {p: _num(r[f"{p}_value"]) for p, _ in _VALUE_PARTS}}
             for r in sites if r["book_value"] not in (None, "") and _num(r["book_value"]) != 0]
    chart = {"kind": "bar_h", "title": "Giá trị tồn theo kho vật lý", "unit": "money",
             "series": [{"key": p, "label": label} for p, label in _VALUE_PARTS],
             "items": _top_items(items, [p for p, _ in _VALUE_PARTS])}
    #  Một kho vật lý thì hình chỉ nhắc lại các ô số: bỏ hình.
    return tiles, chart if len(items) >= 2 else None


def _defect_scrap(ctx, result):
    from .report_service import DEFECT_SCRAP_KINDS

    rows = result.rows
    key_of = {label: key for key, label in DEFECT_SCRAP_KINDS}
    tiles = [tile(f"value_{key}", f"Giá trị {label}", _sum([r for r in rows if r["kind_label"] == label], "value"), "money",
                  filter={"sub_kind": key}) for key, label in DEFECT_SCRAP_KINDS]
    days = [r["days_in"] for r in rows if r.get("days_in") is not None]
    tiles += [tile("codes", "Số mã", len({r["product_code"] for r in rows})),
              tile("max_days", "Nằm lâu nhất", max(days) if days else None, "days")]
    money = ctx.can_value
    items: dict[str, dict] = {}
    for r in rows:
        item = items.setdefault(str(r["site_id"] or r["site_name"]), {
            "key": str(r["site_id"] or r["site_name"]), "label": r["site_name"], "site_id": r["site_id"],
            "values": {key: ZERO for key, _ in DEFECT_SCRAP_KINDS}})
        item["values"][key_of[r["kind_label"]]] += _num(r.get("value")) if money else 1
    chart = {"kind": "bar_h", "title": "Giá trị lỗi và chờ hủy theo kho" if money else "Số dòng lỗi và chờ hủy theo kho",
             "unit": "money" if money else "count", "filter_key": "sub_kind",
             "series": [{"key": key, "label": label} for key, label in DEFECT_SCRAP_KINDS],
             "items": _top_items(list(items.values()), [key for key, _ in DEFECT_SCRAP_KINDS])}
    #  Một kho thì hình chỉ nhắc lại hai ô số: bỏ hình.
    return tiles, chart if len(items) >= 2 else None


def _reorder(ctx, result):
    rows = result.rows
    need = sum(1 for r in rows if _num(r.get("reorder_qty")) > 0)
    empty = sum(1 for r in rows if _num(r.get("usable_qty")) <= 0)
    coming = sum(1 for r in rows if _num(r.get("incoming_qty")) > 0)
    return [tile("need", "Dòng cần đặt thêm", need, tone="warning" if need else None),
            tile("empty", "Đã hết hàng dùng được", empty, tone="warning" if empty else None),
            tile("incoming", "Đang có ĐMH về", coming)], None


def _po_gap(ctx, result):
    from .report_service import GAP_KINDS

    tiles = []
    for key, label in GAP_KINDS:
        count = sum(1 for r in result.rows if r.get("gap_label") == label)
        tiles.append(tile(key, label, count, tone="warning" if count else None, filter={"gap_kind": key}))
    return tiles, None


def _group_book(ctx, result):
    rows = result.rows
    transit = sum(1 for r in rows if _num(r.get("transit")) > 0)
    return [tile("codes", "Số dòng mã", len(rows)), tile("value", "Giá trị", _sum(rows, "value"), "money"),
            tile("transit", "Dòng đang đi đường", transit, filter={"only_transit": True})], None


def _accounting(ctx, result):
    rows = result.rows
    return [tile("docs", "Số phiếu", len({r["doc_id"] for r in rows})), tile("lines", "Số dòng", len(rows)),
            tile("amount", "Tổng tiền", _sum(rows, "amount"), "money")], None


SUMMARIES = {"KB03": _movement, "KB06": _reorder, "KB07": _aging, "KB12": _po_gap, "KB13": _group_book, "KB14": _accounting,
             "KB15": _defect_scrap, "KB16": _stock_value}


def attach(code: str, ctx, result) -> None:
    """Gắn `tiles`, `chart` vào kết quả báo cáo (báo cáo chưa khai thì để trống)."""
    build = SUMMARIES.get(code)
    if build is not None:
        result.tiles, result.chart = build(ctx, result)


def strip_money(tiles: list[dict], chart: dict | None, can_value: bool) -> tuple[list[dict], dict | None]:
    """Người không xem được giá: bỏ ô tiền và hình tiền (máy chủ bỏ hẳn, không che ở giao diện)."""
    if can_value:
        return tiles, chart
    return [t for t in tiles if t["kind"] != "money"], (None if chart and chart.get("unit") == "money" else chart)

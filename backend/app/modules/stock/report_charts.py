"""Khối tóm tắt trên từng báo cáo kho: ô số (`tiles`) và tối đa một biểu đồ (`chart`) (bao-CR-810, plan
`doc/erp/kho/plans/261219-bieu-do-va-bao-cao-kho/plan.md` mục 5).

Tính trên toàn bộ dòng sau lọc, không chỉ trang đang xem. Ô tiền chỉ cộng ô người xem được thấy (ô bị che là None, không cộng);
controller bỏ hẳn ô tiền và hình tiền khi người xem không có `stock_value.read`.

Dạng trả:

- ô số: `{key, label, value, kind (money · int · days), hint?, tone? (warning), filter? {ô lọc: giá trị}}`;
- hình: `{kind, title, unit (money · count), filter_key?}` cộng
  - `stack_100`: `parts [{key, label, value}]`, bấm một phần đặt ô lọc `filter_key` bằng `key`;
  - `bar_h`: `series [{key, label}]`, `items [{key, label, site_id?, values {series: số}}]`, bấm một đoạn đặt `filter_key` bằng
    khóa dãy;
  - `waterfall`: `parts [{key, label, value, total}]`, phần `total` đứng từ 0, phần khác cộng trừ nối tiếp.
"""
from dataclasses import replace
from decimal import Decimal

ZERO = Decimal(0)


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
    parts = []
    for key, label in AGE_GROUPS:
        group = [r for r in every if key_of.get(r["age_group"]) == key]
        parts.append({"key": key, "label": label, "value": _sum(group, "value") if money else len(group)})
    chart = {"kind": "stack_100", "title": "Giá trị tồn theo tuổi" if money else "Số dòng tồn theo tuổi",
             "unit": "money" if money else "count", "filter_key": "age_group", "parts": parts}
    return tiles, chart


def _movement(ctx, result):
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
    parts = [{"key": "opening", "label": "Đầu kỳ", "value": opening, "total": True},
             {"key": "in", "label": "Nhập", "value": inflow, "total": False},
             {"key": "out", "label": "Xuất", "value": -outflow, "total": False},
             {"key": "transfer", "label": "Chuyển đến trừ chuyển đi", "value": value("transfer_in") - value("transfer_out"),
              "total": False},
             {"key": "adjust", "label": "Điều chỉnh", "value": value("adjust"), "total": False},
             {"key": "closing", "label": "Cuối kỳ", "value": closing, "total": True}]
    return tiles, {"kind": "waterfall", "title": "Giá trị từ đầu kỳ tới cuối kỳ", "unit": "money", "parts": parts}


def _stock_value(ctx, result):
    from .report_service import _VALUE_PARTS

    if not result.rows:
        return [], None
    *sites, total = result.rows
    tiles = [tile("book", "Tổng sổ sách", total["book_value"], "money"),
             tile("defect", "Lỗi", total["defect_value"], "money"),
             tile("scrap", "Chờ hủy", total["scrap_value"], "money", hint="còn trong sổ sách, chờ phiếu xuất hủy")]
    items = [{"key": str(r["site_id"] or r["site_name"]), "label": r["site_name"], "site_id": r["site_id"],
              "values": {p: _num(r[f"{p}_value"]) for p, _ in _VALUE_PARTS}}
             for r in sites if r["book_value"] not in (None, "") and _num(r["book_value"]) != 0]
    chart = {"kind": "bar_h", "title": "Giá trị tồn theo kho vật lý", "unit": "money",
             "series": [{"key": p, "label": label} for p, label in _VALUE_PARTS], "items": items}
    return tiles, chart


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
             "series": [{"key": key, "label": label} for key, label in DEFECT_SCRAP_KINDS], "items": list(items.values())}
    return tiles, chart if items else None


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

"""Bước kiểm của bộ nạp thử thẻ / bảng: gọi đúng các đường API mà màn dùng (phiên quản trị) và in bảng mã -> id -> số dòng từng tab, kèm kiểm phân trang danh sách.

Mỗi tab chỉ bị coi là rỗng khi mã ĐƯỢC KỲ VỌNG có dữ liệu mà số dòng bằng 0 hoặc API trả lỗi 4xx / 5xx. Trả số vấn đề để script thoát mã khác 0.
"""
from .nap_thu_ui_the_mobile_local_cr834_chung import CODE_PREFIX, Ctx2, pid_of
from .nap_thu_ui_the_mobile_local_cr834_mua_kho_du_lieu import CASES, DOCS
from .nap_thu_ui_the_mobile_local_cr834_ma_ncc import PAIRS
from .nap_thu_ui_the_mobile_local_cr834_phap_ly import NAMES
from .nap_thu_ui_the_mobile_local_cr834_san_pham_du_lieu import PRODUCTS

BOM_KEYS = {"S01", "T03", "T09", "T10", "T11", "T12", "T13"}
HISTORY_KEYS = {"T01", "T02", "B01"}


def _expected() -> dict[str, set[str]]:
    """Khóa mã kỳ vọng có dữ liệu ở từng tab (suy ra từ chính các bảng dữ liệu nạp)."""
    stock = {line[0] for doc in DOCS for line in doc["lines"]} | {c["product"] for c in CASES if c["receipts"]}
    return {"mua": {c["product"] for c in CASES if c["receipts"] and not c.get("cancel")}, "ton": stock, "ncc": {p[0] for p in PAIRS},
            "bom": BOM_KEYS, "phaply": {k for n in NAMES for k in n[2]}, "sua": HISTORY_KEYS}


def _count(ctx: Ctx2, tab: str, key: str, pid: int):
    """Số dòng của một tab; lỗi API ném ra cho nơi gọi đếm."""
    code = CODE_PREFIX + key
    if tab == "mua":
        return ctx.call("GET", f"/api/products/{code}/purchase-history?page=1&page_size=200")["total"]
    if tab == "ton":
        return ctx.call("GET", f"/api/stock/balances?product_id={pid}&has_stock=1&page_size=100")["total"]
    if tab == "ncc":
        return ctx.call("GET", f"/api/product-supplier-codes?product_id={pid}&page_size=100")["total"]
    if tab == "bom":
        return ctx.call("GET", f"/api/boms?product_id={pid}&page_size=100")["total"]
    if tab == "phaply":
        info = ctx.call("POST", "/api/legal-checks", {"product_ids": [pid], "detail": True})
        return len((info.get(str(pid)) or {}).get("records") or [])
    return len(ctx.call("GET", f"/api/product-history?object=product&id={pid}&limit=50&views=none")["items"])


def check_tabs(ctx: Ctx2) -> int:
    """In từng mã một dòng (mua, tồn, mã NCC, định mức, pháp lý, lịch sử); trả số ô kỳ vọng mà rỗng hoặc lỗi."""
    expected, bad = _expected(), 0
    tabs = ("mua", "ton", "ncc", "bom", "phaply", "sua")
    ctx.say("| Mã | id | Mua hàng | Tồn kho | Mã NCC | Định mức | Pháp lý | Lịch sử |")
    ctx.say("|---|---|---|---|---|---|---|---|")
    for p in PRODUCTS:
        pid, cells = pid_of(ctx, p["key"]), []
        for tab in tabs:
            try:
                n = _count(ctx, tab, p["key"], pid)
            except Exception as exc:        # noqa: BLE001 - in nguyên lỗi rồi đếm là hỏng
                cells.append(f"LỖI {str(exc)[:60]}")
                bad += 1
                continue
            cells.append(str(n))
            if p["key"] in expected[tab] and not n and not (tab == "bom" and p["key"] == "T09"):
                bad += 1
                cells[-1] += " (RỖNG)"
        ctx.say(f"| {CODE_PREFIX}{p['key']} | {pid} | " + " | ".join(cells) + " |")
    bad += _check_paging(ctx)
    return bad


def _check_paging(ctx: Ctx2) -> int:
    """Danh sách `/api/products` tìm `THUUI2-`: tổng, trang 1 (25) và trang 2 (phần còn lại), mỗi loại mã."""
    total = len(PRODUCTS)
    bad = 0
    p1 = ctx.call("GET", "/api/products?search=THUUI2-&page=1&page_size=25&item_role=0,1,2,3,4")
    p2 = ctx.call("GET", "/api/products?search=THUUI2-&page=2&page_size=25&item_role=0,1,2,3,4")
    ctx.say(f"Danh sách: tổng {p1['total']} (kỳ vọng {total}); trang 1 có {len(p1['items'])}; trang 2 có {len(p2['items'])}.")
    if p1["total"] != total or len(p1["items"]) != 25 or len(p2["items"]) != total - 25:
        bad += 1
    for role in range(5):
        got = ctx.call("GET", f"/api/products?search=THUUI2-&item_role={role}&page_size=100")["total"]
        want = sum(1 for p in PRODUCTS if p["role"] == role)
        ctx.say(f"  loại mã {role}: {got} (kỳ vọng {want})")
        bad += got != want
    return bad

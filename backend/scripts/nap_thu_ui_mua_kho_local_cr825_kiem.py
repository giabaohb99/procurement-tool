"""Bước kiểm của bộ nạp thử: gọi đúng hai đường API mà hai tab dùng (phiên quản trị) và in bảng mã -> id -> số dòng / giá trị để bấm thử.

Đường của tab Lịch sử mua hàng: `GET /api/products/{mã}/purchase-history`; của tab Tồn kho: `GET /api/stock/balances?product_id=&has_stock=1`
(đúng tham số tab gửi). Trả số mã bị rỗng hoặc lỗi để script thoát mã khác 0.
"""
from .nap_thu_ui_mua_kho_local_cr825_chung import Ctx, rows

CODES = tuple("THUUI-" + s for s in ("TP1", "TP2", "TP3", "TP4", "TP5", "TP6", "BTP1", "NL1", "NL2", "PK1")) + \
    ("NAP0136", "COC0004", "NLT0017", "NLT0015")
NO_STOCK_OK = ()            # mã được phép không có tồn (hiện không có)


def check_tabs(ctx: Ctx) -> int:
    """In từng mã một dòng; trả số mã có tab rỗng hoặc gọi lỗi."""
    bad = 0
    ctx.say("| Mã | id | Lịch sử mua (số dòng) | Giá thấp - cao | Tồn (số dòng tồn) | Tổng tồn |")
    ctx.say("|---|---|---|---|---|---|")
    for code in CODES:
        pid = rows(ctx, "select id from tab_product where code = :c", c=code)[0][0]
        try:
            hist = ctx.call("GET", f"/api/products/{code}/purchase-history?page=1&page_size=200")
            bal = ctx.call("GET", f"/api/stock/balances?product_id={pid}&has_stock=1&page_size=100")
        except Exception as exc:        # noqa: BLE001 - in nguyên lỗi rồi đếm là hỏng
            ctx.say(f"| {code} | {pid} | LỖI: {exc} | | | |")
            bad += 1
            continue
        prices = [float(i["price"]) for i in hist["items"]]
        total = sum(float(i["qty"]) for i in bal["items"])
        unit = bal["items"][0]["unit_name"] if bal["items"] else ""
        span = f"{min(prices):,.0f} - {max(prices):,.0f}" if prices else "-"
        ctx.say(f"| {code} | {pid} | {hist['total']} | {span} | {bal['total']} | {total:,.0f} {unit} |")
        if hist["total"] == 0 or bal["total"] == 0:
            bad += 1
    return bad

"""Bước 4 của bộ nạp thử thẻ / bảng: lô hàng và phiếu kho thử (nhập đầu kỳ, hàng chờ kiểm / lỗi / thu hồi, xuất, chuyển kho, hai thương hiệu) cho tab Tồn kho.

Mã chỉ có phiếu nhập đầu kỳ (không có giá mua) ra giá trị 0, thẻ hiện *Chưa có giá*. Mọi phiếu lập bằng `POST /api/stock/docs` rồi `.../confirm`; luật cấm tồn âm của máy chủ
vẫn áp nên KHÔNG có tồn âm. Không có đường API nào tạo lô, nên các lô thử chèn thẳng bằng mô hình `StockLot` (ghi chú `[THU UI 2]`, dọn được).
"""
from datetime import date

from sqlalchemy import text

from .nap_thu_ui_the_mobile_local_cr834_chung import BRAND, MARK, Ctx2, one, pid_of
from .nap_thu_ui_the_mobile_local_cr834_don_mua import sub_code
from .nap_thu_ui_the_mobile_local_cr834_mua_kho_du_lieu import DOCS, LOTS, SITES

POSTED = 2      # `StockDocStatus.POSTED`
COMPANY_OF_SITE = {s[0]: s[3] for s in SITES}
BRAND_OF_COMPANY = {1: BRAND["DEGO"], 2: BRAND["IDA"]}      # phiếu xuất / chuyển phải nêu đúng thương hiệu của dòng tồn


def _doc_state(ctx: Ctx2, note: str):
    rows = ctx.db.execute(text("select id, status from tab_stock_doc where note = :n"), {"n": note}).all()
    ctx.db.commit()
    return tuple(rows[0]) if rows else None


def run_lots(ctx: Ctx2) -> dict[str, int]:
    """Chèn các lô thử chưa có (khóa: mã sản phẩm + số lô); trả bảng khóa lô -> id."""
    from app.modules.stock.model import StockLot

    ids: dict[str, int] = {}
    for key, product, lot_no, mfg, exp in LOTS:
        found = one(ctx, "select id from tab_stock_lot where product_code = :p and lot_no = :n", p="THUUI2-" + product, n=lot_no)
        if found is None and not ctx.dry:
            lot = StockLot(product_id=pid_of(ctx, product), product_code="THUUI2-" + product, lot_no=lot_no, mfg_date=date.fromisoformat(mfg),
                           exp_date=date.fromisoformat(exp), note=f"{MARK} lô thử")
            ctx.db.add(lot)
            ctx.db.commit()
            found = lot.id
        ids[key] = found or 0
    return ids


def _body(ctx: Ctx2, doc: dict, lots: dict[str, int]) -> dict:
    company = COMPANY_OF_SITE[doc["site"]]
    brand = doc["brand"] or BRAND_OF_COMPANY[company]
    lines = []
    for item in doc["lines"]:
        line = {"product_id": pid_of(ctx, item[0]), "qty": str(item[1]), "condition": item[2], "brand_id": brand}
        if len(item) > 3:
            line["lot_id"] = lots[item[3]]
        lines.append(line)
    wh = lambda site, sub: one(ctx, "select id from tab_warehouse where code = :c", c=sub_code(ctx, site, sub))      # noqa: E731
    body = {"doc_type": doc["type"], "company_id": company, "doc_date": doc["date"], "warehouse_id": wh(doc["site"], doc["sub"]), "note": f"{MARK} {doc['key']}",
            "lines": lines, "reason_id": one(ctx, "select id from tab_stock_reason where code = :c", c=doc["reason"])}
    if doc.get("to"):
        body["to_warehouse_id"] = wh(*doc["to"])
    return body


def run_stock_docs(ctx: Ctx2) -> None:
    """Lập và xác nhận các phiếu chưa có (khóa ở ghi chú phiếu), theo đúng thứ tự trong `DOCS`; nháp sót của lần chạy lỗi thì xóa rồi lập lại."""
    lots = run_lots(ctx)
    todo = []
    for doc in DOCS:
        state = _doc_state(ctx, f"{MARK} {doc['key']}")
        if state is not None and state[1] != POSTED and not ctx.dry:
            ctx.call("DELETE", f"/api/stock/docs/{state[0]}")
            state = None
        if state is None:
            todo.append(doc)
    ctx.say(f"Lô thử: {len(lots)}; phiếu kho thử: {len(DOCS) - len(todo)} đã có, {len(todo)} sẽ lập.")
    if ctx.dry:
        return
    for doc in todo:
        did = ctx.call("POST", "/api/stock/docs", _body(ctx, doc, lots))["id"]
        result = ctx.call("POST", f"/api/stock/docs/{did}/confirm", {"acknowledged": True})     # cảnh báo (chưa có giá, ghi lùi ngày) là chủ ý của dữ liệu thử
        if not result.get("posted"):
            raise RuntimeError(f"Phiếu {doc['key']} chưa xác nhận được: {result}")

"""Bước 3 của bộ nạp thử: phiếu kho thử (nhập đầu kỳ, hàng chờ kiểm / lỗi / thu hồi, xuất sản xuất, chuyển kho, lô) cho tab Tồn kho.

Tồn của THUUI-* đã có sẵn từ các lần nhận hàng của bước ĐMH; bước này thêm nhiều kho, nhiều tình trạng, tồn của vài mã thật, và dòng tồn về 0.
Mọi phiếu lập bằng `POST /api/stock/docs` rồi `POST /api/stock/docs/{id}/confirm` (luật cấm tồn âm của máy chủ vẫn áp, nên KHÔNG có tồn âm).
Lô: không có đường API nào tạo lô (lô nạp từ phiếu nhập tệp ở giai đoạn sau), nên các lô thử chèn thẳng bằng mô hình `StockLot` (ghi chú `[THU UI]`).
"""
from datetime import date

from sqlalchemy import text

from .nap_thu_ui_mua_kho_local_cr825_chung import MARK, Ctx, one
from .nap_thu_ui_mua_kho_local_cr825_kho_phieu_du_lieu import DOCS, LOTS

POSTED = 2      # `StockDocStatus.POSTED`: phiếu đã xác nhận
BRAND_OF_COMPANY = {1: 5, 2: 7}      # thương hiệu DEGO (5) cho công ty DEGO, IDA (7) cho công ty IDA; phiếu xuất / chuyển phải nêu đúng thương hiệu của dòng tồn
COMPANY_OF_SITE = {"THUUIA": 1, "THUUIB": 1, "THUUIC": 2}


def one_row(ctx: Ctx, note: str):
    """(id, trạng thái) của phiếu mang ghi chú này, không có thì None."""
    rows = ctx.db.execute(text("select id, status from tab_stock_doc where note = :n"), {"n": note}).all()
    ctx.db.commit()
    return tuple(rows[0]) if rows else None


def _product_id(ctx: Ctx, code: str) -> int:
    pid = one(ctx, "select id from tab_product where code = :c", c=code)
    if pid is None:
        raise RuntimeError(f"Chưa có mã {code}")
    return pid


def run_lots(ctx: Ctx) -> dict[str, int]:
    """Chèn các lô thử chưa có (khóa: mã sản phẩm + số lô); trả bảng khóa lô -> id."""
    from app.modules.stock.model import StockLot

    ids: dict[str, int] = {}
    for key, product, lot_no, mfg, exp in LOTS:
        ctx.db.commit()
        found = one(ctx, "select id from tab_stock_lot where product_code = :p and lot_no = :n", p=product, n=lot_no)
        if found is None and not ctx.dry:
            lot = StockLot(product_id=_product_id(ctx, product), product_code=product, lot_no=lot_no,
                           mfg_date=date.fromisoformat(mfg), exp_date=date.fromisoformat(exp), note=f"{MARK} lô thử")
            ctx.db.add(lot)
            ctx.db.commit()
            found = lot.id
        ids[key] = found or 0
    return ids


def _body(ctx: Ctx, doc: dict, lots: dict[str, int]) -> dict:
    sub = doc["sub"]
    site = one(ctx, "select p.code from tab_warehouse s join tab_warehouse p on p.id = s.parent_id where s.code = :c", c=sub)
    lines = []
    brand = BRAND_OF_COMPANY[COMPANY_OF_SITE[site]]
    for item in doc["lines"]:
        product, qty, cond = item[0], item[1], item[2]
        line = {"product_id": _product_id(ctx, product), "qty": str(qty), "condition": cond, "brand_id": brand}
        if len(item) > 3:
            line["lot_id"] = lots[item[3]]
        lines.append(line)
    body = {"doc_type": doc["type"], "company_id": COMPANY_OF_SITE[site], "doc_date": doc["date"],
            "warehouse_id": one(ctx, "select id from tab_warehouse where code = :c", c=sub), "note": f"{MARK} {doc['key']}", "lines": lines,
            "reason_id": one(ctx, "select id from tab_stock_reason where code = :c", c=doc["reason"])}
    if doc.get("to"):
        body["to_warehouse_id"] = one(ctx, "select id from tab_warehouse where code = :c", c=doc["to"])
    return body


def run_stock_docs(ctx: Ctx) -> None:
    """Lập và xác nhận các phiếu chưa có (khóa ở ghi chú phiếu), theo đúng thứ tự trong `DOCS`."""
    lots = run_lots(ctx)
    todo = []
    for doc in DOCS:
        row = one_row(ctx, f"{MARK} {doc['key']}")
        if row is not None and row[1] != POSTED and not ctx.dry:
            ctx.call("DELETE", f"/api/stock/docs/{row[0]}")      # nháp sót của lần chạy lỗi: xóa rồi lập lại
            row = None
        if row is None:
            todo.append(doc)
    ctx.say(f"Lô thử: {len(lots)}; phiếu kho thử: {len(DOCS) - len(todo)} đã có, {len(todo)} sẽ lập.")
    if ctx.dry:
        return
    for doc in todo:
        did = ctx.call("POST", "/api/stock/docs", _body(ctx, doc, lots))["id"]
        result = ctx.call("POST", f"/api/stock/docs/{did}/confirm", {"acknowledged": True})   # cảnh báo (chưa có giá, ghi lùi ngày) là chủ ý của dữ liệu thử
        if not result.get("posted"):
            raise RuntimeError(f"Phiếu {doc['key']} chưa xác nhận được: {result}")

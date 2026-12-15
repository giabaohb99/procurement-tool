"""Dọn đúng lô nạp thử mua hàng và tồn kho: chỉ đụng ĐMH mang ghi chú `[THU UI]`, phiếu kho do lô này lập, ba kho vật lý `THUUI*`, lô thử.

Dữ liệu này không có đường API xóa (ĐMH đã nhận hàng, phiếu kho đã xác nhận bất biến) nên dọn bằng DELETE có điều kiện theo id suy ra từ nhãn;
sổ kho local trống từ trước lần nạp nên mọi dòng sổ / tồn của kho `THUUI*` và của mã có phiếu thử đều là của lô này.
"""
from sqlalchemy import text

from .nap_thu_ui_mua_kho_local_cr825_chung import MARK, SITE_PREFIX, Ctx


def _ids(ctx: Ctx, sql: str, **p) -> list[int]:
    return [r[0] for r in ctx.db.execute(text(sql), p)]


def _in(ids: list[int]) -> str:
    return ",".join(str(int(i)) for i in ids) or "0"


def _del(ctx: Ctx, table: str, where: str) -> int:
    return ctx.db.execute(text(f"delete from {table} where {where}")).rowcount or 0


def delete_batch(ctx: Ctx) -> None:
    """Xóa theo thứ tự phụ thuộc: sổ kho, phiếu kho, lô, ĐMH và mọi bảng con, kho thử, nhật ký. Chạy lại khi không còn gì thì không làm gì."""
    pos = _ids(ctx, "select id from tab_purchase_order where note like :m", m=MARK + "%")
    codes = [r[0] for r in ctx.db.execute(text("select code from tab_purchase_order where note like :m"), {"m": MARK + "%"})]
    whs = _ids(ctx, "select id from tab_warehouse where code like :p", p=SITE_PREFIX + "%")
    docs = _ids(ctx, "select id from tab_stock_doc where note like :m or warehouse_id in (" + _in(whs) + ")", m=MARK + "%")
    docs += [d for d in _ids(ctx, f"select id from tab_stock_doc where source_code in ({_in_text(codes)})") if d not in docs]
    n = {}
    n["tab_stock_ledger"] = _del(ctx, "tab_stock_ledger", f"doc_id in ({_in(docs)})")
    n["tab_stock_balance"] = _del(ctx, "tab_stock_balance", f"warehouse_id in ({_in(whs)}) or product_code like 'THUUI-%'")
    n["tab_stock_doc_line"] = _del(ctx, "tab_stock_doc_line", f"doc_id in ({_in(docs)})")
    n["tab_stock_doc"] = _del(ctx, "tab_stock_doc", f"id in ({_in(docs)})")
    n["tab_stock_level"] = _del(ctx, "tab_stock_level", f"warehouse_id in ({_in(whs)})")
    n["tab_stock_period"] = _del(ctx, "tab_stock_period", f"warehouse_id in ({_in(whs)})")
    n["tab_stock_lot"] = _del(ctx, "tab_stock_lot", f"note like '{MARK}%'")
    n["tab_po_receipt_delta"] = _del(ctx, "tab_po_receipt_delta", f"po_id in ({_in(pos)})")
    n["tab_purchase_history"] = _del(ctx, "tab_purchase_history", f"po_id in ({_in(pos)}) and source = 'system'")
    n["tab_product_price_ledger"] = _del(ctx, "tab_product_price_ledger", "product_code like 'THUUI-%'")
    n["tab_inventory_move"] = _del(ctx, "tab_inventory_move", "product_code like 'THUUI-%'")
    n["tab_inventory"] = _del(ctx, "tab_inventory", "product_code like 'THUUI-%'")
    n["tab_payable"] = _del(ctx, "tab_payable", f"po_id in ({_in(pos)})")
    n["tab_goods_receipt"] = _del(ctx, "tab_goods_receipt", f"po_id in ({_in(pos)})")
    for table in ("tab_po_delivery", "tab_po_cost", "tab_po_item"):
        n[table] = _del(ctx, table, f"po_id in ({_in(pos)})")
    n["tab_purchase_order"] = _del(ctx, "tab_purchase_order", f"id in ({_in(pos)})")
    n["tab_warehouse"] = _delete_warehouses(ctx, whs)
    _del(ctx, "tab_audit_log", f"(entity = 'purchase_order' and entity_id in ({_in(pos)})) or (entity = 'warehouse' and entity_id in ({_in(whs)})) "
                              f"or (entity = 'stock_doc' and entity_id in ({_in(docs)}))")
    _del(ctx, "tab_change_log", f"table_name in ('tab_purchase_order', 'tab_stock_doc') and row_id in ({_in(pos + docs)})")
    ctx.db.commit()
    ctx.say("Đã dọn: " + ", ".join(f"{k} {v}" for k, v in n.items() if v) + ".")


def _in_text(values: list[str]) -> str:
    """Danh sách chuỗi cho IN: mã ĐMH chỉ gồm chữ và số nên nháy đơn là đủ an toàn; rỗng thì trả một chuỗi không khớp."""
    safe = [v for v in values if v.isalnum()]
    return ",".join(f"'{v}'" for v in safe) or "''"


def _delete_warehouses(ctx: Ctx, whs: list[int]) -> int:
    """Xóa kho con rồi kho vật lý, cùng dòng thủ kho và phân loại hàng nhận gắn với chúng."""
    _del(ctx, "tab_warehouse_keeper", f"warehouse_id in ({_in(whs)})")
    _del(ctx, "tab_warehouse_item_group", f"warehouse_id in ({_in(whs)})")
    return _del(ctx, "tab_warehouse", f"parent_id in ({_in(whs)})") + _del(ctx, "tab_warehouse", f"id in ({_in(whs)})")

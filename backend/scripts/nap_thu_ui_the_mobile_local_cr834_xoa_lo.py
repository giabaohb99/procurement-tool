"""Dọn đúng lô nạp thử thẻ / bảng (`THUUI2-*`, `[THU UI 2]`, kho `UIT2*`). KHÔNG đụng lô cũ `THUUI-*`, `THU825_*`, `NV*`, `ZZ-*`.

Thứ tự theo phụ thuộc: định mức, cặp mã nhà cung cấp, hồ sơ pháp lý (con của tên), sổ kho và ĐMH (không có đường API xóa vì đơn đã nhận hàng và phiếu đã xác nhận bất biến,
nên dọn bằng DELETE có điều kiện theo id suy ra từ nhãn), mã sản phẩm (qua `delete_product_with_links`, xóa mã TRƯỚC tên pháp lý), tên pháp lý, kho thử, nhật ký, phiên đăng nhập.
"""
from sqlalchemy import text

from .nap_thu_ui_the_mobile_local_cr834_chung import AGENT, CODE_PREFIX, MARK, SITE_PREFIX, Ctx2


def _ids(ctx: Ctx2, sql: str, **p) -> list[int]:
    return [r[0] for r in ctx.db.execute(text(sql), p)]


def _in(ids) -> str:
    return ",".join(str(int(i)) for i in ids) or "0"


def _del(ctx: Ctx2, table: str, where: str) -> int:
    return ctx.db.execute(text(f"delete from {table} where {where}")).rowcount or 0


def _purge_logs(ctx: Ctx2, entity: str, table: str, ids: list[int]) -> None:
    if ids:
        ctx.db.execute(text("delete from tab_audit_log where entity = :e and entity_id in (" + _in(ids) + ")"), {"e": entity})
        ctx.db.execute(text("delete from tab_change_log where table_name = :t and row_id in (" + _in(ids) + ")"), {"t": table})


def _delete_boms(ctx: Ctx2, pids: list[int]) -> int:
    bom_ids = _ids(ctx, f"select id from tab_bom where product_id in ({_in(pids)})")
    if bom_ids:
        marks = _in(bom_ids)
        ctx.db.execute(text(f"delete from tab_formula_view_session where bom_id in ({marks})"))
        ctx.db.execute(text(f"update tab_bom set replaces_bom_id = null where id in ({marks})"))
        ctx.db.execute(text(f"delete from tab_bom_line where bom_id in ({marks})"))
        _purge_logs(ctx, "bom", "tab_bom", bom_ids)
        ctx.db.execute(text(f"delete from tab_bom where id in ({marks})"))
    return len(bom_ids)


def _delete_legal_children(ctx: Ctx2) -> list[int]:
    """Xóa giấy, bên, phạm vi, hồ sơ của các tên thử; trả id các tên (xóa tên sau cùng, khi mã đã đi)."""
    name_ids = _ids(ctx, "select id from tab_legal_name where name like :m", m=MARK + "%")
    rec_ids = _ids(ctx, f"select id from tab_legal_record where legal_name_id in ({_in(name_ids)})")
    for table in ("tab_legal_document", "tab_legal_record_party", "tab_legal_record_scope"):
        _del(ctx, table, f"legal_record_id in ({_in(rec_ids)})")
    _del(ctx, "tab_legal_record", f"id in ({_in(rec_ids)})")
    return name_ids


def _delete_orders_and_stock(ctx: Ctx2) -> dict:
    pos = _ids(ctx, "select id from tab_purchase_order where note like :m", m=MARK + "%")
    codes = [r[0] for r in ctx.db.execute(text("select code from tab_purchase_order where note like :m"), {"m": MARK + "%"}) if str(r[0]).isalnum()]
    whs = _ids(ctx, "select id from tab_warehouse where code like :p", p=SITE_PREFIX + "%")
    docs = _ids(ctx, f"select id from tab_stock_doc where note like :m or warehouse_id in ({_in(whs)})", m=MARK + "%")
    quoted = ",".join(f"'{c}'" for c in codes) or "''"
    docs += [d for d in _ids(ctx, f"select id from tab_stock_doc where source_code in ({quoted})") if d not in docs]
    mine = f"product_code like '{CODE_PREFIX}%'"
    n = {"tab_stock_ledger": _del(ctx, "tab_stock_ledger", f"doc_id in ({_in(docs)})"),
         "tab_stock_balance": _del(ctx, "tab_stock_balance", f"warehouse_id in ({_in(whs)}) or {mine}"),
         "tab_stock_doc_line": _del(ctx, "tab_stock_doc_line", f"doc_id in ({_in(docs)})"), "tab_stock_doc": _del(ctx, "tab_stock_doc", f"id in ({_in(docs)})"),
         "tab_stock_level": _del(ctx, "tab_stock_level", f"warehouse_id in ({_in(whs)})"), "tab_stock_period": _del(ctx, "tab_stock_period", f"warehouse_id in ({_in(whs)})"),
         "tab_stock_lot": _del(ctx, "tab_stock_lot", f"note like '{MARK}%'"), "tab_po_receipt_delta": _del(ctx, "tab_po_receipt_delta", f"po_id in ({_in(pos)})"),
         "tab_purchase_history": _del(ctx, "tab_purchase_history", f"po_id in ({_in(pos)}) and source = 'system'"),
         "tab_product_price_ledger": _del(ctx, "tab_product_price_ledger", mine), "tab_inventory_move": _del(ctx, "tab_inventory_move", mine),
         "tab_inventory": _del(ctx, "tab_inventory", mine), "tab_payable": _del(ctx, "tab_payable", f"po_id in ({_in(pos)})"),
         "tab_goods_receipt": _del(ctx, "tab_goods_receipt", f"po_id in ({_in(pos)})")}
    for table in ("tab_po_delivery", "tab_po_cost", "tab_po_item"):
        n[table] = _del(ctx, table, f"po_id in ({_in(pos)})")
    n["tab_purchase_order"] = _del(ctx, "tab_purchase_order", f"id in ({_in(pos)})")
    _del(ctx, "tab_warehouse_keeper", f"warehouse_id in ({_in(whs)})")
    _del(ctx, "tab_warehouse_item_group", f"warehouse_id in ({_in(whs)})")
    n["tab_warehouse"] = _del(ctx, "tab_warehouse", f"parent_id in ({_in(whs)})") + _del(ctx, "tab_warehouse", f"id in ({_in(whs)})")
    _purge_logs(ctx, "purchase_order", "tab_purchase_order", pos)
    _purge_logs(ctx, "warehouse", "tab_warehouse", whs)
    _purge_logs(ctx, "stock_doc", "tab_stock_doc", docs)
    return n


def delete_batch(ctx: Ctx2) -> None:
    from app.modules.product.model import Product
    from app.modules.product.service import delete_product_with_links

    pids = _ids(ctx, "select id from tab_product where code like :c", c=CODE_PREFIX + "%")
    n_bom = _delete_boms(ctx, pids)
    pair_ids = _ids(ctx, "select id from tab_product_supplier_code where supplier_item_code like :c", c=CODE_PREFIX + "%")
    _del(ctx, "tab_product_supplier_code", f"id in ({_in(pair_ids)})")
    _purge_logs(ctx, "product_supplier_code", "tab_product_supplier_code", pair_ids)
    name_ids = _delete_legal_children(ctx)
    stock = _delete_orders_and_stock(ctx)
    ctx.db.commit()
    for pid in pids:
        delete_product_with_links(ctx.db, ctx.db.get(Product, pid))
    ctx.db.commit()
    _purge_logs(ctx, "product", "tab_product", pids)
    _del(ctx, "tab_legal_name", f"id in ({_in(name_ids)})")
    _purge_logs(ctx, "legal_name", "tab_legal_name", name_ids)
    ctx.db.execute(text("delete from tab_login_session where user_agent = :a"), {"a": AGENT})
    ctx.db.commit()
    ctx.say(f"Đã dọn: {len(pids)} mã sản phẩm, {n_bom} bản định mức, {len(pair_ids)} cặp mã, {len(name_ids)} tên pháp lý; " + ", ".join(f"{k} {v}" for k, v in stock.items() if v) + ".")

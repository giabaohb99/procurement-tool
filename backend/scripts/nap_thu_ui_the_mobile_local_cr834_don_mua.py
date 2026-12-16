"""Bước 3 của bộ nạp thử thẻ / bảng: kho vật lý thử (kèm kho con theo mẫu) và ĐMH đi đủ luồng thật (lập nháp, gửi duyệt, duyệt, thủ kho ghi lần nhận).

Lịch sử mua hàng chỉ có dòng khi dòng ĐMH ĐÃ NHẬN HÀNG (SL nhận > 0) và đơn đã duyệt trở đi: đơn nháp, đơn hủy KHÔNG hiện ở tab (đơn hủy lập để thử việc nó vắng mặt).
Kho đã bật sổ nên mỗi lần nhận máy tự lập và xác nhận phiếu nhập: tab Tồn kho có hàng từ chính các lần nhận.
"""
from .nap_thu_ui_the_mobile_local_cr834_chung import MARK, Ctx2, one, rows
from .nap_thu_ui_the_mobile_local_cr834_mua_kho_du_lieu import CASES, ITEM_GROUP, RECEIVE_SITE, SITES, SUB_NAME_OF_ROLE
from .nap_thu_ui_the_mobile_local_cr834_san_pham_du_lieu import PRODUCTS

NAME_OF = {p["key"]: p["name"][len(MARK) + 1:][:100] for p in PRODUCTS}
_SUPPLIER: dict[str, str] = {}


def sub_code(ctx: Ctx2, site: str, sub_name: str) -> str:
    """Mã kho con theo TÊN kho con của một kho vật lý (tên theo mẫu của loại địa điểm)."""
    code = one(ctx, "select s.code from tab_warehouse s join tab_warehouse p on p.id = s.parent_id where p.code = :c and s.name = :n order by s.id limit 1", c=site, n=sub_name)
    if not code:
        raise RuntimeError(f"Chưa có kho con '{sub_name}' của {site}: {[r[0] for r in rows(ctx, 'select s.name from tab_warehouse s join tab_warehouse p on p.id = s.parent_id where p.code = :c', c=site)]}")
    return code


def run_sites(ctx: Ctx2) -> None:
    """Tạo các kho vật lý chưa có (`POST /api/stock/sites`); kho con do máy sinh theo mẫu của loại địa điểm."""
    todo = [s for s in SITES if not one(ctx, "select id from tab_warehouse where code = :c", c=s[0])]
    ctx.say(f"Kho vật lý thử: {len(SITES) - len(todo)} đã có, {len(todo)} sẽ tạo.")
    if ctx.dry:
        return
    for code, name, kind, company in todo:
        ctx.call("POST", "/api/stock/sites", {"code": code, "name": name, "warehouse_type": kind, "company_id": company, "note": f"{name} - dọn bằng --xoa-lo"})


def _po_note(key: str) -> str:
    return f"{MARK} {key}"


def _build_body(ctx: Ctx2, case: dict) -> dict:
    key = case["product"]
    role = one(ctx, "select item_role from tab_product where code = :c", c="THUUI2-" + key) or 0
    if case["supplier"] not in _SUPPLIER:
        _SUPPLIER[case["supplier"]] = one(ctx, "select name from tab_supplier where code = :c", c=case["supplier"]) or case["supplier"]
    date = case["date"]
    item = {"product_code": "THUUI2-" + key, "product_name": NAME_OF[key], "invoice_name": NAME_OF[key], "item_group": ITEM_GROUP[role], "required_date": date,
            "expected_date": date, "unit": case["unit"], "warehouse_code": sub_code(ctx, RECEIVE_SITE[case["company"]], SUB_NAME_OF_ROLE[role]),
            "qty_request": case["qty"], "qty_order": case["qty"], "price": case["price"], "vat": case["vat"]}
    return {"company_id": case["company"], "supplier_code": case["supplier"], "supplier_name": _SUPPLIER[case["supplier"]], "department_id": 17,
            "approver_employee_id": 2, "order_date": date, "vat_rate": case["vat"] / 100, "payment_terms": "Chuyển khoản 30 ngày", "note": _po_note(case["key"]), "items": [item]}


def _receive(ctx: Ctx2, pid: int, case: dict) -> None:
    """Ghi các lần nhận của đơn qua màn thủ kho (`POST /api/goods-receipt/purchase-orders/{id}/receipts`)."""
    item_id = one(ctx, "select id from tab_po_item where po_id = :p order by id limit 1", p=pid)
    wh = one(ctx, "select warehouse_code from tab_po_item where id = :i", i=item_id)
    for date, qty in case["receipts"]:
        body = {"po_item_id": item_id, "warehouse_code": wh, "qty": qty, "receipt_date": date, "qc_result": "Đạt"}
        if case.get("factor"):
            body["entry_factor"] = str(case["factor"])
        ctx.call("POST", f"/api/goods-receipt/purchase-orders/{pid}/receipts", body, actor=1)


def run_orders(ctx: Ctx2) -> None:
    """Lập từng ĐMH chưa có theo bảng `CASES`; chạy lại bỏ qua đơn đã có (khóa ở ghi chú đơn)."""
    todo = [c for c in CASES if one(ctx, "select id from tab_purchase_order where note = :n", n=_po_note(c["key"])) is None]
    ctx.say(f"ĐMH thử: {len(CASES) - len(todo)} đã có, {len(todo)} sẽ lập.")
    if ctx.dry:
        return
    for case in todo:
        pid = ctx.call("POST", "/api/purchase-orders", _build_body(ctx, case))["id"]
        ctx.call("POST", f"/api/purchase-orders/{pid}/submit")
        ctx.call("POST", f"/api/purchase-orders/{pid}/approve")
        if case.get("cancel"):
            ctx.call("POST", f"/api/purchase-orders/{pid}/cancel", {"reason": f"{MARK} nhà cung cấp hết hàng, hủy đơn"})
            continue
        _receive(ctx, pid, case)

"""Bước 2 của bộ nạp thử: ĐMH thử đi đủ luồng thật (lập nháp -> gửi duyệt -> duyệt -> thủ kho ghi lần nhận), để tab Lịch sử mua hàng
của mã có dòng thật và tab Tồn kho có hàng từ chính các lần nhận đó (kho đã bật sổ nên máy tự lập và xác nhận phiếu nhập).

Lịch sử mua hàng chỉ có dòng khi dòng ĐMH ĐÃ NHẬN HÀNG (SL nhận > 0) và đơn đã duyệt: đơn mới duyệt chưa nhận, đơn nháp, đơn hủy
KHÔNG hiện ở tab (đơn hủy được lập để thử việc nó vắng mặt).
"""
from .nap_thu_ui_mua_kho_local_cr825_chung import MARK, RECEIVE_SITE, Ctx, one, sub_code
from .nap_thu_ui_mua_kho_local_cr825_don_mua_du_lieu import CASES, ITEM_GROUP, PRODUCT_NAME, SUB_OF_ROLE

SUPPLIER_NAME = {}   # mã nhà cung cấp -> tên, nạp một lần từ DB


def _supplier_name(ctx: Ctx, code: str) -> str:
    if code not in SUPPLIER_NAME:
        SUPPLIER_NAME[code] = one(ctx, "select name from tab_supplier where code = :c", c=code) or code
    return SUPPLIER_NAME[code]


def _po_note(key: str) -> str:
    return f"{MARK} {key}"


def _build_body(ctx: Ctx, case: dict) -> dict:
    code = "THUUI-" + case["product"]
    role = one(ctx, "select item_role from tab_product where code = :c", c=code)
    site = RECEIVE_SITE[case["company"]]
    wh = sub_code(ctx, site, 1) if role is None else _sub_by_role(ctx, site, role)
    date = case["date"]
    item = {"product_code": code, "product_name": PRODUCT_NAME[case["product"]], "invoice_name": PRODUCT_NAME[case["product"]],
            "item_group": ITEM_GROUP[role or 4], "required_date": date, "expected_date": date, "unit": case["unit"],
            "warehouse_code": wh, "qty_request": case["qty"], "qty_order": case["qty"], "price": case["price"], "vat": case["vat"]}
    return {"company_id": case["company"], "supplier_code": case["supplier"], "supplier_name": _supplier_name(ctx, case["supplier"]),
            "department_id": 17, "approver_employee_id": 2, "order_date": date, "vat_rate": case["vat"] / 100,
            "payment_terms": case.get("terms", "Chuyển khoản 30 ngày"), "note": _po_note(case["key"]), "items": [item]}


def _sub_by_role(ctx: Ctx, site: str, role: int) -> str:
    """Kho con Dùng được của kho vật lý theo loại mã (nguyên liệu / bao bì / bán thành phẩm / thành phẩm)."""
    return one(ctx, "select s.code from tab_warehouse s join tab_warehouse p on p.id = s.parent_id where p.code = :c and s.sub_kind = 1 "
                    "and s.code like :suffix order by s.id limit 1", c=site, suffix="%" + SUB_OF_ROLE[role]) or sub_code(ctx, site, 1)


def _po_id(ctx: Ctx, key: str):
    return one(ctx, "select id from tab_purchase_order where note = :n", n=_po_note(key))


def run_orders(ctx: Ctx) -> None:
    """Lập từng ĐMH chưa có theo bảng `CASES`; chạy lại bỏ qua đơn đã có (khóa ở ghi chú đơn)."""
    todo = [c for c in CASES if _po_id(ctx, c["key"]) is None]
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


def _receive(ctx: Ctx, pid: int, case: dict) -> None:
    """Ghi các lần nhận của đơn qua màn thủ kho (`POST /api/goods-receipt/purchase-orders/{id}/receipts`)."""
    item_id = one(ctx, "select id from tab_po_item where po_id = :p order by id limit 1", p=pid)
    wh = one(ctx, "select warehouse_code from tab_po_item where id = :i", i=item_id)
    for date, qty in case["receipts"]:
        body = {"po_item_id": item_id, "warehouse_code": wh, "qty": qty, "receipt_date": date, "qc_result": "Đạt"}
        if case.get("factor"):
            body["entry_factor"] = str(case["factor"])
        ctx.call("POST", f"/api/goods-receipt/purchase-orders/{pid}/receipts", body, actor=1)

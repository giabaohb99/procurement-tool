"""Bước 4 của bộ nạp thử giao diện: cặp mã nhà cung cấp ở đủ trạng thái (chờ duyệt, đã duyệt, ngưng) kèm quy đổi đơn vị."""
from sqlalchemy import select, text

from app.modules.product_supplier_code.model import ProductSupplierCode as Pair

from .nap_thu_ui_san_pham_local_cr825_chung import CODE_PREFIX, MARK, UNIT, Ctx

# (mã sản phẩm, chỉ số nhà cung cấp, mã bên họ, tên bên họ, đơn vị bên họ, hệ số, tình trạng hàng, kết cục)
PAIRS = (
    ("NL1", 0, "THUUI-A1", "NL1 đóng bao 25 kg", "bao", "25", 1, "duyet"),
    ("NL1", 1, "THUUI-A2", "NL1 loại A đóng kg", "kg", "1", 1, "duyet"),
    ("NL1", 0, "THUUI-A1-LOI", "NL1 hàng lỗi", "bao", "25", 2, "cho"),
    ("NL2", 0, "THUUI-B1", "Phụ gia 2 tính theo gram", "gram", "0.001", 1, "duyet_roi_sua"),
    ("NL2", 2, "THUUI-B2", "Phụ gia 2 của nhà cung cấp thứ ba", "kg", "1", 1, "cho"),
    ("PK1", 1, "THUUI-C1", "Chai nhựa lô cũ", "cai", "1", 1, "duyet_roi_ngung"),
    ("PK1", 2, "THUUI-C2", "Chai nhựa nhà cung cấp ba", "cai", "1", 1, "ngung_luon"),
    ("BTP1", 1, "THUUI-D1", "Ruột mua ngoài", "kg", "1", 1, "cho"),
    ("NL2", 1, "THUUI-A2", "Trùng mã bên họ với cặp NL1 (cố ý xung đột)", "kg", "1", 1, "cho"),
)


def _suppliers(ctx: Ctx) -> list[int]:
    return [r[0] for r in ctx.db.execute(text("select id from tab_supplier where is_active = 1 and is_processor = 0 and code not like 'DEMO%' order by id limit 3"))]


def run_pairs(ctx: Ctx) -> None:
    """Thêm từng cặp qua `POST /api/product-supplier-codes`, rồi duyệt / sửa / ngưng theo kết cục. Cặp đã có (cùng mã bên họ + mã) thì bỏ."""
    sups = _suppliers(ctx)
    have = {r.supplier_item_code for r in ctx.db.scalars(select(Pair).where(Pair.supplier_item_code.like("THUUI-%")))}
    todo = [p for p in PAIRS if p[2] not in have]
    ctx.say(f"Mã nhà cung cấp: {len(PAIRS) - len(todo)} cặp đã có, {len(todo)} sẽ tạo (nhà cung cấp dùng: {sups}).")
    if ctx.dry or not todo:
        return
    for key, si, code, name, unit, factor, cond, fate in todo:
        pair = ctx.call("POST", "/api/product-supplier-codes", {
            "product_id": ctx.product_id(CODE_PREFIX + key), "supplier_id": sups[si], "supplier_item_code": code,
            "supplier_item_name": name, "supplier_unit_id": UNIT[unit], "conversion_factor": factor, "stock_condition": cond,
            "note": f"{MARK} {fate}"})
        pid = (pair.get("pair") or pair)["id"]
        if fate.startswith("duyet"):
            ctx.call("POST", "/api/product-supplier-codes/approve", {"ids": [pid]}, actor=1)
        if fate == "duyet_roi_sua":      # sửa cặp đã duyệt: về chờ duyệt, thấy cả lịch sử
            ctx.call("PATCH", f"/api/product-supplier-codes/{pid}", {"supplier_item_code": code, "supplier_item_name": name + " (đã sửa)",
                                                                   "supplier_unit_id": UNIT[unit], "conversion_factor": "0.002"})
        if fate in ("duyet_roi_ngung", "ngung_luon"):
            ctx.call("POST", f"/api/product-supplier-codes/{pid}/stop", {"note": f"{MARK} nhà cung cấp ngừng bán mã này"}, actor=2)

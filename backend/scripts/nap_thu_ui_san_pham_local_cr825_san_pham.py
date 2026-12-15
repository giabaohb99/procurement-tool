"""Bước 1 của bộ nạp thử giao diện: các mã sản phẩm mang nhãn `THUUI-` và dòng lịch sử thay đổi cho mã TP1."""
from .nap_thu_ui_san_pham_local_cr825_chung import CODE_PREFIX, MARK, UNIT, Ctx

# (mã, tên, loại mã 1 bao bì / 2 nguyên liệu / 3 bán thành phẩm / 4 thành phẩm, đơn vị tồn)
PRODUCTS = (
    ("TP1", "Thành phẩm vòng đời định mức (bản cũ, bản hiệu lực, bản nháp)", 4, "chai"),
    ("TP2", "Thành phẩm chỉ có bản nháp định mức", 4, "chai"),
    ("TP3", "Thành phẩm định mức nhiều tầng, bản thuế, nơi gia công", 4, "chai"),
    ("TP4", "Thành phẩm Giá NVL: một vai nhiều dòng (cảnh báo 8)", 4, "chai"),
    ("TP5", "Thành phẩm Giá NVL: khách, nơi gia công lo (cảnh báo 9)", 4, "chai"),
    ("TP6", "Thành phẩm Giá NVL: không đổi được đơn vị (cảnh báo 10)", 4, "chai"),
    ("BTP1", "Bán thành phẩm ruột dùng cho định mức nhiều tầng", 3, "kg"),
    ("NL1", "Nguyên liệu 1 (nhà cung cấp bán theo bao 25 kg)", 2, "kg"),
    ("NL2", "Phụ gia 2 (nhà cung cấp bán theo gram)", 2, "kg"),
    ("PK1", "Chai nhựa thử", 1, "cai"),
)


def run_products(ctx: Ctx) -> None:
    """Tạo các mã chưa có (qua `POST /api/products`)."""
    missing = [p for p in PRODUCTS if ctx.product_id(CODE_PREFIX + p[0]) is None]
    ctx.say(f"Sản phẩm: {len(PRODUCTS) - len(missing)} đã có, {len(missing)} sẽ tạo.")
    if ctx.dry:
        return
    for key, name, role, unit in missing:
        ctx.call("POST", "/api/products", {"code": CODE_PREFIX + key, "name": f"{MARK} {name}", "item_role": role,
                                           "stock_unit_id": UNIT[unit], "design_note": f"{MARK} mã thử giao diện, dọn bằng --xoa-lo"})


def run_history(ctx: Ctx) -> None:
    """Sửa mã TP1 nhiều lần bởi ba người để tab Lịch sử thay đổi có nhiều dòng, có diff trước / sau. Chạy một lần (đã có >= 8 dòng thì bỏ)."""
    from sqlalchemy import func, select

    from app.modules.audit.model import AuditLog
    pid = ctx.product_id(CODE_PREFIX + "TP1")
    if pid is None:
        return
    have = ctx.db.scalar(select(func.count(AuditLog.id)).where(AuditLog.entity == "product", AuditLog.entity_id == pid)) or 0
    ctx.say(f"Lịch sử TP1: đang có {have} dòng nhật ký" + (" (đủ, bỏ qua)" if have >= 8 else ", sẽ thêm lượt sửa."))
    if ctx.dry or have >= 8:
        return
    edits = (
        {"specs": "Chai 500 ml"}, {"trade_name": "Thuốc thử A"}, {"shelf_life_days": 730}, {"specs": "Chai 450 ml"},
        {"design_note": f"{MARK} đã đổi nhãn lần 2"}, {"tax_code": "3808"}, {"trade_name": "Thuốc thử A plus"}, {"shelf_life_days": 1095},
    )
    for i, body in enumerate(edits):
        ctx.call("PATCH", f"/api/products/{pid}", body, actor=i)
    ctx.call("POST", f"/api/products/{pid}/status", {"design_status": 1, "note": f"{MARK} thiết kế xong"}, actor=1)
    ctx.call("POST", f"/api/products/{pid}/status", {"biz_status": 2, "note": f"{MARK} tạm ngưng thử"}, actor=2)
    ctx.call("POST", f"/api/products/{pid}/status", {"biz_status": 1, "note": f"{MARK} dùng lại"}, actor=0)

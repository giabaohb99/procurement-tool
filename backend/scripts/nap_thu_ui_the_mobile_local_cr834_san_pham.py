"""Bước 1 của bộ nạp thử thẻ / bảng: tạo mã `THUUI2-*`, đặt ba trạng thái, gắn ảnh đại diện, và sửa vài lần để tab Lịch sử thay đổi có diff thật."""
from sqlalchemy import func, select

from .nap_thu_ui_the_mobile_local_cr834_chung import CODE_PREFIX, MARK, Ctx2, make_png, pid_of
from .nap_thu_ui_the_mobile_local_cr834_san_pham_du_lieu import PRODUCTS


def _body(p: dict) -> dict:
    """Thân `POST /api/products`: chỉ gửi trường có giá trị (trường vắng để máy chủ đặt mặc định)."""
    body = {"code": CODE_PREFIX + p["key"], "name": p["name"], "item_role": p["role"], "stock_unit_id": p["unit"]}
    mapping = (("group", "item_group_id"), ("brand", "brand_id"), ("invoice", "invoice_name"), ("trade", "trade_name"), ("specs", "specs"),
               ("tax", "tax_code"), ("shelf", "shelf_life_days"), ("lot", "track_lot"), ("stock", "is_stock_item"), ("design_note", "design_note"))
    for src, dst in mapping:
        if p.get(src) is not None:
            body[dst] = p[src]
    if p.get("hh"):
        body["hh_code"], body["hh_name"] = p["hh"]
    body.setdefault("design_note", f"{MARK} mã thử thẻ điện thoại, dọn bằng --xoa-lo")
    return body


def run_products(ctx: Ctx2) -> None:
    """Tạo mã chưa có; rồi đặt trạng thái (sử dụng, thiết kế, pháp lý tay) cho mọi mã khai khác mặc định. Chạy lại không đẻ trùng, không đổi gì."""
    missing = [p for p in PRODUCTS if ctx.product_id(CODE_PREFIX + p["key"]) is None]
    ctx.say(f"Sản phẩm: {len(PRODUCTS) - len(missing)} đã có, {len(missing)} sẽ tạo.")
    if ctx.dry:
        return
    for p in missing:
        ctx.call("POST", "/api/products", _body(p))
    for p in PRODUCTS:
        change = {k: p[k] for k in ("biz", "design", "legal") if p.get(k)}
        if not change:
            continue
        body = {f"{k}_status": v for k, v in change.items()}
        ctx.call("POST", f"/api/products/{pid_of(ctx, p['key'])}/status", {**body, "note": f"{MARK} {p.get('note', 'đặt trạng thái thử')}"}, actor=1)
    run_thumbnails(ctx)


def run_thumbnails(ctx: Ctx2) -> None:
    """Gắn ảnh đại diện cho mã khai `thumb` mà chưa có ảnh (đường tệp đính kèm thật, ảnh PNG dựng sẵn)."""
    from app.modules.attachment.model import FileLink
    done = 0
    for p in PRODUCTS:
        if not p.get("thumb"):
            continue
        pid = pid_of(ctx, p["key"])
        ctx.db.commit()
        if ctx.db.scalar(select(func.count(FileLink.id)).where(FileLink.entity == "product", FileLink.entity_id == pid)):
            continue
        ctx.upload_image("product", pid, f"{p['key'].lower()}-thu.png", make_png(*p["thumb"]))
        done += 1
    ctx.say(f"Ảnh đại diện: gắn mới {done} ảnh.")


def run_history(ctx: Ctx2) -> None:
    """Sửa T01, T02, B01 nhiều lần (ba người) để tab Lịch sử thay đổi có nhiều dòng; đã có từ 7 dòng nhật ký thì bỏ."""
    from app.modules.audit.model import AuditLog
    plans = {
        "T01": ({"specs": "Chai 500 ml"}, {"trade_name": "Dego Abamectin plus"}, {"shelf_life_days": 1095}, {"specs": "Chai 480 ml"},
                {"design_note": f"{MARK} đổi nhãn lần 2"}, {"tax_code": "3808.91"}, {"invoice_name": "Thuốc BVTV Abamectin 3.6EC chai 500 ml"}),
        "T02": ({"specs": "Chai 1 lít"}, {"trade_name": "IDA Grow plus"}, {"shelf_life_days": 1095}, {"design_note": f"{MARK} thêm tem phụ"}),
        "B01": ({"specs": "Cổ 28 mm, nặng 30 g"}, {"trade_name": "Chai PET 500 ml mới"}, {"tax_code": "3923.30"}),
    }
    for key, edits in plans.items():
        pid = ctx.product_id(CODE_PREFIX + key)
        if pid is None:
            ctx.say(f"Lịch sử {key}: mã chưa có, sẽ thêm lượt sửa sau khi tạo mã.")
            continue
        have = ctx.db.scalar(select(func.count(AuditLog.id)).where(AuditLog.entity == "product", AuditLog.entity_id == pid)) or 0
        ctx.say(f"Lịch sử {key}: có {have} dòng nhật ký" + (" (đủ, bỏ qua)." if have >= 7 else ", sẽ thêm lượt sửa."))
        if ctx.dry or have >= 7:
            continue
        for i, body in enumerate(edits):
            ctx.call("PATCH", f"/api/products/{pid}", body, actor=i)
        if key == "T02":
            ctx.call("POST", f"/api/products/{pid}/status", {"design_status": 5, "note": f"{MARK} cần in lại nhãn"}, actor=2)
            ctx.call("POST", f"/api/products/{pid}/status", {"design_status": 3, "note": f"{MARK} đã in lại"}, actor=0)

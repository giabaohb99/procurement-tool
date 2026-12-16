"""Bước 6 của bộ nạp thử thẻ / bảng: cặp mã nhà cung cấp ở đủ trạng thái (chờ duyệt, đã duyệt, mặc định, ngưng) kèm quy đổi đơn vị và tình trạng hàng.

Mỗi mã có vài nhà cung cấp khác nhau; cặp chờ duyệt để màn Duyệt có thêm việc. Nhà cung cấp lấy theo MÃ (`tab_supplier.code`), có hai tên rất dài (Thành Công, Cẩm Hùng).
"""
from sqlalchemy import select

from app.modules.product_supplier_code.model import ProductSupplierCode as Pair

from .nap_thu_ui_the_mobile_local_cr834_chung import CODE_PREFIX, MARK, UNIT, Ctx2, one, pid_of

LONG_ITEM_NAME = ("Nhãn decal bóng 100 x 150 mm in bốn màu cán màng mờ, keo vĩnh viễn chịu ẩm, cuộn 1.000 tem, lõi giấy 76 mm, "
                  "đóng thùng 10 cuộn, kèm phiếu kiểm tra chất lượng từng lô")
# (mã thử, mã nhà cung cấp, đuôi mã bên họ, tên hàng bên họ, đơn vị bên họ, hệ số, tình trạng hàng 1 thường / 2 lỗi / 3 thu hồi, kết cục)
PAIRS = (
    ("N01", "Minh Ngọc", "MN", "Abamectin 95% bao 25 kg", "bao", "25", 1, "mac_dinh"),
    ("N01", "Tân Đức", "TD", "Abamectin 95% đóng kg", "kg", "1", 1, "duyet"),
    ("N01", "Thành Công", "TC-LOI", "Abamectin 95% hàng lỗi cần xử lý lại", "bao", "25", 2, "cho"),
    ("N01", "Cẩm Hùng", "CH-THU", "Abamectin 95% thu hồi", "bao", "25", 3, "ngung"),
    ("N02", "Tân Đức", "TD", "Phụ gia bám dính tính theo gram", "gram", "0.001", 1, "mac_dinh"),
    ("N02", "Hns", "HNS", "Phụ gia bám dính loại 2", "kg", "1", 1, "duyet"),
    ("N02", "Cẩm Hùng", "CH", "Phụ gia bám dính loại 3", "kg", "1", 1, "cho"),
    ("N02", "Đông Tây", "DT", "Phụ gia bám dính (đã sửa hệ số)", "gram", "0.001", 1, "duyet_roi_sua"),
    ("B01", "Cẩm Hùng", "CH", "Chai PET 500 ml thùng 100 cái", "thung", "100", 1, "mac_dinh"),
    ("B01", "An Tín", "AT", "Chai PET 500 ml bán lẻ", "cai", "1", 1, "duyet"),
    ("B01", "Cường Phát", "CP", "Chai PET 500 ml mẫu mới", "cai", "1", 1, "cho"),
    ("B01", "Hns", "HNS", "Chai PET 500 ml ngừng bán", "cai", "1", 1, "ngung"),
    ("B02", "Đông Tây", "DT", "Nắp nhôm 28 mm", "cai", "1", 1, "duyet"),
    ("B02", "Hns", "HNS", "Nắp nhôm 28 mm có seal", "cai", "1", 1, "cho"),
    ("B03", "Thành Công", "TC", LONG_ITEM_NAME, "cai", "1", 1, "mac_dinh"),
    ("B03", "Hồ Gia", "HG", "Nhãn decal loại thường", "cai", "1", 1, "cho"),
    ("N03", "Thành Công", "TC", "Xylen can 20 lít", "can", "20", 1, "duyet"),
    ("N03", "Cẩm Hùng", "CH", "Xylen phuy 200 lít", "thung", "200", 1, "cho"),
    ("T01", "Đông Tây", "DT", "Thuốc Abamectin 3.6EC chai 500 ml", "chai", "1", 1, "mac_dinh"),
    ("T01", "Hồ Gia", "HG", "Thuốc Abamectin 3.6EC thùng 20 chai", "thung", "20", 1, "duyet"),
    ("T01", "Cẩm Hùng", "CH-LOI", "Thuốc Abamectin 3.6EC hàng lỗi", "chai", "1", 2, "cho"),
    ("S01", "Tân Đức", "TD", "Ruột Abamectin 3.6EC", "lit", "1", 1, "duyet"),
    ("S01", "Minh Ngọc", "MN", "Ruột Abamectin 3.6EC can 20 lít", "can", "20", 1, "cho"),
    ("T02", "An Tín", "AT", "Phân bón lá IDA Grow", "chai", "1", 1, "duyet"),
    ("N05", "Tân Đức", "TD", "Trichoderma bột 1 kg", "kg", "1", 1, "duyet"),
)


def run_pairs(ctx: Ctx2) -> None:
    """Thêm từng cặp qua `POST /api/product-supplier-codes`, rồi duyệt / đặt mặc định / sửa / ngưng theo kết cục. Cặp đã có (cùng mã bên họ) thì bỏ."""
    have = {r.supplier_item_code for r in ctx.db.scalars(select(Pair).where(Pair.supplier_item_code.like(CODE_PREFIX + "%")))}
    todo = [p for p in PAIRS if f"{CODE_PREFIX}{p[0]}-{p[2]}" not in have]
    ctx.say(f"Mã nhà cung cấp: {len(PAIRS) - len(todo)} cặp đã có, {len(todo)} sẽ tạo.")
    if ctx.dry:
        return
    for key, sup, tail, name, unit, factor, cond, fate in todo:
        supplier_id = one(ctx, "select id from tab_supplier where code = :c", c=sup)
        if supplier_id is None:
            raise RuntimeError(f"Chưa có nhà cung cấp mã {sup}")
        code = f"{CODE_PREFIX}{key}-{tail}"
        pair = ctx.call("POST", "/api/product-supplier-codes", {
            "product_id": pid_of(ctx, key), "supplier_id": supplier_id, "supplier_item_code": code, "supplier_item_name": name,
            "supplier_unit_id": UNIT[unit], "conversion_factor": factor, "stock_condition": cond, "note": f"{MARK} {fate}"})
        pid = (pair.get("pair") or pair)["id"]
        if fate in ("mac_dinh", "duyet", "duyet_roi_sua", "ngung"):
            ctx.call("POST", "/api/product-supplier-codes/approve", {"ids": [pid]}, actor=1)
        if fate == "mac_dinh":
            ctx.call("POST", f"/api/product-supplier-codes/{pid}/set-default", actor=1)
        if fate == "duyet_roi_sua":       # sửa cặp đã duyệt đổi hệ số: về chờ duyệt, thấy cả lịch sử
            ctx.call("PATCH", f"/api/product-supplier-codes/{pid}", {"supplier_item_code": code, "supplier_item_name": name,
                                                                   "supplier_unit_id": UNIT[unit], "conversion_factor": "0.002"})
        if fate == "ngung":
            ctx.call("POST", f"/api/product-supplier-codes/{pid}/stop", {"note": f"{MARK} nhà cung cấp ngừng bán mã này"}, actor=2)

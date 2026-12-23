"""Luật của TỪNG DÒNG định mức (duoc-CR-814, luật 6, 10, 14, 16; plan quyết 13). Thuần: nhận dòng đã gửi và các bảng tra đã nạp sẵn.

`normalize_line` ép kiểu và kiểm dải (400 nêu số dòng). `check_line` kiểm quan hệ với dữ liệu khác, CHỈ cho phần *đặt mới*:
dòng mới, hoặc đổi `component_id` / `component_bom_id` / `same_as_product_id` (gửi lại nguyên giá trị cũ thì không kiểm, bẫy N2 của
P2: một thành phần nay đã ngưng không làm 400 cả lần lưu). Cảnh báo (luật 15) tính lúc đọc, không ở đây.
"""
from decimal import Decimal

from fastapi import HTTPException

from app.core import bom_codes as bc

from .common import to_decimal, to_int

LINE_FIELDS = frozenset({"id", "line_no", "line_role", "component_id", "component_text", "component_bom_id", "qty", "qty_basis",
                         "unit_id", "density", "loss_pct", "supplied_by", "same_as_product_id", "note"})
VALUE_FIELDS = tuple(sorted(LINE_FIELDS - {"id"}))
MAX_LINES = 200
MAX_QTY = Decimal("999999999999.999999")        # Numeric(18, 6)
MAX_DENSITY = Decimal("999999.9999")             # Numeric(10, 4)


def _fail(position: int, message: str):
    raise HTTPException(400, f"Dòng {position}: {message}")


def normalize_line(raw: dict, position: int) -> dict:
    """Chuẩn hóa một dòng gửi lên (không có `id`). `line_no` trống thì lấy theo vị trí."""
    unknown = set(raw) - LINE_FIELDS
    if unknown:
        _fail(position, "cột không nhận: " + ", ".join(sorted(unknown)))
    try:
        out = {
            "line_no": to_int(raw.get("line_no") or position, "Số thứ tự", 1, 32767),
            "line_role": to_int(raw.get("line_role") or bc.BomLineRole.OTHER_MATERIAL, "Vai", 1, 13),
            "component_id": raw.get("component_id") or None,
            "component_text": (raw.get("component_text") or "").strip(),
            "component_bom_id": raw.get("component_bom_id") or None,
            "qty": to_decimal(raw.get("qty"), "Lượng cần", low=0, high=MAX_QTY, places=6, strict_low=True),
            "qty_basis": to_int(raw.get("qty_basis") or bc.BomQtyBasis.PER_OUTPUT, "Cách tính lượng", 1, 3),
            "unit_id": raw.get("unit_id") or None,
            "density": to_decimal(raw.get("density"), "Tỷ trọng", low=0, high=MAX_DENSITY, places=4, strict_low=True),
            "loss_pct": to_decimal(raw.get("loss_pct"), "Hao hụt", low=0, high=100, places=2),
            "supplied_by": to_int(raw.get("supplied_by") or 0, "Bên lo", 0, 3),
            "same_as_product_id": raw.get("same_as_product_id") or None,
            "note": (raw.get("note") or "").strip(),
        }
    except HTTPException as exc:
        _fail(position, exc.detail)
    if len(out["component_text"]) > 255 or len(out["note"]) > 255:
        _fail(position, "mô tả và ghi chú tối đa 255 ký tự")
    if out["component_id"] is None and not out["component_text"]:
        _fail(position, "phải có mã thành phần hoặc mô tả")                                   # luật 6
    if out["qty"] is None and not (out["supplied_by"] == bc.BomSupplier.PROCESSOR and out["component_id"] is None):
        _fail(position, "thiếu lượng (chỉ dòng không mã do nơi gia công lo mới được để trống)")   # luật 10
    if out["component_bom_id"] and out["component_id"] is None:
        _fail(position, "chỉ ghim bản định mức cho dòng có mã thành phần")
    if out["same_as_product_id"] and (out["line_role"] != bc.BomLineRole.INTERMEDIATE or out["component_id"] is not None):
        _fail(position, "mã cùng ruột chỉ đặt ở dòng ruột chưa có mã")                        # luật 16
    return out


def is_placed_new(old, new: dict, field: str) -> bool:
    """Giá trị của `field` là đặt mới (dòng mới hoặc khác giá trị cũ) và không trống."""
    return new[field] is not None and (old is None or getattr(old, field) != new[field])


def check_line(position: int, old, new: dict, products: dict, boms: dict, units: dict, owner_product_id: int) -> None:
    """Kiểm phần đặt mới của một dòng; `products`, `boms`, `units` là `{id: dòng}` đã đọc khóa."""
    if is_placed_new(old, new, "component_id"):
        comp = products.get(new["component_id"])
        if comp is None:
            _fail(position, "mã thành phần không có")
        if not comp.is_active:
            _fail(position, f"thành phần \"{comp.code}\" đã ngưng dùng")                       # luật 6
    if new["unit_id"] and new["unit_id"] not in units:
        _fail(position, "đơn vị không có")
    #  Đổi mã thành phần mà giữ nguyên ghim cũ thì ghim ấy là của mã khác: phải kiểm lại luật 14 như đặt mới (rà N1).
    repointed = old is not None and new["component_bom_id"] and old.component_id != new["component_id"]
    if is_placed_new(old, new, "component_bom_id") or repointed:
        pin = boms.get(new["component_bom_id"])
        if pin is None or pin.product_id != new["component_id"]:
            _fail(position, "bản ghim không phải bản định mức của mã thành phần")             # luật 14
        if pin.status != bc.BomStatus.ACTIVE:
            _fail(position, "bản ghim phải đang hiệu lực")                                     # quyết 13
    if is_placed_new(old, new, "same_as_product_id"):
        same_as = new["same_as_product_id"]
        if same_as == owner_product_id:
            _fail(position, "mã cùng ruột không được là chính mã được làm ra")
        if same_as not in products:
            _fail(position, "mã cùng ruột không có")

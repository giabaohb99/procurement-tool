"""Hệ số quy đổi và cảnh báo của cặp mã (duoc-CR-815, plan quyết 12).

`lượng của mình (đơn vị tồn) = lượng bên họ x conversion_factor`. Khi đơn vị bên họ và đơn vị tồn của mã CÙNG một nhóm vật lý
(khối lượng, thể tích, dài, diện tích) và đều có `factor_to_base` thì hệ số tính được: `hệ số bên họ / hệ số đơn vị tồn`, làm tròn
6 số lẻ nửa lên. Nhóm đếm, đóng gói, khác nhóm, thiếu hệ số: hệ số theo người nhập.
"""
from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.product_codes import ProductBizStatus, UnitCategory
from app.modules.catalog.model import Unit
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from .model import ProductSupplierCode

FACTOR_MAX = Decimal("999999999999.999999")        # lớn nhất của DECIMAL(18,6)
FACTOR_PLACES = 6
PHYSICAL = frozenset({int(UnitCategory.MASS), int(UnitCategory.VOLUME), int(UnitCategory.LENGTH), int(UnitCategory.AREA)})
_QUANT = Decimal(1).scaleb(-FACTOR_PLACES)

W_FACTOR_DIFFERS = "factor_differs_from_units"
W_NO_STOCK_UNIT = "product_no_stock_unit"
W_PRODUCT_STOPPED = "product_stopped"
W_SUPPLIER_INACTIVE = "supplier_inactive"
WARNING_TEXT = {
    W_FACTOR_DIFFERS: "Hệ số khác với số tính từ hai đơn vị",
    W_NO_STOCK_UNIT: "Mã chưa có đơn vị tồn nên hệ số chưa có nghĩa",
    W_PRODUCT_STOPPED: "Mã đã ngưng dùng",
    W_SUPPLIER_INACTIVE: "Nhà cung cấp đã ngưng dùng",
}


def check_factor_range(value: Decimal) -> Decimal:
    """Hệ số hữu hạn, > 0, tối đa 6 số lẻ, không quá giá trị lớn nhất của cột (400)."""
    if not value.is_finite() or value <= 0:
        raise HTTPException(400, "Hệ số quy đổi phải là số lớn hơn 0")
    if -value.as_tuple().exponent > FACTOR_PLACES:
        raise HTTPException(400, f"Hệ số quy đổi tối đa {FACTOR_PLACES} số lẻ")
    if value > FACTOR_MAX:
        raise HTTPException(400, f"Hệ số quy đổi không được lớn hơn {FACTOR_MAX}")
    return value


def auto_factor(supplier_unit: Unit | None, stock_unit: Unit | None) -> Decimal | None:
    """Số tự tính, hoặc `None` khi hai đơn vị không cùng nhóm vật lý / thiếu hệ số. Ra 0 hay quá lớn thì 400."""
    if supplier_unit is None or stock_unit is None:
        return None
    if int(supplier_unit.category or 0) != int(stock_unit.category or 0) or int(supplier_unit.category or 0) not in PHYSICAL:
        return None
    fs, ft = supplier_unit.factor_to_base, stock_unit.factor_to_base
    if not fs or not ft or fs <= 0 or ft <= 0:
        return None
    value = (Decimal(fs) / Decimal(ft)).quantize(_QUANT, rounding=ROUND_HALF_UP)
    if value <= 0:
        raise HTTPException(400, "Hai đơn vị chênh nhau quá lớn nên hệ số tự tính ra 0, hãy chọn đơn vị khác")
    if value > FACTOR_MAX:
        raise HTTPException(400, "Hai đơn vị chênh nhau quá lớn nên hệ số tự tính vượt giới hạn, hãy chọn đơn vị khác")
    return value


def collect_pair_warnings(db: Session, pairs: list[ProductSupplierCode]) -> dict[int, list[dict]]:
    """Cảnh báo của từng cặp (không lưu): `{pair_id: [{code, message}]}`. Số truy vấn cố định: ba (mã, nhà cung cấp, đơn vị)."""
    if not pairs:
        return {}
    products = {r.id: r for r in db.execute(select(Product).where(Product.id.in_({p.product_id for p in pairs}))).scalars()}
    suppliers = {r.id: r for r in db.execute(select(Supplier).where(Supplier.id.in_({p.supplier_id for p in pairs}))).scalars()}
    unit_ids = {p.supplier_unit_id for p in pairs if p.supplier_unit_id} | {
        products[p.product_id].stock_unit_id for p in pairs if p.product_id in products and products[p.product_id].stock_unit_id}
    units = {r.id: r for r in db.execute(select(Unit).where(Unit.id.in_(unit_ids))).scalars()} if unit_ids else {}
    out: dict[int, list[dict]] = {}
    for pair in pairs:
        codes: list[str] = []
        prod, sup = products.get(pair.product_id), suppliers.get(pair.supplier_id)
        if prod is not None and prod.biz_status == int(ProductBizStatus.STOPPED):
            codes.append(W_PRODUCT_STOPPED)
        if sup is not None and not sup.is_active:
            codes.append(W_SUPPLIER_INACTIVE)
        if prod is not None and not prod.stock_unit_id:
            codes.append(W_NO_STOCK_UNIT)
        elif prod is not None and pair.supplier_unit_id:
            try:
                expected = auto_factor(units.get(pair.supplier_unit_id), units.get(prod.stock_unit_id))
            except HTTPException:
                expected = None
            if expected is not None and Decimal(pair.conversion_factor) != expected:
                codes.append(W_FACTOR_DIFFERS)
        out[pair.id] = [{"code": c, "message": WARNING_TEXT[c]} for c in codes]
    return out

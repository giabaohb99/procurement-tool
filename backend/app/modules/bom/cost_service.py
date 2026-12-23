"""Giá thành của một bản định mức, tính cho 1 đơn vị đầu ra, chưa VAT (duoc-CR-876). HÀM CHỈ ĐỌC.

    Giá thành = Σ (lượng cần × đơn giá) của thứ BÊN MÌNH lo + phí gia công của bản

  * Lượng dùng đúng công thức của bung lượng (`explode._line_amount`: cách tính theo đầu ra / thùng / hộp, hao hụt) nhưng KHÔNG làm
    tròn: tính cho 1 chai mà làm tròn lên thì 1/12 cái thùng thành cả cái thùng.
  * Đơn giá một thành phần: giá mới nhất ở sổ giá (báo giá hoặc lần mua gần nhất, luật chung `price_state_service`); chưa mua bao giờ,
    hoặc đơn vị mua không đổi được, thì lấy GIÁ THÀNH của bản định mức con (ruột tự phối). Tên cách lấy và ngày trả kèm từng dòng.
  * Khách lo: không cộng. Nơi gia công lo: không cộng, tiền đã nằm trong phí gia công (`13-gia-von.md` mục 3.2). Bên lo để trống tính
    như bên mình lo.
  * Thiếu giá thì KHÔNG coi là 0: dòng mang `status = missing` kèm lý do và `is_complete = False`.
  * Phí nhập ở `tab_bom_fee` thắng dòng phí trong định mức; dòng phí có mã đã mua thì lấy giá mua; còn lại là thiếu.

Số truy vấn không tăng theo số dòng: 1 đầu bản, 1 đơn vị, mỗi tầng 2 (dòng; bản con), 1 phí, tối đa 3 cho giá.
"""
import decimal

from sqlalchemy.orm import Session

from app.modules.product_price.price_state_service import get_price_states

from .cost_calculator import CostCalculator
from .cost_types import BomCost
from .explode import _load_root
from .fee_service import load_fees
from .pick import BomRow
from .quantity_math import BomOverflow, load_units, precise_context


def compute_bom_cost(db: Session, bom_id: int, *, scope_cond=None) -> tuple[BomCost, BomRow, str]:
    """`(giá thành, đầu bản, tên đơn vị đầu ra)`. `scope_cond` là phạm vi của người xem trên sổ giá (None = mọi pháp nhân)."""
    units = load_units(db)
    root, code, stock_unit = _load_root(db, bom_id, units)
    calc = CostCalculator(units)
    calc.load_tiers(db, root, code, stock_unit)
    calc.fees = load_fees(db, calc.rows)
    codes = calc.component_codes()
    if codes:
        calc.prices = get_price_states(db, codes, scope_cond=scope_cond, new_only=True)
    try:
        with decimal.localcontext(precise_context()):
            cost = calc.cost_of(bom_id)
    except decimal.DecimalException:
        raise BomOverflow("Tiền tính ra vượt giới hạn cho phép, kiểm tra lại định mức") from None
    base = units.get(root.base_unit_id)
    return cost, root, base.name if base else ""

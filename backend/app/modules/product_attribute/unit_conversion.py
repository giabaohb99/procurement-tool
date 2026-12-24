"""Đổi số thuộc tính về đơn vị gốc và ngược lại (duoc-CR-811, tệp 01 mục 4.6, plan P2 quyết 13).

Công thức: `số gốc = nhập × hệ số(đơn vị nhập) ÷ hệ số(đơn vị gốc)`; mọi thuộc tính kiểu số lưu theo đơn vị gốc của nó
(ML, Gram, mm...), đơn vị người nhập chỉ để hiện lại. Bốn điều dễ sai (đã đo trên MySQL, rà cổng 2):

  * Làm tròn 4 số lẻ NỬA LÊN (`ROUND_HALF_UP`), khớp `DECIMAL(18,4)` của MySQL (`0.00005` thành `0.0001`); `Decimal.quantize` mặc
    định là nửa chẵn nên phải nêu rõ. SQLite lưu số thực nên bài kiểm SQLite không thấy lệch này, chỉ ca (M) thấy.
  * Trần `abs < 10**14` kiểm SAU khi đổi đơn vị (Tấn sang Gram nhân 10**6), nếu không MySQL báo 1264 thành lỗi 500.
  * Đơn vị nhập thiếu hệ số (nhóm đếm, đóng gói, hoặc nhóm vật lý bị xóa hệ số): 400, không chia cho `None`.
  * Đơn vị khác nhóm với đơn vị gốc (lít sang kg): 400.
"""
from decimal import ROUND_HALF_UP, Decimal

from fastapi import HTTPException

from app.modules.catalog.model import Unit

PLACES = Decimal("0.0001")           # DECIMAL(18,4)
MAX_STORED = Decimal(10) ** 14       # `abs(value_num)` phải nhỏ hơn: 18 chữ số trừ 4 chữ số lẻ


def round_half_up(value: Decimal) -> Decimal:
    return value.quantize(PLACES, rounding=ROUND_HALF_UP)


def to_decimal(raw: int | float | str | Decimal) -> Decimal:
    """Số người gõ sang `Decimal` qua chuỗi (không qua nhị phân) để `0.1` vẫn là `0.1`."""
    return raw if isinstance(raw, Decimal) else Decimal(str(raw))


def factor_of(unit: Unit) -> Decimal:
    """Hệ số về gốc của đơn vị; thiếu hoặc không dương là 400 (không bao giờ chia cho `None`)."""
    factor = unit.factor_to_base
    if factor is None or to_decimal(factor) <= 0:
        raise HTTPException(400, f"Đơn vị \"{unit.name}\" chưa có hệ số quy đổi, không dùng để nhập số được")
    return to_decimal(factor)


def _ensure_same_category(input_unit: Unit, base_unit: Unit) -> None:
    if int(input_unit.category or 0) != int(base_unit.category or 0):
        raise HTTPException(400, f"Đơn vị \"{input_unit.name}\" khác nhóm đo lường với đơn vị gốc \"{base_unit.name}\" của thuộc tính")


def check_stored_range(stored: Decimal, name: str = "") -> Decimal:
    """400 khi số đã đổi về gốc không nằm gọn trong cột; trả về chính số đó."""
    if abs(stored) >= MAX_STORED:
        who = f" của \"{name}\"" if name else ""
        raise HTTPException(400, f"Giá trị{who} vượt giới hạn lưu (sau khi đổi về đơn vị gốc phải nhỏ hơn 10^14)")
    return stored


def to_base_value(value: int | float | str | Decimal, input_unit: Unit | None, base_unit: Unit | None, name: str = "") -> Decimal:
    """Số người nhập (đơn vị `input_unit`) sang số lưu (đơn vị gốc `base_unit`), làm tròn nửa lên, kiểm trần.

    Cả hai đơn vị cùng trống là số đếm: chỉ làm tròn và kiểm trần.
    """
    number = to_decimal(value)
    if input_unit is not None and base_unit is not None:
        _ensure_same_category(input_unit, base_unit)
        number = number * factor_of(input_unit) / factor_of(base_unit)
    return check_stored_range(round_half_up(number), name)


def from_base_value(stored: Decimal | int | float | str, base_unit: Unit | None, display_unit: Unit | None) -> Decimal:
    """Số lưu (đơn vị gốc) sang số hiện ở đơn vị người đã nhập: 1000 ML hiện lại 1 Lít."""
    number = to_decimal(stored)
    if base_unit is not None and display_unit is not None and base_unit.id != display_unit.id:
        number = number * factor_of(base_unit) / factor_of(display_unit)
    return round_half_up(number)

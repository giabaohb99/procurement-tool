"""Đổi đơn vị và làm tròn của bung lượng (duoc-CR-814, tệp 01 mục 6.7 bước 5 và 7, plan quyết 10, 11, 22).

Mọi phép tính dùng `Decimal` trong `decimal.localcontext(prec=60)` (`precise_context()`): 28 chữ số mặc định tràn ở biên hợp lệ
(Q 10^9 x qty 10^12 x đổi Tấn sang Gram). NHÂN TRƯỚC, CHIA SAU để không sinh nhiễu kiểu 2 ÷ 3 x 3. Không bao giờ để
`ROUND_HALF_EVEN` mặc định (bẫy N3 của P2): làm tròn 3 số lẻ NỬA LÊN; đơn vị `must_be_whole` thì khử nhiễu về 9 số lẻ rồi làm tròn LÊN.
Giới hạn đã biết của việc khử nhiễu: một lượng thật 2,0000000004 thành 2.

Công thức đổi đơn vị (ML là đơn vị gốc nhóm thể tích, Gram là đơn vị gốc nhóm khối lượng, `f` = `factor_to_base`):
  cùng nhóm vật lý:     lượng x f(nguồn) / f(đích)
  thể tích -> khối lượng: lượng x f(nguồn) / 1000 x tỷ trọng x 1000 / f(đích)     (ML -> lít -> kg -> gram)
  khối lượng -> thể tích: lượng x f(nguồn) / 1000 / tỷ trọng x 1000 / f(đích)     (gram -> kg -> lít -> ML)
Ví dụ: 500 ML x 1 / 1000 x 1,05 x 1000 / 1000 = 0,525 Kg. Khác nhóm khác, thiếu tỷ trọng, thiếu hệ số: giữ đơn vị cũ + cảnh báo.
"""
import decimal
from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.product_codes import PHYSICAL_UNIT_CATEGORIES, UnitCategory
from app.modules.catalog.model import Unit

PRECISION = 60
MAX_ABS = Decimal(10) ** 15          # lượng sau mỗi bước vượt mức này là `BomOverflow`
WHOLE_NOISE = Decimal("1e-9")
THREE_PLACES = Decimal("0.001")
THOUSAND = Decimal(1000)


class BomExplodeError(Exception):
    """Gốc của lỗi bung lượng; đường API trả 400."""


class BomOverflow(BomExplodeError):
    """Lượng tràn (vượt 10^15) hoặc phép tính ra giá trị vô nghĩa."""


class BomTooLarge(BomExplodeError):
    """Định mức quá lớn để bung (quá 5.000 dòng đầu ra hay 2.000 bản chọn ở một tầng)."""


class BomTooDeep(BomExplodeError):
    """Bung tới tầng thứ 11."""


@dataclass(frozen=True)
class UnitInfo:
    id: int
    name: str
    category: int
    factor: Decimal | None
    must_be_whole: bool


@dataclass(frozen=True)
class Converted:
    value: Decimal
    ok: bool                      # đã đổi sang đơn vị đích?
    warning: str | None = None    # mã cảnh báo khi không đổi được


def precise_context() -> decimal.Context:
    """Ngữ cảnh `Decimal` 60 chữ số; dùng `with decimal.localcontext(precise_context()):`. Lỗi số học nâng thành `BomOverflow` ở nơi gọi."""
    return decimal.Context(prec=PRECISION)


def load_units(db: Session) -> dict[int, UnitInfo]:
    """Cả bảng đơn vị (nhỏ) một truy vấn."""
    out = {}
    for u in db.execute(select(Unit.id, Unit.name, Unit.category, Unit.factor_to_base, Unit.must_be_whole)):
        out[int(u.id)] = UnitInfo(int(u.id), u.name, int(u.category or 0),
                                  Decimal(u.factor_to_base) if u.factor_to_base is not None else None, bool(u.must_be_whole))
    return out


def guard(value: Decimal) -> Decimal:
    """Ném `BomOverflow` khi vượt trần hoặc không phải số hữu hạn."""
    if not value.is_finite() or abs(value) > MAX_ABS:
        raise BomOverflow("Lượng tính ra vượt giới hạn cho phép, kiểm tra lại định mức")
    return value


def convert(qty: Decimal, src: UnitInfo | None, dst: UnitInfo | None, density: Decimal | None = None) -> Converted:
    """Đổi `qty` từ `src` sang `dst`. Gọi trong `localcontext(prec=60)`."""
    if src is None or dst is None:
        return Converted(qty, False, "unit_missing")
    if src.id == dst.id:
        return Converted(qty, True)
    phys = PHYSICAL_UNIT_CATEGORIES
    if src.category == dst.category and src.category in phys:
        if not src.factor or not dst.factor:                 # trống hoặc 0 (hệ số 0 mà chia thì tràn)
            return Converted(qty, False, "unit_no_factor")
        return Converted(guard(qty * src.factor / dst.factor), True)
    pair = (src.category, dst.category)
    if pair in ((UnitCategory.VOLUME, UnitCategory.MASS), (UnitCategory.MASS, UnitCategory.VOLUME)):
        if not src.factor or not dst.factor:
            return Converted(qty, False, "unit_no_factor")
        if not density or density <= 0:
            return Converted(qty, False, "missing_density")
        if src.category == UnitCategory.VOLUME:
            return Converted(guard(qty * src.factor / THOUSAND * density * THOUSAND / dst.factor), True)
        return Converted(guard(qty * src.factor / THOUSAND / density * THOUSAND / dst.factor), True)
    return Converted(qty, False, "unit_category_mismatch")


def round_quantity(value: Decimal, unit: UnitInfo | None) -> Decimal:
    """Làm tròn SAU KHI CỘNG (bước 7): đơn vị `must_be_whole` thì khử nhiễu 9 số lẻ rồi làm tròn lên số nguyên; còn lại 3 số lẻ nửa lên."""
    try:
        if unit is not None and unit.must_be_whole:
            denoised = value.quantize(WHOLE_NOISE, rounding=decimal.ROUND_HALF_UP)
            return guard(denoised.to_integral_value(rounding=decimal.ROUND_CEILING))
        return guard(value.quantize(THREE_PLACES, rounding=decimal.ROUND_HALF_UP))
    except decimal.InvalidOperation:
        raise BomOverflow("Lượng tính ra vượt giới hạn cho phép, kiểm tra lại định mức") from None

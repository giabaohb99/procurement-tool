"""Bảng đơn vị chuẩn của phần Sản phẩm (duoc-CR-809, tệp 01 mục 4.2).

Nguồn sự thật cho nhóm, hệ số về gốc, cờ gốc, cờ số nguyên. Thuần dữ liệu (không import model) để migration
`sanpham809` chụp lại và bài kiểm so hai bản. `aliases` là cách viết khác gộp về đúng tên chuẩn.
"""
from decimal import Decimal
from typing import NamedTuple

from app.core.product_codes import UnitCategory


class StandardUnit(NamedTuple):
    name: str
    category: int
    factor_to_base: Decimal | None
    is_base: bool
    must_be_whole: bool
    aliases: tuple[str, ...] = ()


_C = UnitCategory
STANDARD_UNITS: tuple[StandardUnit, ...] = (
    StandardUnit("Gram", _C.MASS, Decimal(1), True, False, ("g", "gr")),
    StandardUnit("Kg", _C.MASS, Decimal(1000), False, False, ("kg",)),
    StandardUnit("Tấn", _C.MASS, Decimal(1000000), False, False),
    StandardUnit("ML", _C.VOLUME, Decimal(1), True, False, ("ml",)),
    StandardUnit("Lít", _C.VOLUME, Decimal(1000), False, False, ("l", "lit")),
    StandardUnit("mm", _C.LENGTH, Decimal(1), True, False),
    StandardUnit("cm", _C.LENGTH, Decimal(10), False, False),
    StandardUnit("m", _C.LENGTH, Decimal(1000), False, False),
    StandardUnit("m2", _C.AREA, Decimal(1), True, False),
    *(StandardUnit(n, _C.COUNT, None, False, True) for n in ("Cái", "Bộ", "Cây", "Viên")),
    StandardUnit("Túi", _C.PACKAGING, None, False, True, ("túi/gói",)),
    *(StandardUnit(n, _C.PACKAGING, None, False, True)
      for n in ("Chai", "Thùng", "Hộp", "Bịch", "Cuộn", "Can", "Xô", "Gói", "Lon", "Bao")),
)


def _alias_to_canon() -> dict[str, str]:
    """Khóa so của mọi cách viết (kể cả tên chuẩn) -> khóa so của tên chuẩn."""
    from .name_key import normalize_name_key
    out: dict[str, str] = {}
    for std in STANDARD_UNITS:
        canon = normalize_name_key(std.name)
        out[canon] = canon
        for alias in std.aliases:
            out[normalize_name_key(alias)] = canon
    return out


def ensure_standard_units(db) -> dict:
    """Bản ORM của bước 5 trong migration `sanpham809`, cho seed của DB dựng mới (`create_all` + `stamp head` không chạy migration).

    Gán nhóm, hệ số, gốc, số nguyên cho đơn vị chuẩn đã có (CHỈ dòng còn `category = 0`, không đè sửa tay) và chèn đơn vị chuẩn chưa
    có (`code` = tên viết liền không dấu, trùng thì thêm số). Không commit: nơi gọi tự commit. Trả `{"assigned": n, "inserted": n}`.
    Bản trong migration `sanpham809` đã chạy xong ở các DB đang dùng nên giữ nguyên (mã = tên); mã cũ không đổi.
    """
    from app.core.code_format import to_plain_code

    from .model import Unit
    from .name_key import normalize_name_key

    alias = _alias_to_canon()
    rows = db.query(Unit).order_by(Unit.id).all()
    by_canon: dict[str, Unit] = {}
    for unit in rows:
        key = normalize_name_key(unit.name)
        by_canon.setdefault(alias.get(key, key), unit)
    codes = {normalize_name_key(u.code) for u in rows}
    assigned = inserted = 0
    for std in STANDARD_UNITS:
        fields = {"category": int(std.category), "factor_to_base": std.factor_to_base,
                  "is_base": std.is_base, "must_be_whole": std.must_be_whole}
        row = by_canon.get(normalize_name_key(std.name))
        if row is not None:
            if not row.category:
                for key, value in fields.items():
                    setattr(row, key, value)
                assigned += 1
            continue
        #  bao-CR-810: mã MỚI viết liền, không dấu (`Thùng` -> `THUNG`); trùng mã đã có thì thêm số (`CHAI1`).
        base = to_plain_code(std.name) or "DVT"
        code, n = base, 0
        while normalize_name_key(code) in codes:
            n += 1
            code = f"{base}{n}"
        codes.add(normalize_name_key(code))
        db.add(Unit(code=code, name=std.name, is_active=True, created_by=0, updated_by=0, **fields))
        inserted += 1
    db.flush()
    return {"assigned": assigned, "inserted": inserted}

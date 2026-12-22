"""Luật đơn vị tính (duoc-CR-809, tệp 01 mục 4.2 và luật 20): một lõi, bốn chỗ gọi.

Bốn chỗ gọi: `before_create`, `before_update` của `unit_router`; `validate_import_row` của CSV chung; `validate_row` của
adapter `ImportModule.UNIT` ở nhập Excel danh mục. Lõi xét trên giá trị GỘP (`obj` + giá trị gửi lên) nên không chỗ nào
tự viết lại luật.

Luật:
1. Tên không trùng khóa so (bỏ dấu, chữ thường, cắt khoảng trắng) với dòng khác, kể cả dòng đang chờ trong phiên
   (CSV nhập nhiều dòng trong một phiên không autoflush).
2. `is_base` chỉ ở nhóm vật lý (khối lượng, thể tích, chiều dài, diện tích), hệ số bằng 1, mỗi nhóm đúng một gốc.
3. Đơn vị đã có chỗ dùng (sổ chặn xóa `unit`): không đổi hệ số đang có giá trị, không đổi nhóm, không bỏ cờ gốc.
   Hệ số từ trống sang có thì được.
"""
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core import reference_guard
from app.core.product_codes import PHYSICAL_UNIT_CATEGORIES, UNIT_CATEGORY_LABELS, UnitCategory

from .model import Unit
from .name_key import normalize_name_key

_FIELDS = ("name", "category", "factor_to_base", "is_base")


def _current_values(unit: Unit | None) -> dict:
    if unit is None:
        return {"name": "", "category": 0, "factor_to_base": None, "is_base": False}
    return {k: getattr(unit, k) for k in _FIELDS}


def merge_unit_values(unit: Unit | None, values: dict) -> dict:
    """Giá trị sau khi áp `values` lên `unit` (hoặc lên mặc định khi tạo mới). Chỉ lấy bốn trường mà luật xét."""
    merged = _current_values(unit)
    merged.update({k: v for k, v in values.items() if k in _FIELDS and (v is not None or k == "factor_to_base")})
    return merged


def _category_label(category: int) -> str:
    try:
        return UNIT_CATEGORY_LABELS[UnitCategory(int(category))].lower()
    except (ValueError, KeyError):
        return str(category)


def _other_units(db: Session, current: Unit | None) -> list[Unit]:
    """Mọi đơn vị khác `current`: đã lưu (tải một lần, bảng chỉ vài chục dòng) + đang chờ trong phiên."""
    rows = [u for u in db.query(Unit).all() if current is None or u.id != current.id]
    pending = [o for o in db.new if isinstance(o, Unit) and o is not current and o not in rows]
    return rows + pending


def _same_decimal(a, b) -> bool:
    if a is None or b is None:
        return a is b
    return Decimal(str(a)) == Decimal(str(b))


def check_unit_change(db: Session, current: Unit | None, merged: dict) -> str | None:
    """Trả câu lỗi tiếng Việt hoặc None. `current` None là tạo mới."""
    key = normalize_name_key(merged.get("name"))
    if not key:
        return "Tên đơn vị không được để trống"
    others = _other_units(db, current)
    for other in others:
        if normalize_name_key(other.name) == key:
            return (f"Đơn vị \"{merged['name']}\" trùng tên với đơn vị \"{other.name}\" "
                    "(không phân biệt hoa thường, dấu, khoảng trắng)")

    category = int(merged.get("category") or 0)
    if merged.get("is_base"):
        if category not in PHYSICAL_UNIT_CATEGORIES:
            return "Chỉ nhóm khối lượng, thể tích, chiều dài, diện tích mới có đơn vị gốc"
        factor = merged.get("factor_to_base")
        if factor is None or Decimal(str(factor)) != 1:
            return "Đơn vị gốc phải có hệ số về gốc bằng 1"
        for other in others:
            if other.is_base and int(other.category or 0) == category:
                return f"Nhóm {_category_label(category)} đã có đơn vị gốc là \"{other.name}\""

    if current is not None:
        old = _current_values(current)
        changed = []
        if old["factor_to_base"] is not None and not _same_decimal(old["factor_to_base"], merged.get("factor_to_base")):
            changed.append("hệ số về gốc")
        if int(old["category"] or 0) != category:
            changed.append("nhóm")
        if old["is_base"] and not merged.get("is_base"):
            changed.append("cờ đơn vị gốc")
        if changed:
            refs = reference_guard.count_references(db, "unit", current)
            if refs:
                detail = ", ".join(f"{n} {lbl}" for lbl, n in refs)
                return (f"Đơn vị \"{current.name}\" đã được dùng ở {sum(n for _, n in refs)} chỗ ({detail}), "
                        f"không đổi {' / '.join(changed)} được")
    return None


# ---- Bốn chỗ gọi ----------------------------------------------------------------------------------
def before_create_unit(db: Session, data) -> None:
    """Chốt `before_create` của `unit_router`."""
    err = check_unit_change(db, None, merge_unit_values(None, data.model_dump()))
    if err:
        raise HTTPException(400, err)


def before_update_unit(db: Session, obj: Unit, values: dict) -> None:
    """Chốt `before_update` của `unit_router` (gọi trước khi gán, nên `obj` còn giá trị cũ)."""
    err = check_unit_change(db, obj, merge_unit_values(obj, values))
    if err:
        raise HTTPException(400, err)


def validate_unit_row(db: Session, existing: Unit | None, data: dict) -> str | None:
    """CSV chung (`validate_import_row`) và Excel danh mục (`validate_row`): `data` là dict cột -> giá trị chữ."""
    name = (data.get("name") or "").strip()
    #  CSV chung tìm theo mã, không thấy thì tìm theo tên. MySQL so tên không phân biệt hoa thường, dấu nên dòng "N1,kg" khớp
    #  đơn vị "Kg" và đổi tên nó. Khớp nhờ tên mà cách viết khác thì xét như dòng mới, để báo trùng tên.
    code_key = normalize_name_key(data.get("code"))
    if existing is not None and name != existing.name and code_key != normalize_name_key(existing.code):
        existing = None
    values = {"name": name} if name else {}
    return check_unit_change(db, existing, merge_unit_values(existing, values))


def enrich_unit_rows(db: Session, rows: list[dict]) -> None:
    """Gắn `base_unit_name` (tên đơn vị gốc cùng nhóm; trống khi nhóm không có gốc) vào các dòng trả ra, một truy vấn."""
    base_names = dict(db.query(Unit.category, Unit.name).filter(Unit.is_base.is_(True)).all())
    for row in rows:
        row["base_unit_name"] = base_names.get(row.get("category"), "")

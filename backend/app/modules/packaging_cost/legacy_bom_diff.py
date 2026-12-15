"""Đối chiếu CẤU TRÚC định mức bao bì cũ với định mức chung (B14, duoc-CR-825, phase 01 mục 7). Chỉ đọc.

`diff_structure(db)` trả `{loại lệch: [(mã hàng hóa, chi tiết)]}`; `summarize` gom theo loại (số dòng + mẫu) để biên bản ghi MỘT lý do mỗi
loại (Q7). Khớp mã bằng `fg_key`. Mỗi loại lệch là một khóa của `CATEGORY_LABELS`. So SỐ TIỀN từng sản phẩm nằm ở `legacy_bom_numbers.py`.
Tệp này đọc cả vai 6 trở lên (chỉ ĐẾM, không lấy mã) vì B14 phải thấy định mức chung có dòng ngoài phạm vi cụm giá (Q9); công cụ này chạy
bằng tài khoản máy chủ, không có đường API.
"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.bom.model import Bom, BomLine
from app.modules.bom.pick_sql import ROLE_MAX, chosen_internal_boms, chosen_packaging_lines
from app.modules.product.model import Product

from .bom_import import fg_key
from .bom_parts_service import BomRow
from .model import PackagingBom, PackagingBomPart
from .shared_bom_reader import load_bom_rows as load_shared_rows

CATEGORY_LABELS = {
    "only_legacy": "Chỉ có ở định mức cũ (không có mặt ở cụm đọc bảng chung)",
    "only_shared": "Chỉ có ở định mức chung",
    "diff_code": "Khác mã thành phần (theo vai)",
    "diff_carton_qty": "Khác quy cách thùng",
    "multi_line_role": "Vai có nhiều dòng (tính dòng đầu)",
    "outsourced_role": "Vai do khách hoặc nơi gia công lo",
    "outsourced_bottle": "Chai do khách hoặc nơi gia công lo",
    "all_outsourced": "Mọi vai 1 đến 5 do bên khác lo (không vào cụm)",
    "processor_only_default": "Chỉ có bản mặc định theo nơi làm cụ thể",
    "factor_not_one": "Hệ số khác 1",
    "unit_not_convertible": "Đơn vị không đổi được",
    "legacy_empty": "Định mức cũ rỗng thành phần",
    "loss_pct": "Dòng vai 1 đến 5 có hao hụt lớn hơn 0 (giá không nhân hao hụt)",
    "role_beyond_five": "Bản chung có dòng vai 6 trở lên (ngoài cụm giá)",
}
SAMPLE_SIZE = 5


def _legacy(db: Session) -> dict[str, tuple[str, int, dict[int, str]]]:
    """`{fg_key: (mã gốc, quy cách thùng, {vai: mã})}`; định mức không có thành phần có `{}`."""
    out: dict[str, tuple[str, int, dict[int, str]]] = {}
    for bom in db.execute(select(PackagingBom.id, PackagingBom.fg_code, PackagingBom.carton_qty)):
        out[fg_key(bom.fg_code)] = (bom.fg_code, int(bom.carton_qty or 0), {})
    ids = {b.id: fg_key(b.fg_code) for b in db.execute(select(PackagingBom.id, PackagingBom.fg_code))}
    for part in db.execute(select(PackagingBomPart.bom_id, PackagingBomPart.part_type, PackagingBomPart.part_code)):
        if part.part_code:
            out[ids[part.bom_id]][2][int(part.part_type)] = part.part_code
    return out


def _add(found: dict[str, list[tuple[str, str]]], cat: str, code: str, detail: str = "") -> None:
    found.setdefault(cat, []).append((code, detail))


def _compare_row(found, old: tuple[str, int, dict[int, str]], new: BomRow) -> None:
    """Một mã có ở cả hai nguồn: so quy cách thùng và mã thành phần theo vai (vai do bên khác lo đã được `_flag_row` ghi riêng)."""
    code, carton, codes = old
    if carton != new.carton_qty:
        _add(found, "diff_carton_qty", code, f"cũ {carton}, chung {new.carton_qty}")
    for role in sorted(set(codes) | set(new.codes)):
        if codes.get(role, "") != new.codes.get(role, ""):
            _add(found, "diff_code", code, f"vai {role}: cũ {codes.get(role, '') or '(trống)'}, chung {new.codes.get(role, '') or '(trống)'}")


def _flag_row(found, new: BomRow) -> None:
    """Cờ riêng của bảng chung, ghi cho MỌI mã của cụm (kể cả mã chỉ có ở bảng chung): bên khác lo, nhiều dòng, đơn vị, hệ số."""
    code = new.fg_code
    for role in sorted(new.outsourced_roles):
        _add(found, "outsourced_bottle" if role == 1 else "outsourced_role", code, f"vai {role}")
    for role in sorted(new.multi_line_roles):
        _add(found, "multi_line_role", code, f"vai {role}")
    for role, why in sorted(new.unconvertible_reasons.items()):
        _add(found, "unit_not_convertible", code, f"vai {role}: {why}")
    for role, factor in sorted(new.factors.items()):
        if factor != 1:
            _add(found, "factor_not_one", code, f"vai {role}: {factor.normalize():f}")


def _extra_flags(db: Session, found) -> None:
    """Loại lệch cần truy vấn riêng: mọi vai do bên khác lo, nơi làm cụ thể, hao hụt, vai 6 trở lên."""
    lines = chosen_packaging_lines()
    own = {fg_key(c) for c in db.scalars(select(lines.c.fg_code).where(lines.c.supplied_by.not_in((2, 3))).distinct())}
    for (code,) in db.execute(select(lines.c.fg_code).distinct()):
        if fg_key(code) not in own:
            _add(found, "all_outsourced", code)
    for code, loss, role in db.execute(select(lines.c.fg_code, lines.c.loss_pct, lines.c.line_role).where(lines.c.loss_pct > 0)):
        _add(found, "loss_pct", code, f"vai {role}: {loss}%")
    boms = chosen_internal_boms()
    for code, in db.execute(select(Product.code).join(Bom, Bom.product_id == Product.id).join(boms, boms.c.id == Bom.id)
                            .where(Bom.processor_id.is_not(None))):
        _add(found, "processor_only_default", code)
    beyond = (select(Product.code, func.count(BomLine.id)).select_from(BomLine).join(boms, boms.c.id == BomLine.bom_id)
              .join(Product, Product.id == boms.c.product_id).where(BomLine.line_role > ROLE_MAX).group_by(Product.code))
    for code, n in db.execute(beyond):
        _add(found, "role_beyond_five", code, f"{n} dòng")


def diff_structure(db: Session) -> dict[str, list[tuple[str, str]]]:
    """Mọi loại lệch cấu trúc giữa hai nguồn: `{loại: [(mã hàng hóa, chi tiết)]}` (chỉ loại có dòng)."""
    found: dict[str, list[tuple[str, str]]] = {}
    legacy = _legacy(db)
    shared = {fg_key(r.fg_code): r for r in load_shared_rows(db)}
    for key, old in sorted(legacy.items()):
        if not old[2]:
            _add(found, "legacy_empty", old[0])
        elif key not in shared:
            _add(found, "only_legacy", old[0])
        else:
            _compare_row(found, old, shared[key])
    for key, row in sorted(shared.items()):
        _flag_row(found, row)
        if key not in legacy:
            _add(found, "only_shared", row.fg_code)
    _extra_flags(db, found)
    return found


def summarize(found: dict[str, list[tuple[str, str]]]) -> list[tuple[str, str, int, list[tuple[str, str]]]]:
    """`[(khóa, nhãn, số dòng, mẫu năm dòng)]` theo thứ tự `CATEGORY_LABELS`, để biên bản ghi một lý do mỗi loại."""
    return [(key, label, len(found[key]), found[key][:SAMPLE_SIZE]) for key, label in CATEGORY_LABELS.items() if key in found]

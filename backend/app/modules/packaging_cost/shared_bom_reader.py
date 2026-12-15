"""Bản đọc định mức bao bì từ bảng CHUNG `tab_bom` / `tab_bom_line` cho sáu hàm đọc của cụm Giá nguyên vật liệu (duoc-CR-825).

Chỉ chạy khi công tắc `packaging_bom_source_shared` BẬT (xem `bom_source_switch.py`); mỗi hàm cùng tên, cùng kiểu trả về với bản cũ ở
`bom_parts_service` / `history_product_pairs`. Cả sáu hàm đi qua MỘT truy vấn con `bom.pick_sql.chosen_packaging_lines`, nên "mỗi vai một
dòng, bên mình lo" định nghĩa ở đúng một chỗ và số sản phẩm dùng, số cặp Lịch sử, chi phí không lệch nhau.

Chỉ đọc vai 1 đến 5 (điều kiện `line_role` nằm ở `pick_sql`, có bài canh), không đọc bản nháp / chờ duyệt / bản thuế, không nơi làm, không ghi
dấu xem công thức. Tên pháp lý chỉ lấy cột chữ `tab_product.legal_name`. Mã chỉ có ở bảng cũ KHÔNG rơi về bảng cũ (Q5).
"""
from collections.abc import Iterable
from itertools import groupby

from sqlalchemy import Subquery, func, select
from sqlalchemy.orm import Session

from app.modules.bom.pick_sql import OUTSOURCED_SUPPLIERS, chosen_packaging_lines
from app.modules.bom.quantity_math import UnitInfo, load_units

from .bom_parts_service import BomRow
from .shared_bom_factors import LineFacts, line_factor


def _own(lines):
    """Điều kiện: dòng do bên mình lo (khách, nơi gia công lo thì không tính tiền, không vào tập mã)."""
    return lines.c.supplied_by.not_in(OUTSOURCED_SUPPLIERS)


def _codes(values: Iterable[str] | None) -> list[str] | None:
    """`None` hoặc rỗng = không lọc (như bản cũ: `fg_codes` rỗng là mọi sản phẩm)."""
    out = [str(v) for v in values] if values is not None else None
    return out or None


def _unit_loader(db: Session):
    """Bảng đơn vị tải lười: một truy vấn, chỉ khi có dòng cần đổi đơn vị thật sự."""
    cache: dict[int, UnitInfo] = {}

    def units() -> dict[int, UnitInfo]:
        if not cache:
            cache.update(load_units(db))
        return cache
    return units


def _build_row(rows: list, units) -> BomRow | None:
    """Gộp các dòng đã chọn (mỗi vai một) của MỘT bản thành `BomRow`; `None` nếu mọi vai do bên khác lo."""
    head = rows[0]
    bom = BomRow(head.fg_code, head.fg_name or "", head.legal_name or "", int(head.carton_qty or 0))
    outsourced, multi, bad = set(), set(), {}
    for r in rows:
        role = int(r.line_role)
        if r.line_count > 1:
            multi.add(role)
        if int(r.supplied_by) in OUTSOURCED_SUPPLIERS:
            outsourced.add(role)
            continue
        bom.codes[role] = r.code
        fac = line_factor(LineFacts(role, r.qty, int(r.qty_basis), r.unit_id, r.comp_unit_id, int(r.carton_qty or 0),
                                    int(r.box_qty or 0), r.base_qty, r.base_unit_id, r.stock_unit_id), units)
        if fac.value is None:
            bad[role] = fac.reason
        else:
            bom.factors[role] = fac.value
    if not bom.codes:
        return None
    bom.outsourced_roles, bom.multi_line_roles = frozenset(outsourced), frozenset(multi)
    bom.unconvertible_roles, bom.unconvertible_reasons = frozenset(bad), bad
    return bom


def load_bom_rows(db: Session, *, fg_codes: Iterable[str] | None = None, uses_codes: Iterable[str] | None = None) -> list[BomRow]:
    """Bản bảng chung của `bom_parts_service.load_bom_rows`: MỘT truy vấn (cộng một truy vấn đơn vị khi có dòng khác đơn vị)."""
    uses = set(uses_codes) if uses_codes is not None else None
    lines = chosen_packaging_lines(list(fg_codes) if fg_codes is not None else None,
                                   sorted(uses) if uses is not None else None)
    units = _unit_loader(db)
    out: list[BomRow] = []
    for _, group in groupby(db.execute(select(lines).order_by(lines.c.fg_code, lines.c.line_role)), key=lambda r: r.bom_id):
        bom = _build_row(list(group), units)
        if bom is not None and (uses is None or bom.code_set() & uses):
            out.append(bom)
    return out


def usage_by_code(db: Session, codes: Iterable[str] | None = None) -> dict[str, int]:
    """`{mã vật tư: số sản phẩm dùng}` trên dòng đã chọn, bên mình lo."""
    wanted = list(codes) if codes is not None else None
    lines = chosen_packaging_lines(None, wanted)
    query = (select(lines.c.code, func.count(func.distinct(lines.c.bom_id))).where(_own(lines)).group_by(lines.c.code))
    if wanted is not None:
        query = query.where(lines.c.code.in_(wanted))
    return {code: int(n) for code, n in db.execute(query)}


def component_codes_query():
    """`select` một cột mã vật tư của mọi dòng đã chọn, bên mình lo (có trùng)."""
    lines = chosen_packaging_lines()
    return select(lines.c.code).where(_own(lines))


def build_bom_pairs(fg_codes: list[str]) -> Subquery:
    """Truy vấn con `(fg_code, fg_name, code, role)`: mỗi (sản phẩm, mã thành phần) một dòng, `role` nhỏ nhất."""
    lines = chosen_packaging_lines(_codes(fg_codes))
    return (select(lines.c.fg_code.label("fg_code"), lines.c.fg_name.label("fg_name"), lines.c.code.label("code"),
                   func.min(lines.c.line_role).label("role")).where(_own(lines))
            .group_by(lines.c.fg_code, lines.c.fg_name, lines.c.code).subquery())


def count_bom_products(fg_codes: list[str]):
    """Truy vấn con vô hướng: số sản phẩm có ít nhất một thành phần bên mình lo trong phạm vi chọn."""
    lines = chosen_packaging_lines(_codes(fg_codes))
    return select(func.count(func.distinct(lines.c.product_id))).where(_own(lines)).scalar_subquery()


def list_bom_products(db: Session) -> list[tuple[str, str]]:
    """`[(mã, tên)]` sản phẩm có thành phần bên mình lo, xếp mã tăng dần."""
    lines = chosen_packaging_lines()
    query = select(lines.c.fg_code, lines.c.fg_name).where(_own(lines)).distinct().order_by(lines.c.fg_code)
    return [(code, name or "") for code, name in db.execute(query)]

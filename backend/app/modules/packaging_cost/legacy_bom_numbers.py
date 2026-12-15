"""So SỐ giữa hai nguồn định mức và dấu vân tay bảng cũ (duoc-CR-825, phase 01 mục 7). Chỉ đọc.

`compare_numbers(db)`: cùng phiên, cùng trạng thái giá (`get_price_states` MỘT lần cho hợp tập mã), chạy sáu hàm đọc ở HAI nguồn bằng
`force_bom_source` rồi so: số sản phẩm dùng mỗi mã, tập mã, tập cặp (sản phẩm, mã, vai), số sản phẩm, danh sách ô chọn, và
`compute_product_cost` TỪNG sản phẩm (chi phí / chai cũ, mới, đang áp, /thùng, xu hướng, bộ cảnh báo). Ngưỡng tiền 0,0001.
Kết quả `{nhóm: [dòng lệch]}` (nhóm rỗng thì không có khóa). Dữ liệu thật lệch ở các loại đã biết của `legacy_bom_diff`; bộ song sinh của bài
kiểm phải ra RỖNG.

`legacy_fingerprint(db)`: giờ sửa cuối của `tab_packaging_bom` + số dòng và băm các bộ `(id, bom_id, part_type, part_code)` của bảng thành phần
(bảng này không có cột thời gian), để thấy bảng cũ có bị sửa sau lần đối chiếu trước không (N-13).
"""
import hashlib
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.product_price.price_state_service import get_price_states

from .bom_import import fg_key
from .bom_parts_service import component_codes_query, list_bom_products, load_bom_rows, usage_by_code
from .bom_source_switch import force_bom_source
from .cost_service import compute_product_cost
from .history_product_pairs import build_bom_pairs, count_bom_products
from .model import PackagingBom, PackagingBomPart

MONEY_EPS = Decimal("0.0001")
COST_FIELDS = ("cost_old_bottle", "cost_new_bottle", "cost_applied_bottle", "cost_old_carton", "diff_bottle")


def _snapshot(db: Session, shared: bool) -> dict:
    """Kết quả sáu hàm đọc ở một nguồn."""
    with force_bom_source(shared):
        pairs = build_bom_pairs([])
        return {"rows": {fg_key(r.fg_code): r for r in load_bom_rows(db)}, "usage": usage_by_code(db),
                "codes": set(db.scalars(component_codes_query(db))),
                "pairs": {(fg_key(f), c, int(r)) for f, c, r in db.execute(select(pairs.c.fg_code, pairs.c.code, pairs.c.role))},
                "count": int(db.scalar(select(count_bom_products([])))), "options": {fg_key(c) for c, _ in list_bom_products(db)}}


def _differs(a: Decimal | None, b: Decimal | None) -> bool:
    if a is None or b is None:
        return (a is None) != (b is None)
    return abs(a - b) > MONEY_EPS


def compare_numbers(db: Session) -> dict[str, list[str]]:
    """So sáu hàm và chi phí từng sản phẩm giữa định mức cũ và định mức chung (xem đầu tệp)."""
    old, new = _snapshot(db, False), _snapshot(db, True)
    out: dict[str, list[str]] = {}

    def note(group: str, text: str) -> None:
        out.setdefault(group, []).append(text)

    for code in sorted(set(old["usage"]) | set(new["usage"])):
        if old["usage"].get(code, 0) != new["usage"].get(code, 0):
            note("usage_by_code", f"{code}: cũ {old['usage'].get(code, 0)}, chung {new['usage'].get(code, 0)}")
    for name in ("codes", "pairs", "options"):
        for item in sorted(old[name] ^ new[name], key=str):
            note(name, f"{item} chỉ ở {'cũ' if item in old[name] else 'chung'}")
    if old["count"] != new["count"]:
        note("count_bom_products", f"cũ {old['count']}, chung {new['count']}")
    needed = set().union(*(r.code_set() for src in (old, new) for r in src["rows"].values())) if old["rows"] or new["rows"] else set()
    states = get_price_states(db, needed, scope_cond=None, also=needed, stats_codes=set()) if needed else {}
    units = {c: s.p1.unit for c, s in states.items() if s.p1}
    for key in sorted(set(old["rows"]) & set(new["rows"])):
        a, b = compute_product_cost(old["rows"][key], states, None, units), compute_product_cost(new["rows"][key], states, None, units)
        for name in COST_FIELDS:
            if _differs(getattr(a, name), getattr(b, name)):
                note("cost", f"{old['rows'][key].fg_code} {name}: cũ {getattr(a, name)}, chung {getattr(b, name)}")
        if a.trend != b.trend:
            note("trend", f"{old['rows'][key].fg_code}: cũ {int(a.trend)}, chung {int(b.trend)}")
        if sorted((int(w), int(r) if r is not None else 0) for w, r in a.warnings) != sorted(
                (int(w), int(r) if r is not None else 0) for w, r in b.warnings):
            note("warnings", f"{old['rows'][key].fg_code}: cũ {sorted(int(w) for w, _ in a.warnings)}, chung {sorted(int(w) for w, _ in b.warnings)}")
    return out


def legacy_fingerprint(db: Session) -> dict:
    """Dấu vân tay bảng định mức cũ: `{max_updated_at, parts, digest}`."""
    digest = hashlib.sha256()
    count = 0
    for row in db.execute(select(PackagingBomPart.id, PackagingBomPart.bom_id, PackagingBomPart.part_type,
                                 PackagingBomPart.part_code).order_by(PackagingBomPart.id)):
        digest.update(f"{row.id}|{row.bom_id}|{row.part_type}|{row.part_code}\n".encode())
        count += 1
    return {"max_updated_at": db.scalar(select(func.max(PackagingBom.updated_at))), "parts": count, "digest": digest.hexdigest()}

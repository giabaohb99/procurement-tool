"""Mã kho bên phần mềm kế toán (Misa) cho báo cáo kho (bao-CR-810, plan `261216-nhap-tu-xep-kho-con-va-bao-cao` mục 3.3, mục 7
điểm 14).

- Mã Misa của một kho con là mã của chính nó; trống thì lấy mã của kho vật lý chứa nó (plan gốc mục 2, N9).
- Hai mã **trống không coi là trùng**: kho chưa có mã đứng riêng, không gộp chung với kho chưa có mã khác.
- Dữ liệu hiện chỉ kho con Dùng được có mã: `plan_site_misa_fill` lập danh sách điền mã cho kho vật lý trống mã từ mã chung của các
  kho con Dùng được (chỉ khi mọi kho con Dùng được có mã đều cùng một mã); script `scripts/kho_dien_ma_misa_kho_vat_ly.py` gọi.

Đặt ở tệp riêng của báo cáo, không đặt trong `warehouse_tree.py` (gói nhập kho tự xếp kho con đang sửa tệp đó).
"""
from sqlalchemy.orm import Session

from app.core.stock_codes import SubWarehouseKind
from app.modules.catalog.model import Warehouse

from .warehouse_tree import WarehouseTree, load_tree


def _clean(code: str | None) -> str:
    return (code or "").strip()


def effective_misa_code(warehouse: Warehouse | None, tree: WarehouseTree) -> str:
    """Mã Misa dùng cho một kho: mã của chính nó; trống thì mã của kho vật lý chứa nó; không có thì chuỗi rỗng."""
    if warehouse is None:
        return ""
    own = _clean(warehouse.misa_code)
    if own:
        return own
    site = tree.site_of(warehouse.id)
    if site is not None and site.id != warehouse.id:
        return _clean(site.misa_code)
    return ""


def is_same_misa_code(first: str, second: str) -> bool:
    """Hai mã Misa có trùng không: cả hai phải có mã (trống không coi là trùng); không phân biệt hoa thường."""
    first, second = _clean(first), _clean(second)
    return bool(first) and bool(second) and first.casefold() == second.casefold()


def misa_group_key(warehouse_id: int | None, tree: WarehouseTree) -> tuple:
    """Khóa gộp theo mã Misa: kho có mã gộp theo mã (không phân biệt hoa thường); kho chưa có mã đứng riêng theo id kho."""
    code = effective_misa_code(tree.by_id.get(warehouse_id) if warehouse_id else None, tree)
    return ("misa", code.casefold()) if code else ("warehouse", warehouse_id)


def plan_site_misa_fill(db: Session) -> list[dict]:
    """Danh sách kho vật lý trống mã Misa kèm việc sẽ làm, CHƯA ghi.

    Mỗi dòng: `site_id`, `site_code`, `site_name`, `codes` (các mã khác nhau của kho con Dùng được), `action`:
    *fill* (mọi kho con Dùng được có mã đều cùng một mã: điền mã đó vào `misa_code`), *conflict* (các kho con Dùng được mang
    nhiều mã khác nhau: để trống, người phụ trách tự chọn), *none* (không kho con Dùng được nào có mã).
    """
    tree = load_tree(db)
    out = []
    for site in tree.all_sites():
        if _clean(site.misa_code):
            continue
        usable = [s for s in tree.subs_of.get(site.id, []) if int(s.sub_kind or 0) == int(SubWarehouseKind.USABLE)]
        codes: dict[str, str] = {}
        for sub in usable:
            code = _clean(sub.misa_code)
            if code:
                codes.setdefault(code.casefold(), code)
        action = "fill" if len(codes) == 1 else "conflict" if codes else "none"
        out.append({"site_id": site.id, "site_code": site.code, "site_name": site.name,
                    "codes": sorted(codes.values()), "misa_code": next(iter(codes.values())) if action == "fill" else "",
                    "action": action})
    return out


def apply_site_misa_fill(db: Session, plan: list[dict], actor_id: int) -> int:
    """Ghi mã Misa cho các dòng *fill* của `plan_site_misa_fill` (qua ORM); trả số kho đã điền. Nơi gọi tự commit. Kho đã có mã
    lúc ghi (người khác vừa điền) thì bỏ qua, không ghi đè."""
    done = 0
    for step in plan:
        if step["action"] != "fill":
            continue
        site = db.get(Warehouse, step["site_id"])
        if site is None or _clean(site.misa_code):
            continue
        site.misa_code = step["misa_code"]
        site.updated_by = actor_id
        done += 1
    db.flush()
    return done

"""Mã kho bên phần mềm kế toán (Misa) cho báo cáo kho (bao-CR-810, plan `261216-nhap-tu-xep-kho-con-va-bao-cao` mục 3.3, mục 7
điểm 14).

- Plan 261216 rút gọn kho con mục 3.7: **một mã Misa cho một kho vật lý**. Mã của một kho là mã của kho vật lý chứa nó (kho vật lý
  thì chính nó); mã ghi ở kho con không đọc nữa (giữ cột để nạp tồn tìm kho theo tên cũ). Kho cũ chưa xếp (không cha cấp 1) đọc mã
  của chính nó.
- Hai mã **trống không coi là trùng**: kho chưa có mã đứng riêng, không gộp chung với kho chưa có mã khác.
- Dữ liệu cũ có mã ở kho con: `plan_site_misa_fill` lập danh sách điền mã cho kho vật lý trống mã từ mã của **mọi kho con** (gồm
  ngăn đã tắt sau lần gộp); một mã duy nhất thì điền, nhiều mã thì *conflict* để kế toán chọn; script
  `scripts/kho_dien_ma_misa_kho_vat_ly.py` gọi.

Đặt ở tệp riêng của báo cáo, không đặt trong `warehouse_tree.py` (gói nhập kho tự xếp kho con đang sửa tệp đó).
"""
from sqlalchemy.orm import Session

from app.modules.catalog.model import Warehouse

from .warehouse_tree import WarehouseTree, load_tree


def _clean(code: str | None) -> str:
    return (code or "").strip()


def effective_misa_code(warehouse: Warehouse | None, tree: WarehouseTree) -> str:
    """Mã Misa dùng cho một kho: mã của kho vật lý chứa nó (kho vật lý thì mã của chính nó); kho cũ chưa xếp đọc mã của chính
    nó; không có thì chuỗi rỗng. Mã ghi ở kho con không đọc (plan 261216 rút gọn kho con mục 3.7)."""
    if warehouse is None:
        return ""
    site = tree.site_of(warehouse.id)
    if site is not None:
        return _clean(site.misa_code)
    return _clean(warehouse.misa_code)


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

    Mỗi dòng: `site_id`, `site_code`, `site_name`, `codes` (các mã khác nhau của mọi kho con, gồm ngăn đã tắt), `action`:
    *fill* (mọi kho con có mã đều cùng một mã: điền mã đó vào `misa_code`), *conflict* (kho con mang nhiều mã khác nhau: để
    trống, kế toán chọn ở màn 4), *none* (không kho con nào có mã).
    """
    tree = load_tree(db)
    out = []
    for site in tree.all_sites():
        if _clean(site.misa_code):
            continue
        codes: dict[str, str] = {}
        for sub in tree.subs_of.get(site.id, []):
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

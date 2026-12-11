"""bao-CR-810 — bù dữ liệu danh mục sản phẩm trước khi nạp tồn ban đầu: điền đơn vị cho mã đang trống, khai mã còn thiếu.

Chủ dự án chốt 11/12/2026: dữ liệu thiếu thì bù vào từ sheet của phòng. Luật:
- CHỈ điền đơn vị cho mã đang TRỐNG đơn vị; mã đã có đơn vị không đụng.
- Đơn vị phải có sẵn trong danh mục đơn vị (so tên, không phân biệt hoa thường); không có thì bỏ qua và báo, không tự thêm đơn vị.
- Mã thiếu được khai với tên và đơn vị trên sheet; nhóm hàng lấy theo nhóm của đa số mã đang có cùng đầu mã (ba chữ, rồi hai chữ).
Ghi qua ORM để bộ đồng bộ của phần Sản phẩm (duoc-CR-809) tự gắn đơn vị tồn khi nó có mặt.
"""
import re
from collections import Counter
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.modules.catalog.model import Unit
from app.modules.product.model import Product

#  Mã vật tư hợp lệ trên sheet: chữ in hoa rồi số, có thể kèm đuôi ".1"; loại dòng tiêu đề, dòng ví dụ gõ sai.
_CODE_RE = re.compile(r"^[A-Z]{2,5}\d{2,6}(\.\d{1,3})?$")
NAME_MAX_LEN = 255


@dataclass(frozen=True)
class SheetItem:
    """Một mã đọc từ sheet của phòng."""

    code: str
    name: str = ""
    unit: str = ""


@dataclass
class FillPlan:
    unit_updates: list[tuple[Product, str]] = field(default_factory=list)   # (mã đang trống đơn vị, đơn vị sẽ điền)
    new_products: list[dict] = field(default_factory=list)                  # mã sẽ khai
    unknown_units: Counter = field(default_factory=Counter)                 # đơn vị trên sheet chưa có trong danh mục
    skipped_codes: list[str] = field(default_factory=list)                  # mã sai dạng hoặc thiếu tên, không khai

    def summary(self) -> dict:
        return {
            "Mã sẽ điền đơn vị": len(self.unit_updates),
            "Mã sẽ khai mới": len(self.new_products),
            "Đơn vị trên sheet chưa có trong danh mục": dict(self.unknown_units),
            "Mã bỏ qua (sai dạng hoặc thiếu tên)": len(self.skipped_codes),
        }


def is_item_code(code: str) -> bool:
    return bool(_CODE_RE.match(code or ""))


def _group_by_prefix(products: list[Product]) -> dict[str, str]:
    """Đầu mã (3 chữ, 2 chữ) -> nhóm hàng của đa số mã đang có đầu mã đó."""
    counters: dict[str, Counter] = {}
    for p in products:
        group = (p.item_group or "").strip()
        if not group:
            continue
        for size in (3, 2):
            counters.setdefault(p.code[:size], Counter())[group] += 1
    return {prefix: counter.most_common(1)[0][0] for prefix, counter in counters.items()}


def plan_fill(db: Session, items: list[SheetItem], create_codes: set[str] | None = None) -> FillPlan:
    """Lập danh sách việc sẽ làm, CHƯA ghi gì. `create_codes`: chỉ khai mới các mã này (None = mọi mã thiếu trên sheet)."""
    plan = FillPlan()
    products = db.query(Product).all()
    by_code = {p.code: p for p in products}
    units = {(u.name or "").strip().casefold(): u.name for u in db.query(Unit).all() if (u.name or "").strip()}
    groups = _group_by_prefix(products)
    seen: set[str] = set()
    for item in items:
        code = (item.code or "").strip()
        if not code or code in seen:
            continue
        seen.add(code)
        unit_name = units.get((item.unit or "").strip().casefold(), "")
        if (item.unit or "").strip() and not unit_name:
            plan.unknown_units[item.unit.strip()] += 1
        product = by_code.get(code)
        if product is not None:
            if not (product.unit or "").strip() and unit_name:
                plan.unit_updates.append((product, unit_name))
            continue
        if create_codes is not None and code not in create_codes:
            continue
        name = (item.name or "").strip()
        if not is_item_code(code) or not name:
            plan.skipped_codes.append(code)
            continue
        plan.new_products.append({
            "code": code, "name": name[:NAME_MAX_LEN], "unit": unit_name,
            "item_group": groups.get(code[:3]) or groups.get(code[:2]) or ""})
    return plan


def apply_fill(db: Session, plan: FillPlan, actor_id: int = 0) -> None:
    """Ghi theo kế hoạch. Nơi gọi tự commit."""
    for product, unit_name in plan.unit_updates:
        product.unit = unit_name
        product.updated_by = actor_id
    for values in plan.new_products:
        db.add(Product(**values, is_active=True, created_by=actor_id, updated_by=actor_id))
    db.flush()

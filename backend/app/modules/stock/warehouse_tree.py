"""Mô hình kho ba cấp (bao-CR-810 phần A): đọc cây kho, xếp loại dòng tồn, luật kho con.

Thiết kế: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md` mục 2 và 3. Cả ba cấp nằm trong `tab_warehouse`:
cấp 0 Kho tổng (một dòng), cấp 1 kho vật lý và hai kho hệ thống, cấp 2 kho con (chỉ cấp này có tồn).

Các cờ cũ `is_group`, `is_defect`, `uses_stock_ledger` CHƯA bỏ: mã cũ còn đọc. Kho tạo theo mô hình mới được ghi kèm các cờ
đó cho khớp (`mirror_legacy_flags`), tới khi các chỗ đọc chuyển hết sang cấp và loại kho con.
"""
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.core.product_codes import StockCondition
from app.core.stock_codes import (SUB_KIND_COUNTED, SUB_WAREHOUSE_KIND_LABELS, WAREHOUSE_TYPE_LABELS, StockOwner,
                                  SubWarehouseKind, WarehouseLevel, WarehouseType)
from app.modules.catalog.model import Warehouse

#  Ngăn của một dòng tồn theo luật số (plan mục 3.1).
USABLE, PENDING_QC, DEFECT, HELD, SCRAP = "usable", "pending_qc", "defect", "held", "scrap"
COUNTED_BUCKETS = (USABLE, PENDING_QC, DEFECT)
VALUED_BUCKETS = (USABLE, PENDING_QC, DEFECT, SCRAP)

_KIND_BUCKET = {
    int(SubWarehouseKind.USABLE): USABLE,
    int(SubWarehouseKind.PENDING_QC): PENDING_QC,
    int(SubWarehouseKind.DEFECT): DEFECT,
    int(SubWarehouseKind.HELD): HELD,
    int(SubWarehouseKind.SCRAP): SCRAP,
}


def site_kind(site: Warehouse) -> str:
    """`total` / `site` / `transit` / `port` — khóa `kind` của các bản trả về."""
    if int(site.level or 0) == int(WarehouseLevel.TOTAL):
        return "total"
    wtype = int(site.warehouse_type or 0)
    if wtype == int(WarehouseType.TRANSIT):
        return "transit"
    if wtype == int(WarehouseType.PORT):
        return "port"
    return "site"


def condition_bucket(condition: int, owner_type: int) -> str:
    """Ngăn theo tình trạng và chủ hàng của dòng tồn: dùng ở Đang vận chuyển và ở kho con cũ chưa xếp loại."""
    if int(owner_type or 1) != int(StockOwner.OWN):
        return HELD
    condition = int(condition or 1)
    if condition == int(StockCondition.NORMAL):
        return USABLE
    if condition == int(StockCondition.DEFECT):
        return DEFECT
    return PENDING_QC


def balance_bucket(sub: Warehouse, site_kind_value: str, condition: int, owner_type: int) -> str:
    """Ngăn của một dòng tồn. Kho thường và Kho cảng: loại kho con quyết định. Đang vận chuyển: tình trạng và chủ hàng (M2)."""
    if site_kind_value == "transit":
        return condition_bucket(condition, owner_type)
    kind = int(sub.sub_kind or 0)
    if kind == int(SubWarehouseKind.NONE):
        return condition_bucket(condition, owner_type)
    if int(owner_type or 1) != int(StockOwner.OWN):
        return HELD
    return _KIND_BUCKET.get(kind, USABLE)


def sub_counted(sub: Warehouse) -> bool:
    """Kho con có cộng vào *Tồn tại kho* / kho tổng không (chữ xám trên màn 4, máy suy từ loại)."""
    kind = int(sub.sub_kind or 0)
    return kind in SUB_KIND_COUNTED or kind == int(SubWarehouseKind.NONE)


def derive_condition(sub_kind: int, current: int | None) -> int | None:
    """Tình trạng máy ghi cho dòng tồn vào một kho con (plan mục 2.3). `None` là giữ nguyên tình trạng của dòng.

    Dùng được, Giữ hộ → thường; Chờ kiểm → chờ kiểm (giữ *thu hồi* nếu dòng đang là thu hồi); Lỗi, Hủy → lỗi. Kho con cũ chưa xếp
    loại giữ nguyên như trước.
    """
    kind = int(sub_kind or 0)
    if kind in (int(SubWarehouseKind.USABLE), int(SubWarehouseKind.HELD)):
        return int(StockCondition.NORMAL)
    if kind == int(SubWarehouseKind.PENDING_QC):
        recalled = int(current or 0) == int(StockCondition.RECOVERED)
        return int(StockCondition.RECOVERED) if recalled else int(StockCondition.PENDING_QC)
    if kind in (int(SubWarehouseKind.DEFECT), int(SubWarehouseKind.SCRAP)):
        return int(StockCondition.DEFECT)
    return None


def mirror_legacy_flags(warehouse: Warehouse) -> None:
    """Ghi các cờ cũ khớp cấp và loại kho con, để mã còn đọc cờ cũ chạy đúng với kho tạo theo mô hình mới."""
    level = int(warehouse.level or 0)
    warehouse.is_group = level != int(WarehouseLevel.SUB)
    warehouse.is_defect = level == int(WarehouseLevel.SUB) and int(warehouse.sub_kind or 0) == int(SubWarehouseKind.DEFECT)
    if level != int(WarehouseLevel.SUB):
        warehouse.uses_stock_ledger = False


@dataclass
class WarehouseTree:
    """Cây kho đọc một lần (một truy vấn). Kho cũ chưa xếp (cấp 2 không cha cấp 1) nằm ở `orphans`."""

    by_id: dict[int, Warehouse]
    total: Warehouse | None = None
    sites: list[Warehouse] = field(default_factory=list)          # kho vật lý thường
    system_sites: list[Warehouse] = field(default_factory=list)   # Đang vận chuyển, Kho cảng
    subs_of: dict[int, list[Warehouse]] = field(default_factory=dict)
    orphans: list[Warehouse] = field(default_factory=list)

    def site_of(self, warehouse_id: int) -> Warehouse | None:
        """Kho vật lý chứa kho này (chính nó nếu là cấp 1)."""
        warehouse = self.by_id.get(warehouse_id)
        if warehouse is None:
            return None
        if int(warehouse.level or 0) == int(WarehouseLevel.SITE):
            return warehouse
        parent = self.by_id.get(warehouse.parent_id) if warehouse.parent_id else None
        if parent is not None and int(parent.level or 0) == int(WarehouseLevel.SITE):
            return parent
        return None

    def all_sites(self) -> list[Warehouse]:
        return self.sites + self.system_sites

    def sub_ids(self, site_id: int) -> list[int]:
        return [s.id for s in self.subs_of.get(site_id, [])]

    def site_type(self, warehouse_id: int) -> int:
        """Loại địa điểm của bất kỳ kho nào, đọc theo cha (plan N2)."""
        site = self.site_of(warehouse_id)
        if site is not None:
            return int(site.warehouse_type or 0)
        warehouse = self.by_id.get(warehouse_id)
        return int(warehouse.warehouse_type or 0) if warehouse is not None else 0


def _sort_key(w: Warehouse):
    return (int(w.sort_order or 0), w.code or "")


def load_tree(db: Session) -> WarehouseTree:
    rows = db.query(Warehouse).all()
    tree = WarehouseTree(by_id={w.id: w for w in rows})
    for w in sorted(rows, key=_sort_key):
        level = int(w.level if w.level is not None else WarehouseLevel.SUB)
        if level == int(WarehouseLevel.TOTAL):
            tree.total = tree.total or w
        elif level == int(WarehouseLevel.SITE):
            (tree.system_sites if site_kind(w) in ("transit", "port") else tree.sites).append(w)
        else:
            parent = tree.by_id.get(w.parent_id) if w.parent_id else None
            if parent is not None and int(parent.level or 0) == int(WarehouseLevel.SITE):
                tree.subs_of.setdefault(parent.id, []).append(w)
            else:
                tree.orphans.append(w)
    return tree


def site_type_of(db: Session, warehouse: Warehouse) -> int:
    """Loại địa điểm của một kho, đọc theo kho cha khi là kho con (plan N2). Kho cũ chưa xếp đọc cột của chính nó."""
    if int(warehouse.level or 0) == int(WarehouseLevel.SUB) and warehouse.parent_id:
        parent = db.get(Warehouse, warehouse.parent_id)
        if parent is not None and int(parent.level or 0) == int(WarehouseLevel.SITE):
            return int(parent.warehouse_type or 0)
    return int(warehouse.warehouse_type or 0)


def sub_kind_label(kind: int) -> str:
    try:
        return SUB_WAREHOUSE_KIND_LABELS.get(SubWarehouseKind(int(kind or 0)), "")
    except ValueError:
        return ""


def warehouse_type_label(wtype: int) -> str:
    try:
        return WAREHOUSE_TYPE_LABELS.get(WarehouseType(int(wtype or 0)), "")
    except ValueError:
        return ""


def default_receiving_sub(db: Session, site_id: int, item_group_id: int | None) -> Warehouse | None:
    """Kho con nhận mặc định của một mã ở một kho vật lý (plan mục 4 C4, luật nhận theo ĐMH): kho con nhận phân loại hàng của mã
    (`tab_warehouse_item_group`), nhiều kho con thì kho đứng trước (`sort_order`, mã); không khớp thì kho con *Dùng được* đầu tiên.
    Kho vật lý không có kho con Dùng được thì None. Chỉ tính kho con đang dùng."""
    from app.modules.catalog.model import WarehouseItemGroup

    subs = sorted(db.query(Warehouse).filter(Warehouse.parent_id == site_id, Warehouse.level == int(WarehouseLevel.SUB),
                                             Warehouse.is_active.is_(True)).all(), key=_sort_key)
    if item_group_id and subs:
        mapped = {wid for (wid,) in db.query(WarehouseItemGroup.warehouse_id).filter(
            WarehouseItemGroup.item_group_id == item_group_id, WarehouseItemGroup.warehouse_id.in_([s.id for s in subs]))}
        found = next((s for s in subs if s.id in mapped), None)
        if found is not None:
            return found
    return next((s for s in subs if int(s.sub_kind or 0) == int(SubWarehouseKind.USABLE)), None)

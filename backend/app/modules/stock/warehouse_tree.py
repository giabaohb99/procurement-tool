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


def default_receiving_sub(db: Session, site_id: int, item_group_id: int | None, *, product=None) -> Warehouse | None:
    """Kho con nhận mặc định của một mã ở một kho vật lý (plan mục 4 C4, luật nhận theo ĐMH): kho con nhận phân loại hàng của mã
    (`tab_warehouse_item_group`, chỉ kho con Dùng được), nhiều kho con thì kho đứng trước (`sort_order`, mã). Có `product` thì
    thêm hai bậc trước khi lùi (bấm thử phần A: mã bao bì chưa gắn `item_group_id` bị gợi ý kho con Nguyên liệu): phân loại tra
    theo chữ `item_group` của mã
    (trùng tên phân loại), rồi kho con *Dùng được* đang có tồn của mã. Không khớp gì thì kho con *Dùng được* đầu tiên. Kho vật lý
    không có kho con Dùng được thì None. Chỉ tính kho con đang dùng.

    Giới hạn đã biết (bản rà lại phần A, K4): bậc *đang có tồn* tự củng cố lựa chọn cũ; mã từng nhận nhầm kho con vẫn được gợi ý
    kho con đó. Sửa gốc là gắn phân loại cho mã."""
    from sqlalchemy import func

    from app.modules.catalog.model import ItemGroup, WarehouseItemGroup

    subs = sorted(db.query(Warehouse).filter(Warehouse.parent_id == site_id, Warehouse.level == int(WarehouseLevel.SUB),
                                             Warehouse.is_active.is_(True)).all(), key=_sort_key)
    usable = [s for s in subs if int(s.sub_kind or 0) == int(SubWarehouseKind.USABLE)]
    group_id = item_group_id
    if not group_id and product is not None and (product.item_group or "").strip():
        group_id = db.query(ItemGroup.id).filter(func.lower(ItemGroup.name) == product.item_group.strip().lower()).scalar()
    if group_id and usable:
        #  Plan 261216 mục 7 điểm 6: chỉ kho con Dùng được (màn 4 khai được phân loại cho cả kho con Lỗi, Hủy).
        mapped = {wid for (wid,) in db.query(WarehouseItemGroup.warehouse_id).filter(
            WarehouseItemGroup.item_group_id == group_id, WarehouseItemGroup.warehouse_id.in_([s.id for s in usable]))}
        found = next((s for s in usable if s.id in mapped), None)
        if found is not None:
            return found
    if product is not None and usable:
        from .model import StockBalance

        holding = {wid for (wid,) in db.query(StockBalance.warehouse_id).filter(
            StockBalance.product_id == product.id, StockBalance.qty > 0,
            StockBalance.warehouse_id.in_([s.id for s in usable]))}
        found = next((s for s in usable if s.id in holding), None)
        if found is not None:
            return found
    return usable[0] if usable else None


# ── Nhập kho tự xếp vào kho con (plan 261216 mục 2.2, 7 điểm 6) ──────────────────────────────────────────────────────────

def is_physical_site(warehouse: Warehouse | None) -> bool:
    """Kho vật lý (cấp 1) không phải Đang vận chuyển: nơi người dùng chọn khi nhập kho, máy tự xếp dòng vào kho con."""
    return (warehouse is not None and int(warehouse.level if warehouse.level is not None else WarehouseLevel.SUB)
            == int(WarehouseLevel.SITE) and int(warehouse.warehouse_type or 0) != int(WarehouseType.TRANSIT))


def _site_phrase(site: Warehouse | None, site_id: int) -> str:
    name = (site.name if site is not None else "") or str(site_id)
    return name if name.casefold().startswith("kho") else f"Kho {name}"


def receipt_route_kind(condition: int | None, owner_type: int | None = 1) -> int:
    """Loại kho con một dòng nhập phải vào: chủ hàng khác → Giữ hộ; Lỗi → Lỗi; Chờ kiểm, Thu hồi → Chờ kiểm; còn lại Dùng được."""
    if int(owner_type or StockOwner.OWN) != int(StockOwner.OWN):
        return int(SubWarehouseKind.HELD)
    condition = int(condition or StockCondition.NORMAL)
    if condition == int(StockCondition.DEFECT):
        return int(SubWarehouseKind.DEFECT)
    if condition in (int(StockCondition.PENDING_QC), int(StockCondition.RECOVERED)):
        return int(SubWarehouseKind.PENDING_QC)
    return int(SubWarehouseKind.USABLE)


def route_receipt_line(db: Session, site_id: int, product, condition: int | None, owner_type: int | None = 1) -> Warehouse:
    """Kho con nhận một dòng nhập ở kho vật lý `site_id` (plan 261216 mục 2.2). MỌI lối nhập gọi đúng hàm này; khi có bảng điều
    kiện tự khai thì chỉ sửa ở đây.

    Chủ hàng khác → kho con Giữ hộ đầu tiên (luật 31). Tình trạng Lỗi → kho con Lỗi đầu tiên; Chờ kiểm (cả Thu hồi) → kho con Chờ
    kiểm đầu tiên. Bình thường → `default_receiving_sub` (phân loại hàng khai ở kho con Dùng được, rồi kho con Dùng được đang có
    tồn của mã, rồi kho con Dùng được đầu tiên). Không bao giờ trả kho con Hủy. Thiếu kho con cần: 400 *Kho X chưa có kho con Lỗi*.
    """
    from fastapi import HTTPException

    kind = receipt_route_kind(condition, owner_type)
    if kind == int(SubWarehouseKind.USABLE):
        group_id = getattr(product, "item_group_id", None) if product is not None else None
        sub = default_receiving_sub(db, site_id, group_id, product=product)
    else:
        sub = sub_of_kind(db, site_id, kind)
    if sub is None:
        site = db.get(Warehouse, site_id)
        raise HTTPException(400, f"{_site_phrase(site, site_id)} chưa có kho con {sub_kind_label(kind)}; thêm ở màn Danh mục kho")
    return sub


# ── Chuyển hai bước (bao-CR-810 phase-02 mục 5.4) ─────────────────────────────────────────────────────

def parent_site(db: Session, warehouse: Warehouse | None) -> Warehouse | None:
    """Kho vật lý (cấp 1) chứa kho này, chính nó nếu là cấp 1; kho cũ chưa xếp (không cha cấp 1) hoặc Kho tổng: None."""
    if warehouse is None:
        return None
    level = int(warehouse.level if warehouse.level is not None else WarehouseLevel.SUB)
    if level == int(WarehouseLevel.SITE):
        return warehouse
    if level == int(WarehouseLevel.SUB) and warehouse.parent_id:
        parent = db.get(Warehouse, warehouse.parent_id)
        if parent is not None and int(parent.level or 0) == int(WarehouseLevel.SITE):
            return parent
    return None


def is_sub_of_type(db: Session, warehouse: Warehouse | None, site_type: int) -> bool:
    """Kho con (cấp 2) của một kho vật lý thuộc loại địa điểm `site_type` (ví dụ Đang vận chuyển, Kho cảng)."""
    if warehouse is None or int(warehouse.level if warehouse.level is not None else WarehouseLevel.SUB) != int(WarehouseLevel.SUB):
        return False
    site = parent_site(db, warehouse)
    return site is not None and int(site.warehouse_type or 0) == int(site_type)


def is_transit_sub(db: Session, warehouse: Warehouse | None) -> bool:
    return is_sub_of_type(db, warehouse, int(WarehouseType.TRANSIT))


def is_normal_site_sub(db: Session, warehouse: Warehouse | None) -> bool:
    """Kho con của một kho vật lý thường (không phải Đang vận chuyển, Kho cảng)."""
    from app.core.stock_codes import SYSTEM_SITE_TYPES

    if warehouse is None or int(warehouse.level if warehouse.level is not None else WarehouseLevel.SUB) != int(WarehouseLevel.SUB):
        return False
    site = parent_site(db, warehouse)
    return site is not None and int(site.warehouse_type or 0) not in SYSTEM_SITE_TYPES


def first_transit_sub(db: Session) -> Warehouse | None:
    """Kho con đầu (theo thứ tự) đang dùng của kho *Đang vận chuyển*; máy đặt làm kho nhận của phiếu gửi."""
    sites = sorted(db.query(Warehouse).filter(Warehouse.level == int(WarehouseLevel.SITE),
                                              Warehouse.warehouse_type == int(WarehouseType.TRANSIT)).all(), key=_sort_key)
    for site in sites:
        subs = sorted(db.query(Warehouse).filter(Warehouse.parent_id == site.id, Warehouse.level == int(WarehouseLevel.SUB),
                                                 Warehouse.is_active.is_(True)).all(), key=_sort_key)
        if subs:
            return subs[0]
    return None


def sub_of_kind(db: Session, site_id: int, kind: int) -> Warehouse | None:
    """Kho con đầu (theo thứ tự) đang dùng của một kho vật lý có loại `kind` (Lỗi, Chờ kiểm, Giữ hộ, Hủy)."""
    subs = sorted(db.query(Warehouse).filter(Warehouse.parent_id == site_id, Warehouse.level == int(WarehouseLevel.SUB),
                                             Warehouse.is_active.is_(True), Warehouse.sub_kind == int(kind)).all(),
                  key=_sort_key)
    return subs[0] if subs else None


# ── Kho nhận được hàng mua theo ĐMH (bấm thử lớn B9) ────────────────────────────────────────────────────────────────────

NO_PURCHASE_INACTIVE, NO_PURCHASE_TOTAL, NO_PURCHASE_TRANSIT, NO_PURCHASE_KIND = "inactive", "total", "transit", "kind"


def purchase_receipt_block(w: Warehouse, get_parent) -> str:
    """Vì sao kho `w` không nhận được hàng mua; chuỗi rỗng: nhận được. Một luật cho màn Nhận hàng và máy đồng bộ ĐMH sang kho.

    Không nhận: kho ngưng dùng hoặc là nhóm; Kho tổng; kho thuộc kho hệ thống Đang vận chuyển (hàng chỉ vào đó qua phiếu gửi
    của chuyến); kho con Giữ hộ, Hủy. Kho cảng nhận được (hàng nhập khẩu đã là của mình ở cảng, tài liệu Kho 01 và 05); kho
    cũ chưa xếp (`sub_kind` 0) nhận như trước. `get_parent(id)` trả kho cha (dict.get hoặc tra DB)."""
    if not w.is_active or w.is_group:
        return NO_PURCHASE_INACTIVE
    if int(w.level if w.level is not None else WarehouseLevel.SUB) == int(WarehouseLevel.TOTAL):
        return NO_PURCHASE_TOTAL
    node, seen = w, set()
    while node is not None and node.id not in seen:
        if int(node.warehouse_type or 0) == int(WarehouseType.TRANSIT):
            return NO_PURCHASE_TRANSIT
        seen.add(node.id)
        node = get_parent(node.parent_id) if node.parent_id else None
    if w.sub_kind and int(w.sub_kind) not in SUB_KIND_COUNTED:
        return NO_PURCHASE_KIND
    return ""


def purchase_receipt_message(block: str, label: str) -> str:
    """Câu báo cho `purchase_receipt_block`; `label` là *Kho vật lý › Kho con*."""
    tail = "chọn kho Dùng được, Chờ kiểm hoặc Lỗi của một kho vật lý"
    return {
        NO_PURCHASE_INACTIVE: f"Kho {label} đã ngưng dùng hoặc là kho nhóm: không nhận hàng mua; {tail}",
        NO_PURCHASE_TOTAL: f"Kho {label} là Kho tổng (chỉ cộng số): không nhận hàng mua; {tail}",
        NO_PURCHASE_TRANSIT: f"Kho {label} thuộc kho hệ thống Đang vận chuyển: không nhận hàng mua vào đây; {tail}",
        NO_PURCHASE_KIND: f"Kho {label} là kho Giữ hộ hoặc Hủy: không nhận hàng mua; {tail}",
    }.get(block, "")

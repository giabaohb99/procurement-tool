"""Màn thủ kho nhận hàng theo ĐMH (bao-CR-810, `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md` mục 4, 5, 7).

Ai thấy đơn nào (mục 4.2) là HỢP hai đường: theo kho được giao (`tab_warehouse_keeper`) và theo phạm vi `goods_receipt`. Ghi một lần
nhận ở kho đã bật sổ đi bốn giao dịch (mục 7.1): khóa đơn, kiểm, tạo lần giao nếu cần; lập phiếu nháp mã 2; xác nhận (ĐMH cộng số
cùng giao dịch); việc phụ và đồng bộ. Kho chưa bật sổ thì cộng thẳng vào lần giao (mục 7.4).

Màn này không trả giá: dữ liệu ra dựng ở `receiving_serializer.py` bằng danh sách trắng.
"""
import logging
import re
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import and_, case, exists, false, func, not_, or_, select, true
from sqlalchemy.orm import Session, aliased

from app.core.audit import record
from app.core.auth import get_perm_profile
from app.core.product_codes import StockCondition
from app.core.scoping import scope_condition
from app.core.stock_codes import (DeliverySource, LotSource, PoSyncMode, ReceiptDeltaState, ReceiptState, StockDocStatus,
                                  StockDocType, StockSourceType)
from app.core.vn_time import vn_today
from app.modules.catalog.model import Unit, Warehouse
from app.modules.catalog.warehouse_rules import get_descendant_ids, get_keeper_scopes
from app.modules.product.model import Product
from app.modules.purchase_order.base_service import PROG_CANCELLED, PROG_COMPLETED, PROG_NOT_ORDERED
from app.modules.purchase_order.model import STATUS_AFTER_APPROVE, PODelivery, POItem, PurchaseOrder
from app.modules.stock import po_receipt_sync
from app.modules.stock.model import PoReceiptDelta, StockDoc, StockDocLine, StockReason
from app.modules.stock.receipt_brand import NO_BRAND_RECEIPT_LABEL
from app.modules.stock.rules import not_ordered_text

logger = logging.getLogger("app.goods_receipt.receiving")

ENTITY = "goods_receipt"
WRITABLE_STATUSES = tuple(s for s in STATUS_AFTER_APPROVE if s != "completed")
ZERO = Decimal("0")
#  Trần của cột số lượng DECIMAL(18,3): vượt thì MySQL chế độ chặt trả lỗi hệ thống, nên chặn trước bằng câu báo.
MAX_QTY = Decimal("999999999999999.999")
QTY_TOO_LARGE = "Số lượng quá lớn (vượt trần của ô số lượng)"
NO_ASSIGNMENT_MESSAGE = "Bạn chưa được giao kho nào; nhờ quản trị gán ở màn chi tiết kho, nhóm Thủ kho"


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO


def _fmt(value: Decimal) -> str:
    return f"{value.normalize():f}"


# ── Ai thấy, ai ghi (mục 4) ──────────────────────────────────────────────────────────────────────────

@dataclass
class Access:
    """Bối cảnh quyền của một người trên màn thủ kho."""
    user: object
    profile: dict
    keeper: list[tuple[frozenset[int], int | None]]
    warehouses: dict[int, Warehouse] = field(default_factory=dict)

    def keeper_ids(self, company_id: int | None) -> set[int]:
        """Kho mình theo công ty của đơn: dòng gán trống công ty khớp mọi đơn; đơn công ty 0 chỉ khớp dòng trống công ty."""
        out: set[int] = set()
        for ids, row_company in self.keeper:
            if row_company is None or (company_id and row_company == company_id):
                out |= ids
        return out

    def codes_of(self, ids) -> set[str]:
        return {self.warehouses[i].code for i in ids if i in self.warehouses}

    def all_keeper_ids(self) -> set[int]:
        return {i for ids, _ in self.keeper for i in ids}


def load_access(db: Session, user) -> Access:
    keeper = get_keeper_scopes(db, user.id)
    warehouses = {w.id: w for w in db.query(Warehouse).all()}
    return Access(user=user, profile=get_perm_profile(db, user), keeper=keeper, warehouses=warehouses)


def has_action(profile: dict, entity: str, action: str) -> bool:
    return any(g["perms"].get(entity, {}).get(action) for g in profile.get("grants", []))


def has_broad_read(access: Access) -> bool:
    """Có quyền xem `goods_receipt` phạm vi rộng hơn *Của mình* (thấy đơn không cần được gán kho)."""
    return any((g["perms"].get(ENTITY, {}).get("read") and g["perms"][ENTITY].get("scope", "own") != "own")
               for g in access.profile.get("grants", []))


def _effective_code():
    """Kho hiệu lực của lần giao: kho của lần giao, trống thì kho của dòng hàng."""
    return func.coalesce(func.nullif(PODelivery.warehouse_code, ""), POItem.warehouse_code)


def _active_item_exists():
    return exists().where(POItem.po_id == PurchaseOrder.id, POItem.progress_status != PROG_CANCELLED)


def _keeper_condition(access: Access):
    """Đường theo kho được giao: đơn có ít nhất một dòng thuộc kho mình, công ty khớp dòng gán."""
    parts = []
    for ids, company_id in access.keeper:
        codes = access.codes_of(ids)
        if not codes:
            continue
        line = or_(
            exists().where(POItem.po_id == PurchaseOrder.id, POItem.progress_status != PROG_CANCELLED,
                           POItem.warehouse_code.in_(codes)),
            exists().where(PODelivery.po_id == PurchaseOrder.id, POItem.id == PODelivery.po_item_id,
                           POItem.progress_status != PROG_CANCELLED, _effective_code().in_(codes)),
            exists().where(StockDoc.source_type == int(StockSourceType.PURCHASE_ORDER), StockDoc.source_id == PurchaseOrder.id,
                           StockDoc.warehouse_id.in_(ids)))
        parts.append(line if company_id is None else and_(PurchaseOrder.company_id == company_id, line))
    return or_(*parts) if parts else false()


def _scope_part(access: Access, action: str):
    if not has_action(access.profile, ENTITY, action):
        return false()
    cond = scope_condition(PurchaseOrder, ENTITY, access.user, access.profile, action)
    return true() if cond is None else cond


def visible_po_query(db: Session, access: Access):
    """Đơn người này thấy trên màn thủ kho (mục 4.2)."""
    return (db.query(PurchaseOrder)
            .filter(PurchaseOrder.is_deleted.is_(False), PurchaseOrder.status.in_(STATUS_AFTER_APPROVE), _active_item_exists(),
                    or_(_keeper_condition(access), _scope_part(access, "read"))))


def _in_scope(db: Session, access: Access, po_id: int, action: str) -> bool:
    cond = _scope_part(access, action)
    return db.query(PurchaseOrder.id).filter(PurchaseOrder.id == po_id, cond).first() is not None


def get_visible_po(db: Session, access: Access, po_id: int) -> PurchaseOrder:
    po = visible_po_query(db, access).filter(PurchaseOrder.id == po_id).first()
    if po is None:
        raise HTTPException(404, "Không tìm thấy đơn mua hàng")
    return po


def _is_locked(db: Session, po) -> bool:
    from app.modules.purchase_request.invoice_company_return_service import is_po_locked_by_pr_return

    return is_po_locked_by_pr_return(db, po)


def po_lock_reasons(db: Session, po: PurchaseOrder) -> list[str]:
    """Lý do khóa cả đơn không thuộc quyền người xem (đơn hoàn thành, chưa duyệt, khóa vì YCMH trả về). Dùng chung cho màn chi
    tiết và ô lọc *Lệch sổ kho* để số lọc bằng số nút *Ghi vào sổ kho* (Agent 3 soát dev 21/12)."""
    reasons = []
    if po.status not in WRITABLE_STATUSES:
        reasons.append("Đơn đã hoàn thành" if po.status == "completed" else "Đơn chưa duyệt")
    if _is_locked(db, po):
        reasons.append("Đơn đang khóa vì YCMH trả về sửa công ty nhận hóa đơn")
    return reasons


def item_lock_reasons(item: POItem) -> list[str]:
    """Lý do khóa một dòng không thuộc quyền người xem."""
    if item.progress_status == PROG_COMPLETED:
        return ["Dòng đã hoàn thành"]
    if item.progress_status == PROG_CANCELLED:
        return ["Dòng đã hủy"]
    return []


@dataclass
class PoView:
    """Những gì một người thấy và ghi được trên một đơn."""
    po: PurchaseOrder
    items: list[POItem]
    deliveries: dict[int, list[PODelivery]]
    summary: dict[int, dict]
    scope_read: bool
    scope_write: bool
    can_write_any: bool
    po_reasons: list[str]
    mine: set[int]
    mine_codes: set[str]

    def delivery_is_mine(self, d: PODelivery, item: POItem) -> bool:
        code = (d.warehouse_code or "").strip() or (item.warehouse_code or "").strip()
        if code in self.mine_codes:
            return True
        return any(r["warehouse_id"] in self.mine for r in self.summary.get(d.id, {}).get("receipts", []))

    def delivery_visible(self, d: PODelivery, item: POItem) -> bool:
        return self.scope_read or self.delivery_is_mine(d, item)

    def item_is_mine(self, item: POItem) -> bool:
        if (item.warehouse_code or "").strip() in self.mine_codes:
            return True
        return any(self.delivery_is_mine(d, item) for d in self.deliveries.get(item.id, []))

    def item_visible(self, item: POItem) -> bool:
        return self.scope_read or self.item_is_mine(item)

    def item_reasons(self, item: POItem) -> list[str]:
        """Lý do không ghi được lần nhận cho dòng này (rỗng là ghi được)."""
        reasons = list(self.po_reasons) + item_lock_reasons(item)
        if not (self.scope_write or (self.can_write_any and self.item_is_mine(item))):
            reasons.append("Dòng không thuộc kho bạn được giao")
        return reasons

    def delivery_reasons(self, d: PODelivery, item: POItem) -> list[str]:
        reasons = [r for r in self.item_reasons(item) if r != "Dòng không thuộc kho bạn được giao"]
        if not (self.scope_write or (self.can_write_any and self.delivery_is_mine(d, item))):
            reasons.append("Lần giao không thuộc kho bạn được giao")
        return reasons


def build_view(db: Session, access: Access, po: PurchaseOrder) -> PoView:
    from app.modules.purchase_order import service as po_service

    items = po_service.items_of(db, po.id)
    deliveries: dict[int, list[PODelivery]] = {it.id: [] for it in items}
    for d in db.query(PODelivery).filter(PODelivery.po_id == po.id).order_by(PODelivery.id).all():   # một truy vấn cho cả đơn
        if d.po_item_id in deliveries:
            deliveries[d.po_item_id].append(d)
    summary = po_receipt_sync.summarize_deliveries(db, [d for ds in deliveries.values() for d in ds], {it.id: it for it in items})
    can_write_any = has_action(access.profile, ENTITY, "write")
    reasons = []
    if not can_write_any:
        reasons.append("Bạn chỉ có quyền xem")
    reasons += po_lock_reasons(db, po)
    mine = access.keeper_ids(int(po.company_id or 0))
    return PoView(po=po, items=items, deliveries=deliveries, summary=summary,
                  scope_read=_in_scope(db, access, po.id, "read"),
                  scope_write=can_write_any and _in_scope(db, access, po.id, "write"),
                  can_write_any=can_write_any, po_reasons=reasons, mine=mine, mine_codes=access.codes_of(mine))


def _receivable(w: Warehouse, warehouses: dict[int, Warehouse]) -> bool:
    """Kho nhận được hàng mua (luật chung `warehouse_tree.purchase_receipt_block`). `warehouses`: mọi kho theo id."""
    from app.modules.stock.warehouse_tree import purchase_receipt_block

    return not purchase_receipt_block(w, warehouses.get)


def warehouse_row(access: Access, w: Warehouse, subs: list[Warehouse] | None = None) -> dict:
    """Một kho cho ô chọn / bộ lọc màn nhận hàng; `parent_name` là tên kho vật lý (cha) để ghi *Kho vật lý › Kho con*,
    kho không có cha thì chuỗi rỗng.

    Kho vật lý (plan 261216 mục 7 điểm 4, `subs` có giá trị): `is_site` true, `subs` là các kho con nhận được hàng mua (cùng dạng,
    không lồng), `uses_stock_ledger` true khi có kho con bật sổ. Máy chọn kho con theo mã và ô *Tình trạng* lúc ghi."""
    parent = access.warehouses.get(w.parent_id) if w.parent_id else None
    row = {"id": w.id, "code": w.code, "name": w.name, "is_defect": bool(w.is_defect), "parent_id": w.parent_id,
           "parent_name": parent.name if parent else "", "uses_stock_ledger": bool(w.uses_stock_ledger),
           "company_id": w.company_id, "warehouse_type": int(w.warehouse_type or 0), "is_site": subs is not None, "sub_kind": int(w.sub_kind or 0), "subs": []}
    if subs is not None:
        row["subs"] = [warehouse_row(access, sub) for sub in subs]
        row["uses_stock_ledger"] = any(sub.uses_stock_ledger for sub in subs)
    return row


def allowed_targets(access: Access, view: PoView) -> list[Warehouse]:
    """Kho (kho con) thật sự nhận hàng: kho mình theo công ty của đơn; người ghi theo phạm vi thì mọi kho thường đang dùng không
    ghi công ty hoặc cùng công ty với đơn. Cả hai chỉ lấy kho nhận được hàng mua (`_receivable`)."""
    rows = {i: access.warehouses[i] for i in view.mine if i in access.warehouses and _receivable(access.warehouses[i], access.warehouses)}
    if view.scope_write:
        company_id = int(view.po.company_id or 0)
        rows.update({w.id: w for w in access.warehouses.values() if _receivable(w, access.warehouses)
                     and (not w.company_id or not company_id or int(w.company_id) == company_id)})
    return sorted(rows.values(), key=lambda w: (w.code or ""))


def _site_of(access: Access, w: Warehouse) -> Warehouse | None:
    from app.modules.stock.warehouse_tree import is_physical_site

    parent = access.warehouses.get(w.parent_id) if w.parent_id else None
    return parent if is_physical_site(parent) else None


def allowed_warehouses(access: Access, view: PoView) -> list[tuple[Warehouse, list[Warehouse] | None]]:
    """Ô *Kho nhận* (plan 261216 mục 7 điểm 4): kho vật lý có ít nhất một kho con nhận được (kèm các kho con đó), và kho cũ
    chưa xếp cây (không có kho vật lý cha) như trước (`None` ở chỗ kho con)."""
    sites: dict[int, tuple[Warehouse, list[Warehouse]]] = {}
    legacy: list[Warehouse] = []
    for w in allowed_targets(access, view):
        site = _site_of(access, w)
        if site is None:
            legacy.append(w)
        else:
            sites.setdefault(site.id, (site, []))[1].append(w)
    rows = [(site, sorted(subs, key=lambda s: (int(s.sort_order or 0), s.code or ""))) for site, subs in sites.values()]
    rows += [(w, None) for w in legacy]
    return sorted(rows, key=lambda r: (r[0].code or ""))


def resolve_receipt_warehouse(db: Session, access: Access, warehouse: Warehouse | None, item: POItem,
                              condition: int | None) -> tuple[Warehouse | None, Warehouse | None]:
    """Đổi ô *Kho nhận* sang kho con TRƯỚC mọi bước kiểm (plan 261216 mục 7 điểm 4: kho vật lý mang cờ cũ `is_group`,
    `uses_stock_ledger` = 0). Trả (kho con nhận hàng, kho con Dùng được ghi lên lần giao mới).

    Kho vật lý: `route_receipt_line` theo mã của dòng ĐMH và tình trạng. Kho con (giao diện cũ): giữ đúng kho con; có gửi tình
    trạng khác Bình thường thì xếp lại trong kho vật lý cha. Kho khác: giữ nguyên. Thiếu kho con cần: 400.

    Mã kho của lần giao đã nhận có thể trỏ ngăn Dùng được / Chờ kiểm đã gộp (plan 261216 rút gọn kho con mục 3.2): đi qua
    `resolve_active_sub` trước để lần nhận mới vào ngăn giữ."""
    from app.modules.stock.warehouse_tree import is_physical_site, resolve_active_sub, route_receipt_line

    if warehouse is None:
        return None, None
    warehouse = resolve_active_sub(db, warehouse)
    site = warehouse if is_physical_site(warehouse) else None
    if site is None and condition is not None and int(condition) != int(StockCondition.NORMAL):
        site = _site_of(access, warehouse)
    if site is None:
        return warehouse, None
    product = db.query(Product).filter(Product.code == item.product_code).first()
    target = route_receipt_line(db, site.id, product, condition)
    try:
        normal = route_receipt_line(db, site.id, product, None)
    except HTTPException:
        normal = None
    return target, normal


# ── Danh sách (mục 5.1) ──────────────────────────────────────────────────────────────────────────────

def _progress_subquery(db: Session):
    """Mỗi đơn: số dòng còn hiệu lực, số dòng đã nhận đủ, tổng đã nhận."""
    full = case((and_(POItem.qty_order > 0, POItem.qty_received >= POItem.qty_order), 1), else_=0)
    return (db.query(POItem.po_id.label("po_id"), func.count(POItem.id).label("active_lines"),
                     func.sum(full).label("full_lines"), func.sum(func.coalesce(POItem.qty_received, 0)).label("received"))
            .filter(POItem.progress_status != PROG_CANCELLED).group_by(POItem.po_id).subquery())


#  Hai lựa chọn thêm của ô lọc tiến độ nhận (U2, biên bản 261221): không phải mã `ReceiptState` (không lưu, chỉ là ô lọc).
RECEIPT_FILTER_NOT_FULL = "not_full"      # Chưa nhận đủ = Chờ nhận + Nhận một phần
RECEIPT_FILTER_STOCK_GAP = "stock_gap"    # Lệch sổ kho: có lần giao ĐMH đã nhận mà sổ kho chưa có (nút Ghi vào sổ kho)

_ISO_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _still_open_sql():
    """Lần giao còn chờ hàng, viết bằng SQL cùng luật với `purchase_order.base_service.open_delivery_qtys`: cùng đơn vị dòng thì đã
    nhận < SL gửi; gửi theo Kiện, Chuyến thì dòng còn thiếu sau khi trừ phần còn chờ của các lần giao cùng đơn vị (biên bản rà đợt 1
    N-a) và lần giao này chưa nhận gì hoặc là lần cuối thuộc loại này."""
    def same_unit(delivery):
        shipped = func.lower(func.trim(func.coalesce(delivery.ship_unit, "")))
        return or_(shipped == "", shipped == func.lower(func.trim(func.coalesce(POItem.unit, ""))))

    later = aliased(PODelivery)
    has_later = exists().where(later.po_item_id == POItem.id, not_(same_unit(later)),
                               or_(later.delivery_no > PODelivery.delivery_no,
                                   and_(later.delivery_no == PODelivery.delivery_no, later.id > PODelivery.id)))
    got = func.coalesce(PODelivery.received_qty, 0)
    total = aliased(PODelivery)
    line_got = select(func.sum(func.coalesce(total.received_qty, 0))).where(total.po_item_id == POItem.id).scalar_subquery()
    same = aliased(PODelivery)
    shortfall = func.coalesce(same.ship_qty, 0) - func.coalesce(same.received_qty, 0)
    same_open = (select(func.sum(case((shortfall > 0, shortfall), else_=0)))
                 .where(same.po_item_id == POItem.id, same_unit(same)).scalar_subquery())
    return or_(and_(same_unit(PODelivery), got < func.coalesce(PODelivery.ship_qty, 0)),
               and_(not_(same_unit(PODelivery)),
                    func.coalesce(line_got, 0) + func.coalesce(same_open, 0) < func.coalesce(POItem.qty_order, 0),
                    or_(got <= 0, not_(has_later))))


def _open_delivery_where(*conds):
    """Có lần giao CHƯA NHẬN ĐỦ (`_still_open_sql`) của dòng còn hiệu lực, có ngày hẹn, thỏa thêm `conds`. Cùng luật cột
    *Hẹn giao gần nhất* (`receiving_serializer._next_promise`)."""
    return (exists().where(PODelivery.po_id == PurchaseOrder.id, POItem.id == PODelivery.po_item_id,
                           POItem.progress_status != PROG_CANCELLED, func.coalesce(PODelivery.promised_date, "") != "",
                           _still_open_sql(), *conds))


def _next_promise_sql():
    """Khóa xếp cột *Hẹn giao gần nhất* tính tại máy chủ, khớp `_next_promise`: ngày hẹn sớm nhất từ hôm nay của lần giao chưa
    nhận đủ; không có thì ngày hẹn muộn nhất đã qua; không lần giao nào có hẹn thì NULL (xuống cuối)."""
    today = vn_today().isoformat()

    def pick(agg, cond):
        return (select(agg(PODelivery.promised_date)).join(POItem, POItem.id == PODelivery.po_item_id)
                .where(PODelivery.po_id == PurchaseOrder.id, POItem.progress_status != PROG_CANCELLED,
                       func.coalesce(PODelivery.promised_date, "") != "",
                       _still_open_sql(), cond)
                .correlate(PurchaseOrder).scalar_subquery())

    return func.coalesce(pick(func.min, PODelivery.promised_date >= today), pick(func.max, PODelivery.promised_date < today))


def _stock_gap_po_ids(db: Session, po_ids: list[int]) -> set[int]:
    """Đơn có ít nhất một lần giao lệch sổ kho, trong các đơn `po_ids` (đã qua các ô lọc khác). Cùng luật nút *Ghi vào sổ kho*
    (`receiving_serializer._delivery`): `stock_gap` > 0 và lần giao không bị khóa vì đơn / dòng (đơn hoàn thành, chưa duyệt, khóa
    vì YCMH trả về; dòng hoàn thành, đã hủy). Chỉ bỏ qua lý do thuộc quyền người xem (chỉ xem, kho không được giao): lọc để xem,
    không để ghi. Agent 3 soát dev 21/12: thiếu luật khóa thì lọc ra 115 đơn mà chỉ 55 đơn có nút."""
    pos = {po.id: po for po in db.query(PurchaseOrder).filter(PurchaseOrder.id.in_(po_ids),
                                                              PurchaseOrder.status.in_(WRITABLE_STATUSES)).all()}
    deliveries = (db.query(PODelivery).filter(PODelivery.po_id.in_(list(pos)), func.coalesce(PODelivery.received_qty, 0) > 0)
                  .all()) if pos else []
    if not deliveries:
        return set()
    items = {it.id: it for it in db.query(POItem).filter(POItem.id.in_({d.po_item_id for d in deliveries})).all()}
    deliveries = [d for d in deliveries if d.po_item_id in items and not item_lock_reasons(items[d.po_item_id])]
    summary = po_receipt_sync.summarize_deliveries(db, deliveries, items)
    locked: dict[int, bool] = {}
    out = set()
    for d in deliveries:
        if d.po_id in out or stock_gap(db, d, items[d.po_item_id], summary.get(d.id, {}))[0] <= 0:
            continue
        if d.po_id not in locked:
            locked[d.po_id] = bool(po_lock_reasons(db, pos[d.po_id]))
        if not locked[d.po_id]:
            out.add(d.po_id)
    return out


def _at_warehouses(access: Access, codes: set[str]):
    """Đơn có dòng hoặc lần giao ở các kho này. Người không có quyền xem rộng chỉ lọc được kho mình theo công ty của đơn (Z1): mã kho
    khác thì không ra đơn nào, để không lộ đơn mình thấy còn dòng giao về kho đó."""
    def touches(allowed: set[str]):
        return or_(exists().where(POItem.po_id == PurchaseOrder.id, POItem.warehouse_code.in_(allowed)),
                   exists().where(PODelivery.po_id == PurchaseOrder.id, POItem.id == PODelivery.po_item_id,
                                  _effective_code().in_(allowed)))

    if has_broad_read(access):
        return touches(codes)
    parts = []
    for ids, company_id in access.keeper:
        allowed = codes & access.codes_of(ids)
        if allowed:
            parts.append(touches(allowed) if company_id is None else and_(PurchaseOrder.company_id == company_id, touches(allowed)))
    return or_(*parts) if parts else false()


def list_pos(db: Session, access: Access, params, pg: dict) -> dict:
    """Danh sách 5.1. Lọc `warehouse_code` (mã kho vật lý thì gồm mọi ngăn bên dưới, mã một ngăn thì chỉ ngăn đó), `company_id`,
    `brand_id` (0 là mã chưa có thương hiệu), `receipt_state` (mã `ReceiptState`, hoặc `not_full` Chưa nhận đủ, `stock_gap` Lệch sổ kho), `promised_from` / `promised_to` (có lần giao chưa
    nhận đủ hẹn trong khoảng; Quá hẹn là `promised_to` = hôm qua), `q`; xếp tại máy chủ (gồm `next_promised_date`)."""
    from app.modules.company.model import Company

    progress = _progress_subquery(db)
    query = visible_po_query(db, access).outerjoin(progress, progress.c.po_id == PurchaseOrder.id)
    company = (params.get("company_id") or "").strip()
    if company.isdigit():
        query = query.filter(PurchaseOrder.company_id == int(company))
    code = (params.get("warehouse_code") or "").strip()
    if code:
        picked = next((w for w in access.warehouses.values() if w.code == code), None)
        codes = {code} | (access.codes_of(get_descendant_ids(db, picked.id)) if picked else set())
        query = query.filter(_at_warehouses(access, codes))
    brand = (params.get("brand_id") or "").strip()
    if brand.isdigit():
        brand_cond = Product.brand_id.is_(None) if int(brand) == 0 else Product.brand_id == int(brand)
        query = query.filter(exists().where(POItem.po_id == PurchaseOrder.id, POItem.progress_status != PROG_CANCELLED,
                                            Product.code == POItem.product_code, brand_cond))
    state = (params.get("receipt_state") or "").strip()
    active, full_lines, received = (func.coalesce(progress.c.active_lines, 0), func.coalesce(progress.c.full_lines, 0),
                                    func.coalesce(progress.c.received, 0))
    if state == str(int(ReceiptState.FULL)):
        query = query.filter(active > 0, full_lines >= active)
    elif state == str(int(ReceiptState.PARTIAL)):
        query = query.filter(received > 0, full_lines < active)
    elif state == str(int(ReceiptState.WAITING)):
        query = query.filter(received <= 0)
    elif state == RECEIPT_FILTER_NOT_FULL:
        query = query.filter(~and_(active > 0, full_lines >= active))
    promised_from = (params.get("promised_from") or "").strip()
    promised_to = (params.get("promised_to") or "").strip()
    promise_conds = ([PODelivery.promised_date >= promised_from] if _ISO_DAY.match(promised_from) else []) + \
                    ([PODelivery.promised_date <= promised_to] if _ISO_DAY.match(promised_to) else [])
    if promise_conds:
        query = query.filter(_open_delivery_where(*promise_conds))
    keyword = (params.get("q") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(or_(PurchaseOrder.code.like(like), PurchaseOrder.misa_code.like(like),
                                 PurchaseOrder.supplier_name.like(like), PurchaseOrder.supplier_code.like(like),
                                 exists().where(POItem.po_id == PurchaseOrder.id, POItem.product_code.like(like))))
    if state == RECEIPT_FILTER_STOCK_GAP:
        #  Lệch sổ kho tính bằng Python (đơn vị ĐMH, kho bật sổ, mã quản tồn): chỉ trên các đơn đã qua mọi ô lọc khác.
        ids = [po_id for (po_id,) in query.with_entities(PurchaseOrder.id).all()]
        query = query.filter(PurchaseOrder.id.in_(_stock_gap_po_ids(db, ids) if ids else []))
    total = query.count()
    company_name = (db.query(Company.name).filter(Company.id == PurchaseOrder.company_id).correlate(PurchaseOrder)
                    .scalar_subquery())
    sort_keys = {"code": PurchaseOrder.code, "misa_code": PurchaseOrder.misa_code, "supplier_name": PurchaseOrder.supplier_name,
                 "company_name": company_name, "order_date": PurchaseOrder.order_date,
                 "progress": func.coalesce(full_lines * 1.0 / func.nullif(active, 0), 0),
                 "next_promised_date": _next_promise_sql()}
    from app.core.sort_order import build_blank_last_order, with_stable_tiebreak

    sort_by = (params.get("sort_by") or "").strip()
    sort_dir = (params.get("sort_dir") or "asc").strip().lower()
    if sort_by in sort_keys:
        order = with_stable_tiebreak(build_blank_last_order(sort_keys[sort_by], sort_dir), PurchaseOrder.id)
    else:
        order = [PurchaseOrder.order_date.desc(), PurchaseOrder.id.desc()]
    pos = query.order_by(*order).offset(pg["offset"]).limit(pg["limit"]).all()
    from .receiving_serializer import serialize_list

    return {"total": total, "items": serialize_list(db, access, pos)}


def _filter_warehouses(access: Access, codes: set[str]) -> list[tuple[Warehouse, list[Warehouse] | None]]:
    """Ô lọc *Kho nhận*: mỗi kho vật lý một dòng kèm các ngăn có trong `codes`; kho cũ chưa có kho vật lý cha thì dòng riêng
    (`None` ở chỗ ngăn). Cùng dạng với `allowed_warehouses`."""
    from app.modules.stock.warehouse_tree import is_physical_site

    by_code = {w.code: w for w in access.warehouses.values()}
    sites: dict[int, tuple[Warehouse, list[Warehouse]]] = {}
    legacy: list[tuple[Warehouse, None]] = []
    for w in (by_code[c] for c in sorted(codes) if c in by_code):
        site = w if is_physical_site(w) else _site_of(access, w)
        if site is None:
            legacy.append((w, None))
            continue
        subs = sites.setdefault(site.id, (site, []))[1]
        if w.id != site.id:
            subs.append(w)
    return sorted([*sites.values(), *legacy], key=lambda r: (r[0].code or ""))


def get_filter_options(db: Session, access: Access) -> dict:
    """Giá trị cho ô lọc của danh sách, lấy từ chính các đơn người này thấy (không đòi `warehouse.read`, `company.read`,
    `product.read`): kho của tôi (kho được gán, gồm kho con và kho lỗi cùng kho tổng), kho có trên đơn (ngăn gộp về kho vật lý,
    `_filter_warehouses`), công ty, thương hiệu."""
    from app.modules.company.model import Company
    from app.modules.product.model import ProductBrand

    po_ids = visible_po_query(db, access).with_entities(PurchaseOrder.id).subquery()
    active = and_(POItem.po_id.in_(db.query(po_ids.c.id)), POItem.progress_status != PROG_CANCELLED)
    mine = [access.warehouses[i] for i in access.all_keeper_ids() if i in access.warehouses]
    broad = has_broad_read(access)
    if not broad:
        #  Thủ kho chỉ thấy dòng, lần giao kho mình: ô lọc cũng chỉ lấy từ đó (không lộ kho, thương hiệu của kho khác).
        mine_codes = {w.code for w in mine}
        active = and_(active, or_(POItem.warehouse_code.in_(mine_codes),
                                  exists().where(PODelivery.po_item_id == POItem.id, _effective_code().in_(mine_codes))))
        codes: set[str] = set()
    else:
        codes = {c for (c,) in db.query(POItem.warehouse_code).filter(active).distinct() if (c or "").strip()}
        codes |= {c for (c,) in db.query(_effective_code()).select_from(PODelivery)
                  .join(POItem, POItem.id == PODelivery.po_item_id).filter(active).distinct()
                  if (c or "").strip()}
    codes |= {w.code for w in mine if not w.is_group}     # kho được gán luôn có ở ô lọc; ngăn gộp về kho vật lý ở dưới
    company_ids = [c for (c,) in db.query(PurchaseOrder.company_id).filter(PurchaseOrder.id.in_(db.query(po_ids.c.id)))
                   .distinct() if c]
    companies = (db.query(Company.id, Company.name).filter(Company.id.in_(company_ids)).order_by(Company.name).all()
                 if company_ids else [])
    brand_ids = {b for (b,) in db.query(Product.brand_id).select_from(Product)
                 .join(POItem, POItem.product_code == Product.code).filter(active).distinct()}
    named = (db.query(ProductBrand.id, ProductBrand.name).filter(ProductBrand.id.in_({b for b in brand_ids if b}))
             .order_by(ProductBrand.name).all() if any(brand_ids) else [])
    brands = [{"id": i, "name": n} for i, n in named]
    if None in brand_ids:
        brands.append({"id": 0, "name": NO_BRAND_RECEIPT_LABEL})     # mã chưa gán thương hiệu: nhập kho lấy DEGO (bản rà vòng 3 C4)
    return {"my_warehouses": [warehouse_row(access, w) for w in sorted(mine, key=lambda w: w.code or "") if not w.is_group],
            "warehouses": [warehouse_row(access, w, subs) for w, subs in _filter_warehouses(access, codes)],
            "companies": [{"id": i, "name": n} for i, n in companies], "brands": brands}


# ── Ghi lần nhận (mục 7.1, 7.4) ──────────────────────────────────────────────────────────────────────

def _lock_view(db: Session, access: Access, po_id: int) -> PoView:
    """Mở giao dịch mới, khóa đơn, đọc lại (luật khóa 7.1); không thấy thì 404."""
    db.commit()
    po = (db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).with_for_update().populate_existing().first())
    if po is None or visible_po_query(db, access).filter(PurchaseOrder.id == po_id).first() is None:
        db.rollback()
        raise HTTPException(404, "Không tìm thấy đơn mua hàng")
    return build_view(db, access, po)


def _po_unit_row(db: Session, name: str) -> Unit | None:
    if not (name or "").strip():
        return None
    return db.query(Unit).filter(func.lower(Unit.name) == name.strip().lower()).first()


def unit_plan(db: Session, item: POItem, po_unit: str) -> dict:
    """Đơn vị ĐMH so với đơn vị tồn của mã (mục 8.5): cần hỏi hệ số không, hệ số gợi ý. `auto_factor`: hai đơn vị cùng nhóm đo lường
    (Kg với Gram, Lít với ML) thì máy tự đổi, không hỏi."""
    from app.modules.stock.doc_service import resolve_stock_unit

    product = db.query(Product).filter(Product.code == item.product_code).first()
    stock_unit = resolve_stock_unit(db, product) if product else None
    same = stock_unit is None or po_receipt_sync.in_stock_unit(po_unit, stock_unit.name)
    row = None if same else _po_unit_row(db, po_unit)
    auto = None if same else po_receipt_sync.common_factor(row, stock_unit)
    supplier_id = None
    if product and row and auto is None:
        po_supplier = db.query(PurchaseOrder.supplier_code).filter(PurchaseOrder.id == item.po_id).scalar()
        supplier_id = po_receipt_sync.po_supplier_id(db, po_supplier)
    #  A1 chốt 25/12: chỉ gợi ý quy cách của CHÍNH nhà cung cấp này (thùng 24 của nhà A không chọn sẵn cho lần nhận nhà B).
    suggested = po_receipt_sync.previous_factor(db, product.id, row.id, supplier_id) if supplier_id else None
    #  `po_unit_id`: id đơn vị ĐMH cho hộp Chọn quy cách gọi `/api/stock/pack-factors?unit_id=` (null khi cùng đơn vị tồn).
    return {"po_unit": po_unit, "po_unit_id": row.id if row else None, "stock_unit": stock_unit.name if stock_unit else "",
            "needs_factor": not same and auto is None,
            "auto_factor": float(auto) if auto is not None else None,
            "suggested_factor": float(suggested) if suggested is not None else None}


@dataclass
class Pack:
    """Một lần nhận theo quy cách đã tính xong (hợp đồng API quy đổi đợt 2 mục 2.1). `factor` 0 là không quy cách."""
    unit: Unit
    entry_qty: Decimal
    factor: Decimal
    stock_qty: Decimal
    po_qty: Decimal
    stock_unit: str


def resolve_pack(db: Session, item: POItem, po_unit: str, entry_unit_id: int, entry_qty, entry_factor, stock_qty,
                 overridden: bool) -> Pack:
    """Số vào kho và số cộng vào đơn của một lần nhận theo quy cách. Số cộng vào đơn theo đơn vị ĐMH: đơn đặt theo đơn vị đếm thì là
    số kiện (20 Thùng nhận 10 Thùng); theo đơn vị tồn thì là số vào kho (238 Chai); đổi được bằng hệ số chung thì quy ra (20 Bao ×
    25.000 Gram là 500 Kg). Đơn đặt Thùng mà đếm theo đơn vị khác: 400 (bản rà N3)."""
    from app.modules.stock import pack_spec
    from app.modules.stock.doc_service import resolve_stock_unit

    product = db.query(Product).filter(Product.code == item.product_code).first()
    stock_unit = resolve_stock_unit(db, product) if product else None
    if stock_unit is None:
        raise HTTPException(400, f"Mã {item.product_code} chưa có đơn vị tồn: nhập thẳng theo đơn vị ĐMH")
    unit = db.query(Unit).filter(Unit.id == entry_unit_id).first()
    if unit is None or not unit.is_active:
        raise HTTPException(400, "Đơn vị đếm không tồn tại hoặc đã ngưng dùng")
    if unit.id == stock_unit.id:
        raise HTTPException(400, "Đơn vị đếm trùng đơn vị tồn: nhập thẳng")
    entry_qty = _dec(entry_qty)
    auto = po_receipt_sync.common_factor(unit, stock_unit)
    if auto is not None:
        if entry_factor is not None and _dec(entry_factor) != auto:
            raise HTTPException(400, f"1 {unit.name} = {_fmt(auto)} {stock_unit.name} theo hệ số chung; quy cách gửi lên khác")
        factor = auto
    elif entry_factor is None:
        if not overridden:
            raise HTTPException(400, "Không quy cách: gõ tổng số vào kho")
        factor = ZERO
    else:
        factor = _dec(entry_factor)
    stock = _dec(stock_qty) if overridden else (entry_qty * factor).quantize(pack_spec.QTY_STEP)
    if stock <= 0:
        raise HTTPException(400, "Số vào kho phải lớn hơn 0")
    if stock > MAX_QTY:
        raise HTTPException(400, QTY_TOO_LARGE)
    if po_receipt_sync._same(unit.name, po_unit):
        po_qty = entry_qty
    elif po_receipt_sync.in_stock_unit(po_unit, stock_unit.name):
        po_qty = stock
    else:
        common = po_receipt_sync.common_factor(_po_unit_row(db, po_unit), stock_unit)
        if common is None:
            raise HTTPException(400, f"Đơn đặt theo {po_unit or 'đơn vị khác'}: đếm theo {po_unit or 'đơn vị đó'}, số vào kho sửa được")
        po_qty = (stock / common).quantize(pack_spec.QTY_STEP)
    return Pack(unit, entry_qty, factor, stock, po_qty, stock_unit.name or "")


def _next_delivery_no(db: Session, item_id: int) -> int:
    top = db.query(func.max(PODelivery.delivery_no)).filter(PODelivery.po_item_id == item_id).scalar()
    return int(top or 0) + 1


def _check_receipt_input(db: Session, access: Access, view: PoView, item: POItem, delivery: PODelivery | None,
                         warehouse: Warehouse | None, qty: Decimal, when: date) -> None:
    reasons = view.delivery_reasons(delivery, item) if delivery is not None else view.item_reasons(item)
    if reasons:
        raise HTTPException(400, reasons[0])
    if warehouse is None or warehouse.is_group or not warehouse.is_active:
        raise HTTPException(400, "Kho nhận không tồn tại, đã ngưng dùng hoặc là kho tổng")
    from app.modules.stock.warehouse_tree import purchase_receipt_block, purchase_receipt_message

    block = purchase_receipt_block(warehouse, access.warehouses.get)
    if block:
        from app.modules.catalog.warehouse_rules import warehouse_label

        #  L7, bản rà vòng 3 N11: *Kho vật lý › Kho con*
        raise HTTPException(400, purchase_receipt_message(block, warehouse_label(db, warehouse)))
    if warehouse.id not in {w.id for w in allowed_targets(access, view)}:
        #  Cả người ghi theo phạm vi: chỉ kho thường cùng công ty với đơn hoặc kho không ghi công ty (mục 6.3).
        raise HTTPException(400, f"Kho {warehouse.code} không thuộc kho bạn được giao hoặc khác công ty của đơn")
    if qty <= 0:
        raise HTTPException(400, "Số lượng nhận phải lớn hơn 0")
    if when > vn_today():
        raise HTTPException(400, "Ngày nhận không được ở tương lai")


def record_receipt(db: Session, user, po_id: int, data, *, corrects_doc_id: int | None = None) -> dict:
    """Ghi một lần nhận. Trả {delivery_id, doc_id, doc_no, posted, warnings, sync_errors}; lỗi chặn của hàm xác nhận: 400 kèm
    danh sách, phiếu nháp nằm lại (*Thử ghi lại sổ kho* xác nhận tiếp). `corrects_doc_id`: phiếu cũ đã hủy của *Sửa số nhận*."""
    from app.modules.purchase_order.delivery_service import recompute_effects
    from app.modules.purchase_order.edit_service import after_receipt_saved
    from app.modules.stock import serial_posting

    access = load_access(db, user)
    view = _lock_view(db, access, po_id)
    po = view.po
    item = next((it for it in view.items if it.id == data.po_item_id), None)
    if item is None:
        db.rollback()
        raise HTTPException(404, "Dòng hàng không thuộc đơn này")
    delivery = None
    if data.delivery_id:
        delivery = (db.query(PODelivery).filter(PODelivery.id == data.delivery_id).with_for_update().populate_existing().first())
        if delivery is None or delivery.po_item_id != item.id:
            db.rollback()
            raise HTTPException(404, "Lần giao không thuộc dòng hàng này")
    warehouse = db.query(Warehouse).filter(Warehouse.code == (data.warehouse_code or "").strip()).first()
    qty = _dec(data.qty)
    when = data.receipt_date or vn_today()
    try:
        warehouse, normal_sub = resolve_receipt_warehouse(db, access, warehouse, item, getattr(data, "condition", None))
        _check_receipt_input(db, access, view, item, delivery, warehouse, qty, when)
    except HTTPException:
        db.rollback()
        raise
    warnings = []
    if item.progress_status == PROG_NOT_ORDERED:
        warnings.append(not_ordered_text(item.product_code or ""))
    total = sum((_dec(d.received_qty) for d in view.deliveries.get(item.id, [])), ZERO) + qty
    if total > _dec(item.qty_order):
        warnings.append(f"Tổng nhận {_fmt(total)} vượt SL đặt {_fmt(_dec(item.qty_order))}")
    po_unit = po_receipt_sync.po_unit_of(item)
    from app.modules.stock.receipt_delta import find_non_stock_codes

    #  Mã phí, dịch vụ hoặc đã tắt *Hàng tồn kho*: không lập phiếu nhập (luật 4 sẽ chặn), ghi thẳng vào lần giao như kho chưa
    #  bật sổ (bản rà tích hợp Sản phẩm và Kho ngày 16/12/2026).
    non_stock = bool(find_non_stock_codes(db, {item.product_code or ""}))
    uses_ledger = warehouse.uses_stock_ledger and not non_stock
    plan = unit_plan(db, item, po_unit)
    factor = _dec(data.entry_factor) if data.entry_factor is not None else None
    pack = None
    if getattr(data, "entry_unit_id", None) is not None:
        if not uses_ledger:
            db.rollback()       # N14: không có phiếu kho thì không lưu được số kiện và quy cách
            raise HTTPException(400, "Kho chưa bật sổ kho: nhập thẳng số theo đơn vị ĐMH")
        try:
            pack = resolve_pack(db, item, po_unit, data.entry_unit_id, data.entry_qty, data.entry_factor, data.stock_qty,
                                data.qty_overridden)
        except HTTPException:
            db.rollback()
            raise
        if abs(pack.po_qty - qty) > Decimal("0.0005"):
            db.rollback()
            raise HTTPException(400, "Số theo đơn vị ĐMH không khớp số kiện và số vào kho: tải lại trang rồi ghi lại")
        factor = None
    elif not plan["needs_factor"]:
        #  Tab cũ còn mở (trước khi đổi luật đơn vị) gửi 10 Thùng kèm hệ số 24: nhận vào là ghi nhầm 10 Cái, nên bắt tải lại trang.
        known = _dec(plan["auto_factor"]) if plan["auto_factor"] is not None else None
        if factor is not None and factor != (known or 1):
            db.rollback()
            raise HTTPException(400, f"Số nhận tính theo {po_unit or 'đơn vị của dòng'}, không cần hệ số quy đổi: màn hình đang mở "
                                     "là bản cũ, hãy tải lại trang rồi ghi lại")
        factor = known
    elif uses_ledger and (factor is None or factor <= 0):
        db.rollback()
        raise HTTPException(400, f"Đơn vị ĐMH ({po_unit or 'trống'}) khác đơn vị tồn ({plan['stock_unit']}); nhập hệ số "
                                 f"1 {po_unit or 'đơn vị'} = ? {plan['stock_unit']}")
    stock_qty = pack.stock_qty if pack else (qty * factor if factor else qty)
    #  Nhập theo quy cách: lô và seri chia theo số vào kho (bản rà N15).
    part_total = stock_qty if pack else qty
    if max(total, _dec(delivery.received_qty if delivery is not None else 0) + qty, stock_qty) > MAX_QTY:
        db.rollback()
        raise HTTPException(400, QTY_TOO_LARGE)
    lots = list(getattr(data, "lots", None) or [])
    lot_total = sum((_dec(lot.qty) for lot in lots), ZERO)
    if lot_total > part_total:
        db.rollback()
        raise HTTPException(400, f"Tổng số các lô {_fmt(lot_total)} vượt số {'vào kho' if pack else 'nhận'} {_fmt(part_total)}")
    if lots and not uses_ledger:
        warnings.append("Kho chưa bật sổ hoặc mã không quản tồn: số lô không được lưu")
    try:
        serial_parts = _serial_parts(data, lots, part_total)
    except HTTPException:
        db.rollback()
        raise
    if any(serial_parts.values()) and not uses_ledger:
        warnings.append("Kho chưa bật sổ hoặc mã không quản tồn: số seri không được lưu")     # N4 hợp đồng seri
    fresh = delivery is None
    if fresh:
        normal = normal_sub or po_receipt_sync.normal_warehouse_of(db, warehouse)
        delivery = PODelivery(po_id=po.id, po_item_id=item.id, delivery_no=_next_delivery_no(db, item.id),
                              warehouse_code=(normal.code if normal else warehouse.code), ship_qty=0, received_qty=0,
                              created_source=int(DeliverySource.WAREHOUSE), created_by=user.id, updated_by=user.id)
        db.add(delivery)
        db.flush()
    if data.qc_result is not None:
        delivery.qc_result = data.qc_result
    delivery.updated_by = user.id

    if not uses_ledger:
        #  Mục 7.4: kho chưa bật sổ (hoặc mã không quản tồn), cộng thẳng vào lần giao; không bắt phần chênh (miễn ở bài dò mã).
        delivery.received_qty = _dec(delivery.received_qty) + qty
        text = when.isoformat()
        if not (delivery.received_date or "").strip() or text > delivery.received_date:
            delivery.received_date = text
        db.flush()
        recompute_effects(db, po, user.id)
        db.commit()
        after_receipt_saved(db, po, user.id)
        record(db, user.id, "purchase_order", po.id, "receive",
               f"Ghi lần nhận {_fmt(qty)} mã {item.product_code} lần giao {delivery.delivery_no}, kho {warehouse.code} "
               + ("(mã không quản tồn)" if non_stock else "(kho chưa bật sổ)"), doc_code=po.code,
               parent=(LOG_PARENT, delivery.id))
        return {"delivery_id": delivery.id, "doc_id": None, "doc_no": "", "posted": False, "warnings": warnings,
                "sync_errors": [], "stock_qty": None, "stock_unit": plan["stock_unit"]}

    delivery_id, delivery_no = delivery.id, delivery.delivery_no
    db.commit()                                     # bước 1 xong: lần giao mới, kết quả kiểm
    try:
        parts = _lot_parts(db, po, item, lots, part_total, user.id, serial_parts)  # bước 1b: lô, giao dịch ngắn riêng (08 mục 4, 5)
        doc = _create_receipt_doc(db, po, item, delivery, warehouse, qty, when, po_unit, factor,
                                  user.id, parts=parts, pack=pack)
    except Exception as exc:
        #  Bước 2 lỗi (đơn vị, lô, thương hiệu..., kể cả lỗi bất ngờ): gỡ lần giao rỗng vừa tạo ở bước 1 (biên bản rà 24/12
        #  N8, rà chéo 25/12 n7). Lô đã tạo ở bước 1b vẫn giữ: lô có trước phiếu, như màn web.
        db.rollback()
        if fresh:
            _drop_empty_delivery(db, delivery_id)
        if isinstance(exc, po_receipt_sync.SyncError):
            raise HTTPException(400, str(exc) + exc.hint) from None
        raise
    doc_id, doc_code = doc.id, doc.code
    db.commit()                                     # bước 2: phiếu nháp mã 2
    result = _post(db, doc_id, user.id)
    if result.errors:
        db.rollback()
        sync_errors = po_receipt_sync.sync_po(db, po.id, user.id)
        return {"delivery_id": delivery_id, "doc_id": doc_id, "doc_no": doc_code, "posted": False, "warnings": warnings,
                "errors": _issue_texts(db, user, doc_id, result.errors), "sync_errors": sync_errors,
                "stock_qty": float(stock_qty), "stock_unit": plan["stock_unit"]}
    if corrects_doc_id:
        serial_posting.carry_moved_serials(db, corrects_doc_id, doc_id, user.id)
    db.commit()                                     # bước 3: phiếu đã xác nhận, ĐMH đã cộng số
    _start_review(db, doc_id, user.id)
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
    after_receipt_saved(db, po, user.id)
    sync_errors = po_receipt_sync.sync_po(db, po_id, user.id)
    doc = db.query(StockDoc).filter(StockDoc.id == doc_id).first()
    counted = (f" ({_fmt(pack.entry_qty)} {pack.unit.name}, vào kho {_fmt(pack.stock_qty)} {pack.stock_unit})" if pack else "")
    record(db, user.id, "purchase_order", po_id, "receive",
           f"Ghi lần nhận {_fmt(qty)}{counted} mã {item.product_code} lần giao {delivery_no}, kho {warehouse.code}, phiếu "
           f"{doc.doc_no or doc.code}", doc_code=po.code, parent=(LOG_PARENT, delivery_id))
    return {"delivery_id": delivery_id, "doc_id": doc_id, "doc_no": doc.doc_no or doc.code, "posted": True,
            "stock_qty": float(stock_qty), "stock_unit": plan["stock_unit"],
            #  Câu trùng (vd chưa tới Đã đặt hàng báo cả ở đây lẫn ở luật 12 của phiếu) chỉ giữ một lần.
            "warnings": list(dict.fromkeys(warnings + _issue_texts(db, user, doc_id, result.warnings))),
            "sync_errors": sync_errors}


def _drop_empty_delivery(db: Session, delivery_id: int) -> None:
    """Lần giao ngoài kế hoạch vừa tạo ở bước 1 mà bước 2 không lập được phiếu (vd ĐMH ghi đơn vị đóng gói, mã chưa có đơn vị
    tồn): gỡ đi để mỗi lần bấm thử không để lại một lần giao rỗng (Agent 4 kiểm dev 24/12). Chỉ gỡ khi vẫn còn trống: số nhận 0,
    không phiếu kho nào trỏ tới."""
    from app.modules.purchase_order.delivery_service import _cleanup_delivery

    d = db.query(PODelivery).filter(PODelivery.id == delivery_id).first()
    linked = db.query(StockDocLine.id).filter(StockDocLine.source_line_id == delivery_id).first()
    if d is None or _dec(d.received_qty) != 0 or linked is not None:
        return
    _cleanup_delivery(db, delivery_id)
    db.delete(d)
    db.commit()


def _issue_texts(db: Session, user, doc_id: int, issues) -> list[str]:
    """Rà lượt 4 N2: câu thiếu tồn của kho ngoài phạm vi `stock.read` của người bấm đổi sang câu không số."""
    from app.modules.stock import scope_guard

    if not any(i.masked_message for i in issues):
        return [i.message for i in issues]
    company_id = db.query(StockDoc.company_id).filter(StockDoc.id == doc_id).scalar()
    return scope_guard.stock_issue_texts(db, user, company_id, issues)


def _start_review(db: Session, doc_id: int, actor_id: int) -> None:
    """bao-CR-810 phase-02 mục 12.2 (bản rà duyệt N1): lần nhận xác nhận ở màn Nhận hàng cũng mở phiên duyệt, sau commit, lỗi chỉ
    ghi log; người nộp là người ghi lần nhận."""
    from app.modules.stock import approval_bridge

    approval_bridge.start_review(db, doc_id, actor_id)


def _post(db: Session, doc_id: int, actor_id: int):
    from app.modules.stock import posting_service

    return posting_service.post_stock_doc(db, doc_id, actor_id, acknowledged=True, enforce_maker_checker=False, may_backdate=True)


def _is_named(lot) -> bool:
    from app.modules.stock import lot_service

    return bool(lot_service.normalize_lot_no(lot.lot_no) or getattr(lot, "_lot_id", None))


def _serial_parts(data, lots: list, qty: Decimal) -> dict[int | None, list[str]]:
    """Seri của lần nhận theo phần (hợp đồng seri mục 2): khóa là thứ tự của lô có số trong `lots`, `None` là phần không lô
    (seri cấp lần nhận cộng seri của các lô để trống số lô). Chuẩn hóa, kiểm trần 80 ký tự, 5.000 số một phần, 20.000 số một lần
    nhận (P5). Phần không lô không còn số mà vẫn có seri: 400, để seri không mất lặng lẽ."""
    from app.modules.stock import serial_service

    named = [lot for lot in lots if _is_named(lot)]
    out: dict[int | None, list[str]] = {}
    for index, lot in enumerate(named):
        out[index] = serial_service.clean_line_serials(lot.serial_nos, f"Lô {lot.lot_no}".strip())
    loose = list(getattr(data, "serial_nos", None) or [])
    for lot in lots:
        if not _is_named(lot):
            loose.extend(lot.serial_nos or [])
    out[None] = serial_service.clean_line_serials(loose, "Phần không lô")
    total = sum(len(v) for v in out.values())
    if total > serial_service.MAX_SERIALS_PER_DOC:
        raise HTTPException(422, f"Lần nhận có {total} số seri, quá {serial_service.MAX_SERIALS_PER_DOC} số một lần nhận")
    if out[None] and named and qty - sum((_dec(lot.qty) for lot in named), ZERO) <= 0:
        raise HTTPException(400, "Lần nhận không còn phần không lô: ghi seri vào từng lô")
    return out


def _lot_parts(db: Session, po, item, lots: list, qty: Decimal, actor_id: int,
               serial_parts: dict[int | None, list[str]] | None = None) -> list[tuple[int | None, Decimal, list[str]]]:
    """Chia lần nhận theo lô (08 mục 5): mỗi lô có số là một phần, số lô trống và phần chưa gán lô gộp thành một phần không lô
    đứng cuối. Lô tạo bằng `ensure_lots` (TỰ COMMIT, giao dịch ngắn riêng). Nơi làm ra lô là nhà cung cấp của ĐMH. Mỗi phần mang
    seri của nó (`serial_parts`, khóa như `_serial_parts`)."""
    from app.modules.stock import lot_service
    from app.modules.supplier.model import Supplier

    serial_parts = serial_parts or {}
    named = [lot for lot in lots if _is_named(lot)]
    #  Lô máy đã biết id (sửa số nhận chép từ dòng cũ) dùng thẳng: nơi làm ra của lô có thể đã sửa ở KB05 (R4).
    ids = {i: lot._lot_id for i, lot in enumerate(named) if getattr(lot, "_lot_id", None)}
    fresh = [lot for i, lot in enumerate(named) if i not in ids]
    product = db.query(Product).filter(Product.code == item.product_code).first() if fresh else None
    found = iter([])
    if product is not None:
        supplier_id = (db.query(Supplier.id).filter(Supplier.code == po.supplier_code).scalar()
                       if po.supplier_code else None)
        found = iter(lot_service.ensure_lots(db, product, supplier_id, [
            {"lot_no": lot.lot_no, "mfg_date": lot.mfg_date, "exp_date": lot.exp_date} for lot in fresh], actor_id))
    parts: list[tuple[int | None, Decimal, list[str]]] = []
    loose = list(serial_parts.get(None, []))
    for i, lot in enumerate(named):
        lot_id = ids.get(i) or next((row.id for row in found), None)
        if lot_id is not None:
            parts.append((lot_id, _dec(lot.qty), serial_parts.get(i, [])))
        else:
            loose.extend(serial_parts.get(i, []))      # lô không tạo được: hàng và seri vào phần không lô
    rest = qty - sum((part for _, part, _ in parts), ZERO)
    if rest > 0 or not parts:
        parts.append((None, rest, loose))
    return parts


def _create_receipt_doc(db: Session, po, item, delivery, warehouse: Warehouse, qty: Decimal, when: date, po_unit: str,
                        factor: Decimal | None, actor_id: int, *,
                        parts: list[tuple[int | None, Decimal, list[str]]] | None = None, pack: Pack | None = None) -> StockDoc:
    """Phiếu nháp *Nhập mua* mã 2: mỗi lô một dòng (`parts`: lô, số theo đơn vị ĐMH; trống là một dòng không lô), mọi dòng trỏ
    cùng lần giao, kho nhận đã chọn, tình trạng thường, KHÔNG giá (mục 7.1 bước 2; thiết kế lô 08 mục 5)."""
    from app.modules.stock import doc_service
    from app.modules.stock.reason_seed import REASON_PURCHASE
    from app.modules.supplier.model import Supplier

    product = db.query(Product).filter(Product.code == item.product_code).first()
    if product is None:
        raise po_receipt_sync.SyncError(f"Không tìm thấy mã {item.product_code} trong danh mục mã hàng")
    company_id = int(po.company_id or 0) or int(warehouse.company_id or 0)
    if not company_id:
        raise po_receipt_sync.SyncError(po_receipt_sync.NO_COMPANY)
    if pack is not None:
        #  Theo quy cách: `parts` theo số vào kho, số kiện chia theo tỷ lệ, dòng cuối lấy phần dư (N15). Gửi kèm cờ sửa tay để
        #  phiếu giữ đúng số vào kho từng dòng thay vì nhân lại.
        base = {"entry_unit_id": pack.unit.id, "entry_factor": pack.factor or None, "qty_overridden": True}
    elif factor is not None:
        unit_row = _po_unit_row(db, po_unit)
        if unit_row is None:
            raise po_receipt_sync.SyncError(f"Đơn vị trên ĐMH ({po_unit or 'trống'}) không có trong danh mục đơn vị: nhờ người quản "
                                            "lý danh mục Đơn vị tính thêm, rồi ghi lại lần nhận")
        po_receipt_sync.ensure_stock_unit(db, product, po_unit, actor_id, po.code)
        base = {"entry_unit_id": unit_row.id, "entry_factor": factor}
    else:
        if po_receipt_sync.ensure_stock_unit(db, product, po_unit, actor_id, po.code) is None:
            from app.modules.stock.unit_suggest import RETRY_RECORD

            raise po_receipt_sync.SyncError(po_receipt_sync.missing_unit_catalog_message(product.code, po_unit, RETRY_RECORD))
        base = {}
    base.update({"product_id": product.id, "brand_id": po_receipt_sync._brand_for(db, product, warehouse.id), "condition": 1,
                 "source_line_id": delivery.id})
    lines = []
    parts = parts or [(None, pack.stock_qty if pack else qty, [])]
    from app.modules.stock.pack_spec import split_entry_qty

    entries = split_entry_qty(pack.entry_qty, [part for _, part, _ in parts]) if pack else []
    for index, (lot_id, part, serials) in enumerate(parts):
        if pack is not None:
            line = {**base, "qty": part, "entry_qty": entries[index], "lot_id": lot_id, "serial_nos": serials}
        else:
            line = {**base, ("entry_qty" if factor is not None else "qty"): part, "lot_id": lot_id, "serial_nos": serials}
        if lot_id is not None:
            line["lot_source"] = int(LotSource.USER)
        lines.append(line)
    reason_id = db.query(StockReason.id).filter(StockReason.code == REASON_PURCHASE).scalar()
    if not reason_id:
        raise po_receipt_sync.SyncError(f"Hệ thống thiếu loại nhập xuất {REASON_PURCHASE}; báo quản trị hệ thống")
    partner_id = db.query(Supplier.id).filter(Supplier.code == po.supplier_code).scalar() if po.supplier_code else None
    data = {"doc_type": int(StockDocType.RECEIPT), "company_id": company_id, "warehouse_id": warehouse.id, "doc_date": when,
            "reason_id": reason_id, "partner_id": partner_id, "source_type": int(StockSourceType.PURCHASE_ORDER),
            "source_id": po.id, "source_code": (po.code or "")[:50], "po_sync_mode": int(PoSyncMode.RECEIVING),
            "note": f"Thủ kho ghi lần nhận ĐMH {po.code} lần giao {delivery.delivery_no}"[:500], "lines": lines}
    return doc_service.create_doc(db, data, actor_id)


# ── Hủy lần nhận, sửa và xóa lần giao, thử ghi lại, bỏ qua ───────────────────────────────────────────

def _receipt_doc(db: Session, doc_id: int) -> StockDoc:
    doc = db.query(StockDoc).filter(StockDoc.id == doc_id).first()
    if (doc is None or int(doc.source_type or 0) != int(StockSourceType.PURCHASE_ORDER) or doc.reverses_doc_id
            or int(doc.po_sync_mode or 0) not in (int(PoSyncMode.STOCK_SCREEN), int(PoSyncMode.RECEIVING))
            or int(doc.doc_type) != int(StockDocType.RECEIPT)):
        raise HTTPException(404, "Không tìm thấy lần nhận")
    return doc


def cancel_receipt(db: Session, user, doc_id: int, reason: str) -> dict:
    """Hủy lần nhận: phiếu nhập mã 1 hoặc 2 của kho mình (hoặc đơn trong phạm vi ghi); ĐMH trừ lại cùng giao dịch. Trả
    {doc_id, reversal_no, warnings}: `warnings` nêu seri đã đi tiếp bằng phiếu sau (V5)."""
    from app.modules.stock import posting_service

    reason = (reason or "").strip()
    if not reason:
        raise HTTPException(400, "Hủy lần nhận phải ghi lý do")
    doc = _receipt_doc(db, doc_id)
    access = load_access(db, user)
    view = _lock_view(db, access, int(doc.source_id or 0))
    doc = _receipt_doc(db, doc_id)
    if not view.can_write_any:
        db.rollback()
        raise HTTPException(403, "Bạn chỉ có quyền xem")
    if view.po_reasons:          # đơn hoàn thành, chưa duyệt, đang khóa vì YCMH trả về (duoc-CR-803): không trừ ĐMH
        db.rollback()
        raise HTTPException(400, view.po_reasons[0])
    if not view.scope_write and doc.warehouse_id not in view.mine:
        db.rollback()
        raise HTTPException(400, "Lần nhận này ở kho không thuộc kho bạn được giao")
    if int(doc.status) != int(StockDocStatus.POSTED):
        db.rollback()
        raise HTTPException(400, "Chỉ hủy được lần nhận đã xác nhận và chưa bị hủy")
    code, po_id = doc.doc_no or doc.code, int(doc.source_id)
    delivery_id = (db.query(StockDocLine.source_line_id).filter(StockDocLine.doc_id == doc_id)
                   .order_by(StockDocLine.line_no, StockDocLine.id).limit(1).scalar() or 0)
    db.commit()
    result = posting_service.cancel_stock_doc(db, doc_id, user.id, reason)
    if not result.posted:
        db.rollback()
        raise HTTPException(400, _issue_texts(db, user, doc_id, result.errors[:1])[0] if result.errors else "Không hủy được lần nhận")
    reversal_no = result.doc.doc_no
    warnings = _issue_texts(db, user, doc_id, result.warnings)
    db.commit()
    #  bao-CR-810 phase-02 mục 12.4 (bản rà duyệt C1): hủy lần nhận thì phiên đang chạy của phiếu đóng bằng hàm hệ thống.
    from app.modules.stock import approval_bridge

    approval_bridge.close_review(db, doc_id, reason, user.id)
    po_receipt_sync.after_doc_saved(db, {po_id}, user.id)
    record(db, user.id, "purchase_order", po_id, "receive", f"Hủy lần nhận phiếu {code} bằng phiếu hủy {reversal_no}: {reason}",
           parent=(LOG_PARENT, int(delivery_id)))
    return {"doc_id": doc_id, "reversal_no": reversal_no, "warnings": list(dict.fromkeys(warnings))}


def correct_receipt(db: Session, user, doc_id: int, qty, reason: str, lots=None, pack: dict | None = None) -> dict:
    """Sửa số nhận (A1 giao 19/12): hủy phiếu nhập cũ rồi ghi lần nhận mới cùng lần giao, kho, ngày, hệ số. Dùng lại đúng hai
    đường hủy và ghi lần nhận nên ĐMH trừ rồi cộng theo luật đồng bộ sẵn có, không thêm luật mới. Hai bước là hai giao dịch: mọi
    điều kiện ghi được kiểm trước khi hủy; hủy xong mà ghi hỏng thì báo rõ lần cũ đã hủy để người dùng ghi lại.

    Lô (thiết kế 08 mục 5): phiếu một dòng sửa bằng `qty`, lô của dòng chép sang lần ghi mới. Phiếu nhiều dòng (nhiều lô, mọi dòng
    cùng lần giao) phải gửi `lots` = [{line_id, qty}]: số mới từng dòng, 0 là bỏ dòng, dòng không gửi giữ nguyên.

    Quy cách (hợp đồng API quy đổi đợt 2 mục 3, bản rà N5): `pack` là bộ trường quy cách gửi lên, khóa `set` cho biết có gửi
    `entry_unit_id` không. Gửi đơn vị đếm: ghi lại đúng bộ số đó, `lots[].qty` theo đơn vị tồn. Gửi null: bỏ quy cách. Không gửi mà
    phiếu cũ theo quy cách: giữ đơn vị đếm và quy cách cũ; đơn theo đơn vị đếm thì số vào kho theo tỷ lệ thật của phiếu cũ.
    """
    from app.modules.stock import serial_service
    from app.modules.stock.model import StockLot

    from .receiving_schema import ReceiptIn, ReceiptLotIn

    reason = (reason or "").strip()
    if not reason:
        raise HTTPException(400, "Sửa số nhận phải ghi lý do")
    doc = _receipt_doc(db, doc_id)
    if int(doc.status) != int(StockDocStatus.POSTED):
        raise HTTPException(400, "Chỉ sửa được lần nhận đã xác nhận và chưa bị hủy")
    lines = (db.query(StockDocLine).filter(StockDocLine.doc_id == doc_id)
             .order_by(StockDocLine.line_no, StockDocLine.id).all())
    if not lines or not lines[0].source_line_id or any(ln.source_line_id != lines[0].source_line_id for ln in lines):
        raise HTTPException(400, "Phiếu này có dòng không trỏ cùng một lần giao nên không sửa số ở đây được: hủy phiếu ở màn Phiếu kho rồi ghi lần nhận mới")
    line = lines[0]
    delivery = db.query(PODelivery).filter(PODelivery.id == line.source_line_id).first()
    item = db.query(POItem).filter(POItem.id == delivery.po_item_id).first() if delivery else None
    warehouse = db.query(Warehouse).filter(Warehouse.id == doc.warehouse_id).first()
    if delivery is None or item is None or warehouse is None:
        raise HTTPException(400, "Lần giao của phiếu này không còn nên không sửa số ở đây được: hủy phiếu ở màn Phiếu kho")
    po_unit = po_receipt_sync.po_unit_of(item)
    units = po_receipt_sync._units_by_id(db, {u for ln in lines for u in (ln.unit_id, ln.entry_unit_id)})
    olds = {ln.id: po_receipt_sync.line_qty_in_po_unit(ln, None, po_unit, units) for ln in lines}
    if any(v is None for v in olds.values()):
        raise HTTPException(400, "Không đổi được số của phiếu sang đơn vị ĐMH nên không sửa số ở đây được: hủy phiếu ở màn Phiếu kho rồi ghi lần nhận mới")
    pack = pack or {}
    #  Hộp bản cũ (không gửi entry_unit_id) chỉ giữ quy cách khi phiếu cũ đếm theo đúng đơn vị ĐMH (10 Thùng của đơn Thùng). Phiếu
    #  cũ ghi theo đơn vị khác (3 Kiện × 100 của đơn 300 Cái, lỗi trước đợt 1) thì ghi lại kiểu nhập thẳng như đợt 1.
    old_pack = all(ln.entry_unit_id and ln.entry_qty is not None and units.get(ln.entry_unit_id) is not None
                   and po_receipt_sync._same(units[ln.entry_unit_id].name, po_unit) for ln in lines)
    if pack.get("set"):
        mode = "pack" if pack.get("entry_unit_id") else "direct"
    else:
        mode = "keep" if old_pack else "direct"
    if mode == "keep" and len(lines) > 1:
        #  Biên bản rà lượt 2 N2-1: số đơn vị đếm của từng lô (4,798 Thùng) nhân tỷ lệ ra số lẻ ở cả đơn lẫn kho. Lần nhận nhiều lô
        #  theo quy cách chỉ sửa theo đơn vị tồn, gửi đủ bộ quy cách.
        raise HTTPException(400, "Lần nhận nhiều lô theo quy cách sửa theo đơn vị tồn: tải lại trang rồi sửa lại")
    if lots is None and len(lines) > 1:
        raise HTTPException(400, "Lần nhận có nhiều lô: sửa số từng lô")
    rows = {}
    for row in lots or []:
        line_id = row["line_id"] if isinstance(row, dict) else row.line_id
        if line_id not in olds:
            raise HTTPException(400, "Dòng không thuộc lần nhận này")
        rows[line_id] = _dec(row["qty"] if isinstance(row, dict) else row.qty)
    old = sum(olds.values(), ZERO)
    stock_news: dict[int, Decimal] | None = None      # số vào kho từng dòng khi ghi lại theo quy cách
    if mode == "pack":
        stock_news = {ln.id: abs(_dec(ln.qty)) for ln in lines}
        if lots is not None:
            stock_news.update(rows)                 # nhiều lô theo quy cách: số từng lô theo đơn vị tồn
            stock_total = sum(stock_news.values(), ZERO)
            if pack.get("stock_qty") is not None and abs(_dec(pack["stock_qty"]) - stock_total) > Decimal("0.0005"):
                raise HTTPException(400, "Số vào kho không khớp tổng các lô")
            overridden, stock_qty = True, stock_total
        else:
            overridden, stock_qty = bool(pack.get("qty_overridden")), pack.get("stock_qty")
        new_pack = resolve_pack(db, item, po_unit, pack["entry_unit_id"], pack.get("entry_qty"), pack.get("entry_factor"),
                                stock_qty, overridden)
        if lots is None:
            stock_news = {line.id: new_pack.stock_qty}
        if qty is not None and abs(_dec(qty) - new_pack.po_qty) > Decimal("0.0005"):
            raise HTTPException(400, "Số theo đơn vị ĐMH không khớp số kiện và số vào kho: tải lại trang rồi ghi lại")
        news, qty = None, new_pack.po_qty
        unchanged = (abs(qty - old) < Decimal("0.0005") and new_pack.unit.id == line.entry_unit_id
                     and _dec(line.entry_factor) == new_pack.factor
                     and new_pack.entry_qty == sum((_dec(ln.entry_qty) for ln in lines if ln.entry_qty is not None), ZERO)
                     and all(abs(stock_news[ln.id] - abs(_dec(ln.qty))) < Decimal("0.0005") for ln in lines))
    else:
        if lots is None:
            if qty is None:
                raise HTTPException(400, "Thiếu số mới")
            news = {line.id: _dec(qty)}
        else:
            news = {**olds, **rows}
        qty = sum(news.values(), ZERO)
        unchanged = all(abs(news[k] - olds[k]) < Decimal("0.0005") for k in olds)
        if mode == "keep":
            #  Số mới theo đơn vị đếm; số vào kho theo tỷ lệ thật của từng dòng cũ (238 / 10 × 9 = 214,2).
            stock_news = {}
            for ln in lines:
                ratio = abs(_dec(ln.qty)) / abs(_dec(ln.entry_qty)) if _dec(ln.entry_qty) else _dec(ln.entry_factor)
                stock_news[ln.id] = (news[ln.id] * ratio).quantize(Decimal("0.001"))
            factor_old = _dec(line.entry_factor)
            new_pack = resolve_pack(db, item, po_unit, line.entry_unit_id, qty, factor_old if factor_old > 0 else None,
                                    sum(stock_news.values(), ZERO), True)
    if unchanged:
        raise HTTPException(400, "Số mới bằng số đang ghi")
    if qty <= 0:
        raise HTTPException(400, "Số mới phải lớn hơn 0; muốn bỏ cả lần nhận thì bấm Hủy lần nhận")
    lot_rows = {r.id: r for r in db.query(StockLot).filter(StockLot.id.in_({ln.lot_id for ln in lines if ln.lot_id})).all()}
    #  Seri chép sang lần ghi mới theo từng dòng (hợp đồng seri mục 2, N2): dòng ghi 0 thì seri của dòng đó không chép.
    #  Seri đã xuất hay chuyển đi sau lần nhận thì cũng không chép, chép là chúng lại *Trong kho*; phiếu mới xác nhận xong thì
    #  `carry_moved_serials` nối vào mà không đổi chỗ đứng.
    moved = serial_service.moved_on_serials(db, doc_id)
    serials = {line_id: [s for s in values if serial_service.serial_key(s) not in moved]
               for line_id, values in serial_service.serials_by_line(db, [ln.id for ln in lines]).items()}
    new_lots, loose = [], []
    parts_of = stock_news if stock_news is not None else news
    for ln in lines:
        if parts_of[ln.id] <= 0:
            continue
        if ln.lot_id in lot_rows:
            part = ReceiptLotIn(lot_no=lot_rows[ln.lot_id].lot_no, qty=parts_of[ln.id], serial_nos=serials.get(ln.id) or None)
            part._lot_id = ln.lot_id          # giữ đúng lô cũ, không tìm lại theo số lô + NCC (R4)
            new_lots.append(part)
        else:
            loose.extend(serials.get(ln.id, []))
    #  Hệ số của phiếu cũ chỉ gửi lại khi giờ vẫn phải hỏi: gửi thừa thì lần ghi mới bị từ chối SAU khi phiếu cũ đã hủy.
    factor = (_dec(line.entry_factor) if line.entry_unit_id and line.entry_factor
              and unit_plan(db, item, po_unit)["needs_factor"] else None) if stock_news is None else None
    when = doc.doc_date
    po_id, code, delivery_id, delivery_no = int(doc.source_id), doc.doc_no or doc.code, delivery.id, delivery.delivery_no
    #  Kiểm trước khi hủy: lần giao còn ghi được, kho còn nhận được, số hợp lệ. Không khóa: hai đường bên dưới tự khóa lại.
    access = load_access(db, user)
    view = build_view(db, access, get_visible_po(db, access, po_id))
    try:
        if not view.can_write_any:
            raise HTTPException(403, "Bạn chỉ có quyền xem")
        _check_receipt_input(db, access, view, item, delivery, warehouse, qty, when)
        if qty > MAX_QTY:
            raise HTTPException(400, QTY_TOO_LARGE)
    except HTTPException:
        db.rollback()
        raise
    db.rollback()
    cancelled = cancel_receipt(db, user, doc_id, f"Sửa số nhận {_fmt(old)} thành {_fmt(qty)}: {reason}"[:255])
    extra = {}
    if stock_news is not None:
        extra = {"entry_unit_id": new_pack.unit.id, "entry_qty": new_pack.entry_qty, "entry_factor": new_pack.factor or None,
                 "stock_qty": new_pack.stock_qty, "qty_overridden": True}
    data = ReceiptIn(delivery_id=delivery_id, po_item_id=item.id, warehouse_code=warehouse.code, qty=qty, receipt_date=when,
                     entry_factor=factor if stock_news is None else extra.pop("entry_factor"), lots=new_lots or None,
                     serial_nos=loose or None, **extra)
    try:
        result = record_receipt(db, user, po_id, data, corrects_doc_id=doc_id)
    except HTTPException as exc:
        raise HTTPException(400, f"Đã hủy lần nhận {code} nhưng chưa ghi được số mới: {exc.detail}. Ghi lại lần nhận cho "
                                 f"lần giao {delivery_no}") from None
    record(db, user.id, "purchase_order", po_id, "receive",
           f"Sửa số nhận phiếu {code}: {_fmt(old)} thành {_fmt(qty)} {po_unit}, phiếu mới {result['doc_no']} (lý do: {reason})",
           parent=(LOG_PARENT, delivery_id))
    return {**result, "cancelled_doc_no": code, "reversal_no": cancelled["reversal_no"]}


#  Nhật ký màn thủ kho ghi ở ĐMH (`purchase_order`, hành động `receive`) và gắn cha là lần giao, để đọc lại theo từng lần giao.
LOG_PARENT = "po_delivery"
CHANGE_LABELS = {"qc_result": "kiểm lúc giao", "received_qty": "số nhận", "received_date": "ngày nhận"}
DELIVERY_LOG_LIMIT = 200


def delivery_log(db: Session, user, delivery_id: int) -> dict:
    """Nhật ký một lần giao ở màn thủ kho: ghi lần nhận, hủy lần nhận, sửa kết quả kiểm, bỏ qua phần chờ; mới nhất trước.

    Dòng ghi từ 19/12/2026 gắn cha `po_delivery`; dòng cũ hơn (không gắn cha) nhận theo câu *lần giao N mã X* hoặc *Hủy lần nhận
    phiếu <số phiếu của lần giao>*. Không thấy lần giao (đơn ngoài phạm vi, thủ kho kho khác): 404."""
    from app.core.audit import resolve_actor
    from app.modules.audit.model import AuditLog

    d = db.query(PODelivery).filter(PODelivery.id == delivery_id).first()
    if d is None:
        raise HTTPException(404, "Không tìm thấy lần giao")
    access = load_access(db, user)
    po = get_visible_po(db, access, int(d.po_id))
    view = build_view(db, access, po)
    item = next((it for it in view.items if it.id == d.po_item_id), None)
    if item is None or not view.delivery_visible(d, item):
        raise HTTPException(404, "Không tìm thấy lần giao")
    legacy = [AuditLog.message.like(f"%lần giao {d.delivery_no} mã {item.product_code}%")]
    for receipt in view.summary.get(d.id, {}).get("receipts", []):
        if receipt.get("doc_no"):
            legacy.append(AuditLog.message.like(f"Hủy lần nhận phiếu {receipt['doc_no']} %"))
    rows = (db.query(AuditLog)
            .filter(AuditLog.entity == "purchase_order", AuditLog.entity_id == po.id, AuditLog.action == "receive",
                    or_(and_(AuditLog.parent_entity == LOG_PARENT, AuditLog.parent_id == d.id),
                        and_(AuditLog.parent_id == 0, or_(*legacy))))
            .order_by(AuditLog.id.desc()).limit(DELIVERY_LOG_LIMIT).all())
    return {"items": [{"id": r.id, "at": r.created_at, "by": resolve_actor(db, r.created_by), "message": r.message or ""}
                      for r in rows]}


def _delivery_for_write(db: Session, user, delivery_id: int) -> tuple[PoView, PODelivery, POItem]:
    d = db.query(PODelivery).filter(PODelivery.id == delivery_id).first()
    if d is None:
        raise HTTPException(404, "Không tìm thấy lần giao")
    access = load_access(db, user)
    view = _lock_view(db, access, int(d.po_id))
    d = db.query(PODelivery).filter(PODelivery.id == delivery_id).with_for_update().populate_existing().first()
    item = next((it for it in view.items if d is not None and it.id == d.po_item_id), None)
    if d is None or item is None or not view.delivery_visible(d, item):
        db.rollback()
        raise HTTPException(404, "Không tìm thấy lần giao")
    reasons = view.delivery_reasons(d, item)
    if reasons:
        db.rollback()
        raise HTTPException(400, reasons[0])
    return view, d, item


def _received_minus_counted(d: PODelivery, info: dict) -> Decimal:
    """Đã nhận trên ĐMH − (Sổ kho + Chờ ghi + Trước bật sổ + Đã bỏ qua) của một lần giao, theo đơn vị ĐMH."""
    counted = sum((_dec(info.get(k, 0)) for k in ("stock_qty", "pending_qty", "before_ledger_qty", "skipped_qty")), ZERO)
    return (_dec(info.get("po_received_qty", d.received_qty)) - counted).quantize(Decimal("0.001"))


def mismatch_hint(db: Session, d: PODelivery, item: POItem, info: dict, gap: Decimal, reasons: list[str]) -> str:
    """Chữ rê chuột của nhãn *Lệch* (L8-11, A1 chốt 25/12): lệch bao nhiêu, vì sao, làm gì. Rỗng khi lần giao không lệch.
    `gap` là phần nút *Ghi vào sổ kho* ghi được (0 khi không ghi được), `reasons` là lý do lần giao không ghi được."""
    from app.modules.catalog.warehouse_rules import warehouse_label
    from app.modules.stock.receipt_delta import find_non_stock_codes
    from app.modules.stock.warehouse_tree import is_physical_site, is_total_warehouse, po_stock_bin

    if not info.get("is_mismatch"):
        return ""
    diff = _received_minus_counted(d, info)
    amount = f"{_fmt(abs(diff))} {item.unit or ''}".strip()
    if diff < 0:
        return (f"Sổ kho nhiều hơn số đã nhận trên đơn {amount}: xem các lần nhận của lần giao này, lần nhận thừa thì hủy; số "
                "trên đơn thiếu thì Thu mua sửa số nhận trên đơn")
    head = f"Đơn đã nhận nhiều hơn sổ kho {amount}, phần này chưa vào sổ kho"
    if gap > 0:
        return f"{head}: bấm Ghi vào sổ kho để ghi bù"
    code = (d.warehouse_code or "").strip() or (item.warehouse_code or "").strip()
    found = db.query(Warehouse).filter(Warehouse.code == code).first() if code else None
    target = po_stock_bin(db, found)
    if found is None:
        why = f"vì không tìm thấy kho {code or '(trống)'} của lần giao: Thu mua sửa kho của lần giao trên đơn"
    elif is_total_warehouse(found):
        why = ("vì lần giao ghi Kho tổng, nơi chỉ cộng số, không giữ hàng: Thu mua đổi kho của lần giao trên đơn sang một kho "
               "vật lý hoặc một ngăn")
    elif is_physical_site(target):
        why = (f"vì {warehouse_label(db, target)} chưa có ngăn Dùng được: người quản lý kho thêm ngăn ở màn Danh mục kho rồi "
               "bấm Ghi vào sổ kho")
    elif target is not None and target.is_group:
        why = "vì lần giao ghi kho nhóm: Thu mua đổi kho của lần giao trên đơn sang một kho vật lý hoặc một ngăn"
    elif target is not None and not target.uses_stock_ledger:
        why = f"vì kho {warehouse_label(db, target)} chưa bật sổ kho"
    elif find_non_stock_codes(db, {item.product_code or ""}):
        why = f"vì mã {item.product_code} không quản tồn"
    elif reasons:
        why = f"; chưa ghi bù được: {reasons[0]}"
        return f"{head}{why}"
    else:
        return head
    return f"{head} {why}"


def stock_gap(db: Session, d: PODelivery, item: POItem, info: dict) -> tuple[Decimal, Warehouse | None]:
    """Phần ĐMH đã nhận mà sổ kho chưa có của một lần giao: Đã nhận − (Sổ kho + Chờ ghi + Trước bật sổ + Đã bỏ qua), theo đơn vị
    ĐMH; chỉ tính khi kho hiệu lực đã bật sổ và mã có quản tồn. `info` là `view.summary[d.id]`. Trả (phần lệch, kho con nhận)."""
    from app.modules.stock.receipt_delta import find_non_stock_codes
    from app.modules.stock.warehouse_tree import po_stock_bin

    gap = _received_minus_counted(d, info)
    if gap <= 0:
        return ZERO, None
    code = (d.warehouse_code or "").strip() or (item.warehouse_code or "").strip()
    #  Kho vật lý ghi trên ĐMH: ngăn Dùng được của nó (Q-I2), cùng luật bắt phần chênh, để nút gỡ được phần nhận trước khi sửa.
    warehouse = po_stock_bin(db, db.query(Warehouse).filter(Warehouse.code == code).first()) if code else None
    if warehouse is None or not warehouse.uses_stock_ledger or warehouse.is_group:
        return ZERO, None
    if find_non_stock_codes(db, {item.product_code or ""}):
        return ZERO, None
    return gap, warehouse


def fill_stock_gap(db: Session, user, delivery_id: int, qty) -> dict:
    """*Ghi vào sổ kho* (A1 chốt 19/12, phương án A): lập dòng phần chênh ĐMH → sổ kho (nguyên nhân 7) rồi chạy đồng bộ sẵn có;
    máy sinh phiếu nhập *Từ ĐMH* (mã 3), loại phiếu này KHÔNG cộng ngược vào ĐMH nên Đã nhận giữ nguyên. Số ghi trong khoảng
    (0, phần lệch]. Đồng bộ hỏng thì dòng nằm lại ở *Chờ ghi*, có lỗi và nút *Thử ghi lại*."""
    from app.core.stock_codes import ReceiptDeltaCause, ReceiptDeltaDirection
    from app.modules.stock.receipt_delta import _parse_date
    from app.modules.stock.warehouse_tree import purchase_receipt_block, purchase_receipt_message

    view, d, item = _delivery_for_write(db, user, delivery_id)
    gap, warehouse = stock_gap(db, d, item, view.summary.get(d.id, {}))
    qty = _dec(qty)
    try:
        if gap <= 0 or warehouse is None:
            raise HTTPException(400, "Lần giao này không có phần đã nhận mà sổ kho chưa có (hoặc kho chưa bật sổ)")
        if qty <= 0 or qty > gap:
            raise HTTPException(400, f"Số ghi vào sổ kho phải lớn hơn 0 và không vượt {_fmt(gap)}")
        block = purchase_receipt_block(warehouse, lambda wid: db.get(Warehouse, wid))
        if block:
            from app.modules.catalog.warehouse_rules import warehouse_label

            raise HTTPException(400, purchase_receipt_message(block, warehouse_label(db, warehouse)))
    except HTTPException:
        db.rollback()
        raise
    po_id, po_code, no, unit = int(d.po_id), view.po.code, d.delivery_no, po_receipt_sync.po_unit_of(item)
    received_date = _parse_date(d.received_date) if (d.received_date or "").strip() else vn_today()
    db.add(PoReceiptDelta(
        direction=int(ReceiptDeltaDirection.PO_TO_STOCK), po_id=po_id, po_item_id=item.id, delivery_id=d.id,
        delivery_no=int(no or 0), product_code=(item.product_code or "")[:50], warehouse_code=warehouse.code[:50],
        receipt_date=received_date, qty_delta=qty, cause=int(ReceiptDeltaCause.KEEPER_FILL),
        state=int(ReceiptDeltaState.PENDING), created_by=user.id, updated_by=user.id))
    db.commit()
    sync_errors = po_receipt_sync.sync_po(db, po_id, user.id)
    record(db, user.id, "purchase_order", po_id, "receive",
           f"Ghi vào sổ kho {_fmt(qty)} {unit} của lần giao {no} mã {item.product_code}, kho {warehouse.code}"
           + (" (chưa ghi được, nằm ở Chờ ghi)" if sync_errors else ""), doc_code=po_code, parent=(LOG_PARENT, delivery_id))
    return {"delivery_id": delivery_id, "qty": float(qty), "sync_errors": sync_errors}


def update_delivery(db: Session, user, delivery_id: int, data) -> dict:
    """Sửa kết quả kiểm; kho chưa bật sổ (hoặc mã không quản tồn) thì sửa cả số nhận, ngày nhận theo luật số gốc (mục 7.3, 7.4)."""
    from app.modules.purchase_order.delivery_service import RECEIPT_WARNINGS_KEY, _merge_with_base, recompute_effects
    from app.modules.purchase_order.edit_service import after_receipt_saved

    view, d, item = _delivery_for_write(db, user, delivery_id)
    values = data.model_dump(exclude_unset=True)
    base = values.pop("base", None) or {}
    touches_qty = any(k in values for k in ("received_qty", "received_date"))
    if touches_qty:
        code = (d.warehouse_code or "").strip() or (item.warehouse_code or "").strip()
        warehouse = db.query(Warehouse).filter(Warehouse.code == code).first() if code else None
        #  Lần giao trống mã kho mà đã có phiếu kho đã xác nhận còn hiệu lực (nháp, đã hủy không tính).
        has_docs = any(int(r["status"]) == int(StockDocStatus.POSTED) for r in view.summary.get(d.id, {}).get("receipts", []))
        from app.modules.stock.receipt_delta import find_non_stock_codes

        non_stock = bool(find_non_stock_codes(db, {item.product_code or ""}))     # mã không quản tồn: sửa như kho chưa bật sổ
        if has_docs or (warehouse is not None and warehouse.uses_stock_ledger and not warehouse.is_group and not non_stock):
            db.rollback()
            raise HTTPException(400, ("Kho đã bật sổ: không sửa số nhận ở đây. Bấm Sửa số nhận ở lần nhận đó; lần nhận máy sinh theo đơn thì Thu mua "
                                     "sửa số nhận trên ĐMH"))
        if values.get("received_date") is not None:
            if values["received_date"] > vn_today():
                db.rollback()
                raise HTTPException(400, "Ngày nhận không được ở tương lai")
            values["received_date"] = values["received_date"].isoformat()
    db.info.pop(RECEIPT_WARNINGS_KEY, None)
    if base:
        _merge_with_base(d, values, base, db)
    if touches_qty and values.get("received_qty") is not None:       # kiểm sau khi ghép số gốc: số ghép mới là số ghi xuống
        if _dec(values["received_qty"]) < 0:
            db.rollback()
            raise HTTPException(400, "Số nhận không được âm")
        if _dec(values["received_qty"]) > MAX_QTY:
            db.rollback()
            raise HTTPException(400, QTY_TOO_LARGE)
    changes = []
    for key in ("qc_result", "received_qty", "received_date"):
        if key in values and values[key] is not None:
            old, new = getattr(d, key), values[key]
            if str(old if old is not None else "") != str(new):
                shown = (lambda v: _fmt(_dec(v))) if key == "received_qty" else (lambda v: str(v))
                changes.append(f"{CHANGE_LABELS[key]} {shown(old) if old not in (None, '') else 'trống'} → {shown(new)}")
            setattr(d, key, values[key])
    d.updated_by = user.id
    db.flush()
    if touches_qty:
        recompute_effects(db, view.po, user.id)
    db.commit()
    if touches_qty:
        after_receipt_saved(db, view.po, user.id)
    record(db, user.id, "purchase_order", view.po.id, "receive",
           f"Sửa lần giao {d.delivery_no} mã {item.product_code}" + (": " + "; ".join(changes) if changes else ""),
           doc_code=view.po.code, parent=(LOG_PARENT, delivery_id))
    return {"delivery_id": delivery_id, "warnings": db.info.pop(RECEIPT_WARNINGS_KEY, None) or []}


def delete_delivery(db: Session, user, delivery_id: int) -> None:
    """Xóa lần nhận ngoài kế hoạch (nguồn 2) còn trống: số nhận 0, không còn phiếu kho nào (nháp hay đã xác nhận) trỏ tới."""
    from app.modules.purchase_order.delivery_service import _cleanup_delivery, recompute_effects

    view, d, item = _delivery_for_write(db, user, delivery_id)
    if int(d.created_source or 1) != int(DeliverySource.WAREHOUSE):
        db.rollback()
        raise HTTPException(400, "Chỉ xóa được lần nhận ngoài kế hoạch do kho thêm")
    if _dec(d.received_qty) != 0:
        db.rollback()
        raise HTTPException(400, "Lần nhận còn số nhận; hủy các lần nhận trước")
    active = (db.query(StockDoc.doc_no, StockDoc.code).join(StockDocLine, StockDocLine.doc_id == StockDoc.id)
              .filter(StockDocLine.source_line_id == d.id, StockDoc.reverses_doc_id.is_(None),
                      StockDoc.status.in_((int(StockDocStatus.DRAFT), int(StockDocStatus.POSTED)))).first())
    if active is not None:
        db.rollback()
        raise HTTPException(400, f"Lần nhận còn phiếu kho {active[0] or active[1]} trỏ tới; hủy hoặc xóa phiếu trước")
    no, removed_id = d.delivery_no, d.id
    _cleanup_delivery(db, d.id)
    db.delete(d)
    db.flush()
    recompute_effects(db, view.po, user.id)
    db.commit()
    record(db, user.id, "purchase_order", view.po.id, "receive", f"Xóa lần nhận ngoài kế hoạch {no} mã {item.product_code}",
           doc_code=view.po.code, parent=(LOG_PARENT, removed_id))


def retry_sync(db: Session, user, po_id: int) -> dict:
    """*Thử ghi lại sổ kho*: xác nhận phiếu nháp mã 2 còn sót của đơn, rồi chạy `sync_po`."""
    from app.modules.purchase_order.edit_service import after_receipt_saved

    access = load_access(db, user)
    view = _lock_view(db, access, po_id)
    if not view.can_write_any:
        db.rollback()
        raise HTTPException(403, "Bạn chỉ có quyền xem")
    drafts = (db.query(StockDoc.id, StockDoc.warehouse_id)
              .filter(StockDoc.source_type == int(StockSourceType.PURCHASE_ORDER), StockDoc.source_id == po_id,
                      StockDoc.po_sync_mode == int(PoSyncMode.RECEIVING), StockDoc.status == int(StockDocStatus.DRAFT))
              .order_by(StockDoc.id).all())
    drafts = [doc_id for doc_id, wid in drafts if view.scope_write or wid in view.mine]
    db.commit()
    errors, posted = [], 0
    for doc_id in drafts:
        db.commit()
        result = _post(db, doc_id, user.id)
        if result.errors:
            db.rollback()
            errors.extend(_issue_texts(db, user, doc_id, result.errors[:1]))
            continue
        db.commit()
        _start_review(db, doc_id, user.id)
        posted += 1
    if posted:
        po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
        after_receipt_saved(db, po, user.id)
    errors += po_receipt_sync.sync_po(db, po_id, user.id)
    pending = db.query(func.count(PoReceiptDelta.id)).filter(PoReceiptDelta.po_id == po_id, PoReceiptDelta.state == int(ReceiptDeltaState.PENDING)).scalar()
    return {"posted_drafts": posted, "errors": errors, "pending_count": int(pending or 0)}


def set_delta_pack(db: Session, user, row_id: int, factor: Decimal) -> dict:
    """*Chọn quy cách* trên dòng chờ thiếu quy cách (A1 chốt 25/12): người có quyền ghi Nhận hàng ở đúng lần giao (cùng cổng
    `_delivery_for_write`: phạm vi kho, đơn khóa) chọn 1 đơn vị ĐMH = `factor` đơn vị tồn; máy chạy lại nhóm (lần giao, kho) với hệ
    số đó. Sổ kho vào một lần, số nhận trên ĐMH không đổi; hệ số được nhớ như quy cách của nhà cung cấp (phiếu nhập tự sinh có
    quy cách tính vào `pack_spec.posted_factor_query`). Trả {doc_id, pending_count, errors}."""
    from app.core.stock_codes import ReceiptDeltaDirection

    row = db.query(PoReceiptDelta).filter(PoReceiptDelta.id == row_id).first()
    if row is None or not row.delivery_id:
        raise HTTPException(404, "Không tìm thấy phần chờ")
    po_id, delivery_id, warehouse_code = int(row.po_id), int(row.delivery_id), row.warehouse_code
    view, d, item = _delivery_for_write(db, user, delivery_id)
    row = db.query(PoReceiptDelta).filter(PoReceiptDelta.id == row_id).with_for_update().populate_existing().first()
    if (row is None or int(row.state) != int(ReceiptDeltaState.PENDING)
            or int(row.direction) != int(ReceiptDeltaDirection.PO_TO_STOCK)
            or not (row.error or "").startswith(po_receipt_sync.PACK_ERROR_PREFIX)):
        db.rollback()
        raise HTTPException(400, "Dòng này không còn chờ chọn quy cách; tải lại màn để xem số mới")
    po_unit = po_receipt_sync.po_unit_of(item)
    db.commit()
    errors = po_receipt_sync.apply_group_with_factor(db, po_id, delivery_id, warehouse_code, user.id, factor)
    db.expire_all()
    row = db.query(PoReceiptDelta).filter(PoReceiptDelta.id == row_id).first()
    pending = (db.query(func.count(PoReceiptDelta.id))
               .filter(PoReceiptDelta.po_id == po_id, PoReceiptDelta.state == int(ReceiptDeltaState.PENDING)).scalar())
    if row is not None and int(row.state) == int(ReceiptDeltaState.DONE):
        record(db, user.id, "purchase_order", po_id, "receive",
               f"Chọn quy cách 1 {po_unit} = {_fmt(factor)} cho phần chờ lần giao {row.delivery_no} mã {row.product_code}",
               parent=(LOG_PARENT, delivery_id))
    return {"doc_id": row.stock_doc_id if row is not None else None, "pending_count": int(pending or 0), "errors": errors}


def skip_delta(db: Session, user, row_id: int, reason: str) -> dict:
    """Bỏ qua một phần chờ (người có quyền duyệt phiếu kho): quyền `stock_doc.approve` trong phạm vi theo công ty của đơn."""
    from app.modules.stock.scope_guard import is_company_in_scope

    row = db.query(PoReceiptDelta).filter(PoReceiptDelta.id == row_id).first()
    if row is None:
        raise HTTPException(404, "Không tìm thấy phần chờ")
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == row.po_id).first()
    company_id = int(po.company_id or 0) if po else 0
    if not company_id:
        warehouse = db.query(Warehouse).filter(Warehouse.code == row.warehouse_code).first() if row.warehouse_code else None
        company_id = int(warehouse.company_id or 0) if warehouse else 0
    if not is_company_in_scope(db, company_id, user, "approve"):
        raise HTTPException(404, "Không tìm thấy phần chờ")
    db.commit()
    row = db.query(PoReceiptDelta).filter(PoReceiptDelta.id == row_id).with_for_update().populate_existing().first()
    po_receipt_sync.skip_delta(db, row, user.id, reason)
    db.commit()
    record(db, user.id, "purchase_order", row.po_id, "receive",
           f"Bỏ qua phần chờ {_fmt(_dec(row.qty_delta))} lần giao {row.delivery_no} mã {row.product_code}: {reason.strip()}",
           parent=(LOG_PARENT, int(row.delivery_id or 0)))
    return {"id": row.id, "state": int(row.state)}

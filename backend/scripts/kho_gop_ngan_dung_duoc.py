# -*- coding: utf-8 -*-
"""Gộp các ngăn Dùng được, Chờ kiểm của mỗi kho vật lý thường về MỘT ngăn (bao-CR-810, plan
`doc/erp/kho/plans/261216-rut-gon-kho-con-theo-loai-ma/plan.md` mục 4).

Mặc định CHỈ IN việc sẽ làm; thêm `--apply` mới ghi. `--site <mã>` chạy một kho vật lý. Ghi qua ORM, mỗi kho vật lý một giao
dịch: một kho bị chặn thì lùi kho đó, in lý do, chạy tiếp kho khác. Người ghi: id 1. DB dev / prod phải hỏi chủ dự án trước khi
`--apply`. Chạy lại được: lần sau chỉ làm phần còn thiếu (ngăn đã tắt mà còn tồn hay còn chỗ trỏ lại được gom).

    docker compose exec -T api python scripts/kho_gop_ngan_dung_duoc.py                     # xem trước
    docker compose exec -T api python scripts/kho_gop_ngan_dung_duoc.py --apply > D:/tmp/kho_gop_<ngày>.log

Ngăn giữ: ngăn Dùng được đang dùng có nhiều chỗ trỏ nhất (dòng tồn khác 0, phiếu, dòng ĐMH, lần giao, dòng YCMH), bằng nhau thì
`sort_order` rồi id nhỏ. Ngăn thừa: mọi ngăn Dùng được, Chờ kiểm khác ngăn giữ, đang dùng hoặc đã tắt mà còn tồn hay còn chỗ trỏ.

Các bước khi ghi: kiểm chặn (mục 4.3) → đổi tên ngăn giữ thành tên kho vật lý, chép tên cũ của ngăn giữ và các ngăn thừa vào
`alias` → dời tồn bằng phiếu chuyển `is_auto` qua hàm xác nhận chung (hàng Lỗi sang ngăn Lỗi, hàng của người khác sang ngăn Giữ
hộ) → giữ ngày nhập của dòng tồn đích → đổi kho của phiếu nháp qua `update_doc` → đổi mã kho ở lần giao chưa nhận, dòng ĐMH, dòng
YCMH, phần chênh chưa xử lý; dời mức tối thiểu, gán thủ kho lên kho vật lý → tắt ngăn thừa. Ghi vết (JSON) của MỖI kho in ra stdout
ngay sau khi kho đó commit, giữa hai dòng `=== GHI VẾT ===`; sau cùng script tự so tổng theo kho vật lý, sổ khớp tồn và chỗ trỏ còn
sót.

Bước đầu, chạy trước mọi bước khác (17/12/2026): ngăn đang mang loại Dùng được mà tên đúng bằng tên mặc định của ngăn riêng (*Hủy*,
*Chờ hủy*, *Giữ hộ*, *Lỗi*) được sửa lại đúng loại, để bước gộp không coi đó là ngăn Dùng được thừa.

Bước riêng, chạy trước khi gộp (bản phác duyệt 16/12/2026): kho con loại `SCRAP` có tên đúng bằng chữ mặc định cũ *Hủy* đổi tên
thành *Chờ hủy*, tên cũ chép vào `alias`; tên người dùng tự đặt giữ nguyên. Một giao dịch, một khối ghi vết (`"site": null`).

Vì sao đổi tên ngăn giữ thành tên kho vật lý (không phải *Dùng được*): tên ngăn được chép vào cột chữ `warehouse` của dòng YCMH, báo
cáo, tệp Excel và dùng để tra tên ra mã; *Dùng được* trùng nhau ở mọi kho vật lý nên tra tên ra sai kho, còn tên kho vật lý chỉ một
kho có và khớp nhãn màn hình (ngăn Dùng được hiện bằng tên kho vật lý).

Đường lùi (plan mục 4.6): hủy phiếu gộp với `allow_auto=True`, bật lại ngăn thừa, trả chỗ trỏ, tên và `alias` theo giá trị cũ trong ghi
vết. Đường lùi KHÔNG đặt lại `last_in_date`: dòng tồn đích giữ ngày đã đặt ở bước giữ ngày nhập, dòng tồn về lại ngăn cũ mang ngày của
phiếu hủy.
"""
import argparse
import json
import sys
from dataclasses import dataclass, field
from decimal import Decimal

sys.path.insert(0, "/app")

import app.core.all_models  # noqa: E402,F401
from fastapi import HTTPException  # noqa: E402
from sqlalchemy import func, or_, select  # noqa: E402

from app.core.database import SessionLocal  # noqa: E402
from app.core.product_codes import ItemRole, StockCondition  # noqa: E402
from app.core.stock_codes import (PoSyncMode, ReceiptDeltaState, StockDocStatus, StockDocType, StockOwner,  # noqa: E402
                                  SubWarehouseKind, TransferKind, WarehouseLevel, WarehouseType)
from app.core.vn_time import vn_today  # noqa: E402
from app.modules.catalog.model import Warehouse, WarehouseKeeper  # noqa: E402
from app.modules.inventory.model import InventoryMove  # noqa: E402
from app.modules.product.model import Product  # noqa: E402
from app.modules.purchase_order.model import PODelivery, POItem  # noqa: E402
from app.modules.purchase_request.model import PurchaseRequestItem  # noqa: E402
from app.modules.purchase_request.warehouse_ref import WarehouseCatalog, sync_line_warehouse  # noqa: E402
from app.modules.stock import doc_service, posting_service  # noqa: E402
from app.modules.stock.model import (PoReceiptDelta, StockBalance, StockDoc, StockDocLine, StockLedger,  # noqa: E402
                                     StockLevel, StockPeriod, StockReason)
from app.modules.stock.reason_seed import REASON_TRANSFER  # noqa: E402
from app.modules.stock.rules import PERIOD_CLOSED  # noqa: E402
from app.modules.stock.transit_service import in_transit_send_ids  # noqa: E402
from app.modules.stock.warehouse_tree import sub_of_kind  # noqa: E402

ACTOR_ID = 1
ALIAS_MAX = 255                 # độ dài cột `tab_warehouse.alias`
NOTE = "Gộp ngăn Dùng được (bao-CR-810)"
TRACE_MARK = "=== GHI VẾT ==="
MERGEABLE = (int(SubWarehouseKind.USABLE), int(SubWarehouseKind.PENDING_QC))
SYSTEM_TYPES = (int(WarehouseType.TRANSIT), int(WarehouseType.PORT))
ZERO = Decimal("0")

#  Đích của một dòng tồn ở ngăn thừa.
TO_KEEP, TO_DEFECT, TO_HELD = "keep", "defect", "held"


class SiteBlocked(Exception):
    """Kho vật lý bị bỏ (kiểm chặn, hoặc hàm xác nhận chặn phiếu gộp); giao dịch của kho đã lùi."""


@dataclass
class Move:
    row: StockBalance
    target: str
    to_condition: int


@dataclass
class SitePlan:
    site: Warehouse
    keep: Warehouse | None = None
    extras: list[Warehouse] = field(default_factory=list)
    moves: list[Move] = field(default_factory=list)
    defect_sub: Warehouse | None = None
    held_sub: Warehouse | None = None
    blocks: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    deliveries: list[PODelivery] = field(default_factory=list)
    po_items: list[POItem] = field(default_factory=list)
    pr_items: list[PurchaseRequestItem] = field(default_factory=list)
    deltas: list[PoReceiptDelta] = field(default_factory=list)
    drafts: list[StockDoc] = field(default_factory=list)
    levels: list[StockLevel] = field(default_factory=list)
    keepers: list[WarehouseKeeper] = field(default_factory=list)
    new_name: str = ""          # tên mới của ngăn giữ (tên kho vật lý); trống: giữ tên
    new_alias: str | None = None  # `alias` mới của ngăn giữ; None: giữ

    @property
    def extra_ids(self) -> list[int]:
        return [w.id for w in self.extras]

    @property
    def extra_codes(self) -> list[str]:
        return [w.code for w in self.extras if w.code]

    def pointer_count(self) -> int:
        return sum(len(x) for x in (self.deliveries, self.po_items, self.pr_items, self.deltas, self.drafts, self.levels,
                                    self.keepers))


# ── Đọc ─────────────────────────────────────────────────────────────────────────────────────────────────────────────

def _fmt(value) -> str:
    return f"{Decimal(value or 0):,.3f}".rstrip("0").rstrip(".").replace(",", ".")


def normal_sites(db, site_code: str | None = None) -> list[Warehouse]:
    """Kho vật lý thường (cấp 1, không phải Đang vận chuyển, Kho cảng)."""
    query = db.query(Warehouse).filter(Warehouse.level == int(WarehouseLevel.SITE),
                                       or_(Warehouse.warehouse_type.is_(None), Warehouse.warehouse_type.notin_(SYSTEM_TYPES)))
    if site_code:
        query = query.filter(Warehouse.code == site_code)
    return query.order_by(Warehouse.sort_order, Warehouse.id).all()


def _subs(db, site_id: int) -> list[Warehouse]:
    return (db.query(Warehouse).filter(Warehouse.parent_id == site_id, Warehouse.level == int(WarehouseLevel.SUB))
            .order_by(Warehouse.sort_order, Warehouse.id).all())


def _received_delivery_ids():
    return select(InventoryMove.ref_id).where(InventoryMove.ref_type == "gr")


def _stock_rows(db, warehouse_ids: list[int]) -> list[StockBalance]:
    if not warehouse_ids:
        return []
    return (db.query(StockBalance).filter(StockBalance.warehouse_id.in_(warehouse_ids),
                                          or_(StockBalance.qty != 0, StockBalance.value != 0))
            .order_by(StockBalance.warehouse_id, StockBalance.company_id, StockBalance.product_id, StockBalance.id).all())


def _reference_count(db, w: Warehouse) -> int:
    """Số chỗ trỏ tới ngăn, để chọn ngăn giữ."""
    total = len(_stock_rows(db, [w.id]))
    total += db.query(func.count(StockDoc.id)).filter(or_(StockDoc.warehouse_id == w.id, StockDoc.to_warehouse_id == w.id,
                                                          StockDoc.dest_warehouse_id == w.id)).scalar() or 0
    if w.code:
        for model in (POItem, PODelivery, PurchaseRequestItem):
            total += db.query(func.count(model.id)).filter(model.warehouse_code == w.code).scalar() or 0
    return int(total)


def _find_pointers(db, plan: SitePlan) -> None:
    """Chỗ trỏ ngăn thừa còn đổi được (mục 4.2 bước 4, 5)."""
    ids, codes = plan.extra_ids, plan.extra_codes
    if not ids:
        return
    received = _received_delivery_ids()
    if codes:
        plan.deliveries = (db.query(PODelivery).filter(PODelivery.warehouse_code.in_(codes),
                                                       func.coalesce(PODelivery.received_qty, 0) == 0,
                                                       PODelivery.id.notin_(received)).order_by(PODelivery.id).all())
        for item in db.query(POItem).filter(POItem.warehouse_code.in_(codes)).order_by(POItem.id).all():
            #  Lần giao đã nhận mà mã lần giao trống đang dựa vào mã của dòng (`_post_received_delivery` lấy
            #  `d.warehouse_code or it.warehouse_code`): đổi mã dòng sẽ dời dòng sổ Thu mua, nên giữ.
            relies = (db.query(PODelivery.id).filter(PODelivery.po_item_id == item.id,
                                                     or_(PODelivery.warehouse_code == "", PODelivery.warehouse_code.is_(None)),
                                                     or_(PODelivery.received_qty > 0, PODelivery.id.in_(received))).first())
            if relies is None:
                plan.po_items.append(item)
        plan.pr_items = (db.query(PurchaseRequestItem).filter(PurchaseRequestItem.warehouse_code.in_(codes))
                         .order_by(PurchaseRequestItem.id).all())
        plan.deltas = (db.query(PoReceiptDelta).filter(PoReceiptDelta.warehouse_code.in_(codes),
                                                       PoReceiptDelta.state == int(ReceiptDeltaState.PENDING))
                       .order_by(PoReceiptDelta.id).all())
    plan.drafts = (db.query(StockDoc).filter(StockDoc.status == int(StockDocStatus.DRAFT),
                                             or_(StockDoc.warehouse_id.in_(ids), StockDoc.to_warehouse_id.in_(ids),
                                                 StockDoc.dest_warehouse_id.in_(ids))).order_by(StockDoc.id).all())
    plan.levels = db.query(StockLevel).filter(StockLevel.warehouse_id.in_(ids)).order_by(StockLevel.id).all()
    plan.keepers = db.query(WarehouseKeeper).filter(WarehouseKeeper.warehouse_id.in_(ids)).order_by(WarehouseKeeper.id).all()


def _classify_rows(db, plan: SitePlan) -> None:
    """Dòng tồn ở ngăn thừa đi đâu, và các ca chặn của mục 4.3 (ca 1 đến 5)."""
    from app.modules.stock.doc_service import resolve_stock_unit

    for row in _stock_rows(db, plan.extra_ids):
        qty, value = Decimal(row.qty or 0), Decimal(row.value or 0)
        where = f"dòng tồn {row.product_code} ở {_code_of(plan, row.warehouse_id)}"
        if qty < 0:
            plan.blocks.append(f"{where} đang âm ({_fmt(qty)}); xử lý bằng phiếu điều chỉnh rồi chạy lại")
            continue
        if qty == 0:
            plan.blocks.append(f"Ca 5: {where} số lượng 0 mà giá trị {_fmt(value)}; xử lý bằng phiếu điều chỉnh giá trị")
            continue
        product = db.get(Product, row.product_id)
        if product is None:
            plan.blocks.append(f"Ca 3: {where}: mã không còn trong danh mục")
            continue
        if int(product.item_role or 0) == int(ItemRole.FEE_SERVICE):
            plan.blocks.append(f"Ca 3: mã {product.code} là phí, dịch vụ mà còn tồn ở {_code_of(plan, row.warehouse_id)}; sửa mã")
            continue
        if not product.is_stock_item:
            plan.blocks.append(f"Ca 3: mã {product.code} đã tắt ô Hàng tồn kho mà còn tồn ở {_code_of(plan, row.warehouse_id)}; "
                               "bật lại ô ở màn Sản phẩm")
            continue
        if resolve_stock_unit(db, product) is None:
            plan.blocks.append(f"Ca 3, 4: mã {product.code} chưa có đơn vị tính; khai đơn vị ở màn Sản phẩm")
            continue
        if int(row.owner_type or StockOwner.OWN) != int(StockOwner.OWN):
            if plan.held_sub is None:
                plan.blocks.append(f"Ca 2: {where} là hàng của người khác mà kho chưa có ngăn Giữ hộ; thêm ngăn ở màn 4")
                continue
            plan.moves.append(Move(row, TO_HELD, int(row.condition or StockCondition.NORMAL)))
        elif int(row.condition or 0) == int(StockCondition.DEFECT):
            if plan.defect_sub is None:
                plan.blocks.append(f"Ca 1: {where} là hàng Lỗi mà kho chưa có ngăn Lỗi; thêm ngăn ở màn 4")
                continue
            plan.moves.append(Move(row, TO_DEFECT, int(StockCondition.DEFECT)))
        else:
            plan.moves.append(Move(row, TO_KEEP, int(StockCondition.NORMAL)))


def _code_of(plan: SitePlan, warehouse_id: int) -> str:
    for w in plan.extras:
        if w.id == warehouse_id:
            return w.code
    return str(warehouse_id)


def _check_period(db, plan: SitePlan, today) -> None:
    """Ca 6: tháng của ngày gộp đã chốt sổ ở ngăn thừa, ngăn giữ, ngăn Lỗi, ngăn Giữ hộ."""
    period = f"{today:%Y%m}"
    targets = {m.target for m in plan.moves}
    places = list(plan.extras) + [plan.keep]
    if TO_DEFECT in targets:
        places.append(plan.defect_sub)
    if TO_HELD in targets:
        places.append(plan.held_sub)
    ids = [w.id for w in places if w is not None]
    closed = (db.query(StockPeriod.warehouse_id).filter(StockPeriod.warehouse_id.in_(ids), StockPeriod.period == period,
                                                        StockPeriod.status == PERIOD_CLOSED).all()) if ids else []
    for (wid,) in closed:
        name = next((w.code for w in places if w is not None and w.id == wid), str(wid))
        plan.blocks.append(f"Ca 6: tháng {today:%m/%Y} của {name} đã chốt sổ")


def _check_same_place_drafts(plan: SitePlan) -> None:
    """Phiếu chuyển nháp giữa ngăn thừa và ngăn giữ (hay giữa hai ngăn thừa): sau khi gộp kho đi trùng kho đến. Chỉ cảnh báo."""
    ids = set(plan.extra_ids) | {plan.keep.id}
    for doc in plan.drafts:
        if doc.warehouse_id in ids and doc.to_warehouse_id in ids:
            plan.warnings.append(f"Phiếu nháp {doc.code} chuyển giữa hai ngăn sẽ gộp: sau khi gộp kho đi trùng kho đến; xóa hoặc "
                                 "sửa phiếu")


def _check_open_sends(db, plan: SitePlan) -> None:
    """Ca 7: ngăn thừa là kho đi của phiếu gửi chưa nhận xong. Chỉ cảnh báo."""
    if not plan.extra_ids:
        return
    sends = (db.query(StockDoc).filter(StockDoc.id.in_(in_transit_send_ids(db)), StockDoc.warehouse_id.in_(plan.extra_ids))
             .order_by(StockDoc.id).all())
    for doc in sends:
        plan.warnings.append(f"Ca 7: phiếu gửi {doc.doc_no or doc.code} đi từ {_code_of(plan, doc.warehouse_id)} chưa nhận xong; "
                             "hủy phiếu đó về sau sẽ trả hàng vào ngăn đã tắt, chạy lại script sau khi chuyến xong")


def _plan_rename(plan: SitePlan) -> None:
    """Tên mới của ngăn giữ = tên kho vật lý; tên cũ của ngăn giữ và các ngăn thừa chép vào `alias` (giữ phần đã có, bỏ trùng, cách
    nhau dấu phẩy như cột đang dùng). Quá độ dài cột thì bỏ các tên cuối và cảnh báo (ngăn thừa còn dòng của nó nên tên cũ của ngăn
    thừa vẫn tra được)."""
    from app.modules.stock.warehouse_tree import split_alias

    keep, site_name = plan.keep, (plan.site.name or "").strip()
    if not site_name:
        return
    parts = split_alias(keep.alias)
    seen = {x.casefold() for x in parts} | {site_name.casefold()}
    for text in [keep.name] + [w.name for w in plan.extras]:
        text = (text or "").strip().replace(",", " ")
        if text and text.casefold() not in seen:
            seen.add(text.casefold())
            parts.append(text)
    kept: list[str] = []
    for part in parts:
        if len(", ".join(kept + [part])) > ALIAS_MAX:
            plan.warnings.append(f"Tên gọi khác của {keep.code} quá {ALIAS_MAX} ký tự: bỏ \"{part}\"")
            continue
        kept.append(part)
    alias = ", ".join(kept)
    if (keep.name or "").strip() != site_name:
        plan.new_name = site_name
    if alias != (keep.alias or ""):
        plan.new_alias = alias


def _check_approval_flows(db, plan: SitePlan) -> None:
    """Rủi ro 9.2: cấu hình luồng duyệt phiếu kho có điều kiện nhắc id ngăn thừa. Chỉ in để sửa tay."""
    from app.modules.approval.flow_model import ApprovalFlow, ApprovalNode
    from app.modules.stock.approval_bridge import ENTITY

    ids = set(plan.extra_ids)

    def mentions(node) -> bool:
        if isinstance(node, list):
            return any(mentions(x) for x in node)
        if not isinstance(node, dict):
            return False
        if "warehouse" in str(node.get("field") or ""):
            value = node.get("value")
            values = value if isinstance(value, list) else [value]
            if any(str(v).strip().isdigit() and int(str(v).strip()) in ids for v in values):
                return True
        return any(mentions(v) for v in node.values() if isinstance(v, (list, dict)))

    def check(raw: str) -> bool:
        try:
            return mentions(json.loads(raw)) if raw else False
        except ValueError:
            return False

    flows = db.query(ApprovalFlow).filter(ApprovalFlow.entity == ENTITY).all()
    for flow in flows:
        hits = [f"luồng {flow.code}"] if check(flow.condition) else []
        for node in db.query(ApprovalNode).filter(ApprovalNode.flow_id == flow.id).order_by(ApprovalNode.seq).all():
            if check(node.condition):
                hits.append(f"bước {node.seq} của luồng {flow.code}")
        for hit in hits:
            plan.warnings.append(f"Điều kiện duyệt ở {hit} nhắc id ngăn thừa; sửa tay sang ngăn giữ {plan.keep.code} (id "
                                 f"{plan.keep.id})")


def plan_site(db, site: Warehouse, today) -> SitePlan:
    plan = SitePlan(site=site)
    subs = _subs(db, site.id)
    candidates = [w for w in subs if int(w.sub_kind or 0) in MERGEABLE]
    usable = [w for w in candidates if w.is_active and int(w.sub_kind or 0) == int(SubWarehouseKind.USABLE)]
    if not usable:
        if candidates:
            plan.blocks.append("Chưa có ngăn Dùng được đang dùng; thêm hoặc bật một ngăn ở màn 4 rồi chạy lại")
        return plan
    refs = {w.id: _reference_count(db, w) for w in usable}
    plan.keep = sorted(usable, key=lambda w: (-refs[w.id], int(w.sort_order or 0), w.id))[0]
    plan.defect_sub = sub_of_kind(db, site.id, int(SubWarehouseKind.DEFECT))
    plan.held_sub = sub_of_kind(db, site.id, int(SubWarehouseKind.HELD))
    for w in candidates:
        if w.id == plan.keep.id:
            continue
        if w.is_active:
            plan.extras.append(w)
            continue
        #  Ngăn đã tắt: chỉ xét khi còn tồn hoặc còn chỗ trỏ (lần chạy trước, hay hủy phiếu cũ trả hàng về, mục 4.5).
        probe = SitePlan(site=site, extras=[w])
        _find_pointers(db, probe)
        if _stock_rows(db, [w.id]) or probe.pointer_count():
            plan.extras.append(w)
    if not plan.extras:
        return plan
    _classify_rows(db, plan)
    _find_pointers(db, plan)
    _check_period(db, plan, today)
    _check_open_sends(db, plan)
    _check_approval_flows(db, plan)
    _check_same_place_drafts(plan)
    _plan_rename(plan)
    return plan


OLD_SCRAP_NAME = "Hủy"


def _append_alias(alias: str | None, text: str) -> str | None:
    """`alias` thêm `text` (bỏ trùng, cách nhau dấu phẩy); quá độ dài cột thì None (không thêm được)."""
    from app.modules.stock.warehouse_tree import split_alias

    parts = split_alias(alias)
    if text.casefold() in {x.casefold() for x in parts}:
        return ", ".join(parts)
    joined = ", ".join(parts + [text])
    return joined if len(joined) <= ALIAS_MAX else None


#  Tên mặc định của ngăn riêng -> loại đúng. DB dev 17/12/2026 có 8 kho vật lý mà ngăn *Hủy*, *Giữ hộ* bị ghi loại Dùng được (dựng
#  bằng bản cũ của script ba cấp); để nguyên thì bước gộp coi đó là ngăn Dùng được thừa và đổ hàng hủy vào hàng dùng được.
KIND_BY_OWN_BIN_NAME = {
    "hủy": SubWarehouseKind.SCRAP,
    "chờ hủy": SubWarehouseKind.SCRAP,
    "giữ hộ": SubWarehouseKind.HELD,
    "lỗi": SubWarehouseKind.DEFECT,
}


def mislabeled_subs(db, site_ids: set[int]) -> list[tuple[Warehouse, SubWarehouseKind]]:
    """Ngăn của kho vật lý thường đang mang loại Dùng được mà tên đúng bằng tên mặc định của ngăn riêng (*Hủy*, *Giữ hộ*, *Lỗi*)."""
    rows = (db.query(Warehouse).filter(Warehouse.level == int(WarehouseLevel.SUB), Warehouse.sub_kind == int(SubWarehouseKind.USABLE),
                                       Warehouse.parent_id.in_(site_ids)).order_by(Warehouse.id).all()) if site_ids else []
    out = []
    for w in rows:
        kind = KIND_BY_OWN_BIN_NAME.get((w.name or "").strip().casefold())
        if kind is not None:
            out.append((w, kind))
    return out


def fix_sub_kinds(db, items: list[tuple[Warehouse, SubWarehouseKind]]) -> dict:
    """Ghi lại loại đúng cho các ngăn của `mislabeled_subs`. Chưa commit."""
    trace = {"site": None, "step": "sua_loai_ngan_rieng", "docs": [], "changes": []}
    for w, kind in items:
        _change(trace, "tab_warehouse", w.id, "sub_kind", w.sub_kind, int(kind))
        w.sub_kind, w.updated_by = int(kind), ACTOR_ID
    db.flush()
    return trace


def scrap_subs_to_rename(db) -> list[Warehouse]:
    """Kho con loại Chờ hủy (`SCRAP`) còn tên mặc định cũ *Hủy* (đúng chữ, bỏ khoảng trắng đầu cuối)."""
    rows = (db.query(Warehouse).filter(Warehouse.level == int(WarehouseLevel.SUB), Warehouse.sub_kind == int(SubWarehouseKind.SCRAP))
            .order_by(Warehouse.id).all())
    return [w for w in rows if (w.name or "").strip() == OLD_SCRAP_NAME]


def rename_scrap_subs(db, subs: list[Warehouse]) -> dict:
    """Đổi tên *Hủy* thành *Chờ hủy*, chép tên cũ vào `alias`. Chưa commit."""
    from app.core.stock_codes import SUB_WAREHOUSE_KIND_LABELS

    new_name = SUB_WAREHOUSE_KIND_LABELS[int(SubWarehouseKind.SCRAP)]
    trace = {"site": None, "step": "doi_ten_kho_con_cho_huy", "docs": [], "changes": []}
    for w in subs:
        _change(trace, "tab_warehouse", w.id, "name", w.name, new_name)
        alias = _append_alias(w.alias, OLD_SCRAP_NAME)
        if alias is not None and alias != (w.alias or ""):
            _change(trace, "tab_warehouse", w.id, "alias", w.alias, alias)
            w.alias = alias
        w.name, w.updated_by = new_name, ACTOR_ID
    db.flush()
    return trace


# ── Ghi ─────────────────────────────────────────────────────────────────────────────────────────────────────────────

def _balance_row(db, company_id, warehouse_id, product_id, brand_id, condition, lot_id, owner_type, owner_id):
    query = db.query(StockBalance).filter(StockBalance.company_id == company_id, StockBalance.warehouse_id == warehouse_id,
                                          StockBalance.product_id == product_id, StockBalance.condition == condition,
                                          StockBalance.owner_type == owner_type, StockBalance.owner_id == owner_id)
    query = query.filter(StockBalance.brand_id.is_(None) if brand_id is None else StockBalance.brand_id == brand_id)
    query = query.filter(StockBalance.lot_id.is_(None) if lot_id is None else StockBalance.lot_id == lot_id)
    return query.first()


def _target_of(plan: SitePlan, target: str) -> Warehouse:
    return {TO_KEEP: plan.keep, TO_DEFECT: plan.defect_sub, TO_HELD: plan.held_sub}[target]


def _dest_key(plan: SitePlan, move: Move) -> tuple:
    row = move.row
    return (row.company_id, _target_of(plan, move.target).id, row.product_id, row.brand_id, move.to_condition, row.lot_id,
            int(row.owner_type), int(row.owner_id or 0))


def _later(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return max(a, b)


def _move_stock(db, plan: SitePlan, today, trace: dict) -> None:
    reason_id = db.query(StockReason.id).filter(StockReason.code == REASON_TRANSFER).scalar()
    if not reason_id:
        raise SiteBlocked(f"Chưa có loại nhập xuất {REASON_TRANSFER}; chạy seed loại nhập xuất")
    #  Ngày nhập giữ theo ngày lớn hơn của dòng đích (trước phiếu) và dòng nguồn (mục 4.2 bước 3). Đọc TRƯỚC mọi phiếu.
    keep_dates: dict[tuple, object] = {}
    for move in plan.moves:
        key = _dest_key(plan, move)
        if key not in keep_dates:
            dest = _balance_row(db, *key)
            keep_dates[key] = dest.last_in_date if dest is not None else None
        keep_dates[key] = _later(keep_dates[key], move.row.last_in_date)
    groups: dict[tuple, list[Move]] = {}
    for move in plan.moves:
        groups.setdefault((move.row.warehouse_id, move.row.company_id, move.target), []).append(move)
    for (source_id, company_id, target), moves in groups.items():
        to_sub = _target_of(plan, target)
        payload = {"doc_type": int(StockDocType.TRANSFER), "company_id": company_id, "warehouse_id": source_id,
                   "to_warehouse_id": to_sub.id, "reason_id": reason_id, "doc_date": today, "note": NOTE, "is_auto": True,
                   "lines": [{"product_id": m.row.product_id, "brand_id": m.row.brand_id, "condition": int(m.row.condition),
                              "lot_id": m.row.lot_id, "owner_type": int(m.row.owner_type), "owner_id": int(m.row.owner_id or 0),
                              "qty": Decimal(m.row.qty)} for m in moves]}
        if target != TO_DEFECT:
            #  Hàng vào Lỗi phải là phiếu chuyển lỗi / hủy (luật 32): máy tự xếp kiểu khi không gửi `transfer_kind`.
            payload["transfer_kind"] = int(TransferKind.INTERNAL)
        try:
            doc = doc_service.create_doc(db, payload, ACTOR_ID)
        except HTTPException as exc:
            raise SiteBlocked(f"Lập phiếu gộp từ {_code_of(plan, source_id)}: {exc.detail}") from None
        #  `apply_sub_conditions` đã ép tình trạng theo loại ngăn đi; đặt lại theo dòng tồn (mục 4.3 ca 1).
        lines = db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()
        for line, move in zip(lines, moves):
            line.condition, line.to_condition = int(move.row.condition), move.to_condition
        db.flush()
        doc_id = doc.id
        try:
            result = posting_service.post_stock_doc(db, doc_id, ACTOR_ID, acknowledged=True, enforce_maker_checker=False,
                                                    retry=False)
        except posting_service.ConcurrentWrite:
            raise SiteBlocked("Có người ghi kho cùng lúc; chạy lại sau") from None
        if not result.posted:
            raise SiteBlocked("Hàm xác nhận chặn phiếu gộp: " + "; ".join(i.message for i in result.errors))
        trace["docs"].append({"doc_id": doc_id, "code": result.doc.doc_no, "from": _code_of(plan, source_id),
                              "to": to_sub.code, "company_id": company_id, "lines": len(moves)})
    for key, kept in keep_dates.items():
        dest = _balance_row(db, *key)
        if dest is not None and kept is not None and dest.last_in_date != kept:
            dest.last_in_date = kept
    db.flush()


def _change(trace: dict, table: str, row_id: int, column: str, old, new) -> None:
    trace["changes"].append({"table": table, "id": row_id, "column": column, "old": old, "new": new})


def _is_machine_doc(db, doc: StockDoc) -> bool:
    """Phiếu máy sinh: dấu `is_auto`, phiếu tự sinh theo ĐMH (`PoSyncMode.FROM_PO`), hoặc đã gắn dòng phần chênh."""
    if doc.is_auto or int(doc.po_sync_mode or 0) == int(PoSyncMode.FROM_PO):
        return True
    return db.query(PoReceiptDelta.id).filter(PoReceiptDelta.stock_doc_id == doc.id).first() is not None


def _move_drafts(db, plan: SitePlan, trace: dict) -> None:
    ids = set(plan.extra_ids)
    for doc in plan.drafts:
        values = {}
        if doc.warehouse_id in ids:
            #  Phiếu nhập nháp lập tay về kho vật lý (máy tách vào ngăn lúc xác nhận ở màn). Phiếu nhập máy sinh (phần chênh của
            #  ĐMH) về ngăn giữ: `po_receipt_sync._run_round` xác nhận thẳng bằng `post_stock_doc`, không qua bước tách, nên ở kho
            #  vật lý luật 3 chặn mãi. Phiếu khác về ngăn giữ.
            manual_receipt = int(doc.doc_type) == int(StockDocType.RECEIPT) and not _is_machine_doc(db, doc)
            values["warehouse_id"] = plan.site.id if manual_receipt else plan.keep.id
        if doc.to_warehouse_id in ids:
            values["to_warehouse_id"] = plan.keep.id
        if doc.dest_warehouse_id in ids:
            values["dest_warehouse_id"] = plan.keep.id
        old = {k: getattr(doc, k) for k in values}
        was_auto = bool(doc.is_auto)
        #  Phiếu nháp máy sinh (phần chênh của ĐMH) không sửa được ở màn (`ensure_draft`); script tạm gỡ dấu để đi cùng đường cập
        #  nhật phiếu, ghi lại dấu ngay sau, cùng giao dịch.
        doc.is_auto = False
        try:
            doc_service.update_doc(db, doc, values, ACTOR_ID)
        except HTTPException as exc:
            raise SiteBlocked(f"Đổi kho phiếu nháp {doc.code}: {exc.detail}") from None
        finally:
            doc.is_auto = was_auto
        for key, value in old.items():
            _change(trace, "tab_stock_doc", doc.id, key, value, getattr(doc, key))


def _move_pointers(db, plan: SitePlan, trace: dict) -> None:
    new = plan.keep.code
    for d in plan.deliveries:
        _change(trace, "tab_po_delivery", d.id, "warehouse_code", d.warehouse_code, new)
        d.warehouse_code = new
    for it in plan.po_items:
        _change(trace, "tab_po_item", it.id, "warehouse_code", it.warehouse_code, new)
        it.warehouse_code = new
    catalog = WarehouseCatalog(db)
    for it in plan.pr_items:
        data = {"warehouse_code": new, "warehouse": it.warehouse}
        sync_line_warehouse(data, catalog)
        _change(trace, "tab_purchase_request_item", it.id, "warehouse_code", it.warehouse_code, data["warehouse_code"])
        _change(trace, "tab_purchase_request_item", it.id, "warehouse", it.warehouse, data["warehouse"])
        it.warehouse_code, it.warehouse = data["warehouse_code"], data["warehouse"]
    for delta in plan.deltas:
        _change(trace, "tab_po_receipt_delta", delta.id, "warehouse_code", delta.warehouse_code, new)
        delta.warehouse_code = new
    for lv in plan.levels:
        clash = (db.query(StockLevel).filter(StockLevel.warehouse_id == plan.site.id, StockLevel.product_id == lv.product_id,
                                             StockLevel.brand_key == lv.brand_key).first())
        if clash is not None:
            _change(trace, "tab_stock_level", lv.id, "deleted", {"warehouse_id": lv.warehouse_id, "product_code": lv.product_code,
                                                                  "min_qty": str(lv.min_qty), "moq": str(lv.moq)}, None)
            db.delete(lv)
            continue
        _change(trace, "tab_stock_level", lv.id, "warehouse_id", lv.warehouse_id, plan.site.id)
        lv.warehouse_id = plan.site.id
        db.flush()
    for kp in plan.keepers:
        clash = (db.query(WarehouseKeeper).filter(WarehouseKeeper.warehouse_id == plan.site.id, WarehouseKeeper.user_id == kp.user_id,
                                                  func.coalesce(WarehouseKeeper.company_id, 0) == int(kp.company_id or 0)).first())
        if clash is not None:
            _change(trace, "tab_warehouse_keeper", kp.id, "deleted", {"warehouse_id": kp.warehouse_id, "user_id": kp.user_id,
                                                                       "company_id": kp.company_id}, None)
            db.delete(kp)
            continue
        _change(trace, "tab_warehouse_keeper", kp.id, "warehouse_id", kp.warehouse_id, plan.site.id)
        kp.warehouse_id = plan.site.id
        db.flush()
    db.flush()


def apply_site(db, plan: SitePlan, today) -> dict:
    """Ghi một kho vật lý; chưa commit. Lỗi thì ném `SiteBlocked` (nơi gọi lùi giao dịch)."""
    trace = {"site": plan.site.code, "keep": {"id": plan.keep.id, "code": plan.keep.code},
             "extras": [{"id": w.id, "code": w.code, "was_active": bool(w.is_active)} for w in plan.extras],
             "docs": [], "changes": []}
    #  Đổi tên ngăn giữ TRƯỚC khi đổi dòng YCMH, để cột chữ `warehouse` lấy tên mới.
    keep = plan.keep
    if plan.new_name:
        _change(trace, "tab_warehouse", keep.id, "name", keep.name, plan.new_name)
        keep.name = plan.new_name
    if plan.new_alias is not None:
        _change(trace, "tab_warehouse", keep.id, "alias", keep.alias, plan.new_alias)
        keep.alias = plan.new_alias
    keep.updated_by = ACTOR_ID
    #  Ngăn thừa đã tắt: bật tạm trong giao dịch để luật 3 cho qua; tắt lại ở cuối, cùng giao dịch.
    for w in plan.extras:
        w.is_active = True
    db.flush()
    _move_stock(db, plan, today, trace)
    _move_drafts(db, plan, trace)
    _move_pointers(db, plan, trace)
    for w in plan.extras:
        w.is_active = False
        w.updated_by = ACTOR_ID
    db.flush()
    return trace


# ── Kiểm sau khi chạy ──────────────────────────────────────────────────────────────────────────────────────────────

def site_totals(db, site: Warehouse) -> dict[tuple, tuple[Decimal, Decimal]]:
    """Tổng số lượng, giá trị theo (công ty, mã, thương hiệu, lô, chủ hàng) trên mọi ngăn của kho vật lý. Không tính tình trạng:
    hàng Chờ kiểm, Thu hồi về ngăn Dùng được đổi sang Bình thường đúng theo thiết kế."""
    ids = [w.id for w in _subs(db, site.id)]
    if not ids:
        return {}
    rows = (db.query(StockBalance.company_id, StockBalance.product_id, StockBalance.brand_id, StockBalance.lot_id,
                     StockBalance.owner_type, StockBalance.owner_id, func.sum(StockBalance.qty), func.sum(StockBalance.value))
            .filter(StockBalance.warehouse_id.in_(ids))
            .group_by(StockBalance.company_id, StockBalance.product_id, StockBalance.brand_id, StockBalance.lot_id,
                      StockBalance.owner_type, StockBalance.owner_id).all())
    return {tuple(r[:6]): (Decimal(r[6] or 0), Decimal(r[7] or 0)) for r in rows if Decimal(r[6] or 0) or Decimal(r[7] or 0)}


def ledger_mismatches(db, site: Warehouse) -> set[tuple]:
    """Khóa dòng tồn của kho vật lý mà tổng sổ kho khác số trên dòng tồn."""
    ids = [w.id for w in _subs(db, site.id)]
    if not ids:
        return set()
    cols = (StockLedger.company_id, StockLedger.warehouse_id, StockLedger.product_id, StockLedger.brand_id, StockLedger.lot_id,
            StockLedger.condition, StockLedger.owner_type, StockLedger.owner_id)
    ledger = {tuple(r[:8]): (Decimal(r[8] or 0), Decimal(r[9] or 0)) for r in
              db.query(*cols, func.sum(StockLedger.qty), func.sum(StockLedger.amount)).filter(StockLedger.warehouse_id.in_(ids))
              .group_by(*cols).all()}
    bal_cols = (StockBalance.company_id, StockBalance.warehouse_id, StockBalance.product_id, StockBalance.brand_id,
                StockBalance.lot_id, StockBalance.condition, StockBalance.owner_type, StockBalance.owner_id)
    balance = {tuple(r[:8]): (Decimal(r[8] or 0), Decimal(r[9] or 0)) for r in
               db.query(*bal_cols, StockBalance.qty, StockBalance.value).filter(StockBalance.warehouse_id.in_(ids)).all()}
    out = set()
    for key in set(ledger) | set(balance):
        if ledger.get(key, (ZERO, ZERO)) != balance.get(key, (ZERO, ZERO)):
            out.add(key)
    return out


def state_problems(db, sites: list[Warehouse]) -> list[str]:
    """Mỗi kho vật lý thường một ngăn Dùng được đang dùng, không ngăn Chờ kiểm đang dùng; ngăn đã tắt không còn tồn, không còn
    lần giao chưa nhận, dòng YCMH, phần chênh chưa xử lý, phiếu nháp trỏ tới."""
    out = []
    for site in sites:
        subs = _subs(db, site.id)
        usable = [w for w in subs if w.is_active and int(w.sub_kind or 0) == int(SubWarehouseKind.USABLE)]
        pending = [w for w in subs if w.is_active and int(w.sub_kind or 0) == int(SubWarehouseKind.PENDING_QC)]
        if len(usable) != 1:
            out.append(f"{site.code}: {len(usable)} ngăn Dùng được đang dùng")
        if pending:
            out.append(f"{site.code}: còn ngăn Chờ kiểm đang dùng {', '.join(w.code for w in pending)}")
        off = [w for w in subs if not w.is_active and int(w.sub_kind or 0) in MERGEABLE]
        if not off:
            continue
        if _stock_rows(db, [w.id for w in off]):
            out.append(f"{site.code}: ngăn đã tắt còn tồn")
        probe = SitePlan(site=site, extras=off)
        _find_pointers(db, probe)
        left = len(probe.deliveries) + len(probe.pr_items) + len(probe.deltas) + len(probe.drafts)
        if left:
            out.append(f"{site.code}: còn {left} chỗ trỏ ngăn đã tắt (lần giao chưa nhận, dòng YCMH, phần chênh, phiếu nháp)")
    return out


# ── In ──────────────────────────────────────────────────────────────────────────────────────────────────────────────

def print_plan(plan: SitePlan) -> None:
    site = plan.site
    if plan.keep is None and not plan.blocks:
        return
    if plan.keep is not None and not plan.extras:
        return
    extras = ", ".join(f"{w.code}{'' if w.is_active else ' (đã tắt)'}" for w in plan.extras) or "-"
    print(f"== {site.code} ({site.name}): giữ {plan.keep.code if plan.keep else '-'}; thừa {extras}")
    by_company: dict[int, list[Decimal]] = {}
    for m in plan.moves:
        acc = by_company.setdefault(m.row.company_id, [ZERO, ZERO, 0])
        acc[0] += Decimal(m.row.qty or 0)
        acc[1] += Decimal(m.row.value or 0)
        acc[2] += 1
    for company_id, (qty, value, n) in sorted(by_company.items()):
        print(f"   Dời tồn công ty {company_id}: {n} dòng, số lượng {_fmt(qty)}, giá trị {_fmt(value)}")
    if not plan.moves:
        print("   Dời tồn: không có")
    to_defect = sum(1 for m in plan.moves if m.target == TO_DEFECT)
    to_held = sum(1 for m in plan.moves if m.target == TO_HELD)
    relabel = sum(1 for m in plan.moves if m.target == TO_KEEP and int(m.row.condition) != int(StockCondition.NORMAL))
    print(f"   Sang ngăn Lỗi: {to_defect} dòng; sang ngăn Giữ hộ: {to_held} dòng; đổi tình trạng về Bình thường: {relabel} dòng")
    print(f"   Chỗ trỏ sẽ đổi: lần giao chưa nhận {len(plan.deliveries)}, dòng ĐMH {len(plan.po_items)}, dòng YCMH "
          f"{len(plan.pr_items)}, phần chênh {len(plan.deltas)}, phiếu nháp {len(plan.drafts)}, mức tối thiểu {len(plan.levels)}, "
          f"gán thủ kho {len(plan.keepers)}")
    if plan.new_name or plan.new_alias is not None:
        print(f"   Ngăn giữ {plan.keep.code}: tên \"{plan.keep.name}\" → \"{plan.new_name or plan.keep.name}\"; tên gọi khác "
              f"\"{plan.new_alias if plan.new_alias is not None else plan.keep.alias}\"")
    for w in plan.warnings:
        print(f"   Cảnh báo: {w}")
    for b in plan.blocks:
        print(f"   BỎ KHO: {b}")


def run(db, apply: bool, site_code: str | None = None) -> int:
    today = vn_today()
    sites = normal_sites(db, site_code)
    if site_code and not sites:
        print(f"Không thấy kho vật lý thường mã {site_code}")
        return 1
    #  Sửa loại ngăn riêng bị ghi nhầm TRƯỚC khi lập kế hoạch gộp; chạy thử thì cuối hàm rollback nên không ghi gì.
    kind_fixes = mislabeled_subs(db, {s.id for s in sites})
    for w, kind in kind_fixes:
        print(f"Sửa loại kho con {w.code} \"{w.name}\": Dùng được → {kind.name}")
    kind_trace = fix_sub_kinds(db, kind_fixes) if kind_fixes else None
    if apply and kind_trace:
        db.commit()
        print(TRACE_MARK)
        print(json.dumps(kind_trace, ensure_ascii=False, default=str, indent=1))
        print(TRACE_MARK, flush=True)
    scrap = [w for w in scrap_subs_to_rename(db) if not site_code or w.parent_id in {s.id for s in sites}]
    for w in scrap:
        print(f"Đổi tên kho con {w.code}: \"{w.name}\" → \"Chờ hủy\" (tên cũ vào tên gọi khác)")
    plans = [plan_site(db, site, today) for site in sites]
    for plan in plans:
        print_plan(plan)
    todo = [p for p in plans if p.keep is not None and p.extras and not p.blocks]
    blocked = [p for p in plans if p.blocks]
    print(f"Tổng: {len(sites)} kho vật lý, {len(todo)} kho sẽ gộp, {len(blocked)} kho bị bỏ, "
          f"{sum(len(p.extras) for p in todo)} ngăn thừa, {sum(len(p.moves) for p in todo)} dòng tồn sẽ dời, "
          f"{len(scrap)} kho con Hủy đổi tên thành Chờ hủy, {len(kind_fixes)} ngăn riêng sửa lại loại")
    if not apply:
        db.rollback()
        print("Chỉ in. Thêm --apply để ghi.")
        return 0

    traces, failed = [], [p.site.code for p in blocked]
    if scrap:
        try:
            trace = rename_scrap_subs(db, scrap)
            db.commit()
        except Exception as exc:  # noqa: BLE001 — lỗi thì lùi bước này, vẫn gộp
            db.rollback()
            failed.append("đổi tên Chờ hủy")
            print(f"BỎ BƯỚC đổi tên kho con Hủy: {exc}")
        else:
            print(TRACE_MARK)
            print(json.dumps(trace, ensure_ascii=False, default=str, indent=1))
            print(TRACE_MARK, flush=True)
    before: dict[int, tuple[dict, set]] = {}
    for plan in todo:
        site_id, site_code = plan.site.id, plan.site.code
        before[site_id] = (site_totals(db, plan.site), ledger_mismatches(db, plan.site))
        try:
            trace = apply_site(db, plan, today)
            db.commit()
        except Exception as exc:  # noqa: BLE001 — một kho lỗi (kể cả kẹt khóa 409) thì lùi kho đó, chạy tiếp kho khác
            db.rollback()
            failed.append(site_code)
            detail = exc if isinstance(exc, SiteBlocked) else getattr(exc, "detail", None) or f"{type(exc).__name__}: {exc}"
            print(f"BỎ KHO {site_code}: {detail}")
            continue
        traces.append(trace)
        #  In ghi vết ngay sau commit: script dừng giữa chừng vẫn còn vết của các kho đã ghi.
        print(TRACE_MARK)
        print(json.dumps(trace, ensure_ascii=False, default=str, indent=1))
        print(TRACE_MARK, flush=True)

    problems = []
    for trace in traces:
        if not trace.get("site"):
            continue
        site = db.query(Warehouse).filter(Warehouse.code == trace["site"]).one()
        totals_before, mismatch_before = before[site.id]
        if site_totals(db, site) != totals_before:
            problems.append(f"{site.code}: tổng theo kho vật lý lệch sau khi gộp")
        fresh = ledger_mismatches(db, site) - mismatch_before
        if fresh:
            problems.append(f"{site.code}: {len(fresh)} dòng tồn lệch sổ kho sau khi gộp")
        if mismatch_before:
            print(f"Lưu ý {site.code}: {len(mismatch_before)} dòng tồn đã lệch sổ kho từ trước khi gộp (không do script)")
    problems += state_problems(db, [s for s in sites if s.code not in failed])
    for p in problems:
        print(f"KIỂM SAU KHI CHẠY: {p}")
    print(f"Đã gộp {len(traces)} kho; bỏ {len(failed)} kho{': ' + ', '.join(failed) if failed else ''}; "
          f"kiểm sau khi chạy: {'đạt' if not problems else f'{len(problems)} lỗi'}")
    return 0 if not problems and not failed else 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Gộp ngăn Dùng được, Chờ kiểm của mỗi kho vật lý về một ngăn.")
    parser.add_argument("--apply", action="store_true", help="Ghi thật (mặc định chỉ in)")
    parser.add_argument("--site", default=None, help="Chỉ chạy một kho vật lý (mã kho)")
    args = parser.parse_args()
    db = SessionLocal()
    try:
        code = run(db, args.apply, args.site)
    finally:
        db.close()
    sys.exit(code)


if __name__ == "__main__":
    main()

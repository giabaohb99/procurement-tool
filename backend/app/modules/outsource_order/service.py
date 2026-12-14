"""Nghiệp vụ lệnh gia công và NCC báo có hàng (kế hoạch 261207 P13, P14; SX-DH-42…54). Hàm không commit.

- **Lập lệnh** từ phần còn chưa lập lệnh của một dòng đơn sản xuất đã xác nhận (lập nhiều lần được), hoặc lệnh *Khác*. Lệnh
  **chụp định mức** lúc lập (`material_plan.bom_for`): SL cần mỗi vật tư = SL lệnh × định mức, làm tròn lên số nguyên với vật tư
  tính theo thùng.
- **Chuyển vật tư sang kho NCC** = lập **phiếu kho chuyển kho nháp** (qua TBP duyệt, Điều phối kho ghi sổ như mọi phiếu kho),
  phiếu mang `origin_type = outsource_order`. Đã yêu cầu / đã chuyển của lệnh tính lại từ các phiếu đó (`refresh_transfers`).
- **Gửi đơn NCC:** Chưa gửi đơn → Chưa có lịch SX. NCC bật cờ *đủ vật tư mới gửi* thì chặn khi còn vật tư chưa chuyển đủ.
  Ghi ngày NCC hẹn có hàng → Đang SX.
- **NCC báo có hàng** (nhiều lần): cộng SL đã sản xuất, **trừ vật tư tại kho NCC theo định mức × SL** (máy ghi, chặn âm), so
  dung sai (mặc định 5 %, theo NCC): vượt mức trên thì phải bấm *nhận dư* (không thì ghi sự cố). Lệnh thành *Đủ điều kiện nhận hàng*.
- **Hoàn thành** tự động khi số đã nhập kho đạt ≥ SL lệnh × (1 − dung sai), hoặc bấm tay khi đã đủ điều kiện nhận hàng.
- **Hủy:** chưa gửi NCC thì hủy thẳng; đã gửi thì phải ghi NCC chấp nhận hủy (QT04 phần B, trường hợp NCC không chấp nhận thì
  lệnh giữ nguyên, chờ KD quyết nhận hàng hay chuyển sự cố). Mọi thay đổi tính lại đơn sản xuất và đơn CRM.
"""
from datetime import date, datetime
from decimal import ROUND_CEILING, Decimal

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.decision_codes import DecisionAction
from app.core.production_codes import (OutputTolerance, OutsourceOrderSource, OutsourceOrderStatus as S,
                                       ProductionConfirmStatus, SupplySource, label_of)
from app.core.stock_codes import StockBucket, StockDocStatus
from app.modules.decision_log.service import record_decision

from .model import OutsourceOrder, OutsourceOrderMaterial, OutsourceReceipt

ENTITY = "outsource_order"
ORIGIN = "outsource_order"
LIVE = (S.NOT_SENT, S.NO_SCHEDULE, S.IN_PRODUCTION, S.READY, S.PAUSED)
_Q3 = Decimal("0.001")


def _production(db: Session, po_id: int):
    from app.modules.production_order.model import ProductionOrder

    po = db.get(ProductionOrder, po_id) if po_id else None
    return po if po is not None and not po.is_deleted else None


def _recompute_parent(db: Session, order: OutsourceOrder) -> None:
    from app.modules.production_order import service as po_service

    po = _production(db, order.production_order_id)
    if po is not None:
        po_service.recompute_production_status(db, po)


def tolerance_pct(db: Session, supplier_id: int) -> Decimal:
    from app.modules.production_order.service import profile_of

    prof = profile_of(db, supplier_id)
    return Decimal(prof.tolerance_pct) if prof is not None else Decimal(5)


# ── Lập, sửa ──────────────────────────────────────────────────────────────────

def _snapshot_materials(db: Session, order: OutsourceOrder, user_id: int) -> list[str]:
    from app.modules.production_order import material_plan

    db.query(OutsourceOrderMaterial).filter(OutsourceOrderMaterial.order_id == order.id).delete()
    mats, warnings = material_plan.bom_for(db, order.product_code)
    for m in mats:
        req = Decimal(order.qty) * m["qty_per_unit"]
        #  Vật tư dạng 1 / n (thùng, nhãn thùng, thùng con) làm tròn LÊN số nguyên — 4,25 thùng là 5 thùng; BTP tính kg
        #  (0,015 / gói) giữ 3 số lẻ, không thành 61 kg cho 60,03 kg.
        req = req.quantize(Decimal(1), rounding=ROUND_CEILING) if material_plan.whole_pack_size(m["qty_per_unit"])             else req.quantize(_Q3)
        db.add(OutsourceOrderMaterial(order_id=order.id, material_code=m["material_code"], material_name=m["material_name"],
                                      unit=m["unit"], role=m["role"], qty_per_unit=m["qty_per_unit"],
                                      supply_source=m["supply_source"], qty_required=req, created_by=user_id,
                                      updated_by=user_id))
    db.flush()
    return warnings


def create(db: Session, data, user) -> tuple[OutsourceOrder, list[str]]:
    from app.core.utils import generate_code
    from app.modules.product.model import Product
    from app.modules.production_order import material_plan
    from app.modules.production_order.model import ProductionOrderLine
    from app.modules.production_order.service import profile_of
    from app.modules.stock_doc import approver_picker as picker

    order = OutsourceOrder(source=int(data.source), qty=data.qty, qty_sample=data.qty_sample, due_date=data.due_date,
                           formula=data.formula, color=data.color, kind=int(data.kind), priority=int(data.priority),
                           note=data.note, status=int(S.NOT_SENT), created_by=user.id, updated_by=user.id)
    if data.source == OutsourceOrderSource.FROM_ORDER:
        line = db.get(ProductionOrderLine, data.production_order_line_id) if data.production_order_line_id else None
        po = _production(db, line.order_id) if line else None
        if line is None or po is None:
            raise HTTPException(422, "Chọn dòng của đơn sản xuất để lập lệnh")
        if po.confirm_status != ProductionConfirmStatus.CONFIRMED:
            raise HTTPException(400, f"Đơn sản xuất {po.code} chưa được QLSX xác nhận")
        remaining = Decimal(line.qty_needed) - Decimal(line.qty_planned or 0)
        if Decimal(data.qty) > remaining:
            raise HTTPException(422, f"Dòng {line.product_code} chỉ còn {max(remaining, Decimal(0)).normalize():f} "
                                     f"{line.unit} chưa lập lệnh")
        order.production_order_id, order.production_order_line_id, order.production_order_code = po.id, line.id, po.code
        order.company_id, order.product_code = po.company_id, line.product_code
        order.supplier_id = int(data.supplier_id or po.supplier_id)
        order.due_date = data.due_date or po.production_due
    else:
        if not data.product_code.strip() or not data.company_id:
            raise HTTPException(422, "Lệnh Khác phải có mã thành phẩm và công ty sở hữu")
        if not data.note.strip():
            raise HTTPException(422, "Lệnh Khác (mẫu, R&D, sản xuất bù) phải ghi lý do ở Ghi chú")
        picker.check_company(db, data.company_id)
        order.company_id, order.product_code, order.supplier_id = data.company_id, data.product_code.strip(), data.supplier_id
    from app.modules.production_order.service import _supplier

    _supplier(db, order.supplier_id)
    product = db.query(Product).filter(Product.code == order.product_code).first()
    if product is None:
        raise HTTPException(422, f"Mã {order.product_code} không có trong danh mục")
    order.product_name, order.unit = product.name or "", product.unit or ""
    order.carton_qty = material_plan.carton_qty_of(db, order.product_code)
    prof = profile_of(db, order.supplier_id)
    order.supplier_warehouse_code = (data.supplier_warehouse_code or (prof.warehouse_code if prof else "")).strip()
    order.code = generate_code(db, OutsourceOrder, f"LGC{date.today():%y%m}")
    db.add(order)
    db.flush()
    warnings = _snapshot_materials(db, order, user.id)
    _recompute_parent(db, order)
    return order, warnings


def ensure_not_sent(order: OutsourceOrder) -> None:
    if order.status != S.NOT_SENT:
        raise HTTPException(400, "Chỉ sửa được lệnh chưa gửi NCC")


def update(db: Session, order: OutsourceOrder, data, user) -> None:
    ensure_not_sent(order)
    fields = data.model_fields_set
    if "qty" in fields and data.qty is not None and Decimal(data.qty) != Decimal(order.qty):
        if order.production_order_line_id:
            from app.modules.production_order.model import ProductionOrderLine

            line = db.get(ProductionOrderLine, order.production_order_line_id)
            room = Decimal(line.qty_needed) - Decimal(line.qty_planned) + Decimal(order.qty)
            if Decimal(data.qty) > room:
                raise HTTPException(422, f"Chỉ còn {room.normalize():f} chưa lập lệnh")
        order.qty = data.qty
        _snapshot_materials(db, order, user.id)
    for k in ("supplier_warehouse_code", "formula", "color", "kind", "priority", "note"):
        if k in fields and getattr(data, k) is not None:
            setattr(order, k, getattr(data, k))
    if "due_date" in fields:
        order.due_date = data.due_date
    order.updated_by = user.id
    db.flush()
    _recompute_parent(db, order)


# ── Vật tư: chuyển sang kho NCC ─────────────────────────────────────────────────

def materials_of(db: Session, order_id: int) -> list[OutsourceOrderMaterial]:
    return (db.query(OutsourceOrderMaterial).filter(OutsourceOrderMaterial.order_id == order_id)
            .order_by(OutsourceOrderMaterial.id).all())


def refresh_transfers(db: Session, order: OutsourceOrder) -> None:
    """Đã yêu cầu = dòng phiếu chuyển chưa hủy; đã chuyển = dòng phiếu đã ghi sổ (phiếu có `origin` là lệnh này)."""
    from app.modules.stock_doc.model import StockDoc, StockDocLine

    rows = (db.query(StockDocLine.product_code, StockDoc.status, func.sum(StockDocLine.qty))
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDoc.origin_type == ORIGIN, StockDoc.origin_id == order.id, StockDoc.is_deleted.is_(False))
            .group_by(StockDocLine.product_code, StockDoc.status).all())
    requested: dict[str, Decimal] = {}
    transferred: dict[str, Decimal] = {}
    for code, status, q in rows:
        if status == StockDocStatus.CANCELLED:
            continue
        requested[code] = requested.get(code, Decimal(0)) + Decimal(q or 0)
        if status == StockDocStatus.POSTED:
            transferred[code] = transferred.get(code, Decimal(0)) + Decimal(q or 0)
    for m in materials_of(db, order.id):
        m.qty_requested = requested.get(m.material_code, Decimal(0))
        m.qty_transferred = transferred.get(m.material_code, Decimal(0))
    db.flush()


def on_stock_doc_changed(db: Session, doc) -> None:
    """Gọi từ phiếu kho khi phiếu do lệnh sinh ra được ghi sổ / hủy."""
    if getattr(doc, "origin_type", "") != ORIGIN or not doc.origin_id:
        return
    order = db.get(OutsourceOrder, doc.origin_id)
    if order is not None:
        refresh_transfers(db, order)


def request_transfer(db: Session, order: OutsourceOrder, data, user):
    from app.modules.stock_doc import service as sd_service
    from app.modules.stock_doc.schema import StockDocCreate, StockDocLineIn

    from .stock_posting import txn_type_id

    if order.status not in LIVE:
        raise HTTPException(400, "Lệnh đã hoàn thành hoặc đã hủy")
    if not order.supplier_warehouse_code:
        raise HTTPException(422, "Lệnh chưa có kho tại NCC; khai kho NCC trên lệnh hoặc ở thông số NCC")
    if data.from_warehouse_code.strip() == order.supplier_warehouse_code:
        raise HTTPException(422, "Kho xuất phải khác kho tại NCC")
    refresh_transfers(db, order)
    mats = {m.material_code: m for m in materials_of(db, order.id) if m.supply_source == SupplySource.COMPANY}
    if data.lines:
        wanted = {}
        for ln in data.lines:
            m = mats.get(ln.material_code)
            if m is None:
                raise HTTPException(422, f"Mã {ln.material_code} không có trong vật tư công ty cấp của lệnh")
            wanted[ln.material_code] = wanted.get(ln.material_code, Decimal(0)) + Decimal(ln.qty)
    else:
        wanted = {c: Decimal(m.qty_required) - Decimal(m.qty_requested) for c, m in mats.items()}
    wanted = {c: q for c, q in wanted.items() if q > 0}
    if not wanted:
        raise HTTPException(400, "Vật tư của lệnh đã được yêu cầu chuyển đủ")
    doc = sd_service.create(db, StockDocCreate(
        doc_date=date.today(), txn_type_id=txn_type_id(db, "XUAT_CHUYEN_KHO"), company_id=order.company_id,
        approver_user_id=data.approver_user_id, from_warehouse_code=data.from_warehouse_code.strip(),
        to_warehouse_code=order.supplier_warehouse_code,
        reason=f"Chuyển vật tư sang NCC cho lệnh gia công {order.code} ({order.product_code})"[:500],
        lines=[StockDocLineIn(product_code=c, qty=q) for c, q in sorted(wanted.items())]), user)
    doc.origin_type, doc.origin_id = ORIGIN, order.id
    db.flush()
    refresh_transfers(db, order)
    return doc


def materials_ready(db: Session, order: OutsourceOrder) -> bool:
    mats = [m for m in materials_of(db, order.id) if m.supply_source == SupplySource.COMPANY]
    return all(Decimal(m.qty_transferred) >= Decimal(m.qty_required) for m in mats)


# ── Gửi đơn, tiến độ, tạm ngưng ──────────────────────────────────────────────────

def send(db: Session, order: OutsourceOrder, user) -> None:
    from app.modules.production_order.service import profile_of

    ensure_not_sent(order)
    refresh_transfers(db, order)
    prof = profile_of(db, order.supplier_id)
    if prof is not None and prof.require_materials_before_send and not materials_ready(db, order):
        raise HTTPException(409, "NCC này chỉ nhận đơn khi đã đủ vật tư: còn vật tư chưa chuyển đủ sang kho NCC")
    order.status, order.sent_at, order.updated_by = int(S.NO_SCHEDULE), datetime.now(), user.id
    record_decision(db, user.id, ENTITY, order.id, DecisionAction.SUBMIT, doc_code=order.code,
                    evidence=[("NCC", _supplier_name(db, order.supplier_id)), ("Thành phẩm", order.product_code),
                              ("SL", f"{Decimal(order.qty).normalize():f}")])
    _recompute_parent(db, order)


def update_progress(db: Session, order: OutsourceOrder, data, user) -> None:
    if order.status not in (S.NO_SCHEDULE, S.IN_PRODUCTION, S.READY, S.PAUSED):
        raise HTTPException(400, "Chỉ cập nhật tiến độ cho lệnh đã gửi NCC và chưa xong")
    fields = data.model_fields_set
    if "supplier_confirmed_at" in fields:
        order.supplier_confirmed_at = data.supplier_confirmed_at
    if "expected_date" in fields:
        order.expected_date = data.expected_date
        if data.expected_date and order.status == S.NO_SCHEDULE:
            order.status = int(S.IN_PRODUCTION)
    if "progress_note" in fields and data.progress_note is not None:
        order.progress_note = data.progress_note
    order.updated_by = user.id
    _recompute_parent(db, order)


def set_paused(db: Session, order: OutsourceOrder, paused: bool, note: str, user) -> None:
    if paused:
        if order.status not in (S.NO_SCHEDULE, S.IN_PRODUCTION, S.READY):
            raise HTTPException(400, "Chỉ tạm ngưng được lệnh đang chạy")
        order.status = int(S.PAUSED)
    else:
        if order.status != S.PAUSED:
            raise HTTPException(400, "Lệnh không ở trạng thái tạm ngưng")
        order.status = int(S.READY if Decimal(order.qty_produced or 0) > 0 else
                           S.IN_PRODUCTION if order.expected_date else S.NO_SCHEDULE)
    if note:
        order.progress_note = note[:500]
    order.updated_by = user.id
    _recompute_parent(db, order)


def cancel(db: Session, order: OutsourceOrder, reason: str, supplier_accepted: bool, user) -> None:
    if order.status not in LIVE:
        raise HTTPException(400, "Lệnh đã hoàn thành hoặc đã hủy")
    if Decimal(order.qty_produced or 0) > 0:
        raise HTTPException(409, "NCC đã báo có hàng cho lệnh này; nhận phần đã làm hoặc chuyển sự cố, không hủy cả lệnh")
    if order.status != S.NOT_SENT and not supplier_accepted:
        raise HTTPException(409, "Lệnh đã gửi NCC: chỉ hủy khi NCC chấp nhận hủy. NCC không chấp nhận thì giữ lệnh, chờ Kinh "
                                 "doanh quyết nhận hàng hay chuyển sự cố")
    order.status, order.cancel_reason, order.updated_by = int(S.CANCELLED), reason[:500], user.id
    record_decision(db, user.id, ENTITY, order.id, DecisionAction.CANCEL, doc_code=order.code, reason=reason,
                    evidence=[("NCC chấp nhận hủy", "Có" if supplier_accepted else "Chưa gửi NCC")])
    _recompute_parent(db, order)


def complete(db: Session, order: OutsourceOrder, user) -> None:
    if order.status not in (S.READY, S.IN_PRODUCTION):
        raise HTTPException(400, "Chỉ hoàn thành được lệnh NCC đã có hàng")
    order.status, order.updated_by = int(S.DONE), user.id
    record_decision(db, user.id, ENTITY, order.id, DecisionAction.CONFIRM, doc_code=order.code,
                    evidence=[("SL đã sản xuất", f"{Decimal(order.qty_produced).normalize():f}"),
                              ("SL đã nhập kho", f"{Decimal(order.qty_stocked).normalize():f}")])
    _recompute_parent(db, order)


# ── NCC báo có hàng ───────────────────────────────────────────────────────────────

def tolerance_state(db: Session, order: OutsourceOrder) -> int:
    tol = tolerance_pct(db, order.supplier_id) / 100
    produced, qty = Decimal(order.qty_produced or 0), Decimal(order.qty)
    if produced > qty * (1 + tol):
        return int(OutputTolerance.OVER)
    if produced < qty * (1 - tol):
        return int(OutputTolerance.SHORT)
    return int(OutputTolerance.OK)


def record_receipt(db: Session, order: OutsourceOrder, data, user) -> OutsourceReceipt:
    from app.core.utils import generate_code

    from .stock_posting import post_moves

    if order.status not in (S.NO_SCHEDULE, S.IN_PRODUCTION, S.READY):
        raise HTTPException(400, "Chỉ ghi báo có hàng cho lệnh đã gửi NCC, đang chạy")
    tol = tolerance_pct(db, order.supplier_id) / 100
    new_total = Decimal(order.qty_produced or 0) + Decimal(data.qty)
    if new_total > Decimal(order.qty) * (1 + tol) and not data.accept_over:
        raise HTTPException(409, f"Tổng SL NCC làm ({new_total.normalize():f}) vượt dung sai {tol * 100:.0f}% của lệnh "
                                 f"({Decimal(order.qty).normalize():f}): Kinh doanh đồng ý nhận dư thì bấm nhận dư, "
                                 "không thì chuyển sự cố")
    if not order.supplier_warehouse_code:
        raise HTTPException(422, "Lệnh chưa có kho tại NCC, chưa trừ vật tư được")
    receipt = OutsourceReceipt(order_id=order.id, report_date=data.report_date, qty=data.qty, lot_no=data.lot_no.strip(),
                               mfg_date=data.mfg_date, expiry_date=data.expiry_date, note=data.note,
                               created_by=user.id, updated_by=user.id)
    receipt.qty_carton = (Decimal(data.qty) / Decimal(order.carton_qty)).quantize(_Q3) if order.carton_qty else Decimal(0)
    receipt.code = generate_code(db, OutsourceReceipt, f"BCH{date.today():%y%m}")
    db.add(receipt)
    db.flush()
    #  Trừ vật tư công ty cấp tại kho NCC theo định mức × SL (từ phần đang giữ cho lệnh). NCC bật *Trừ theo thùng chẵn* thì vật
    #  tư dạng 1 / n (nhãn thùng, thùng, thùng con) trừ số thùng chẵn của TỔNG đã làm trừ phần đã trừ — phần lẻ cộng dồn lần sau.
    from app.modules.production_order.material_plan import whole_pack_size
    from app.modules.production_order.service import profile_of

    prof = profile_of(db, order.supplier_id)
    whole = bool(prof is not None and prof.consume_whole_packs)
    moves, consumed = [], []
    for m in materials_of(db, order.id):
        if m.supply_source != SupplySource.COMPANY:
            continue
        pack = whole_pack_size(m.qty_per_unit) if whole else None
        if pack:
            use = Decimal(int(new_total // pack)) - Decimal(m.qty_consumed or 0)
        else:
            use = (Decimal(data.qty) * Decimal(m.qty_per_unit)).quantize(_Q3)
        if use <= 0:
            continue
        moves.append({"warehouse_code": order.supplier_warehouse_code, "product_code": m.material_code,
                      "product_name": m.material_name, "unit": m.unit, "qty": -use, "bucket": StockBucket.ACTUAL})
        consumed.append((m, use))
    if moves:
        post_moves(db, company_id=order.company_id, moves=moves, txn_code="DON_XUAT_SAN_XUAT",
                   ref_type="outsource_receipt", ref_id=receipt.id,
                   note=f"{order.code} · NCC báo có hàng {receipt.code} · trừ theo định mức", user_id=user.id)
    for m, use in consumed:
        m.qty_consumed = Decimal(m.qty_consumed or 0) + use
    order.qty_produced = new_total
    order.finished_date = data.report_date
    if order.status in (S.NO_SCHEDULE, S.IN_PRODUCTION):
        order.status = int(S.READY)
    order.updated_by = user.id
    record_decision(db, user.id, ENTITY, order.id, DecisionAction.POST, doc_code=order.code,
                    evidence=[("Lần báo", receipt.code), ("SL", f"{Decimal(data.qty).normalize():f}"),
                              ("Lô", receipt.lot_no or "—"), ("Nhận dư", "Có" if data.accept_over else "Không")])
    db.flush()
    _recompute_parent(db, order)
    return receipt


def after_stock_in(db: Session, order: OutsourceOrder) -> None:
    """Gọi sau khi nhập kho thành phẩm của một lần báo: cộng số đã nhập, tự hoàn thành khi đủ."""
    receipts = db.query(OutsourceReceipt).filter(OutsourceReceipt.order_id == order.id).all()
    order.qty_stocked = sum((Decimal(r.qty_stocked or 0) for r in receipts), Decimal(0))
    order.qty_defect = sum((Decimal(r.qty_failed or 0) for r in receipts if r.stocked_at), Decimal(0))
    tol = tolerance_pct(db, order.supplier_id) / 100
    if order.status == S.READY and Decimal(order.qty_stocked) >= Decimal(order.qty) * (1 - tol):
        order.status = int(S.DONE)
    db.flush()
    _recompute_parent(db, order)


# ── Đọc ───────────────────────────────────────────────────────────────────────

def _supplier_name(db: Session, supplier_id: int) -> str:
    from app.modules.supplier.model import Supplier

    sup = db.get(Supplier, supplier_id) if supplier_id else None
    return sup.name if sup else ""


def lateness_days(order: OutsourceOrder) -> int | None:
    """Số ngày lệch = ngày NCC SX xong (hoặc hôm nay nếu chưa xong) − ngày yêu cầu sẵn kho; dương là trễ."""
    if not order.due_date:
        return None
    end = order.finished_date or (date.today() if order.status in LIVE else None)
    return (end - order.due_date).days if end else None


def serialize(db: Session, orders: list[OutsourceOrder], with_detail: bool = False) -> list[dict]:
    from app.modules.company.model import Company
    from app.modules.supplier.model import Supplier

    sup_ids = {o.supplier_id for o in orders} - {0}
    suppliers = {r.id: r.name for r in db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_(sup_ids))} if sup_ids else {}
    cids = {o.company_id for o in orders} - {0}
    companies = {r.id: r.name for r in db.query(Company.id, Company.name).filter(Company.id.in_(cids))} if cids else {}
    out = []
    for o in orders:
        row = {c.name: getattr(o, c.name) for c in OutsourceOrder.__table__.columns}
        for k in ("qty", "qty_sample", "qty_produced", "qty_stocked", "qty_defect"):
            row[k] = float(row[k] or 0)
        tol = tolerance_state(db, o) if Decimal(o.qty_produced or 0) > 0 else 0
        late = lateness_days(o)
        row.update(status_label=label_of("outsource_order_status", o.status), kind_label=label_of("outsource_order_kind", o.kind),
                   source_label=label_of("outsource_order_source", o.source), priority_label=label_of("priority", o.priority),
                   supplier_name=suppliers.get(o.supplier_id, ""), company_name=companies.get(o.company_id, ""),
                   tolerance_state=tol, tolerance_label=label_of("output_tolerance", tol) if tol else "",
                   lateness_days=late, is_late=late is not None and late > 0,
                   qty_carton=float((Decimal(o.qty) / Decimal(o.carton_qty)).quantize(_Q3)) if o.carton_qty else None)
        if with_detail:
            refresh_transfers(db, o)
            row["materials"] = [{"id": m.id, "material_code": m.material_code, "material_name": m.material_name,
                                 "unit": m.unit, "role": m.role, "qty_per_unit": float(m.qty_per_unit),
                                 "supply_source": m.supply_source,
                                 "supply_source_label": label_of("supply_source", m.supply_source),
                                 "qty_required": float(m.qty_required), "qty_requested": float(m.qty_requested),
                                 "qty_transferred": float(m.qty_transferred), "qty_consumed": float(m.qty_consumed),
                                 #  Vật tư NCC / khách tự lo không chuyển từ kho công ty nên không có phần "còn phải chuyển"
                                 "qty_remaining_transfer": float(max(Decimal(m.qty_required) - Decimal(m.qty_requested),
                                                                     Decimal(0)))
                                 if m.supply_source == SupplySource.COMPANY else 0.0,
                                 "qty_held": float(max(Decimal(m.qty_transferred) - Decimal(m.qty_consumed), Decimal(0)))}
                                for m in materials_of(db, o.id)]
            row["materials_ready"] = materials_ready(db, o)
            row["receipts"] = receipts_of(db, o.id)
            row["transfer_docs"] = transfer_docs(db, o.id)
            row["tolerance_pct"] = float(tolerance_pct(db, o.supplier_id))
        out.append(row)
    return out


def receipts_of(db: Session, order_id: int) -> list[dict]:
    rows = db.query(OutsourceReceipt).filter(OutsourceReceipt.order_id == order_id).order_by(OutsourceReceipt.id).all()
    return [{"id": r.id, "code": r.code, "report_date": r.report_date, "qty": float(r.qty), "qty_carton": float(r.qty_carton),
             "lot_no": r.lot_no, "mfg_date": r.mfg_date, "expiry_date": r.expiry_date, "note": r.note,
             "qc_status": r.qc_status, "qc_status_label": label_of("qc_status", r.qc_status),
             "qty_passed": float(r.qty_passed), "qty_failed": float(r.qty_failed), "qty_stocked": float(r.qty_stocked),
             "stock_warehouse_code": r.stock_warehouse_code, "stocked_at": r.stocked_at} for r in rows]


def transfer_docs(db: Session, order_id: int) -> list[dict]:
    from app.core.stock_codes import STOCK_DOC_STATUS_LABELS
    from app.modules.stock_doc.model import StockDoc

    docs = (db.query(StockDoc).filter(StockDoc.origin_type == ORIGIN, StockDoc.origin_id == order_id,
                                      StockDoc.is_deleted.is_(False)).order_by(StockDoc.id).all())
    return [{"id": d.id, "code": d.code, "status": d.status,
             "status_label": STOCK_DOC_STATUS_LABELS.get(StockDocStatus(d.status), ""),
             "from_warehouse_code": d.from_warehouse_code, "to_warehouse_code": d.to_warehouse_code} for d in docs]


def planning_board(db: Session, user, start: date, end: date, supplier_id: int = 0) -> dict:
    """Bảng kế hoạch theo NCC (P12): lệnh còn chạy có hạn trong khoảng, cảnh báo ngày nghỉ NCC và hẹn trễ hơn hạn."""
    from app.core.auth import get_perm_profile
    from app.core.scoping import apply_scope
    from app.modules.production_order.model import SupplierProductionProfile

    q = (db.query(OutsourceOrder).filter(OutsourceOrder.is_deleted.is_(False),
                                         OutsourceOrder.status.in_([int(s) for s in LIVE]),
                                         OutsourceOrder.due_date >= start, OutsourceOrder.due_date <= end))
    if supplier_id:
        q = q.filter(OutsourceOrder.supplier_id == supplier_id)
    q = apply_scope(q, OutsourceOrder, ENTITY, user, get_perm_profile(db, user)).order_by(OutsourceOrder.due_date)
    orders = q.all()
    profiles = {p.supplier_id: p for p in db.query(SupplierProductionProfile)
                .filter(SupplierProductionProfile.supplier_id.in_({o.supplier_id for o in orders} or {0}))}
    groups: dict[int, dict] = {}
    for row, o in zip(serialize(db, orders), orders):
        prof = profiles.get(o.supplier_id)
        holidays = set((prof.holidays if prof else []) or [])
        warns = []
        if o.due_date and o.due_date.isoformat() in holidays:
            warns.append("Hạn sẵn kho rơi vào ngày nghỉ của NCC")
        if o.expected_date and o.expected_date.isoformat() in holidays:
            warns.append("Ngày NCC hẹn rơi vào ngày nghỉ của NCC")
        if o.expected_date and o.due_date and o.expected_date > o.due_date:
            warns.append(f"NCC hẹn trễ {(o.expected_date - o.due_date).days} ngày so với hạn")
        g = groups.setdefault(o.supplier_id, {"supplier_id": o.supplier_id, "supplier_name": row["supplier_name"],
                                              "holidays": sorted(holidays), "orders": []})
        g["orders"].append({**row, "warnings": warns})
    return {"from": start, "to": end, "suppliers": list(groups.values())}

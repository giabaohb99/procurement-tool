"""Tồn thành phẩm theo lô (14/12/2026). Hàm không commit.

**Một sổ duy nhất:** tồn của lô = tổng `tab_inventory_move` có `lot_id` đó, nhóm tồn thực tế, theo kho. Hàng chưa khai lô =
tồn của (công ty, kho, mã) trừ tổng các lô. Mọi đường xuất (phiếu kho, điều chỉnh, luân chuyển, xuất giao) đi qua
`split_out` nên lô nào bị trừ luôn rõ.

**Khả dụng cho đơn hàng** = tồn còn hạn − đang giữ cho đơn khác (phương án Chờ duyệt / Đã duyệt) − thành phẩm tạm giữ cho đơn
sản xuất. Lô hết hạn không được tính và không được chọn. Thứ tự lấy: **hạn gần nhất xuất trước**, lô không có hạn sau, hàng chưa
khai lô sau cùng.
"""
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.stock_codes import (FINISHED_LOT_SOURCE_LABELS, LOT_EXPIRY_STATE_LABELS, FinishedLotSource, LotExpiryState,
                                  StockBucket, StockPlanStatus)
from app.modules.inventory.model import Inventory, InventoryMove

from .model import FinishedLot, StockPlan, StockPlanLine

#  Còn từ ngần này ngày trở xuống là "Sắp hết hạn" (chỉ cảnh báo, vẫn dùng được).
NEAR_EXPIRY_DAYS = 180
HOLDING = (int(StockPlanStatus.PENDING), int(StockPlanStatus.APPROVED))
_ZERO = Decimal(0)


def fmt(qty) -> str:
    """Số lượng gọn để ghép câu: 8801, 12,5."""
    return f"{Decimal(str(qty or 0)).normalize():f}".replace(".", ",")


def expiry_state(expiry: date | None, today: date | None = None) -> LotExpiryState:
    if expiry is None:
        return LotExpiryState.UNKNOWN
    today = today or date.today()
    if expiry < today:
        return LotExpiryState.EXPIRED
    return LotExpiryState.NEAR_EXPIRY if expiry <= today + timedelta(days=NEAR_EXPIRY_DAYS) else LotExpiryState.VALID


# ── Số dư ─────────────────────────────────────────────────────────────────────

def balance_subquery(db: Session):
    """(lot_id, warehouse_code, qty) — tồn thực tế của từng lô ở từng kho."""
    return (db.query(InventoryMove.lot_id.label("lot_id"), InventoryMove.warehouse_code.label("warehouse_code"),
                     func.sum(InventoryMove.qty).label("qty"))
            .filter(InventoryMove.lot_id > 0, InventoryMove.bucket == int(StockBucket.ACTUAL))
            .group_by(InventoryMove.lot_id, InventoryMove.warehouse_code).subquery())


def held_subquery(db: Session):
    """(lot_id, warehouse_code, qty) — đang giữ cho đơn hàng theo phương án chưa xuất."""
    return (db.query(StockPlanLine.lot_id.label("lot_id"), StockPlanLine.warehouse_code.label("warehouse_code"),
                     func.sum(StockPlanLine.qty).label("qty"))
            .join(StockPlan, StockPlan.id == StockPlanLine.plan_id)
            .filter(StockPlan.status.in_(HOLDING), StockPlanLine.issued_at.is_(None), StockPlanLine.lot_id > 0)
            .group_by(StockPlanLine.lot_id, StockPlanLine.warehouse_code).subquery())


def held_for_orders(db: Session, company_id: int, codes: set[str], exclude_order_id: int = 0) -> dict[tuple, Decimal]:
    """{(mã, kho, lô): SL đang giữ cho đơn hàng} của một công ty, trừ phần giữ của chính `exclude_order_id`."""
    if not codes:
        return {}
    q = (db.query(StockPlanLine.product_code, StockPlanLine.warehouse_code, StockPlanLine.lot_id,
                  func.sum(StockPlanLine.qty))
         .join(StockPlan, StockPlan.id == StockPlanLine.plan_id)
         .filter(StockPlan.status.in_(HOLDING), StockPlanLine.issued_at.is_(None), StockPlan.company_id == company_id,
                 StockPlanLine.product_code.in_(codes)))
    if exclude_order_id:
        q = q.filter(StockPlan.sales_order_id != exclude_order_id)
    return {(c, w, int(lot)): Decimal(str(x or 0)) for c, w, lot, x in
            q.group_by(StockPlanLine.product_code, StockPlanLine.warehouse_code, StockPlanLine.lot_id)}


def held_at_warehouse(db: Session, company_id: int, warehouse_code: str, codes: set[str]) -> dict[str, Decimal]:
    """{mã: SL đang giữ cho đơn hàng ở kho này} — phiếu kho và đơn sản xuất không lấy lấn vào phần này."""
    out: dict[str, Decimal] = defaultdict(Decimal)
    for (code, wh, _lot), qty in held_for_orders(db, company_id, codes).items():
        if wh == warehouse_code:
            out[code] += qty
    return dict(out)


@dataclass
class Slot:
    """Một chỗ hàng lấy được: một lô (hoặc hàng chưa khai lô) ở một kho."""

    product_code: str
    warehouse_code: str
    lot: FinishedLot | None
    on_hand: Decimal
    held: Decimal
    free: Decimal
    expired: bool

    @property
    def lot_id(self) -> int:
        return self.lot.id if self.lot else 0


def _pick_order(slot: Slot) -> tuple:
    """Thứ tự nên lấy: có lô trước, hạn gần nhất trước, ngày sản xuất cũ trước."""
    lot = slot.lot
    return (lot is None, (lot.expiry_date if lot else None) or date.max, (lot.mfg_date if lot else None) or date.max,
            slot.lot_id, slot.warehouse_code)


def slots_of(db: Session, company_id: int, codes: set[str], exclude_order_id: int = 0) -> dict[str, list[Slot]]:
    """Các chỗ hàng của từng mã ở một công ty, xếp theo thứ tự nên lấy. Gồm cả lô hết hạn (`free` = 0) để màn hình nói được
    vì sao có tồn mà không dùng được."""
    from app.modules.production_order.service import reserved_finished

    codes = {c for c in codes if c}
    if not codes or not company_id:
        return {}
    db.flush()
    stock = {(r.product_code, r.warehouse_code): Decimal(str(r.qty or 0)) for r in
             db.query(Inventory).filter(Inventory.company_id == company_id, Inventory.product_code.in_(codes))}
    bal = balance_subquery(db)
    rows = (db.query(FinishedLot, bal.c.warehouse_code, bal.c.qty).join(bal, bal.c.lot_id == FinishedLot.id)
            .filter(FinishedLot.company_id == company_id, FinishedLot.product_code.in_(codes), bal.c.qty > 0).all())
    held = held_for_orders(db, company_id, codes, exclude_order_id)
    out: dict[str, list[Slot]] = defaultdict(list)
    in_lots: dict[tuple, Decimal] = defaultdict(Decimal)
    for lot, wh, raw in rows:
        qty = Decimal(str(raw))
        in_lots[(lot.product_code, wh)] += qty
        kept = held.get((lot.product_code, wh, lot.id), _ZERO)
        expired = expiry_state(lot.expiry_date) == LotExpiryState.EXPIRED
        free = _ZERO if expired else max(qty - kept, _ZERO)
        out[lot.product_code].append(Slot(lot.product_code, wh, lot, qty, kept, free, expired))
    for (code, wh), qty in stock.items():
        loose = qty - in_lots.get((code, wh), _ZERO)
        if loose > 0:
            kept = held.get((code, wh, 0), _ZERO)
            out[code].append(Slot(code, wh, None, loose, kept, max(loose - kept, _ZERO), False))
    for code, slots in out.items():
        slots.sort(key=_pick_order)
        #  Thành phẩm tạm giữ cho đơn sản xuất chỉ biết kho, không biết lô: trừ từ chỗ nên lấy sau cùng.
        for wh in {s.warehouse_code for s in slots}:
            keep = reserved_finished(db, company_id, wh, code)
            for s in reversed([x for x in slots if x.warehouse_code == wh]):
                cut = min(keep, s.free)
                s.free, s.held, keep = s.free - cut, s.held + cut, keep - cut
    return dict(out)


def split_out(db: Session, company_id: int, warehouse_code: str, product_code: str, qty) -> list[tuple[int, Decimal]]:
    """Chia một lượt xuất của (công ty, kho, mã) ra từng lô: hạn gần nhất trước (kể cả lô đã hết hạn — phiếu xuất xử lý hàng),
    không lấy vào phần đang giữ cho đơn hàng; không đủ lô thì phần còn lại trừ vào hàng chưa khai lô (`lot_id` = 0)."""
    need = Decimal(str(qty))
    db.flush()
    bal = balance_subquery(db)
    rows = (db.query(FinishedLot, bal.c.qty).join(bal, bal.c.lot_id == FinishedLot.id)
            .filter(FinishedLot.company_id == company_id, FinishedLot.product_code == product_code,
                    bal.c.warehouse_code == warehouse_code, bal.c.qty > 0).all())
    held = held_for_orders(db, company_id, {product_code}) if rows else {}
    out: list[tuple[int, Decimal]] = []
    for lot, have in sorted(rows, key=lambda r: (r[0].expiry_date or date.max, r[0].mfg_date or date.max, r[0].id)):
        take = min(need, max(Decimal(str(have)) - held.get((product_code, warehouse_code, lot.id), _ZERO), _ZERO))
        if take > 0:
            out.append((lot.id, take))
            need -= take
        if need <= 0:
            break
    if need > 0:
        out.append((0, need))
    return out


def lot_in_company(db: Session, lot_id: int, company_id: int, user_id: int) -> int:
    """Lô tương ứng ở công ty khác khi chuyển công ty: cùng số lô, hạn, lệnh sản xuất; chưa có thì chép ra."""
    lot = db.get(FinishedLot, lot_id) if lot_id else None
    if lot is None or lot.company_id == company_id:
        return lot_id or 0
    twin = (db.query(FinishedLot)
            .filter(FinishedLot.company_id == company_id, FinishedLot.product_code == lot.product_code,
                    FinishedLot.lot_no == lot.lot_no, FinishedLot.receipt_id == lot.receipt_id,
                    FinishedLot.expiry_date == lot.expiry_date).first())
    if twin is None:
        skip = {"id", "company_id", "qty_in", "created_at", "updated_at", "created_by", "updated_by"}
        copied = {c.name: getattr(lot, c.name) for c in FinishedLot.__table__.columns if c.name not in skip}
        twin = FinishedLot(**copied, company_id=company_id, qty_in=0, created_by=user_id, updated_by=user_id)
        db.add(twin)
        db.flush()
    return twin.id


# ── Tạo, sửa lô ───────────────────────────────────────────────────────────────

def create_from_receipt(db: Session, receipt, order, qty, user_id: int) -> FinishedLot:
    """Nhập kho thành phẩm từ lệnh gia công thì sinh lô: số lô, ngày SX, HSD theo lần NCC báo (đã đối chiếu KCS)."""
    from app.modules.supplier.model import Supplier

    sup = db.get(Supplier, order.supplier_id) if order.supplier_id else None
    lot = FinishedLot(company_id=order.company_id, product_code=order.product_code, product_name=order.product_name,
                      unit=order.unit, lot_no=receipt.lot_no or "", mfg_date=receipt.mfg_date,
                      expiry_date=receipt.expiry_date, producer_supplier_id=order.supplier_id,
                      producer_name=((sup.name or sup.code) if sup else "")[:255],
                      source=int(FinishedLotSource.PRODUCTION), outsource_order_id=order.id,
                      outsource_order_code=order.code, production_order_code=order.production_order_code or "",
                      receipt_id=receipt.id, receipt_code=receipt.code, qty_in=qty, stocked_at=datetime.now(),
                      created_by=user_id, updated_by=user_id)
    db.add(lot)
    db.flush()
    return lot


def _check_dates(mfg: date | None, expiry: date | None) -> None:
    if mfg and expiry and expiry < mfg:
        raise HTTPException(422, "Hạn sử dụng trước ngày sản xuất")


def create_opening(db: Session, data, company_id: int, user) -> FinishedLot:
    """Khai lô cho hàng tồn. `from_unassigned`: gắn số lô cho hàng ĐANG có trong sổ mà chưa khai lô (tồn không đổi); không thì
    là nhập thêm tồn đầu (tồn tăng)."""
    from app.modules.catalog.model import Warehouse
    from app.modules.outsource_order.stock_posting import post_moves
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier

    product = db.query(Product).filter(Product.code == data.product_code).first()
    if product is None:
        raise HTTPException(422, f"Mã {data.product_code} không có trong danh mục")
    if not db.query(Warehouse.id).filter(Warehouse.code == data.warehouse_code).first():
        raise HTTPException(422, f"Kho {data.warehouse_code} không có trong danh mục kho")
    _check_dates(data.mfg_date, data.expiry_date)
    dup = (db.query(FinishedLot.id).filter(FinishedLot.company_id == company_id, FinishedLot.product_code == product.code,
                                           FinishedLot.lot_no == data.lot_no).first())
    if dup:
        raise HTTPException(409, f"Lô {data.lot_no} của mã {product.code} đã khai")
    sup = db.get(Supplier, data.producer_supplier_id) if data.producer_supplier_id else None
    if data.producer_supplier_id and sup is None:
        raise HTTPException(422, "Đơn vị sản xuất không có trong danh mục NCC")
    qty = Decimal(data.qty)
    if data.from_unassigned:
        loose = next((s for s in slots_of(db, company_id, {product.code}).get(product.code, [])
                      if s.lot is None and s.warehouse_code == data.warehouse_code), None)
        if loose is None or loose.free < qty:
            raise HTTPException(409, f"Kho {data.warehouse_code} chỉ còn {fmt(loose.free if loose else 0)} {product.unit} mã "
                                     f"{product.code} chưa khai lô")
    lot = FinishedLot(company_id=company_id, product_code=product.code, product_name=product.name or "",
                      unit=product.unit or "", lot_no=data.lot_no, mfg_date=data.mfg_date, expiry_date=data.expiry_date,
                      producer_supplier_id=sup.id if sup else 0, producer_name=((sup.name or sup.code) if sup else "")[:255],
                      source=int(FinishedLotSource.OPENING), outsource_order_code=data.outsource_order_code,
                      production_order_code=data.production_order_code, qty_in=qty, stocked_at=datetime.now(),
                      note=data.note, created_by=user.id, updated_by=user.id)
    db.add(lot)
    db.flush()
    if data.from_unassigned:
        _tag_unassigned(db, lot, data.warehouse_code, qty, user.id)
    else:
        post_moves(db, company_id=company_id, txn_code="NHAP_DAU_KY", ref_type="finished_lot", ref_id=lot.id,
                   note=f"Khai lô {lot.lot_no}", user_id=user.id,
                   moves=[{"warehouse_code": data.warehouse_code, "product_code": product.code,
                           "product_name": product.name or "", "unit": product.unit or "", "qty": qty, "lot_id": lot.id}])
    return lot


def _tag_unassigned(db: Session, lot: FinishedLot, warehouse_code: str, qty: Decimal, user_id: int) -> None:
    """Gắn lô cho hàng có sẵn: ghi một cặp trừ / cộng cùng đơn giá nên tồn tổng và giá trị không đổi."""
    from app.modules.inventory.service import _find_row
    from app.modules.outsource_order.stock_posting import txn_type_id

    inv = _find_row(db, lot.company_id, warehouse_code, lot.product_code, lock=True)
    price = float(inv.avg_cost or 0) if inv else 0.0
    tt = txn_type_id(db, "NHAP_KHAC")
    for lot_id, signed in ((0, -qty), (lot.id, qty)):
        db.add(InventoryMove(company_id=lot.company_id, warehouse_code=warehouse_code, product_code=lot.product_code,
                             qty=signed, unit_price=price, bucket=int(StockBucket.ACTUAL), txn_type_id=tt, lot_id=lot_id,
                             ref_type="finished_lot", ref_id=lot.id, note=f"Gắn số lô {lot.lot_no}", created_by=user_id,
                             updated_by=user_id))
    db.flush()


def update_lot(db: Session, lot: FinishedLot, data, user) -> None:
    """Sửa số lô, ngày SX, HSD, ghi chú. Số lượng không sửa ở đây: lập phiếu kho."""
    fields = data.model_fields_set
    mfg = data.mfg_date if "mfg_date" in fields else lot.mfg_date
    expiry = data.expiry_date if "expiry_date" in fields else lot.expiry_date
    _check_dates(mfg, expiry)
    lot.mfg_date, lot.expiry_date = mfg, expiry
    if data.lot_no is not None:
        lot.lot_no = data.lot_no.strip()
    if data.note is not None:
        lot.note = data.note.strip()
    lot.updated_by = user.id
    db.flush()


# ── Đọc ───────────────────────────────────────────────────────────────────────

_LOT_FIELDS = ("id", "company_id", "product_code", "product_name", "unit", "lot_no", "mfg_date", "expiry_date",
               "producer_supplier_id", "producer_name", "source", "outsource_order_id", "outsource_order_code",
               "production_order_code", "receipt_code", "stocked_at", "note")


def company_names(db: Session, ids: set[int]) -> dict[int, str]:
    from app.modules.company.model import Company

    ids = {i for i in ids if i}
    return {r.id: r.name for r in db.query(Company.id, Company.name).filter(Company.id.in_(ids))} if ids else {}


def lot_dict(lot: FinishedLot, companies: dict[int, str]) -> dict:
    state = expiry_state(lot.expiry_date)
    return {**{k: getattr(lot, k) for k in _LOT_FIELDS}, "qty_in": float(lot.qty_in or 0),
            "company_name": companies.get(lot.company_id, ""),
            "source_label": FINISHED_LOT_SOURCE_LABELS.get(FinishedLotSource(lot.source), ""),
            "expiry_state": int(state), "expiry_state_label": LOT_EXPIRY_STATE_LABELS[state],
            "days_left": (lot.expiry_date - date.today()).days if lot.expiry_date else None}


def moves_of(db: Session, lot_id: int) -> list[dict]:
    """Sổ nhập / xuất của một lô, mới nhất trước (không kèm đơn giá)."""
    from app.core.audit import resolve_actor
    from app.modules.stock_doc.model import StockTxnType

    names = {t.id: t.name for t in db.query(StockTxnType.id, StockTxnType.name)}
    rows = (db.query(InventoryMove).filter(InventoryMove.lot_id == lot_id).order_by(InventoryMove.id.desc())
            .limit(200).all())
    who = {uid: resolve_actor(db, uid) for uid in {r.created_by for r in rows if r.created_by}}
    return [{"id": r.id, "at": r.created_at, "type_name": names.get(r.txn_type_id, "Điều chỉnh"), "bucket": r.bucket,
             "warehouse_code": r.warehouse_code, "qty": float(r.qty or 0), "note": r.note,
             "operator_name": who.get(r.created_by, "")} for r in rows]


def slot_dict(s: Slot) -> dict:
    lot = s.lot
    return {"lot_id": s.lot_id, "lot_no": lot.lot_no if lot else "",
            "receipt_code": lot.receipt_code if lot else "", "warehouse_code": s.warehouse_code,
            "mfg_date": lot.mfg_date if lot else None, "expiry_date": lot.expiry_date if lot else None,
            "expiry_state": int(expiry_state(lot.expiry_date if lot else None)),
            "outsource_order_code": lot.outsource_order_code if lot else "",
            "producer_name": lot.producer_name if lot else "", "free": float(s.free), "on_hand": float(s.on_hand)}


def check_lines(db: Session, company_id: int, lines: list[tuple[str, Decimal]], exclude_order_id: int = 0) -> list[dict]:
    """Đối chiếu từng dòng đơn hàng với tồn khả dụng của công ty đặt hàng. Hai dòng cùng mã thì dòng sau chỉ còn phần dòng
    trước chưa lấy. Trả kèm lô nên lấy, tồn hết hạn, tồn công ty khác (muốn dùng phải chuyển công ty) và số đang sản xuất."""
    from app.modules.production_order.material_plan import finished_stock_lookup

    codes = {c for c, _ in lines if c}
    slots = slots_of(db, company_id, codes, exclude_order_id)
    look = {r["product_code"]: r for r in finished_stock_lookup(db, sorted(codes))}
    used: dict[str, Decimal] = defaultdict(Decimal)
    out = []
    for code, raw in lines:
        mine, found = slots.get(code, []), look.get(code, {})
        qty = Decimal(raw or 0)
        free_total = sum((s.free for s in mine), _ZERO)
        free = max(free_total - used[code], _ZERO)
        usable = min(free, qty)
        used[code] += usable
        other = sum(x["qty"] for x in found.get("stock", []) if x["company_id"] != company_id and x["qty"] > 0)
        out.append({"product_code": code, "qty": float(qty), "available": float(free), "free_total": float(free_total),
                    "usable": float(usable),
                    "shortage": float(max(qty - free, _ZERO)), "on_hand": float(sum((s.on_hand for s in mine), _ZERO)),
                    "held": float(sum((s.held for s in mine), _ZERO)),
                    "expired": float(sum((s.on_hand for s in mine if s.expired), _ZERO)),
                    "other_companies": float(other), "in_production": found.get("in_production", 0.0),
                    "lots": [slot_dict(s) for s in mine if s.free > 0][:20]})
    return out

"""Dữ liệu ra của màn thủ kho (bao-CR-810, tài liệu Kho 03 mục 6.3): DANH SÁCH TRẮNG, không gọi serializer của ĐMH.

Bị loại: mọi ô tiền, thuế, tỷ giá, chi phí thu mua, hóa đơn, điều khoản thanh toán, ghi chú tự do, tệp đính kèm, bình luận. Lần
nhận chỉ trả số phiếu, id, số lượng, kho, ngày, người lập.
"""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.status_codes import PO_PROGRESS_STATUS
from app.core.stock_codes import DELIVERY_SOURCE_LABELS, PoSyncMode, ReceiptState, StockDocStatus
from app.core.vn_time import vn_today
from app.modules.catalog.model import Warehouse
from app.modules.catalog.warehouse_rules import warehouse_labels
from app.modules.company.model import Company
from app.modules.product.model import Product, ProductBrand
from app.modules.purchase_order.base_service import PROG_CANCELLED, PROG_NOT_ORDERED, open_delivery_qtys
from app.modules.stock.receipt_brand import NO_BRAND_RECEIPT_LABEL

from .receiving_service import PoView, allowed_warehouses, mismatch_hint, stock_gap, unit_plan, warehouse_row

_RECEIPT_SOURCE_LABELS = {int(PoSyncMode.STOCK_SCREEN): "Kho", int(PoSyncMode.RECEIVING): "Kho",
                          int(PoSyncMode.FROM_PO): "Từ ĐMH"}


def _num(value) -> float:
    return float(value or 0)


def _company_names(db: Session, ids: set) -> dict:
    ids = {i for i in ids if i}
    return dict(db.query(Company.id, Company.name).filter(Company.id.in_(ids)).all()) if ids else {}


def _open_qtys(item, deliveries) -> dict[int, float]:
    """Số còn chờ của từng lần giao, theo đơn vị dòng. `deliveries`: MỌI lần giao của dòng, kể cả lần người xem không thấy."""
    return open_delivery_qtys(deliveries, item.unit, _num(item.qty_order) - sum(_num(d.received_qty) for d in deliveries))


def _next_promise(deliveries, open_qtys: dict[int, float]) -> str:
    """Hẹn giao gần nhất của các lần giao chưa nhận đủ: ngày hẹn sớm nhất từ hôm nay; không có thì ngày hẹn muộn nhất đã qua."""
    today = vn_today().isoformat()
    dates = [d.promised_date for d in deliveries if (d.promised_date or "").strip()
             and open_qtys.get(d.id, 0) > 0]
    upcoming = sorted(x for x in dates if x >= today)
    if upcoming:
        return upcoming[0]
    return max(dates) if dates else ""


def serialize_list(db: Session, access, pos: list) -> list[dict]:
    """Dòng của danh sách 5.1: không cột tiền."""
    from app.modules.purchase_order.model import PODelivery, POItem

    if not pos:
        return []
    ids = [p.id for p in pos]
    items = db.query(POItem).filter(POItem.po_id.in_(ids)).all()
    deliveries = db.query(PODelivery).filter(PODelivery.po_id.in_(ids)).all()
    companies = _company_names(db, {p.company_id for p in pos})
    by_code = {w.code: w for w in access.warehouses.values()}
    used = {(row.warehouse_code or "").strip() for row in [*items, *deliveries]}
    labels = warehouse_labels(db, {by_code[c].id for c in used if c in by_code})
    out = []
    for po in pos:
        lines = [it for it in items if it.po_id == po.id and it.progress_status != PROG_CANCELLED]
        line_ids = {it.id for it in lines}
        dels = [d for d in deliveries if d.po_item_id in line_ids]
        open_qtys: dict[int, float] = {}
        for it in lines:
            open_qtys.update(_open_qtys(it, [d for d in dels if d.po_item_id == it.id]))
        codes = {(d.warehouse_code or "").strip() for d in dels} | {(it.warehouse_code or "").strip() for it in lines}
        mine = access.codes_of(access.keeper_ids(int(po.company_id or 0)))
        codes = {c for c in codes if c}
        #  Mỗi tên một lần: mã kho vật lý và mã ngăn Dùng được của nó cùng ghi tên kho vật lý.
        shown = {}
        for c in sorted(c for c in codes if c in mine) or sorted(codes):
            shown.setdefault(labels.get(by_code[c].id, "") if c in by_code else c, c)
        full = sum(1 for it in lines if _num(it.qty_order) > 0 and _num(it.qty_received) >= _num(it.qty_order))
        received = sum(_num(it.qty_received) for it in lines)
        state = (ReceiptState.FULL if lines and full == len(lines)
                 else ReceiptState.PARTIAL if received > 0 else ReceiptState.WAITING)
        out.append({"id": po.id, "code": po.code, "misa_code": po.misa_code, "supplier_code": po.supplier_code,
                    "supplier_name": po.supplier_name, "company_id": po.company_id,
                    "company_name": companies.get(po.company_id, ""), "order_date": po.order_date, "status": po.status,
                    "warehouses": [{"code": c, "name": name if c in by_code else ""} for name, c in shown.items()],
                    "next_promised_date": _next_promise(dels, open_qtys), "full_lines": full, "active_lines": len(lines),
                    "receipt_state": int(state)})
    return out


def _receipt(row: dict, mine: set[int], scope_write: bool, po_writable: bool, labels: dict[int, str]) -> dict:
    mode = int(row["po_sync_mode"])
    cancellable = (po_writable and row["status"] == int(StockDocStatus.POSTED) and mode in (int(PoSyncMode.STOCK_SCREEN), int(PoSyncMode.RECEIVING))
                   and row["reason_code"] == "NHAP_MUA" and (scope_write or row["warehouse_id"] in mine))
    return {"doc_id": row["doc_id"], "doc_no": row["doc_no"], "doc_date": row["doc_date"], "status": row["status"],
            "qty": row["qty"], "warehouse_code": row["warehouse_code"],
            "warehouse_name": labels.get(row["warehouse_id"]) or row["warehouse_name"],
            "is_defect": row["is_defect"], "source": mode, "source_label": _RECEIPT_SOURCE_LABELS.get(mode, ""),
            "kind": row["reason_code"], "created_by_name": row["created_by_name"], "can_cancel": cancellable,
            #  Lô của lần nhận (08 mục 5): mỗi dòng phiếu một phần, `line_id` cho hộp *Sửa số nhận* sửa từng lô.
            "lots": row.get("lots", []),
            #  Quy cách của lần nhận (hợp đồng API quy đổi đợt 2 mục 7.2): `stock_qty` là số vào kho theo đơn vị tồn.
            "stock_qty": row.get("stock_qty"), "stock_unit": row.get("stock_unit", ""),
            **{key: row.get(key) for key in ("entry_unit_name", "entry_qty", "entry_factor", "pack_expected_qty", "pack_diff_qty")},
            "pack_diff_text": row.get("pack_diff_text", ""),
            #  Seri của phần không lô (hợp đồng seri mục 2); seri của từng lô ở `lots[].serial_nos`.
            "serial_nos": [s for part in row.get("lots", []) if not part.get("lot_id") for s in part.get("serial_nos", [])]}


def _delivery(view: PoView, d, item, plan_of, gap_of, hint_of, labels: dict[int, str], code_ids: dict[str, int]) -> dict:
    info = view.summary.get(d.id, {})
    receipts = info.get("receipts", [])
    posted = [r for r in receipts if r["status"] == int(StockDocStatus.POSTED) and r["reason_code"] == "NHAP_MUA"]
    reasons = view.delivery_reasons(d, item) if view.can_write_any else ["Bạn chỉ có quyền xem"]
    gap = gap_of(d, item, info) if not reasons else Decimal(0)
    source = int(d.created_source or 1)
    po_unit = item.unit or ""          # số nhận LUÔN theo đơn vị dòng; `ship_unit` chỉ để đối chiếu với SL gửi
    effective = (d.warehouse_code or "").strip() or (item.warehouse_code or "").strip()
    return {"id": d.id, "delivery_no": d.delivery_no, "created_source": source,
            "created_source_label": DELIVERY_SOURCE_LABELS.get(source, ""), "warehouse_code": d.warehouse_code,
            "effective_warehouse_code": effective,
            #  Tên kho cùng luật với lần nhận bên dưới (soát dev 21/12: cột ghi mã ADU, phiếu ghi Hàng DEGO, là một kho).
            "effective_warehouse_name": labels.get(code_ids.get(effective.casefold(), 0), ""),
            "carrier_name": d.carrier_name, "ship_qty": _num(d.ship_qty), "ship_unit": (d.ship_unit or "").strip() or po_unit,
            "remaining_qty": _open_qtys(item, view.deliveries.get(item.id, [])).get(d.id, 0.0),
            "po_unit": po_unit, "unit_plan": plan_of(item, po_unit),
            "promised_date": d.promised_date, "received_qty": _num(d.received_qty), "received_date": d.received_date,
            "qc_result": d.qc_result, "receipt_count": info.get("receipt_count", 0),
            "last_receipt_date": max((r["doc_date"] for r in posted), default=None),
            "receipts": [_receipt(r, view.mine, view.scope_write, not view.po_reasons, labels) for r in receipts],
            "po_received_qty": info.get("po_received_qty", _num(d.received_qty)), "stock_qty": info.get("stock_qty", 0.0),
            "stock_unit": info.get("stock_unit", ""), "stock_unit_qty": info.get("stock_unit_qty", 0.0),
            "pack_diff_qty": info.get("pack_diff_qty", 0.0), "pack_diff_text": info.get("pack_diff_text", ""),
            "pending_qty": info.get("pending_qty", 0.0), "before_ledger_qty": info.get("before_ledger_qty", 0.0),
            "skipped_qty": info.get("skipped_qty", 0.0), "pending": info.get("pending", []),
            "is_mismatch": bool(info.get("is_mismatch")), "can_write": not reasons, "write_reasons": reasons,
            "can_delete": (source == 2 and _num(d.received_qty) == 0 and not receipts and not reasons),
            #  Nút *Ghi vào sổ kho* (A1 19/12): phần ĐMH đã nhận mà sổ kho chưa có; 0 khi kho chưa bật sổ hoặc không ghi được.
            "stock_gap_qty": float(gap),
            #  Chữ rê chuột nhãn *Lệch* (L8-11): lệch bao nhiêu, vì sao, làm gì.
            "mismatch_hint": hint_of(d, item, info, gap, reasons)}


def serialize_detail(db: Session, access, view: PoView) -> dict:
    """Chi tiết 5.2: đầu đơn, dòng hàng, lần giao (chỉ lần giao người này thấy), lần nhận, kho chọn được."""
    po = view.po
    codes = {it.product_code for it in view.items}
    products = {p.code: p for p in db.query(Product).filter(Product.code.in_(codes)).all()} if codes else {}
    brand_ids = {p.brand_id for p in products.values() if p.brand_id}
    brands = dict(db.query(ProductBrand.id, ProductBrand.name).filter(ProductBrand.id.in_(brand_ids)).all()) if brand_ids else {}
    plans: dict = {}

    def plan_of(item, po_unit: str) -> dict:
        key = (item.product_code, po_unit.strip().lower())
        if key not in plans:
            plans[key] = unit_plan(db, item, po_unit)
        return plans[key]

    def gap_of(d, item, info) -> Decimal:
        return stock_gap(db, d, item, info)[0] if info.get("is_mismatch") else Decimal(0)

    def hint_of(d, item, info, gap, reasons) -> str:
        return mismatch_hint(db, d, item, info, gap, reasons)

    eff_codes = {(d.warehouse_code or "").strip() or (it.warehouse_code or "").strip()
                 for it in view.items for d in view.deliveries.get(it.id, [])} - {""}
    code_ids = ({code.casefold(): wid for wid, code in db.query(Warehouse.id, Warehouse.code)
                 .filter(Warehouse.code.in_(eff_codes)).all()} if eff_codes else {})
    receipt_ids = {r["warehouse_id"] for info in view.summary.values() for r in info.get("receipts", [])}
    labels = warehouse_labels(db, set(code_ids.values()) | receipt_ids)

    items = []
    for it in view.items:
        if not view.item_visible(it):
            continue
        product = products.get(it.product_code)
        dels = [d for d in view.deliveries.get(it.id, []) if view.delivery_visible(d, it)]
        reasons = view.item_reasons(it) if view.can_write_any else ["Bạn chỉ có quyền xem"]
        received = sum(_num(d.received_qty) for d in view.deliveries.get(it.id, []))
        items.append({
            "id": it.id, "product_id": product.id if product else None, "product_code": it.product_code,
            "product_name": it.product_name, "spec": it.spec, "brand_id": product.brand_id if product else None,
            "brand_name": (brands.get(product.brand_id, "") if product and product.brand_id else NO_BRAND_RECEIPT_LABEL),
            "unit": it.unit, "warehouse_code": it.warehouse_code,
            "qty_order": _num(it.qty_order), "qty_received": received,
            "shelf_life_days": product.shelf_life_days if product else None,   # hộp lô tự tính hạn dùng (08 mục 5)
            "qty_remaining": max(_num(it.qty_order) - received, 0.0), "progress_status": it.progress_status,
            "progress_label": PO_PROGRESS_STATUS.label_of(it.progress_status), "is_not_ordered": it.progress_status == PROG_NOT_ORDERED,
            "can_write": not reasons, "write_reasons": reasons, "unit_plan": plan_of(it, it.unit or ""),
            "deliveries": [_delivery(view, d, it, plan_of, gap_of, hint_of, labels, code_ids) for d in dels]})
    companies = _company_names(db, {po.company_id})
    pending = sum(1 for it in items for d in it["deliveries"] for _ in d["pending"])
    drafts = sum(1 for it in items for d in it["deliveries"] for r in d["receipts"]
                 if r["status"] == int(StockDocStatus.DRAFT) and r["source"] == int(PoSyncMode.RECEIVING))
    return {"id": po.id, "code": po.code, "misa_code": po.misa_code, "supplier_code": po.supplier_code,
            "supplier_name": po.supplier_name, "company_id": po.company_id, "company_name": companies.get(po.company_id, ""),
            "order_date": po.order_date, "nspt": po.nspt, "status": po.status, "can_write": not view.po_reasons,
            "write_reasons": view.po_reasons, "show_retry": bool(pending or drafts), "items": items,
            "my_warehouses": [warehouse_row(access, w, subs) for w, subs in allowed_warehouses(access, view)]}

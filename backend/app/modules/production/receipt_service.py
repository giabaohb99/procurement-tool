"""Lần nhập kho của dòng đơn: popup dòng, lưu một lượt nhiều lần nhập, làm lại, thẻ Nhập kho của đơn (hop-dong-api mục 7.1–7.3).

Hai bước (thiết kế dữ liệu mục 7):
1. Một giao dịch: kiểm hết, ghi các lần nhập (thêm, sửa, đánh dấu bỏ), số đặt và số mẫu nếu có, đặt `state` 1 cho lần nhập có
   thay đổi đụng sổ kho, rồi commit. Lỗi kiểm trả 400 theo ô (`create[0].doc_date`), không ghi gì.
2. Với mỗi lần nhập đó gọi `receipt_sync.sync_receipt` (Agent 3), mỗi lần một giao dịch riêng; lỗi ở một lần không làm lùi lần
   khác, lần đó *ghi sổ lỗi* kèm `sync_error`. Hàm đồng bộ tự gọi `apply_receipt_totals` để tính lại dòng đơn, đơn, yêu cầu.
   Không gọi `sync_receipt` giữa một giao dịch còn dữ liệu chưa lưu (hàm commit ngay khi vào; tạo lô cũng tự commit).
"""
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.production_codes import (PRODUCTION_RECEIPT_KIND_LABELS, ProductionReceiptKind, ProductionReceiptState)
from app.core.vn_time import vn_today

from .common import FieldErrors, dec, name_map
from .model import ProductionOrder, ProductionOrderLine, ProductionOrderLineRequest, ProductionReceipt
from .order_status import status_label
from .schema import ReceiptBatchIn, ReceiptFields

ZERO = Decimal("0")
ENTITY = "production_order"
#  Ô mà đổi thì phải làm lại phiếu kho (bảng thiết kế mục 7); số hóa đơn, ngày hóa đơn thì hàm đồng bộ chép sang phiếu.
STOCK_FIELDS = ("kind", "doc_date", "qty", "from_warehouse_id", "to_warehouse_id", "lot_no", "mfg_date", "exp_date",
                "invoice_no", "invoice_date")
TEXT_FIELDS = ("lot_no", "invoice_no", "lab_request_code", "vehicle_no", "driver_name", "note")
ALL_FIELDS = STOCK_FIELDS + ("lab_request_code", "lab_sent_date", "lab_reply_date", "lab_result", "lab_resolved",
                             "vehicle_no", "driver_name", "note")
#  Loại lần nhập -> (cần kho xuất, kho nhận mặc định). Kho nơi gia công `processor`, kho công ty `company`.
KIND_WAREHOUSES = {
    int(ProductionReceiptKind.FINISHED): (None, "processor"),
    int(ProductionReceiptKind.SAMPLE): (None, "processor"),
    int(ProductionReceiptKind.SURPLUS): (None, "processor"),
    int(ProductionReceiptKind.BRING_HOME): ("processor", "company"),
    int(ProductionReceiptKind.RETURN): ("company", "processor"),
}


def kind_label(kind: int) -> str:
    try:
        return PRODUCTION_RECEIPT_KIND_LABELS[ProductionReceiptKind(kind)]
    except (ValueError, KeyError):
        return ""


# ── kho mặc định ────────────────────────────────────────────────────────────


def _usable_sub(db: Session, **site_filters):
    """Ngăn *Dùng được* đầu tiên của kho vật lý bật sổ thỏa điều kiện."""
    from app.core.stock_codes import SubWarehouseKind, WarehouseLevel
    from app.modules.catalog.model import Warehouse

    site_ids = (db.query(Warehouse.id).filter(Warehouse.level == int(WarehouseLevel.SITE),
                                              Warehouse.is_active.is_(True), *site_filters.values())
                .order_by(Warehouse.sort_order, Warehouse.id))
    return (db.query(Warehouse).filter(Warehouse.parent_id.in_(site_ids),
                                       Warehouse.sub_kind == int(SubWarehouseKind.USABLE),
                                       Warehouse.is_active.is_(True), Warehouse.uses_stock_ledger.is_(True))
            .order_by(Warehouse.parent_id, Warehouse.sort_order, Warehouse.id).first())


def default_warehouses(db: Session, order: ProductionOrder) -> dict:
    """Hai kho điền sẵn (hợp đồng 7.1): ngăn Dùng được của kho nơi gia công, của kho công ty. `None` khi chưa có kho bật sổ."""
    from app.core.stock_codes import WarehouseType
    from app.modules.catalog.model import Warehouse

    processor = _usable_sub(db, kind=Warehouse.warehouse_type == int(WarehouseType.PROCESSOR),
                            owner=Warehouse.supplier_id == order.processor_id)
    company = _usable_sub(db, kind=Warehouse.warehouse_type == int(WarehouseType.COMPANY),
                          owner=Warehouse.company_id == order.company_id)
    labels = warehouse_labels(db, [w.id for w in (processor, company) if w is not None])
    return {"processor": {"id": processor.id, "label": labels.get(processor.id, "")} if processor else None,
            "company": {"id": company.id, "label": labels.get(company.id, "")} if company else None}


def warehouse_labels(db: Session, ids) -> dict[int, str]:
    """Nhãn kho dạng *kho vật lý / ngăn*."""
    from app.modules.catalog.model import Warehouse

    wanted = {int(i) for i in ids if i}
    if not wanted:
        return {}
    rows = db.query(Warehouse.id, Warehouse.name, Warehouse.parent_id).filter(Warehouse.id.in_(wanted)).all()
    parents = name_map(db, Warehouse, (r[2] for r in rows))
    return {i: (f"{parents[p]} / {n}" if p in parents else n) for i, n, p in rows}


# ── popup dòng (7.1) ────────────────────────────────────────────────────────


def receipt_out(r: ProductionReceipt, labels: dict, doc_codes: dict) -> dict:
    return {
        "id": r.id, "receipt_no": r.receipt_no, "kind": r.kind, "kind_label": kind_label(r.kind), "doc_date": r.doc_date,
        "qty": dec(r.qty), "from_warehouse_id": r.from_warehouse_id,
        "from_warehouse_label": labels.get(r.from_warehouse_id, "") if r.from_warehouse_id else "",
        "to_warehouse_id": r.to_warehouse_id,
        "to_warehouse_label": labels.get(r.to_warehouse_id, "") if r.to_warehouse_id else "",
        "lot_no": r.lot_no, "mfg_date": r.mfg_date, "exp_date": r.exp_date, "invoice_no": r.invoice_no,
        "invoice_date": r.invoice_date, "lab_request_code": r.lab_request_code, "lab_sent_date": r.lab_sent_date,
        "lab_reply_date": r.lab_reply_date, "lab_result": r.lab_result, "lab_resolved": r.lab_resolved,
        "vehicle_no": r.vehicle_no, "driver_name": r.driver_name, "note": r.note, "is_cancelled": r.is_cancelled,
        "state": r.state, "posted_qty": dec(r.posted_qty), "stock_doc_code": doc_codes.get(r.stock_doc_id, ""),
        "sync_error": r.sync_error,
    }


def _doc_codes(db: Session, receipts) -> dict[int, str]:
    from app.modules.stock.model import StockDoc

    return name_map(db, StockDoc, (r.stock_doc_id for r in receipts), "code")


def line_popup(db: Session, order: ProductionOrder, line: ProductionOrderLine, actions: dict, base_line: dict) -> dict:
    """Gói popup dòng đơn (M8): mọi ô của dòng ở gói chính, thêm phần yêu cầu, hạn dùng, kho điền sẵn, quyền, các lần nhập."""
    from app.modules.product.model import Product

    from .model import ProductionRequest, ProductionRequestLine

    link = (db.query(ProductionRequest.code, ProductionRequestLine.need_date, ProductionRequestLine.note)
            .join(ProductionRequestLine, ProductionRequestLine.request_id == ProductionRequest.id)
            .join(ProductionOrderLineRequest, ProductionOrderLineRequest.request_line_id == ProductionRequestLine.id)
            .filter(ProductionOrderLineRequest.order_line_id == line.id).first())
    shelf_days = db.query(Product.shelf_life_days).filter(Product.id == line.product_id).scalar()
    receipts = (db.query(ProductionReceipt).filter(ProductionReceipt.order_line_id == line.id)
                .order_by(ProductionReceipt.receipt_no, ProductionReceipt.id).all())
    labels = warehouse_labels(db, [w for r in receipts for w in (r.from_warehouse_id, r.to_warehouse_id)])
    doc_codes = _doc_codes(db, receipts)
    return {
        **base_line,
        "request_code": link[0] if link else base_line.get("request_code", ""),
        "need_date": link[1] if link else None, "request_note": link[2] if link else "",
        "shelf_life_months": round(shelf_days / 30) if shelf_days else None,
        "warehouses": default_warehouses(db, order),
        **actions,
        "receipts": [receipt_out(r, labels, doc_codes) for r in receipts],
    }


# ── lưu một lượt (7.2) ──────────────────────────────────────────────────────


def _validate_one(item: ReceiptFields, prefix: str, label: str, current: ProductionReceipt | None,
                  defaults: dict, shelf_days: int | None) -> tuple[dict, list[dict]]:
    """Kiểm một lần nhập (thêm hoặc sửa). Trả (giá trị sẽ ghi, lỗi theo ô). Chỉ số trong ô lỗi đếm từ 0 như hợp đồng 7.2."""
    from datetime import timedelta

    sent = item.model_fields_set if current is not None else set(ALL_FIELDS) | {"kind", "doc_date", "qty"}
    values = {name: getattr(item, name) for name in ALL_FIELDS if name in sent}
    errors = []
    if current is not None and "kind" in values and values["kind"] != current.kind:
        errors.append({"field": f"{prefix}.kind", "message": f"{label}: không đổi loại của lần nhập đã lưu; bỏ lần này "
                                                            "rồi thêm lần mới"})
    #  Hạn dùng máy tự tính khi có ngày sản xuất mà không gửi hạn (màn không gửi `exp_date`), theo hạn dùng của mã.
    if "mfg_date" in values and values["mfg_date"] and "exp_date" not in item.model_fields_set and shelf_days:
        values["exp_date"] = values["mfg_date"] + timedelta(days=int(shelf_days))
    for name in TEXT_FIELDS:
        if name in values:
            values[name] = (values[name] or "").strip()

    def merged(name):
        return values[name] if name in values else (getattr(current, name) if current is not None else None)

    kind = merged("kind")
    if kind not in KIND_WAREHOUSES:
        errors.append({"field": f"{prefix}.kind", "message": f"{label}: chưa chọn loại nhập"})
    doc_date = merged("doc_date")
    if doc_date is None:
        errors.append({"field": f"{prefix}.doc_date", "message": f"{label}: chưa có ngày"})
    elif doc_date > vn_today():
        errors.append({"field": f"{prefix}.doc_date", "message": f"{label}: ngày không được sau hôm nay"})
    qty = merged("qty")
    if current is None and (qty is None or qty <= 0):
        errors.append({"field": f"{prefix}.qty", "message": f"{label}: số lượng phải lớn hơn 0"})
    mfg, exp = merged("mfg_date"), merged("exp_date")
    if mfg and exp and exp < mfg:
        errors.append({"field": f"{prefix}.exp_date", "message": f"{label}: hạn dùng phải sau ngày sản xuất"})
    if kind in KIND_WAREHOUSES:
        need_from, need_to = KIND_WAREHOUSES[kind]
        for name, slot in (("from_warehouse_id", need_from), ("to_warehouse_id", need_to)):
            if slot is None:
                values[name] = None
                continue
            if merged(name) is None:
                default = defaults.get(slot)
                if default is None:
                    errors.append({"field": f"{prefix}.{name}",
                                   "message": f"{label}: chưa có kho {'nơi gia công' if slot == 'processor' else 'công ty'} "
                                              "bật sổ kho để điền sẵn, chọn kho"})
                else:
                    values[name] = default["id"]
    return values, errors


def save_batch(db: Session, order: ProductionOrder, line: ProductionOrderLine, data: ReceiptBatchIn, user) -> dict:
    """Bước 1 rồi bước 2 (xem đầu tệp). Trả gói kết quả của hợp đồng 7.2."""
    from app.core.audit import record

    from .order_service import ensure_open
    from .order_status import refresh_order

    actor = getattr(user, "id", 0) or 0
    ensure_open(order)
    before = order.status
    existing = {r.id: r for r in db.query(ProductionReceipt).filter(ProductionReceipt.order_line_id == line.id)}
    defaults = default_warehouses(db, order)
    from app.modules.product.model import Product

    shelf_days = db.query(Product.shelf_life_days).filter(Product.id == line.product_id).scalar()
    errors: list[dict] = []
    staged_new, staged_update = [], []
    for i, item in enumerate(data.create):
        values, problems = _validate_one(item, f"create[{i}]", f"Lần nhập mới {i + 1}", None, defaults, shelf_days)
        errors += problems
        staged_new.append(values)
    for i, item in enumerate(data.update):
        current = existing.get(item.id)
        if current is None or current.is_cancelled:
            errors.append({"field": f"update[{i}].id", "message": f"Lần nhập sửa {i + 1}: không còn, tải lại rồi sửa"})
            continue
        values, problems = _validate_one(item, f"update[{i}]", f"Lần nhập {current.receipt_no}", current, defaults,
                                         shelf_days)
        errors += problems
        staged_update.append((current, values))
    for i, rid in enumerate(data.cancel):
        current = existing.get(rid)
        if current is None or current.is_cancelled:
            errors.append({"field": f"cancel[{i}]", "message": f"Lần nhập bỏ {i + 1}: không còn, tải lại rồi làm"})
    for i, rid in enumerate(data.restore):
        current = existing.get(rid)
        if current is None or not current.is_cancelled or current.state == int(ProductionReceiptState.REMOVED):
            errors.append({"field": f"restore[{i}]",
                           "message": f"Lần nhập thôi bỏ {i + 1}: chỉ thôi bỏ được lần đã bỏ mà phiếu kho chưa gỡ xong"})
    if errors:
        raise FieldErrors(errors)

    touched: list[int] = []
    next_no = (max((r.receipt_no for r in existing.values()), default=0))
    created = []
    for values in staged_new:
        next_no += 1
        row = ProductionReceipt(order_id=order.id, order_line_id=line.id, receipt_no=next_no,
                                state=int(ProductionReceiptState.PENDING), created_by=actor, updated_by=actor)
        for name, value in values.items():
            setattr(row, name, value if value is not None or name not in TEXT_FIELDS else "")
        db.add(row)
        created.append(row)
    updated_ids: list[int] = []
    for current, values in staged_update:
        stock_change = any(name in values and getattr(current, name) != values[name] for name in STOCK_FIELDS)
        for name, value in values.items():
            setattr(current, name, value if value is not None or name not in TEXT_FIELDS else "")
        current.updated_by = actor
        if stock_change:
            current.state = int(ProductionReceiptState.PENDING)
            touched.append(current.id)
        updated_ids.append(current.id)
    for rid in data.cancel:
        current = existing[rid]
        current.is_cancelled = True
        current.state = int(ProductionReceiptState.PENDING)
        current.updated_by = actor
        touched.append(rid)
    for rid in data.restore:
        current = existing[rid]
        current.is_cancelled = False
        current.state = int(ProductionReceiptState.PENDING)
        current.updated_by = actor
        touched.append(rid)
    qty_changes = []
    if data.qty_ordered is not None and data.qty_ordered != line.qty_ordered:
        qty_changes.append(f"số đặt {line.qty_ordered} -> {data.qty_ordered}")
        line.qty_ordered = data.qty_ordered
        for link in db.query(ProductionOrderLineRequest).filter(ProductionOrderLineRequest.order_line_id == line.id):
            link.qty = data.qty_ordered
    if data.qty_sample is not None and data.qty_sample != line.qty_sample:
        qty_changes.append(f"số mẫu {line.qty_sample} -> {data.qty_sample}")
        line.qty_sample = data.qty_sample
    db.flush()
    touched = [r.id for r in created] + touched
    if qty_changes:
        refresh_order(db, order, actor_user=actor)
    record(db, actor, ENTITY, order.id, "update",
           f"Nhập kho dòng {line.line_no} ({line.product_code}): thêm {len(created)}, sửa {len(updated_ids)}, "
           f"bỏ {len(data.cancel)}, thôi bỏ {len(data.restore)}"
           + (f"; {'; '.join(qty_changes)}" if qty_changes else ""), doc_code=order.code or "", commit=False)
    db.commit()   # hết bước 1; từ đây mỗi lần nhập một giao dịch riêng

    results = [_sync_one(db, rid, actor) for rid in _sync_order(db, list(dict.fromkeys(touched)))]
    failed = {r["id"] for r in results if r["state"] == int(ProductionReceiptState.FAILED)}
    db.expire_all()
    line = db.get(ProductionOrderLine, line.id)
    order = db.get(ProductionOrder, order.id)
    sent = (line.qty_ordered or ZERO) + (line.qty_sample or ZERO)
    from .order_query import produce_label

    return {
        "receipts": results,
        "line": {"qty_ordered": dec(line.qty_ordered), "qty_sample": dec(line.qty_sample),
                 "qty_produced": dec(line.qty_produced), "qty_invoiced": dec(line.qty_invoiced),
                 "qty_received": dec(line.qty_received), "qty_returned": dec(line.qty_returned),
                 "qty_remaining": dec(sent - (line.qty_produced or ZERO)), "produce_label": produce_label(line)},
        "status_changed": (None if order.status == before else
                           {"from_label": status_label(before), "to_label": status_label(order.status)}),
        #  Lần ghi sổ lỗi chỉ đếm ở `failed`, không đếm ở tạo, sửa, bỏ.
        "summary": {"created": sum(1 for r in created if r.id not in failed),
                    "updated": sum(1 for i in updated_ids if i not in failed),
                    "cancelled": sum(1 for i in data.cancel if i not in failed), "failed": len(failed)},
    }


_MOVE_KINDS = (int(ProductionReceiptKind.BRING_HOME), int(ProductionReceiptKind.RETURN))


def _sync_order(db: Session, receipt_ids: list[int]) -> list[int]:
    """Thứ tự ghi sổ trong một lượt để tồn không âm giữa chừng (rà ráp của Agent 6): bỏ lần nhận về, trả hàng trước; rồi lần
    nhập (1, 2, 3); rồi nhận về, trả hàng; bỏ lần nhập sau cùng. Trong cùng nhóm giữ thứ tự gửi lên."""
    rows = {r.id: r for r in db.query(ProductionReceipt).filter(ProductionReceipt.id.in_(receipt_ids or [0]))}

    def rank(rid: int) -> int:
        row = rows.get(rid)
        if row is None:
            return 4
        move = row.kind in _MOVE_KINDS
        if row.is_cancelled:
            return 0 if move else 3
        return 2 if move else 1

    return sorted(receipt_ids, key=lambda rid: (rank(rid), receipt_ids.index(rid)))


def _sync_one(db: Session, receipt_id: int, actor: int) -> dict:
    from .receipt_sync import sync_receipt

    result = sync_receipt(db, receipt_id, actor)
    return {"id": result.receipt_id, "state": result.state, "posted_qty": dec(result.posted_qty),
            "stock_doc_code": result.stock_doc_code, "sync_error": result.sync_error}


def retry(db: Session, order: ProductionOrder, receipt: ProductionReceipt, user) -> dict:
    """Làm lại bước 2 cho một lần nhập *ghi sổ lỗi* hoặc *chờ ghi sổ*."""
    if receipt.state not in (int(ProductionReceiptState.PENDING), int(ProductionReceiptState.FAILED)):
        raise HTTPException(409, "Lần nhập đã khớp sổ, không cần làm lại")
    db.commit()
    return _sync_one(db, receipt.id, getattr(user, "id", 0) or 0)


# ── thẻ Nhập kho của đơn (7.3) ──────────────────────────────────────────────


def order_receipts(db: Session, order: ProductionOrder) -> dict:
    rows = (db.query(ProductionReceipt, ProductionOrderLine.product_code)
            .join(ProductionOrderLine, ProductionOrderLine.id == ProductionReceipt.order_line_id)
            .filter(ProductionReceipt.order_id == order.id)
            .order_by(ProductionReceipt.doc_date.desc(), ProductionReceipt.id.desc()).all())
    labels = warehouse_labels(db, [w for r, _ in rows for w in (r.from_warehouse_id, r.to_warehouse_id)])
    doc_codes = _doc_codes(db, [r for r, _ in rows])
    items = []
    for r, product_code in rows:
        if r.from_warehouse_id and r.to_warehouse_id:
            where = f"{labels.get(r.from_warehouse_id, '')} -> {labels.get(r.to_warehouse_id, '')}"
        else:
            where = labels.get(r.to_warehouse_id, "") if r.to_warehouse_id else ""
        items.append({
            "id": r.id, "order_line_id": r.order_line_id, "doc_date": r.doc_date,
            "stock_doc_code": doc_codes.get(r.stock_doc_id, ""), "kind": r.kind, "kind_label": kind_label(r.kind),
            "warehouse_label": where, "product_code": product_code, "qty": dec(r.qty), "posted_qty": dec(r.posted_qty),
            "lot_no": r.lot_no, "lab_sent_date": r.lab_sent_date, "lab_result": r.lab_result,
            "lab_resolved": r.lab_resolved, "invoice_no": r.invoice_no, "is_cancelled": r.is_cancelled,
            "state": r.state, "sync_error": r.sync_error,
        })
    active = (db.query(func.count(ProductionReceipt.id))
              .filter(ProductionReceipt.order_id == order.id, ProductionReceipt.is_cancelled.is_(False)).scalar())
    return {"active_count": active or 0, "items": items}

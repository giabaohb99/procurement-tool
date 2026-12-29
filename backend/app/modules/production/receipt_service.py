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
from sqlalchemy import and_, func
from sqlalchemy.orm import Session, aliased

from app.core.production_codes import (PRODUCTION_RECEIPT_KIND_LABELS, ProductionApprovalState, ProductionReceiptKind,
                                       ProductionReceiptState)
from app.core.vn_time import vn_today

from .common import FieldErrors, dec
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


def default_warehouses(db: Session, order: ProductionOrder) -> dict:
    """Hai kho điền sẵn (hợp đồng 7.1): ngăn Dùng được, bật sổ, của kho vật lý nơi gia công (`supplier_id` = nơi gia công
    của đơn) và của kho vật lý công ty (công ty của đơn). Một câu cho cả hai. `None` khi chưa có kho bật sổ."""
    from sqlalchemy import and_, or_

    from app.core.stock_codes import SubWarehouseKind, WarehouseLevel, WarehouseType
    from app.modules.catalog.model import Warehouse

    site = aliased(Warehouse)
    is_processor = and_(site.warehouse_type == int(WarehouseType.PROCESSOR), site.supplier_id == order.processor_id)
    is_company = and_(site.warehouse_type == int(WarehouseType.COMPANY), site.company_id == order.company_id)
    rows = (db.query(Warehouse.id, Warehouse.name, site.name, site.warehouse_type)
            .join(site, site.id == Warehouse.parent_id)
            .filter(site.level == int(WarehouseLevel.SITE), site.is_active.is_(True), or_(is_processor, is_company),
                    Warehouse.sub_kind == int(SubWarehouseKind.USABLE), Warehouse.is_active.is_(True),
                    Warehouse.uses_stock_ledger.is_(True))
            .order_by(site.sort_order, site.id, Warehouse.sort_order, Warehouse.id).all())
    out = {"processor": None, "company": None}
    for wid, name, site_name, wtype in rows:
        slot = "processor" if wtype == int(WarehouseType.PROCESSOR) else "company"
        if out[slot] is None:
            out[slot] = {"id": wid, "label": f"{site_name} / {name}"}
    return out


def allowed_warehouses(db: Session, order: ProductionOrder) -> dict[str, set[int]]:
    """Plan điều 61, L18: kho mà mỗi chỗ của lần nhập được nhận. `processor` là kho thuộc nơi gia công của đơn, `company` là
    kho thuộc công ty của đơn; thuộc tính theo kho vật lý cha, kho cũ chưa xếp (không cha) theo chính nó. Kho ngừng dùng (chính
    nó hoặc kho vật lý cha) không nhận (rà Agent 4). Một câu."""
    from sqlalchemy import or_

    from app.core.stock_codes import WarehouseType
    from app.modules.catalog.model import Warehouse

    parent = aliased(Warehouse)
    wtype = func.coalesce(parent.warehouse_type, Warehouse.warehouse_type)
    company = func.coalesce(parent.company_id, Warehouse.company_id)
    supplier = func.coalesce(parent.supplier_id, Warehouse.supplier_id)
    is_processor = and_(wtype == int(WarehouseType.PROCESSOR), supplier == order.processor_id)
    is_company = and_(wtype == int(WarehouseType.COMPANY), company == order.company_id)
    rows = (db.query(Warehouse.id, is_processor)
            .outerjoin(parent, parent.id == Warehouse.parent_id)
            .filter(or_(is_processor, is_company), Warehouse.is_active.is_(True),
                    or_(parent.id.is_(None), parent.is_active.is_(True))).all())
    out: dict[str, set[int]] = {"processor": set(), "company": set()}
    for wid, processor in rows:
        out["processor" if processor else "company"].add(wid)
    return out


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


def receipts_with_names(db: Session, *filters, order_by_cols=None) -> tuple[list, dict, dict]:
    """Lần nhập kèm nhãn kho (vật lý / ngăn) và số phiếu kho trong MỘT câu. Trả (các lần nhập, nhãn kho, số phiếu)."""
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.model import StockDoc

    src, src_site, dst, dst_site = (aliased(Warehouse) for _ in range(4))
    query = (db.query(ProductionReceipt, src.name, src_site.name, dst.name, dst_site.name, StockDoc.code,
                      ProductionOrderLine.product_code)
             .join(ProductionOrderLine, ProductionOrderLine.id == ProductionReceipt.order_line_id)
             .outerjoin(src, src.id == ProductionReceipt.from_warehouse_id)
             .outerjoin(src_site, src_site.id == src.parent_id)
             .outerjoin(dst, dst.id == ProductionReceipt.to_warehouse_id)
             .outerjoin(dst_site, dst_site.id == dst.parent_id)
             .outerjoin(StockDoc, StockDoc.id == ProductionReceipt.stock_doc_id)
             .filter(*filters))
    rows = query.order_by(*(order_by_cols or [ProductionReceipt.receipt_no, ProductionReceipt.id])).all()
    labels, codes, products = {}, {}, {}

    def label(name, site_name):
        return f"{site_name} / {name}" if site_name else (name or "")

    receipts = []
    for r, src_name, src_site_name, dst_name, dst_site_name, doc_code, product_code in rows:
        receipts.append(r)
        if r.from_warehouse_id:
            labels[r.from_warehouse_id] = label(src_name, src_site_name)
        if r.to_warehouse_id:
            labels[r.to_warehouse_id] = label(dst_name, dst_site_name)
        if r.stock_doc_id:
            codes[r.stock_doc_id] = doc_code or ""
        products[r.id] = product_code
    return receipts, labels, {"codes": codes, "products": products}


def line_base(db: Session, order: ProductionOrder, line_id: int) -> tuple[ProductionOrderLine, dict] | None:
    """Dòng đơn kèm mọi tên và phần yêu cầu nối tới, MỘT câu (thay cho dựng cả gói chính của đơn)."""
    from app.modules.catalog.model import Unit
    from app.modules.employee.model import Employee
    from app.modules.product.model import Product, ProductBrand
    from app.modules.supplier.model import Supplier

    from .model import ProductionRequest, ProductionRequestLine

    #  Khối *Kinh doanh ghi* (hợp đồng 0.9, `request_info`) lấy luôn trong câu này để popup giữ năm câu: các cột dòng yêu cầu phụ
    #  thuộc khóa chính đã nhóm nên MySQL nhận.
    row = (db.query(ProductionOrderLine, Product.name, Product.legal_name, Product.item_group, Product.shelf_life_days,
                    Unit.name, ProductBrand.name, ProductionRequestLine.id, ProductionRequest.code,
                    ProductionRequestLine.need_date, ProductionRequestLine.note, Supplier.name,
                    func.count(ProductionReceipt.id), ProductionRequestLine.request_id,
                    ProductionRequestLine.request_kind, ProductionRequestLine.bdm_btp_code,
                    ProductionRequestLine.other_material_note, ProductionRequestLine.customer_material_note,
                    ProductionRequestLine.wish_processor_id, Employee.full_name)
           .outerjoin(Product, Product.id == ProductionOrderLine.product_id)
           .outerjoin(Unit, Unit.id == ProductionOrderLine.unit_id)
           .outerjoin(ProductBrand, ProductBrand.id == ProductionOrderLine.brand_id)
           .outerjoin(ProductionOrderLineRequest, ProductionOrderLineRequest.order_line_id == ProductionOrderLine.id)
           .outerjoin(ProductionRequestLine, ProductionRequestLine.id == ProductionOrderLineRequest.request_line_id)
           .outerjoin(ProductionRequest, ProductionRequest.id == ProductionRequestLine.request_id)
           .outerjoin(Supplier, Supplier.id == ProductionRequestLine.wish_processor_id)
           .outerjoin(Employee, Employee.id == ProductionRequest.requester_id)
           .outerjoin(ProductionReceipt, and_(ProductionReceipt.order_line_id == ProductionOrderLine.id,
                                              ProductionReceipt.is_cancelled.is_(False)))
           .filter(ProductionOrderLine.id == line_id, ProductionOrderLine.order_id == order.id)
           .group_by(ProductionOrderLine.id, Product.name, Product.legal_name, Product.item_group,
                     Product.shelf_life_days, Unit.name, ProductBrand.name, ProductionRequestLine.id,
                     ProductionRequest.code, ProductionRequestLine.need_date, ProductionRequestLine.note, Supplier.name,
                     ProductionRequestLine.request_id, ProductionRequestLine.request_kind,
                     ProductionRequestLine.bdm_btp_code, ProductionRequestLine.other_material_note,
                     ProductionRequestLine.customer_material_note, ProductionRequestLine.wish_processor_id,
                     Employee.full_name)
           .first())
    if row is None:
        return None
    (ln, product_name, legal_name, item_group, shelf_days, unit_name, brand_name, rl_id, request_code, need_date,
     request_note, wish_name, receipt_count, request_id, kind, bdm_btp_code, other_note, customer_note, wish_id,
     requester) = row
    from .order_query import line_extra, produce_label
    from .request_query import kind_label

    request_info = None if rl_id is None else {
        "request_id": request_id, "request_code": request_code or "", "request_kind": kind,
        "request_kind_label": kind_label(kind), "bdm_btp_code": bdm_btp_code or "",
        "other_material_note": other_note or "", "customer_material_note": customer_note or "",
        "note": request_note or "", "need_date": need_date, "wish_processor_id": wish_id,
        "wish_processor_name": wish_name or "", "brand_name": brand_name or "", "requester_name": requester or ""}

    sent = (ln.qty_ordered or ZERO) + (ln.qty_sample or ZERO)
    return ln, {
        "id": ln.id, "line_no": ln.line_no, "product_id": ln.product_id, "product_code": ln.product_code,
        "product_name": product_name or "", "legal_name": legal_name or "", "category_name": item_group or "",
        "unit_name": unit_name or "", "pack_size": ln.pack_size, "brand_name": brand_name or "",
        "qty_ordered": dec(ln.qty_ordered), "qty_sample": dec(ln.qty_sample), "qty_sent": dec(sent),
        "qty_produced": dec(ln.qty_produced), "qty_invoiced": dec(ln.qty_invoiced),
        "qty_received": dec(ln.qty_received), "qty_returned": dec(ln.qty_returned),
        "qty_remaining": dec(max(sent - (ln.qty_produced or ZERO), ZERO)), "produce_label": produce_label(ln),
        "receipt_count": int(receipt_count or 0), "note": ln.note, "request_line_id": rl_id,
        "request_code": request_code or "", "wish_processor_name": wish_name or "",
        "need_date": need_date, "request_note": request_note or "",
        #  Màn tính hạn dùng theo ngày cho khớp máy chủ (rà Agent 4: tính theo tháng lệch vài ngày).
        "shelf_life_days": shelf_days, "shelf_life_months": round(shelf_days / 30) if shelf_days else None,
        **line_extra(ln), "request_info": request_info,
    }


def line_popup(db: Session, order: ProductionOrder, base_line: dict, actions: dict) -> dict:
    """Gói popup dòng đơn (M8): dòng, kho điền sẵn, quyền, mọi lần nhập kể cả đã bỏ."""
    receipts, labels, extra = receipts_with_names(db, ProductionReceipt.order_line_id == base_line["id"])
    #  Plan điều 53: mở lại popup giữa chừng thì *Ghi sổ tiếp* chạy các lần chờ ghi sổ theo đúng thứ tự này (không thêm câu).
    pending = [r for r in receipts if r.state == int(ProductionReceiptState.PENDING)]
    return {**base_line, "warehouses": default_warehouses(db, order), **actions,
            "receipts": [receipt_out(r, labels, extra["codes"]) for r in receipts],
            "pending_ids": [r.id for r in sorted(pending, key=lambda r: (_sync_rank(r, _shrinking(r)), pending.index(r)))]}


def _shrinking(row: ProductionReceipt) -> bool:
    """Lần nhận về / trả hàng chờ ghi sổ mà số mới nhỏ hơn số đang nằm trong sổ: xếp vào nhóm gỡ trước như `save_batch`
    (rà của Agent 4), kẻo tồn âm tạm thời khi mở lại popup rồi *Ghi sổ tiếp*."""
    return (row.kind in _MOVE_KINDS and row.posted_qty is not None and row.qty is not None
            and row.posted_qty > row.qty)


# ── lưu một lượt (7.2) ──────────────────────────────────────────────────────


def _validate_one(item: ReceiptFields, prefix: str, label: str, current: ProductionReceipt | None,
                  defaults: dict, shelf_days: int | None, allowed: dict[str, set[int]]) -> tuple[dict, list[dict]]:
    """Kiểm một lần nhập (thêm hoặc sửa). Trả (giá trị sẽ ghi, lỗi theo ô). Chỉ số trong ô lỗi đếm từ 0 như hợp đồng 7.2."""
    from datetime import timedelta

    sent = item.model_fields_set if current is not None else set(ALL_FIELDS) | {"kind", "doc_date", "qty"}
    values = {name: getattr(item, name) for name in ALL_FIELDS if name in sent}
    errors = []
    if current is not None:
        #  Ô bắt buộc gửi null khi sửa: báo theo ô, không ghi None vào cột không cho trống (rà Agent 4).
        for name in ("kind", "doc_date", "qty", "lab_result", "lab_resolved"):
            if name in values and values[name] is None:
                errors.append({"field": f"{prefix}.{name}", "message": f"{label}: ô này không để trống được"})
                values.pop(name)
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
    if (current is None or "qty" in values) and (qty is None or qty <= 0):
        message = "số lượng phải lớn hơn 0" if current is None else "số lượng phải lớn hơn 0; không nhập nữa thì bấm Bỏ"
        errors.append({"field": f"{prefix}.qty", "message": f"{label}: {message}"})
    mfg, exp = merged("mfg_date"), merged("exp_date")
    if mfg and exp and exp < mfg:
        errors.append({"field": f"{prefix}.exp_date", "message": f"{label}: hạn dùng phải sau ngày sản xuất"})
    if kind in KIND_WAREHOUSES:
        need_from, need_to = KIND_WAREHOUSES[kind]
        for name, slot in (("from_warehouse_id", need_from), ("to_warehouse_id", need_to)):
            if slot is None:
                values[name] = None
                continue
            if merged(name) is None and defaults.get(slot) is not None:
                values[name] = defaults[slot]["id"]
            #  Chưa có kho bật sổ để điền sẵn thì vẫn LƯU lần nhập; bước ghi sổ báo lỗi kèm câu giải thích, dựng kho xong bấm
            #  Làm lại (thiết kế dữ liệu mục 8 dòng *Kho tại nơi gia công*, rà chéo Agent 3).
            #  Plan điều 61, L18: kho gửi lên phải đúng chỗ (kho nơi gia công / kho công ty của đơn). Lần đã lưu mà không đổi ô
            #  kho thì không kiểm lại, để đơn đổi nơi gia công sau đó không làm hỏng lần cũ.
            value = values.get(name)
            changed = name in values and (current is None or getattr(current, name) != value)
            if changed and value is not None and value not in allowed[slot]:
                where = "nơi gia công" if slot == "processor" else "công ty"
                errors.append({"field": f"{prefix}.{name}",
                               "message": f"{label}: {WAREHOUSE_WORDS[name]} phải là kho của {where} của đơn"})
    return values, errors


WAREHOUSE_WORDS = {"from_warehouse_id": "kho xuất", "to_warehouse_id": "kho nhận"}


def _date_warnings(values: dict, current: ProductionReceipt | None, prefix: str, label: str) -> list[dict]:
    """Plan điều 61, L20: nhắc (không chặn) khi lượt này ghi ngày sản xuất, ngày hóa đơn sau hôm nay, hoặc ngày Lab phản hồi
    trước ngày gửi mẫu. Chỉ nhắc ô lượt này đổi."""
    def changed(name):
        return name in values and values[name] is not None and (current is None or getattr(current, name) != values[name])

    def merged(name):
        return values[name] if name in values else (getattr(current, name) if current is not None else None)

    out = []
    today = vn_today()
    for name, word in (("mfg_date", "ngày sản xuất"), ("invoice_date", "ngày hóa đơn")):
        if changed(name) and values[name] > today:
            out.append({"code": "date_after_today", "field": f"{prefix}.{name}",
                        "message": f"{label}: {word} {values[name]:%d/%m/%Y} sau hôm nay, kiểm lại"})
    sent, reply = merged("lab_sent_date"), merged("lab_reply_date")
    if (changed("lab_sent_date") or changed("lab_reply_date")) and sent and reply and reply < sent:
        out.append({"code": "lab_reply_before_sent", "field": f"{prefix}.lab_reply_date",
                    "message": f"{label}: ngày Lab phản hồi {reply:%d/%m/%Y} trước ngày gửi mẫu {sent:%d/%m/%Y}"})
    return out


def save_batch(db: Session, order: ProductionOrder, line: ProductionOrderLine, data: ReceiptBatchIn, user) -> dict:
    """Bước 1 rồi bước 2 (xem đầu tệp). Trả gói kết quả của hợp đồng 7.2."""
    from app.core.audit import record

    from .order_service import _num, ensure_open
    from .order_status import refresh_order

    actor = getattr(user, "id", 0) or 0
    ensure_open(order)
    before = order.status
    #  Mở giao dịch mới và khóa dòng đơn làm câu đầu: hai người thêm lần nhập cùng lúc đi lần lượt, câu đọc sau khóa thấy bản
    #  người trước vừa lưu nên số lần không trùng (rà ráp lượt ba của Agent 6). Không khóa các lần nhập (tránh khóa chéo với
    #  hàm đồng bộ đang giữ khóa lần nhập và chờ khóa dòng).
    order_id, line_id = order.id, line.id
    db.commit()
    locked = db.query(ProductionOrderLine.id).filter(ProductionOrderLine.id == line_id).with_for_update().first()
    if locked is None:
        #  Người khác vừa sửa đơn bỏ dòng này (rà kb14 của Agent 6): báo rõ thay vì 500.
        raise HTTPException(409, "Dòng đơn không còn, tải lại đơn")
    order = db.get(ProductionOrder, order_id)
    #  Kiểm lại sau khóa: đóng đơn, hủy đơn khóa dòng trước đầu đơn (`lock_order_tree`), nên lượt này chờ họ xong rồi thấy
    #  đơn đã đóng (rà NL05 của Agent 4: trước đây lần nhập lọt vào đơn đã đóng).
    ensure_open(order)
    line = db.get(ProductionOrderLine, line_id)
    existing = {r.id: r for r in db.query(ProductionReceipt).filter(ProductionReceipt.order_line_id == line.id)}
    defaults = default_warehouses(db, order)
    allowed = allowed_warehouses(db, order)
    from app.modules.product.model import Product

    shelf_days = db.query(Product.shelf_life_days).filter(Product.id == line.product_id).scalar()
    errors: list[dict] = []
    date_warnings: list[dict] = []
    staged_new, staged_update = [], []
    for i, item in enumerate(data.create):
        values, problems = _validate_one(item, f"create[{i}]", f"Lần nhập mới {i + 1}", None, defaults, shelf_days,
                                         allowed)
        errors += problems
        date_warnings += _date_warnings(values, None, f"create[{i}]", f"Lần nhập mới {i + 1}")
        staged_new.append(values)
    for i, item in enumerate(data.update):
        current = existing.get(item.id)
        if current is None or current.is_cancelled:
            errors.append({"field": f"update[{i}].id", "message": f"Lần nhập sửa {i + 1}: không còn, tải lại rồi sửa"})
            continue
        values, problems = _validate_one(item, f"update[{i}]", f"Lần nhập {current.receipt_no}", current, defaults,
                                         shelf_days, allowed)
        errors += problems
        date_warnings += _date_warnings(values, current, f"update[{i}]", f"Lần nhập {current.receipt_no}")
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
    errors += _line_move_errors(existing, staged_new, staged_update, data)
    if errors:
        raise FieldErrors(errors)
    over_warning = _received_over_produced(existing, staged_new, staged_update, data)
    date_warning = _home_before_made_warning(existing, staged_new, staged_update, data)   # A1 28/12, Agent 3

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
    shrinking: set[int] = set()   # lần nhận về, trả hàng bị sửa giảm: ghi sổ trước cùng nhóm gỡ
    for current, values in staged_update:
        old_qty = current.qty
        stock_change = any(name in values and getattr(current, name) != values[name] for name in STOCK_FIELDS)
        for name, value in values.items():
            setattr(current, name, value if value is not None or name not in TEXT_FIELDS else "")
        current.updated_by = actor
        if stock_change:
            current.state = int(ProductionReceiptState.PENDING)
            touched.append(current.id)
            if current.kind in _MOVE_KINDS and "qty" in values and values["qty"] is not None and old_qty is not None \
                    and values["qty"] < old_qty:
                shrinking.add(current.id)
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
    from .order_rules import below_received_warning

    below_warning = below_received_warning(line, data.qty_ordered)   # L13: nhắc, không chặn
    qty_changes = []
    if data.qty_ordered is not None and data.qty_ordered != line.qty_ordered:
        qty_changes.append(f"số đặt {_num(line.qty_ordered or ZERO)} -> {_num(data.qty_ordered)}")
        line.qty_ordered = data.qty_ordered
        for link in db.query(ProductionOrderLineRequest).filter(ProductionOrderLineRequest.order_line_id == line.id):
            link.qty = data.qty_ordered
    if data.qty_sample is not None and data.qty_sample != line.qty_sample:
        qty_changes.append(f"số mẫu {_num(line.qty_sample or ZERO)} -> {_num(data.qty_sample)}")
        line.qty_sample = data.qty_sample
    db.flush()
    touched = [r.id for r in created] + touched
    if qty_changes:
        refresh_order(db, order, actor_user=actor)
        if data.qty_ordered is not None and order.approval_state == 2:
            from .order_service import notify_approved

            notify_approved(db, order, f"Đơn {order.code}: dòng {line.line_no} ({line.product_code}) "
                                       f"{'; '.join(qty_changes)}", actor)
    record(db, actor, ENTITY, order.id, "update",
           f"Nhập kho dòng {line.line_no} ({line.product_code}): thêm {len(created)}, sửa {len(updated_ids)}, "
           f"bỏ {len(data.cancel)}, thôi bỏ {len(data.restore)}"
           + (f"; {'; '.join(qty_changes)}" if qty_changes else ""), doc_code=order.code or "", commit=False)
    db.commit()   # hết bước 1; từ đây mỗi lần nhập một giao dịch riêng

    ordered = _sync_order(db, list(dict.fromkeys(touched)), shrinking)
    pending_ids: list[int] = []
    if len(ordered) > SYNC_NOW_LIMIT:
        #  Plan điều 53: lượt lớn chỉ lưu (bước 1), không ghi sổ trong lượt; màn gọi `retry` lần lượt theo `pending_ids`
        #  (đúng thứ tự ghi sổ) và hiện *Đang ghi sổ k/n*. Số trên đơn chỉ tính lần đã khớp sổ (`posted_qty`).
        pending_ids = ordered
        results = _pending_results(db, ordered)
        ordered = []
    else:
        results = [_sync_one(db, rid, actor) for rid in ordered]
    payable_warnings: list[dict] = []
    if ordered:
        from .order_status import settle_line_totals

        payable_warnings = settle_line_totals(db, [line_id])
    failed = {r["id"] for r in results if r["state"] == int(ProductionReceiptState.FAILED)}
    db.expire_all()
    line = db.get(ProductionOrderLine, line.id)
    order = db.get(ProductionOrder, order.id)
    sent = (line.qty_ordered or ZERO) + (line.qty_sample or ZERO)
    from .order_query import produce_label

    #  Plan điều 46: đơn chưa đủ duyệt hoặc chưa có ngày gửi vẫn ghi lần nhập được; máy chỉ nhắc.
    warnings = []
    if created and order.approval_state != int(ProductionApprovalState.APPROVED):   # L19: nhắc, không chặn
        warnings.append({"code": "order_not_approved", "message": "Đơn chưa đủ duyệt mà đã ghi lần nhập"})
    if created and order.sent_date is None:
        warnings.append({"code": "order_not_sent", "message": "Đơn chưa có ngày gửi đơn NCC mà đã ghi lần nhập"})
    if over_warning:
        warnings.append(over_warning)
    if date_warning:
        warnings.append(date_warning)
    warnings.extend(date_warnings)   # plan điều 61, L20
    if below_warning:
        warnings.append(below_warning)
    warnings.extend(payable_warnings)   # công nợ: khoản đã có tiền trả hoặc yêu cầu thanh toán thì giữ số và nhắc
    return {
        "warnings": warnings,
        "receipts": results,
        "pending_ids": pending_ids,
        "line": {"qty_ordered": dec(line.qty_ordered), "qty_sample": dec(line.qty_sample),
                 "qty_produced": dec(line.qty_produced), "qty_invoiced": dec(line.qty_invoiced),
                 "qty_received": dec(line.qty_received), "qty_returned": dec(line.qty_returned),
                 "qty_remaining": dec(max(sent - (line.qty_produced or ZERO), ZERO)),
                 "produce_label": produce_label(line)},
        "status_changed": (None if order.status == before else
                           {"from_label": status_label(before), "to_label": status_label(order.status)}),
        #  Lần ghi sổ lỗi chỉ đếm ở `failed`, không đếm ở tạo, sửa, bỏ.
        "summary": {"created": sum(1 for r in created if r.id not in failed),
                    "updated": sum(1 for i in updated_ids if i not in failed),
                    "cancelled": sum(1 for i in data.cancel if i not in failed), "failed": len(failed),
                    "pending": len(pending_ids)},
    }


_MOVE_KINDS = (int(ProductionReceiptKind.BRING_HOME), int(ProductionReceiptKind.RETURN))


def _final_targets(existing: dict, staged_new: list[dict], staged_update: list, data: ReceiptBatchIn):
    """(trước, sau) dạng {loại: tổng số mục tiêu} của dòng: lần bỏ tính 0, theo kết quả CUỐI của cả lượt."""
    before: dict[int, Decimal] = {}
    after_rows = {rid: (int(r.kind), ZERO if r.is_cancelled else (r.qty or ZERO)) for rid, r in existing.items()}
    for kind, qty in after_rows.values():
        before[kind] = before.get(kind, ZERO) + qty
    for current, values in staged_update:
        if current.id in after_rows and values.get("qty") is not None and not current.is_cancelled:
            after_rows[current.id] = (after_rows[current.id][0], values["qty"])
    for rid in data.cancel:
        if rid in after_rows:
            after_rows[rid] = (after_rows[rid][0], ZERO)
    for rid in data.restore:
        if rid in after_rows:
            after_rows[rid] = (after_rows[rid][0], existing[rid].qty or ZERO)
    after: dict[int, Decimal] = {}
    for kind, qty in [*after_rows.values(), *((int(v.get("kind") or 0), v.get("qty") or ZERO) for v in staged_new)]:
        after[kind] = after.get(kind, ZERO) + qty
    return before, after


def _received_over_produced(existing: dict, staged_new: list[dict], staged_update: list,
                            data: ReceiptBatchIn) -> dict | None:
    """A1 chốt 28/12 (nghiệp vụ linh hoạt): số ròng NHẬN VỀ (nhận về trừ trả hàng) lớn hơn ĐÃ SẢN XUẤT (nhập loại 1, 2, 3) thì
    chỉ NHẮC, không chặn (thực tế hàng về trước rồi mới ghi số sản xuất). Chỉ nhắc khi lượt này làm lệch thêm."""
    from .receipt_sync import _qty_text

    before, after = _final_targets(existing, staged_new, staged_update, data)
    home, back = int(ProductionReceiptKind.BRING_HOME), int(ProductionReceiptKind.RETURN)

    def gap(totals) -> tuple[Decimal, Decimal, Decimal]:
        produced = sum((totals.get(k, ZERO) for k in (1, 2, 3)), ZERO)
        received = totals.get(home, ZERO) - totals.get(back, ZERO)
        return received - produced, received, produced

    gap_b, _rb, _pb = gap(before)
    gap_a, received, produced = gap(after)
    if gap_a <= 0 or gap_a <= gap_b:
        return None
    return {"code": "received_over_produced", "field": "",
            "message": f"Đã nhận về {_qty_text(received)} nhiều hơn đã sản xuất {_qty_text(produced)}, kiểm lại số"}


def _home_before_made_warning(existing: dict, staged_new: list[dict], staged_update: list,
                              data: ReceiptBatchIn) -> dict | None:
    """Nhắc (không chặn, A1 chốt 28/12) khi sau lượt này ngày nhập thành phẩm sớm nhất của dòng muộn hơn ngày nhận về sớm
    nhất, tức hàng được nhận về trước khi làm xong. Chỉ nhắc khi lượt này làm lệch: trước lượt chưa lệch như vậy."""
    made, home = int(ProductionReceiptKind.FINISHED), int(ProductionReceiptKind.BRING_HOME)

    def earliest(rows) -> tuple:
        first_made = min((d for k, d in rows if k == made and d), default=None)
        first_home = min((d for k, d in rows if k == home and d), default=None)
        return first_made, first_home

    before = {rid: (int(r.kind), None if r.is_cancelled else r.doc_date) for rid, r in existing.items()
              if int(r.kind) in (made, home)}
    after = dict(before)
    for current, values in staged_update:
        if current.id in after and values.get("doc_date") is not None:
            after[current.id] = (after[current.id][0], values["doc_date"])
    for rid in data.cancel:
        if rid in after:
            after[rid] = (after[rid][0], None)
    for rid in data.restore:
        if rid in after:
            after[rid] = (after[rid][0], existing[rid].doc_date)
    rows = list(after.values()) + [(int(v.get("kind") or 0), v.get("doc_date")) for v in staged_new]
    first_made, first_home = earliest(rows)
    if not (first_made and first_home and first_made > first_home):
        return None
    old_made, old_home = earliest(before.values())
    if old_made and old_home and old_made > old_home:
        return None     # đã lệch từ trước, lượt này không làm lệch thêm
    return {"code": "made_after_home", "field": "",
            "message": f"Ngày nhập thành phẩm {first_made:%d/%m/%Y} sau ngày nhận về {first_home:%d/%m/%Y}, kiểm lại ngày"}


def _line_move_errors(existing: dict, staged_new: list[dict], staged_update: list, data: ReceiptBatchIn) -> list[dict]:
    """Lớp chặn thứ nhất (A1 chốt 28/12, Agent 4 bắt trên dev): sau cả lượt, tổng NHẬN VỀ của dòng không nhỏ hơn tổng TRẢ
    HÀNG. Tính trên kết quả CUỐI của cả lượt (thêm, sửa, bỏ, thôi bỏ), nên lượt vừa giảm nhận về vừa bỏ trả hàng vẫn qua; chỉ
    chặn khi lượt làm lệch thêm. Không dựa vào tồn kho (kho công ty có hàng cùng mã của đơn khác). Lớp thứ hai là
    `receipt_sync._guard_line_moves` lúc ghi sổ (kín Làm lại, Ghi sổ tiếp). Cùng câu báo với lớp đó."""
    from .receipt_sync import reduce_home_message, return_over_message

    home, back = int(ProductionReceiptKind.BRING_HOME), int(ProductionReceiptKind.RETURN)

    def totals(rows) -> tuple[Decimal, Decimal]:
        homes = sum((q for k, q in rows if k == home), ZERO)
        return homes, sum((q for k, q in rows if k == back), ZERO)

    before = {rid: (int(r.kind), ZERO if r.is_cancelled else (r.qty or ZERO)) for rid, r in existing.items()
              if int(r.kind) in _MOVE_KINDS}
    after = dict(before)
    first_field: dict[int, str] = {}   # kind -> ô đầu tiên làm lệch (để báo đúng ô)
    for i, (current, values) in enumerate(staged_update):
        if current.id in after and values.get("qty") is not None:
            kind, old = after[current.id]
            after[current.id] = (kind, values["qty"])
            if (kind == home and values["qty"] < old) or (kind == back and values["qty"] > old):
                first_field.setdefault(kind, f"update[{i}].qty")
    for i, rid in enumerate(data.cancel):
        if rid in after:
            kind, _old = after[rid]
            after[rid] = (kind, ZERO)
            if kind == home:
                first_field.setdefault(home, f"cancel[{i}]")
    for i, rid in enumerate(data.restore):
        if rid in after:
            after[rid] = (after[rid][0], existing[rid].qty or ZERO)
            if after[rid][0] == back:   # thôi bỏ lần trả hàng làm tăng trả hàng (rà Agent 3)
                first_field.setdefault(back, f"restore[{i}]")
    new_rows = []
    for i, values in enumerate(staged_new):
        kind = int(values.get("kind") or 0)
        if kind in _MOVE_KINDS:
            new_rows.append((kind, values.get("qty") or ZERO))
            if kind == back:
                first_field.setdefault(back, f"create[{i}].qty")
    homes_b, returns_b = totals(before.values())
    homes_a, returns_a = totals([*after.values(), *new_rows])
    if returns_a <= homes_a or returns_a - homes_a <= returns_b - homes_b:
        return []
    if homes_a < homes_b:
        return [{"field": first_field.get(home, "receipts"),
                 "message": reduce_home_message(returns_a, single_home=sum(1 for k, q in before.values()
                                                                           if k == home and q > 0) == 1)}]
    return [{"field": first_field.get(back, "receipts"), "message": return_over_message(homes_a)}]
SYNC_NOW_LIMIT = 3   # plan điều 53: lượt lưu tới 3 lần nhập cần ghi sổ thì ghi ngay, nhiều hơn thì để màn ghi lần lượt


def _pending_results(db: Session, receipt_ids: list[int]) -> list[dict]:
    """Gói `receipts` cho lượt chưa ghi sổ: cùng khuôn `_sync_one`, tình trạng *chờ ghi sổ*. Một câu."""
    from app.modules.stock.model import StockDoc

    rows = {r.id: (r, code) for r, code in db.query(ProductionReceipt, StockDoc.code)
            .outerjoin(StockDoc, StockDoc.id == ProductionReceipt.stock_doc_id)
            .filter(ProductionReceipt.id.in_(receipt_ids or [0]))}
    return [{"id": rid, "state": int(ProductionReceiptState.PENDING), "posted_qty": dec(rows[rid][0].posted_qty),
             "stock_doc_code": rows[rid][1] or "", "sync_error": ""} for rid in receipt_ids if rid in rows]


def _sync_order(db: Session, receipt_ids: list[int], shrinking: set[int] | None = None) -> list[int]:
    """Thứ tự ghi sổ trong một lượt để tồn không âm giữa chừng (rà ráp của Agent 6, Agent 3): bỏ hoặc sửa giảm lần nhận về,
    trả hàng trước; rồi lần nhập (1, 2, 3); rồi nhận về, trả hàng; bỏ lần nhập sau cùng. Trong cùng nhóm giữ thứ tự gửi lên."""
    shrinking = shrinking or set()
    rows = {r.id: r for r in db.query(ProductionReceipt).filter(ProductionReceipt.id.in_(receipt_ids or [0]))}

    def rank(rid: int) -> int:
        row = rows.get(rid)
        return 4 if row is None else _sync_rank(row, rid in shrinking)

    return sorted(receipt_ids, key=lambda rid: (rank(rid), receipt_ids.index(rid)))


def _sync_rank(row: ProductionReceipt, shrinking: bool = False) -> int:
    """Nhóm thứ tự ghi sổ của một lần nhập (xem `_sync_order`)."""
    move = row.kind in _MOVE_KINDS
    if row.is_cancelled or shrinking:
        return 0 if move else 3
    return 2 if move else 1


def _sync_one(db: Session, receipt_id: int, actor: int) -> dict:
    from .receipt_sync import sync_receipt

    result = sync_receipt(db, receipt_id, actor)
    return {"id": result.receipt_id, "state": result.state, "posted_qty": dec(result.posted_qty),
            "stock_doc_code": result.stock_doc_code, "sync_error": result.sync_error}


def retry(db: Session, order: ProductionOrder, receipt: ProductionReceipt, user) -> dict:
    """Làm lại bước 2 cho một lần nhập *ghi sổ lỗi* hoặc *chờ ghi sổ*."""
    if receipt.state not in (int(ProductionReceiptState.PENDING), int(ProductionReceiptState.FAILED)):
        raise HTTPException(409, "Lần nhập đã khớp sổ, không cần làm lại")
    from .order_status import settle_line_totals

    line_id = receipt.order_line_id
    db.commit()
    out = _sync_one(db, receipt.id, getattr(user, "id", 0) or 0)
    out["warnings"] = settle_line_totals(db, [line_id])
    return out


# ── thẻ Nhập kho của đơn (7.3) ──────────────────────────────────────────────


def order_receipts(db: Session, order: ProductionOrder) -> dict:
    receipts, labels, extra = receipts_with_names(
        db, ProductionReceipt.order_id == order.id,
        order_by_cols=[ProductionReceipt.doc_date.desc(), ProductionReceipt.id.desc()])
    items = []
    for r in receipts:
        if r.from_warehouse_id and r.to_warehouse_id:
            where = f"{labels.get(r.from_warehouse_id, '')} -> {labels.get(r.to_warehouse_id, '')}"
        else:
            where = labels.get(r.to_warehouse_id, "") if r.to_warehouse_id else ""
        items.append({
            "id": r.id, "order_line_id": r.order_line_id, "doc_date": r.doc_date,
            "stock_doc_code": extra["codes"].get(r.stock_doc_id, ""), "kind": r.kind, "kind_label": kind_label(r.kind),
            "warehouse_label": where, "product_code": extra["products"].get(r.id, ""), "qty": dec(r.qty),
            "posted_qty": dec(r.posted_qty), "lot_no": r.lot_no, "lab_sent_date": r.lab_sent_date,
            "lab_result": r.lab_result, "lab_resolved": r.lab_resolved, "invoice_no": r.invoice_no,
            "is_cancelled": r.is_cancelled, "state": r.state, "sync_error": r.sync_error,
        })
    return {"active_count": sum(1 for r in receipts if not r.is_cancelled), "items": items}

"""Ô chọn *Theo ĐMH* trên màn phiếu kho (bao-CR-810, `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md` mục 5.4).

Phiếu *Nhập mua* / *Trả nhà cung cấp* chọn một lần giao của ĐMH, hoặc *Lần nhận mới* (máy tạo lần giao nguồn 2). Chỉ đơn cùng công ty
với phiếu và công ty đó trong phạm vi `stock_doc.create` của người gọi. Không trả giá.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import require
from app.core.base_controller import pagination
from app.core.database import get_db
from app.core.response import success
from app.core.stock_codes import DELIVERY_SOURCE_LABELS, DeliverySource
from app.modules.catalog.model import Warehouse
from app.modules.product.model import Product
from app.modules.purchase_order.base_service import PROG_CANCELLED, open_delivery_qtys
from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder
from app.modules.supplier.model import Supplier

from . import po_receipt_sync
from .schema import NewDeliveryIn
from .scope_guard import is_company_in_scope, is_warehouse_allowed

router = APIRouter(prefix="/api/stock", tags=["stock"])
ENTITY = "stock_doc"
_HIDDEN_PO_STATUSES = ("draft", "rejected", "cancelled")


def _plan_lookup(db: Session):
    """`unit_plan` (đơn vị ĐMH so với đơn vị tồn, hệ số gợi ý) cùng cách tính như màn thủ kho, nhớ theo (ĐMH, mã hàng, đơn vị ĐMH)
    trong một lần gọi để không truy vấn lặp. Có ĐMH trong khóa vì hệ số gợi ý theo nhà cung cấp của đơn (A1 chốt 25/12)."""
    from app.modules.goods_receipt.receiving_service import unit_plan

    plans: dict = {}

    def plan_of(item: POItem, po_unit: str) -> dict:
        key = (item.po_id, item.product_code, (po_unit or "").strip().lower())
        if key not in plans:
            plans[key] = unit_plan(db, item, po_unit or "")
        return plans[key]

    return plan_of


def _delivery_row(d: PODelivery, item: POItem, plan_of, siblings: list[PODelivery]) -> dict:
    """`siblings`: mọi lần giao của dòng, để tính `remaining_qty` (lần giao gửi theo Kiện thì theo phần còn lại của dòng)."""
    source = int(d.created_source or 1)
    po_unit = po_receipt_sync.po_unit_of(item)
    left = float(item.qty_order or 0) - sum(float(x.received_qty or 0) for x in siblings)
    return {"id": d.id, "delivery_no": d.delivery_no, "warehouse_code": d.warehouse_code,
            "effective_warehouse_code": (d.warehouse_code or "").strip() or (item.warehouse_code or "").strip(),
            "po_unit": po_unit, "unit_plan": plan_of(item, po_unit), "ship_qty": float(d.ship_qty or 0),
            "ship_unit": (d.ship_unit or "").strip() or po_unit,
            "remaining_qty": open_delivery_qtys(siblings, item.unit, left).get(d.id, 0.0),
            "received_qty": float(d.received_qty or 0), "promised_date": d.promised_date, "received_date": d.received_date,
            "created_source": source, "created_source_label": DELIVERY_SOURCE_LABELS.get(source, "")}


@router.get("/po-lines")
def list_po_lines(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                  user=Depends(require(ENTITY, "create"))):
    """Dòng ĐMH cho ô chọn *Theo ĐMH* của phiếu kho, kèm các lần giao; không giá.

    Quyền `stock_doc.create`; bắt buộc `company_id` (công ty của phiếu), công ty phải trong phạm vi lập phiếu của người gọi (không
    thì danh sách rỗng). Chỉ đơn cùng công ty, chưa xóa, không nháp / bị từ chối / hủy; dòng chưa hủy. `po_id` lọc đúng một đơn
    (không phải số: 400). `q` tìm theo số ĐMH, mã MISA, nhà cung cấp, mã hàng. Mỗi dòng có `product_id` (id mã hàng theo `product_code`, trống khi mã không còn trong danh mục),
    `supplier_id` của đơn (theo `supplier_code`, trống khi không còn trong danh mục) và `unit_plan` theo đơn vị dòng; mỗi lần
    giao có cùng `unit_plan` đó (số nhận luôn theo đơn vị dòng), `ship_unit` để đối chiếu và `remaining_qty` là số còn chờ theo đơn
    vị dòng: hộp chọn không cần gọi API mã hàng (đòi `product.read`).
    """
    raw = (request.query_params.get("company_id") or "").strip()
    if not raw.isdigit():
        raise HTTPException(400, "Thiếu công ty của phiếu")
    company_id = int(raw)
    if not is_company_in_scope(db, company_id, user, "create"):
        return success({"total": 0, "items": []})
    query = (db.query(POItem, PurchaseOrder).join(PurchaseOrder, PurchaseOrder.id == POItem.po_id)
             .filter(PurchaseOrder.company_id == company_id, PurchaseOrder.is_deleted.is_(False),
                     PurchaseOrder.status.notin_(_HIDDEN_PO_STATUSES), POItem.progress_status != PROG_CANCELLED))
    po_raw = (request.query_params.get("po_id") or "").strip()
    if po_raw:
        if not po_raw.isdigit():
            raise HTTPException(400, "Mã đơn không hợp lệ")
        query = query.filter(PurchaseOrder.id == int(po_raw))     # một đơn: lọc trước khi đếm và phân trang
    keyword = (request.query_params.get("q") or "").strip()
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(or_(PurchaseOrder.code.like(like), PurchaseOrder.misa_code.like(like),
                                 PurchaseOrder.supplier_name.like(like), PurchaseOrder.supplier_code.like(like),
                                 POItem.product_code.like(like), POItem.product_name.like(like)))
    total = query.count()
    rows = (query.order_by(PurchaseOrder.order_date.desc(), PurchaseOrder.id.desc(), POItem.id)
            .offset(pg["offset"]).limit(pg["limit"]).all())
    item_ids = [it.id for it, _ in rows]
    deliveries = (db.query(PODelivery).filter(PODelivery.po_item_id.in_(item_ids)).order_by(PODelivery.delivery_no).all()
                  if item_ids else [])
    codes = {it.product_code for it, _ in rows if it.product_code}
    product_ids = dict(db.query(Product.code, Product.id).filter(Product.code.in_(codes)).all()) if codes else {}
    supplier_codes = {po.supplier_code for _, po in rows if po.supplier_code}
    supplier_ids = (dict(db.query(Supplier.code, Supplier.id).filter(Supplier.code.in_(supplier_codes)).all())
                    if supplier_codes else {})
    plan_of = _plan_lookup(db)
    items = []
    by_item: dict[int, list[PODelivery]] = {}
    for d in deliveries:
        by_item.setdefault(d.po_item_id, []).append(d)
    for it, po in rows:
        siblings = by_item.get(it.id, [])
        items.append({"po_id": po.id, "po_code": po.code, "misa_code": po.misa_code, "po_status": po.status,
                      "supplier_id": supplier_ids.get(po.supplier_code), "supplier_code": po.supplier_code,
                      "supplier_name": po.supplier_name, "order_date": po.order_date,
                      "po_item_id": it.id, "product_id": product_ids.get(it.product_code), "product_code": it.product_code,
                      "product_name": it.product_name, "unit": it.unit, "unit_plan": plan_of(it, it.unit or ""),
                      "warehouse_code": it.warehouse_code, "qty_order": float(it.qty_order or 0),
                      "progress_status": it.progress_status,
                      "deliveries": [_delivery_row(d, it, plan_of, siblings) for d in siblings]})
    return success({"total": total, "items": items})


@router.post("/po-lines/{po_item_id}/deliveries")
def create_po_line_delivery(po_item_id: int, data: NewDeliveryIn, db: Session = Depends(get_db),
                            user=Depends(require(ENTITY, "create"))):
    """*Lần nhận mới*: tạo một lần giao nguồn 2 (ngoài kế hoạch), số nhận 0, kho thường của kho phiếu, để phiếu kho trỏ vào.

    Quyền `stock_doc.create`, công ty của đơn trong phạm vi lập phiếu (ngoài phạm vi: 404); người chỉ có phạm vi *của mình*: kho
    phải thuộc kho mình (403). `warehouse_id` là kho vật lý (plan 261216 mục 7 điểm 4: lần giao ghi kho con Dùng được máy xếp cho
    mã của dòng) hoặc kho con như cũ. 400: kho không tồn tại, ngưng dùng hoặc là kho tổng, kho vật lý chưa có kho con Dùng được,
    đơn nháp / bị từ chối / hủy, dòng đã hủy. Kho là ngăn Dùng được / Chờ kiểm đã gộp thì máy đổi sang ngăn giữ của cùng kho vật
    lý (plan 261216 rút gọn kho con mục 3.2).
    """
    item = db.query(POItem).filter(POItem.id == po_item_id).first()
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == item.po_id).first() if item else None
    if item is None or po is None or po.is_deleted or not is_company_in_scope(db, int(po.company_id or 0), user, "create"):
        raise HTTPException(404, "Không tìm thấy dòng ĐMH")
    from .warehouse_tree import is_physical_site, resolve_active_sub, route_receipt_line

    warehouse = resolve_active_sub(db, db.query(Warehouse).filter(Warehouse.id == data.warehouse_id).first())
    routed = None
    if is_physical_site(warehouse) and warehouse.is_active:
        product = db.query(Product).filter(Product.code == item.product_code).first()
        routed = route_receipt_line(db, warehouse.id, product, None)     # lần giao ghi kho con Dùng được của mã
    elif warehouse is None or warehouse.is_group or not warehouse.is_active:
        raise HTTPException(400, "Kho không tồn tại, đã ngưng dùng hoặc là kho tổng")
    if not is_warehouse_allowed(db, user, int(po.company_id or 0), warehouse.id, "create"):
        #  Cụm b lượt 4 (N5): người chỉ có phạm vi *của mình* chỉ thêm lần nhận vào kho mình.
        raise HTTPException(403, "Kho nhận không thuộc kho bạn được giao")
    db.commit()                                  # luật khóa 7.1: giao dịch mới rồi khóa đơn
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == item.po_id).with_for_update().populate_existing().one()
    item = db.query(POItem).filter(POItem.id == po_item_id).populate_existing().one()
    if po.status in _HIDDEN_PO_STATUSES or item.progress_status == PROG_CANCELLED:
        db.rollback()
        raise HTTPException(400, "Đơn hoặc dòng không còn nhận hàng")
    top = db.query(func.max(PODelivery.delivery_no)).filter(PODelivery.po_item_id == item.id).scalar()
    normal = routed or po_receipt_sync.normal_warehouse_of(db, warehouse)
    d = PODelivery(po_id=po.id, po_item_id=item.id, delivery_no=int(top or 0) + 1,
                   warehouse_code=(normal.code if normal else warehouse.code), ship_qty=0, received_qty=0,
                   created_source=int(DeliverySource.WAREHOUSE), created_by=user.id, updated_by=user.id)
    db.add(d)
    db.commit()
    record(db, user.id, "purchase_order", po.id, "receive",
           f"Kho thêm lần nhận ngoài kế hoạch {d.delivery_no} mã {item.product_code} từ màn phiếu kho", doc_code=po.code)
    siblings = db.query(PODelivery).filter(PODelivery.po_item_id == item.id).all()
    return success(_delivery_row(d, item, _plan_lookup(db), siblings), "Đã thêm lần nhận mới")

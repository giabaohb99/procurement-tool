# -*- coding: utf-8 -*-
"""Dò dữ liệu ghi theo ĐƠN VỊ VẬN CHUYỂN trước khi đổi luật đơn vị nhận hàng (bao-CR-810, plan 261223 đợt 1). CHỈ ĐỌC, không sửa gì.

Trước bản sửa, số nhận của lần giao ghi 3 Kiện được hiểu là theo Kiện, trong khi dòng đơn đặt 300 Cái. In ra hai danh sách để người
làm sửa tay:

1. Phiếu nhập còn hiệu lực trỏ lần giao mà đơn vị giao dịch là đơn vị vận chuyển, khác đơn vị của dòng đơn. Hủy lần nhận rồi ghi lại
   theo đơn vị của dòng.
2. Mã hàng được máy điền đơn vị tồn từ đơn mua hàng mà khác đơn vị của dòng đơn đó. Sửa đơn vị ở danh mục trước khi nhập tiếp.

Không dò được: phiếu ghi thẳng theo đơn vị tồn (không có đơn vị giao dịch) của mã mới được điền đơn vị theo Kiện; các mã đó nằm ở danh
sách 2, xem lại phiếu của chúng.

    docker compose exec -T api python scripts/list_receipts_in_ship_unit.py
"""
import re
import sys

sys.path.insert(0, "/app")

import app.core.all_models  # noqa: E402,F401
from app.core.database import SessionLocal  # noqa: E402
from app.core.stock_codes import StockDocStatus, StockSourceType  # noqa: E402
from app.modules.audit.model import AuditLog  # noqa: E402
from app.modules.catalog.model import Unit  # noqa: E402
from app.modules.product.model import Product  # noqa: E402
from app.modules.purchase_order.base_service import is_shipped_in_line_unit  # noqa: E402
from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder  # noqa: E402
from app.modules.stock.model import StockDoc, StockDocLine  # noqa: E402

FILLED = re.compile(r"^Máy điền đơn vị từ ĐMH (?P<po>.+): (?P<unit>[^:]+)$")


def _same(a, b) -> bool:
    return (a or "").strip().casefold() == (b or "").strip().casefold()


def find_ship_unit_receipts(db) -> list[dict]:
    rows = (db.query(StockDocLine, StockDoc, PODelivery, POItem, PurchaseOrder.code, Unit.name)
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .join(PODelivery, PODelivery.id == StockDocLine.source_line_id)
            .join(POItem, POItem.id == PODelivery.po_item_id)
            .join(PurchaseOrder, PurchaseOrder.id == POItem.po_id)
            .join(Unit, Unit.id == StockDocLine.entry_unit_id)
            .filter(StockDoc.source_type == int(StockSourceType.PURCHASE_ORDER), StockDoc.reverses_doc_id.is_(None),
                    StockDoc.status != int(StockDocStatus.CANCELLED))
            .order_by(StockDoc.id, StockDocLine.id).all())
    return [{"po_code": po_code, "doc_code": doc.code, "is_draft": int(doc.status) == int(StockDocStatus.DRAFT),
             "product_code": item.product_code, "delivery_no": delivery.delivery_no, "entry_qty": line.entry_qty,
             "entry_unit": entry_unit, "stock_qty": line.qty, "line_unit": item.unit}
            for line, doc, delivery, item, po_code, entry_unit in rows
            if not is_shipped_in_line_unit(delivery.ship_unit, item.unit) and _same(entry_unit, delivery.ship_unit)]


def find_wrong_stock_units(db) -> list[dict]:
    logs = (db.query(AuditLog.entity_id, AuditLog.message)
            .filter(AuditLog.entity == "product", AuditLog.message.like("Máy điền đơn vị từ ĐMH %"))
            .order_by(AuditLog.id).all())
    out = []
    for product_id, message in logs:
        match = FILLED.match(message or "")
        product = db.get(Product, product_id) if match else None
        if product is None:
            continue
        line_units = sorted({(unit or "").strip() for (unit,) in
                             db.query(POItem.unit).join(PurchaseOrder, PurchaseOrder.id == POItem.po_id)
                             .filter(PurchaseOrder.code == match["po"], POItem.product_code == product.code) if (unit or "").strip()})
        #  Đơn vị đã được người sửa lại sau khi máy điền thì không còn sai.
        if line_units and _same(product.unit, match["unit"]) and not any(_same(match["unit"], u) for u in line_units):
            out.append({"product_code": product.code, "filled_unit": match["unit"], "line_units": line_units, "po_code": match["po"]})
    return out


def main() -> None:
    db = SessionLocal()
    try:
        receipts = find_ship_unit_receipts(db)
        print(f"Phiếu nhập ghi theo đơn vị vận chuyển: {len(receipts)} dòng")
        for r in receipts:
            print(f"  {r['doc_code']}{' (nháp)' if r['is_draft'] else ''}  đơn {r['po_code']}  mã {r['product_code']}  lần giao "
                  f"{r['delivery_no']}: {r['entry_qty']} {r['entry_unit']}, vào kho {r['stock_qty']}; đơn vị dòng đơn {r['line_unit']}")
        units = find_wrong_stock_units(db)
        print(f"Mã hàng máy điền đơn vị tồn khác đơn vị dòng đơn: {len(units)} mã")
        for r in units:
            print(f"  {r['product_code']}: đang là {r['filled_unit']}, đơn {r['po_code']} đặt theo {', '.join(r['line_units'])}")
    finally:
        db.rollback()
        db.close()


if __name__ == "__main__":
    main()

"""duoc-CR-803 lượt 3 — gỡ nhận hàng thì tiến độ dòng và trạng thái ĐMH phải LÙI theo dữ liệu.

Ca kiểm thử trên dev 30/11/2026 (PO02377 / PYC-TEST803-A):
  1. nhập SL nhận + Ngày nhận ở một lần giao → dòng Đã nhận hàng, đơn Đã nhận một phần (đúng thiết kế);
  2. xóa lần giao đó → trước đây tiến độ dòng KẸT ở Đã nhận hàng (tự nhảy chỉ đi tới), nên luật chặn trả về YCMH
     sửa công ty nhận hóa đơn đọc thấy "đã nhận hàng" và nút Trả về biến mất;
  3. Hủy đơn dòng đã nhận → trước đây đơn KẸT ở Đã nhận một phần vì tổng nhận vẫn cộng dòng đã hủy.
Lùi chỉ áp khi dòng mất HẾT SL nhận; dữ liệu cũ thiếu ô khác (ngày giao chứng từ, mã MISA) không bị kéo lùi.
"""
from app.modules.purchase_order import service as po_service
from app.modules.purchase_order.model import POItem, PurchaseOrder
from app.modules.purchase_order.schema import DeliveryIn, POItemIn, POUpdate
from app.modules.purchase_request import service as pr_service
from app.modules.purchase_request.model import PurchaseRequest, PurchaseRequestItem


def _world(db, seed, *, po_codes=("SP01", "SP02")):
    """YCMH hai dòng SP01, SP02; ĐMH đã duyệt, có mã MISA, các dòng `po_codes` ở Đã đặt hàng."""
    pr = PurchaseRequest(code="PYC-LUI", company_id=seed.company_id, requester="Người YC", status="dispatched",
                         created_by=seed.u_req_id, updated_by=seed.u_req_id)
    db.add(pr)
    db.flush()
    po = PurchaseOrder(code="PO-LUI", pr_code=pr.code, company_id=seed.company_id, status="approved", misa_code="MS-1",
                       order_date="2026-11-01", created_by=seed.u_req_id, updated_by=seed.u_req_id)
    db.add(po)
    db.flush()
    for code in ("SP01", "SP02"):
        db.add(PurchaseRequestItem(pr_id=pr.id, product_code=code, product_name=code, qty=10, unit="cái", price=1,
                                   line_status="no_po", created_by=seed.u_req_id, updated_by=seed.u_req_id))
    for code in po_codes:
        db.add(POItem(po_id=po.id, product_code=code, product_name=code, qty_order=10, price=1,
                      progress_status="ordered", created_by=seed.u_req_id, updated_by=seed.u_req_id))
    db.commit()
    pr_service.sync_from_purchase_orders(db, pr.code)
    items = db.query(POItem).filter(POItem.po_id == po.id).order_by(POItem.id).all()
    return pr, po, items


def _save(db, po, items, sp01_deliveries):
    """Lưu cả đơn như màn Sửa ĐMH: dòng đầu (SP01) mang `sp01_deliveries`, các dòng sau không có lần giao."""
    po_service.update_po(db, po.id, POUpdate(items=[
        POItemIn(id=it.id, product_code=it.product_code, product_name=it.product_name, qty_order=10, price=1,
                 deliveries=sp01_deliveries if i == 0 else [])
        for i, it in enumerate(items)]), 1)
    db.expire_all()


RECEIVE_3 = [DeliveryIn(received_qty=3, received_date="2026-11-28")]


def test_receiving_part_marks_line_received_and_po_partial(db, seed):
    _, po, items = _world(db, seed)
    _save(db, po, items, RECEIVE_3)
    assert db.get(PurchaseOrder, po.id).status == "partial"
    assert db.get(POItem, items[0].id).progress_status == "received"


def test_deleting_the_delivery_rolls_line_and_po_back(db, seed):
    #  ĐMH chỉ phủ SP01 → YCMH Đang mua hàng, đúng ca của người kiểm thử.
    pr, po, items = _world(db, seed, po_codes=("SP01",))
    _save(db, po, items, RECEIVE_3)
    assert pr_service.find_invoice_company_return_blocker(db, db.get(PurchaseRequest, pr.id)) != ""
    _save(db, po, items, [])
    line = db.get(POItem, items[0].id)
    #  Lùi về Đã đặt hàng (mã MISA vẫn còn), không về tận Chưa đặt hàng.
    assert (line.progress_status, line.line_status, float(line.qty_received)) == ("ordered", "not_delivered", 0)
    assert db.get(PurchaseOrder, po.id).status == "approved"
    pr = db.get(PurchaseRequest, pr.id)
    assert pr.status == "purchasing"
    assert pr_service.find_invoice_company_return_blocker(db, pr) == ""


def test_cancelling_a_received_line_drops_po_back_to_approved(db, seed):
    _, po, items = _world(db, seed)
    _save(db, po, items, RECEIVE_3)
    po_service.set_item_progress(db, po.id, items[0].id, "cancelled", "NCC ngưng giao", 1)
    db.expire_all()
    assert db.get(PurchaseOrder, po.id).status == "approved"
    #  Lưu cả đơn sau đó cũng không đưa đơn quay lại Đã nhận một phần.
    _save(db, po, items, RECEIVE_3)
    assert db.get(PurchaseOrder, po.id).status == "approved"


def test_cancelled_line_does_not_hold_back_a_fully_received_po(db, seed):
    _, po, items = _world(db, seed)
    _save(db, po, items, RECEIVE_3)
    po_service.set_item_progress(db, po.id, items[0].id, "cancelled", "NCC ngưng giao", 1)
    po_service.update_po(db, po.id, POUpdate(items=[
        POItemIn(id=items[0].id, product_code="SP01", product_name="SP01", qty_order=10, price=1, deliveries=RECEIVE_3),
        POItemIn(id=items[1].id, product_code="SP02", product_name="SP02", qty_order=10, price=1,
                 deliveries=[DeliveryIn(received_qty=10, received_date="2026-11-28")]),
    ]), 1)
    db.expire_all()
    assert db.get(PurchaseOrder, po.id).status == "received"


def test_line_with_receipt_but_missing_document_date_is_not_rolled_back(db, seed):
    """Dữ liệu cũ: dòng Đã gửi ĐMH cho KT thiếu ngày giao chứng từ nhưng còn SL nhận — giữ nguyên, không lùi ngầm."""
    _, po, items = _world(db, seed)
    _save(db, po, items, RECEIVE_3)
    line = db.get(POItem, items[0].id)
    line.progress_status = "doc_sent"
    db.commit()
    _save(db, po, items, RECEIVE_3)
    assert db.get(POItem, items[0].id).progress_status == "doc_sent"

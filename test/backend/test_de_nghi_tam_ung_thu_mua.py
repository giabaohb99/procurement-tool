"""Phiếu đề nghị tạm ứng thu mua (PĐNTU) và cấn trừ vào phiếu đề nghị thanh toán (PĐNTT).

Luật được canh:
1. Tổng phiếu = tổng dòng chi phí; dòng 0 đồng bị loại; dòng trỏ sang dòng hàng của đơn khác bị từ chối.
2. Dòng đời Nháp → Chờ duyệt → Đã duyệt → Đã thanh toán, không nhảy cóc; từ chối trả về Nháp và bắt buộc có lý do.
3. Chỉ phiếu Nháp sửa / xóa được.
4. Chỉ phiếu Đã thanh toán mới cấn trừ được, đúng đơn, không vượt số còn lại.
5. Xóa nháp / từ chối PĐNTT thì tiền tạm ứng tự quay lại; thanh toán ít hơn tạm ứng thì ra số phải hoàn lại công ty.
"""
import pytest
from fastapi import HTTPException

from app.core.advance_codes import AdvanceStatus
from app.modules.advance_request import service as A
from app.modules.advance_request.schema import AdvanceLineIn, AdvanceOffsetIn, AdvanceRequestCreate, AdvanceRequestUpdate
from app.modules.payment_request import service as P
from app.modules.payment_request.schema import LineIn, PRequestCreate
from app.modules.purchase_order.model import POItem, PurchaseOrder


#  Người duyệt là một tài khoản KHÁC người lập: người lập không tự duyệt phiếu của mình.
APPROVER_ID = 987_654


def _order(db, seed, code="PO-900"):
    po = PurchaseOrder(code=code, supplier_code="NX", supplier_name="Nhà xe NX", company_id=seed.company_id,
                       status="approved", created_by=seed.u_req_id)
    db.add(po)
    db.flush()
    for idx in (1, 2):
        db.add(POItem(po_id=po.id, product_code=f"SP{idx}", product_name=f"Sản phẩm {idx}", qty_order=10, price=100))
    db.commit()
    return po


def _items(db, po):
    return db.query(POItem).filter(POItem.po_id == po.id).order_by(POItem.id).all()


def _advance(db, seed, po, amounts=(4_000_000, 2_000_000), paid=True):
    items = _items(db, po)
    data = AdvanceRequestCreate(po_id=po.id, request_date="2026-09-17", lines=[
        AdvanceLineIn(po_item_id=items[0].id, description="Đặt cọc", amount=amounts[0]),
        AdvanceLineIn(po_item_id=0, description="Phí vận chuyển cả đơn", amount=amounts[1]),
        AdvanceLineIn(description="Dòng trống", amount=0),
    ])
    req = A.create_request(db, data, po, seed.u_req_id)
    if paid:
        A.submit(db, req.id, seed.u_req_id)
        A.approve(db, req.id, APPROVER_ID)
        A.mark_paid(db, req.id, APPROVER_ID)
        db.refresh(req)
    return req


def _payment(db, seed, po_code="PO-900", amount=5_912_516):
    data = PRequestCreate(request_date="2026-09-30", supplier_code="NX", company_id=seed.company_id,
                          source_type="goods", lines=[LineIn(po_code=po_code, invoice_no="HD-1", amount=amount)])
    return P.create_requests(db, data, seed.u_req_id)[0]


class TestLapPhieu:
    def test_tong_bang_tong_dong_va_bo_dong_khong_dong(self, db, seed):
        req = _advance(db, seed, _order(db, seed), paid=False)
        lines = A.lines_of(db, req.id)
        assert float(req.total) == 6_000_000
        assert [ln.product_code for ln in lines] == ["SP1", ""]
        assert req.code == f"PDNTU{req.id:05d}"
        assert req.status == AdvanceStatus.DRAFT

    def test_khong_co_dong_nao_lon_hon_khong_thi_tu_choi(self, db, seed):
        po = _order(db, seed)
        with pytest.raises(HTTPException) as err:
            A.create_request(db, AdvanceRequestCreate(po_id=po.id, lines=[AdvanceLineIn(amount=0)]), po, seed.u_req_id)
        assert err.value.status_code == 400

    def test_dong_hang_cua_don_khac_bi_tu_choi(self, db, seed):
        po, other = _order(db, seed), _order(db, seed, "PO-901")
        data = AdvanceRequestCreate(po_id=po.id, lines=[AdvanceLineIn(po_item_id=_items(db, other)[0].id, amount=1000)])
        with pytest.raises(HTTPException):
            A.create_request(db, data, po, seed.u_req_id)

    def test_don_da_huy_khong_lap_duoc(self, db, seed):
        po = _order(db, seed)
        po.status = "cancelled"
        db.commit()
        with pytest.raises(HTTPException):
            _advance(db, seed, po, paid=False)


class TestDongDoi:
    def test_khong_nhay_coc(self, db, seed):
        req = _advance(db, seed, _order(db, seed), paid=False)
        for step in (A.approve, A.mark_paid):
            with pytest.raises(HTTPException):
                step(db, req.id, seed.u_req_id)
        A.submit(db, req.id, seed.u_req_id)
        with pytest.raises(HTTPException):
            A.submit(db, req.id, seed.u_req_id)      # bấm đúp không gửi hai lần
        with pytest.raises(HTTPException):
            A.mark_paid(db, req.id, seed.u_req_id)

    def test_tu_choi_can_ly_do_va_tra_ve_nhap(self, db, seed):
        req = _advance(db, seed, _order(db, seed), paid=False)
        A.submit(db, req.id, seed.u_req_id)
        with pytest.raises(HTTPException):
            A.reject(db, req.id, APPROVER_ID, "   ")
        back = A.reject(db, req.id, APPROVER_ID, "Thiếu báo giá")
        assert back.status == AdvanceStatus.DRAFT and back.reject_reason == "Thiếu báo giá"
        assert A.submit(db, req.id, seed.u_req_id).reject_reason == ""

    def test_nguoi_lap_khong_tu_duyet_khong_tu_tu_choi(self, db, seed):
        req = _advance(db, seed, _order(db, seed), paid=False)
        A.submit(db, req.id, seed.u_req_id)
        for step in (lambda: A.approve(db, req.id, seed.u_req_id),
                     lambda: A.reject(db, req.id, seed.u_req_id, "tự từ chối")):
            with pytest.raises(HTTPException) as err:
                step()
            assert err.value.status_code == 403
        assert A.get_live(db, req.id).status == AdvanceStatus.SUBMITTED
        assert A.can_decide(db, req, seed.u_req_id) is False and A.can_decide(db, req, APPROVER_ID) is True
        assert A.approve(db, req.id, APPROVER_ID).status == AdvanceStatus.APPROVED

    def test_chi_nhap_moi_sua_xoa(self, db, seed):
        req = _advance(db, seed, _order(db, seed), paid=False)
        A.update_request(db, req.id, AdvanceRequestUpdate(lines=[AdvanceLineIn(amount=1_500_000)]), seed.u_req_id)
        assert float(A.get_live(db, req.id).total) == 1_500_000
        A.submit(db, req.id, seed.u_req_id)
        with pytest.raises(HTTPException):
            A.update_request(db, req.id, AdvanceRequestUpdate(note="x"), seed.u_req_id)
        with pytest.raises(HTTPException):
            A.delete_request(db, req.id, seed.u_req_id)

    def test_chuyen_khoan_thieu_tai_khoan_khong_gui_duoc(self, db, seed):
        req = _advance(db, seed, _order(db, seed), paid=False)
        A.update_request(db, req.id, AdvanceRequestUpdate(payment_method=2), seed.u_req_id)
        with pytest.raises(HTTPException):
            A.submit(db, req.id, seed.u_req_id)


class TestCanTru:
    def test_thanh_toan_it_hon_tam_ung_thi_phai_hoan_lai(self, db, seed):
        """Đúng ca trong tệp mẫu: tạm ứng 6.000.000, hóa đơn 5.912.516 → hoàn lại công ty 87.484."""
        adv = _advance(db, seed, _order(db, seed))
        pay = _payment(db, seed)
        A.attach_on_create(db, [pay], [AdvanceOffsetIn(advance_id=adv.id, amount=6_000_000)], seed.u_req_id)
        out = A.settlement_of_payment_request(db, pay)
        assert out["advance_total"] == 6_000_000
        assert out["refund_to_company"] == 87_484 and out["remaining_to_pay"] == 0
        assert A.available_of(adv, A.settled_map(db, [adv.id])[adv.id]) == 0

    def test_thanh_toan_nhieu_hon_tam_ung_thi_con_phai_chi(self, db, seed):
        adv = _advance(db, seed, _order(db, seed))
        pay = _payment(db, seed, amount=10_000_000)
        A.replace_settlement(db, pay, [AdvanceOffsetIn(advance_id=adv.id, amount=6_000_000)], seed.u_req_id)
        out = A.settlement_of_payment_request(db, pay)
        assert out["remaining_to_pay"] == 4_000_000 and out["refund_to_company"] == 0

    def test_phieu_chua_chi_tam_ung_khong_can_tru_duoc(self, db, seed):
        adv = _advance(db, seed, _order(db, seed), paid=False)
        with pytest.raises(HTTPException):
            A.replace_settlement(db, _payment(db, seed), [AdvanceOffsetIn(advance_id=adv.id, amount=1)], seed.u_req_id)

    def test_khong_vuot_so_con_lai_ke_ca_qua_hai_phieu(self, db, seed):
        adv = _advance(db, seed, _order(db, seed))
        first, second = _payment(db, seed), _payment(db, seed)
        A.replace_settlement(db, first, [AdvanceOffsetIn(advance_id=adv.id, amount=4_000_000)], seed.u_req_id)
        with pytest.raises(HTTPException):
            A.replace_settlement(db, second, [AdvanceOffsetIn(advance_id=adv.id, amount=2_000_001)], seed.u_req_id)
        A.replace_settlement(db, second, [AdvanceOffsetIn(advance_id=adv.id, amount=2_000_000)], seed.u_req_id)
        #  Ghi lại chính phiếu đầu với số cũ vẫn được: phần nó đang giữ không tính là "đã dùng".
        A.replace_settlement(db, first, [AdvanceOffsetIn(advance_id=adv.id, amount=4_000_000)], seed.u_req_id)

    def test_tam_ung_cua_don_khac_bi_tu_choi(self, db, seed):
        adv = _advance(db, seed, _order(db, seed, "PO-901"))
        _order(db, seed)
        with pytest.raises(HTTPException):
            A.replace_settlement(db, _payment(db, seed), [AdvanceOffsetIn(advance_id=adv.id, amount=1)], seed.u_req_id)
        with pytest.raises(HTTPException):
            A.attach_on_create(db, [_payment(db, seed)], [AdvanceOffsetIn(advance_id=adv.id, amount=1)], seed.u_req_id)

    def test_xoa_hoac_tu_choi_phieu_thanh_toan_thi_tam_ung_quay_lai(self, db, seed):
        adv = _advance(db, seed, _order(db, seed))
        first, second = _payment(db, seed), _payment(db, seed)
        A.replace_settlement(db, first, [AdvanceOffsetIn(advance_id=adv.id, amount=3_000_000)], seed.u_req_id)
        A.replace_settlement(db, second, [AdvanceOffsetIn(advance_id=adv.id, amount=3_000_000)], seed.u_req_id)
        P.delete_request(db, first.id, seed.u_req_id)
        assert A.settled_map(db, [adv.id])[adv.id] == 3_000_000
        second.status = "submitted"      # bỏ qua cổng khớp công nợ của bước gửi duyệt, không thuộc bài này
        db.commit()
        P.set_status(db, second.id, "cancelled", seed.u_req_id, "sai")
        assert A.settled_map(db, [adv.id]) == {}

    def test_phieu_thanh_toan_da_gui_duyet_khong_sua_can_tru(self, db, seed):
        adv = _advance(db, seed, _order(db, seed))
        pay = _payment(db, seed)
        pay.status = "submitted"
        db.commit()
        with pytest.raises(HTTPException):
            A.replace_settlement(db, pay, [AdvanceOffsetIn(advance_id=adv.id, amount=1)], seed.u_req_id)

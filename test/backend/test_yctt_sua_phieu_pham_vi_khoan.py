"""Sửa yêu cầu thanh toán (PATCH) không gắn được khoản công nợ ngoài phạm vi người sửa được xem — lỗ có từ trước, đường lập
mới đã hỏi `ensure_payables_in_scope` (bao-CR-274) mà đường sửa thì chưa (rà của Agent 4, Agent 6, 26/12).

Khoản MỚI thêm vào dòng phải nằm trong phạm vi `payable`; khoản đã nằm sẵn trên phiếu thì giữ, kể cả khi người sửa không còn
thấy nó, để phiếu cũ vẫn sửa được ghi chú."""
import pytest
from fastapi import HTTPException

from app.modules.payable.model import Payable
from app.modules.payment_request import controller as prc
from app.modules.payment_request.model import PaymentRequest, PaymentRequestLine
from app.modules.payment_request.schema import LineIn, PRequestUpdate
from scope_factory import build_world


def _setup(db):
    world = build_world(db)
    a, b = world.co["A"], world.co["B"]
    pay_a = Payable(source_type="goods", ref_type="delivery", ref_id=1, company_id=a, supplier_code="NCC1",
                    po_code="PO1", invoice_no="HD1", amount=100, total=100, remaining=100)
    pay_b = Payable(source_type="goods", ref_type="delivery", ref_id=2, company_id=b, supplier_code="NCC1",
                    po_code="PO2", invoice_no="HD2", amount=200, total=200, remaining=200)
    db.add_all([pay_a, pay_b])
    db.flush()
    req = PaymentRequest(code="YC-B", source_type="goods", supplier_code="NCC1", company_id=b, status="draft", total=200)
    db.add(req)
    db.flush()
    db.add(PaymentRequestLine(request_id=req.id, payable_id=pay_b.id, po_code="PO2", invoice_no="HD2", amount=200))
    db.commit()
    #  Nhân viên thu mua công ty B: xem công nợ và lập, sửa yêu cầu thanh toán trong công ty mình.
    world.grant("b1", "payable", "company", actions=("read",))
    world.grant("b1", "payment_request", "company", actions=("read", "create", "write"))
    return world, pay_a, pay_b, req


def _line(p) -> LineIn:
    return LineIn(payable_id=p.id, po_code=p.po_code, invoice_no=p.invoice_no, amount=float(p.total))


def test_nhan_vien_cong_ty_b_gan_khoan_cong_ty_a_bi_tu_choi(db):
    world, pay_a, pay_b, req = _setup(db)
    user = world.actor("b1").user
    with pytest.raises(HTTPException) as exc:
        prc.update_(req.id, PRequestUpdate(lines=[_line(pay_b), _line(pay_a)]), db, user)
    assert exc.value.status_code == 403
    assert [ln.payable_id for ln in db.query(PaymentRequestLine).filter_by(request_id=req.id)] == [pay_b.id]


def test_khoan_da_nam_san_tren_phieu_van_sua_ghi_chu_duoc(db):
    """Phiếu cũ đang trỏ khoản người sửa không còn thấy (đổi phạm vi sau khi lập): sửa ghi chú, gửi lại đúng dòng cũ vẫn lưu."""
    world, pay_a, _pay_b, req = _setup(db)
    line = db.query(PaymentRequestLine).filter_by(request_id=req.id).one()
    line.payable_id, line.po_code, line.invoice_no = pay_a.id, pay_a.po_code, pay_a.invoice_no
    db.commit()
    user = world.actor("b1").user
    prc.update_(req.id, PRequestUpdate(note="Sửa ghi chú", lines=[_line(pay_a)]), db, user)
    db.expire_all()
    assert db.get(PaymentRequest, req.id).note == "Sửa ghi chú"


def test_bm039_dong_go_tay_chi_khop_khoan_cua_cong_ty_phieu(db):
    """Dòng gõ tay (không id khoản) đúng NCC, số đơn, số hóa đơn của công ty A trên phiếu công ty B: không khớp khoản công ty A."""
    from app.modules.payment_request import service

    world, pay_a, pay_b, req = _setup(db)
    ln = PaymentRequestLine(request_id=req.id, payable_id=0, po_code=pay_a.po_code, invoice_no=pay_a.invoice_no,
                            amount=100)
    db.add(ln)
    db.commit()
    assert service.payables_of_line(db, req, ln) == [], "không đọc được khoản công ty khác qua chữ gõ tay"
    own = PaymentRequestLine(request_id=req.id, payable_id=0, po_code=pay_b.po_code, invoice_no=pay_b.invoice_no,
                             amount=200)
    assert [p.id for p in service.payables_of_line(db, req, own)] == [pay_b.id], "khoản công ty mình vẫn khớp"


def test_bm039_lap_phieu_go_tay_voi_cong_ty_ngoai_pham_vi_bi_tu_choi(db):
    from app.modules.payment_request import service

    world, *_ = _setup(db)
    user = world.actor("b1").user
    service.ensure_company_in_scope(db, user, world.co["B"])
    with pytest.raises(HTTPException) as exc:
        service.ensure_company_in_scope(db, user, world.co["A"])
    assert exc.value.status_code == 403


def test_bm039_cong_ty_rong_khong_lach_duoc(db):
    """Rà Agent 4: company_id 0 không được coi là "không kiểm"; phiếu cũ không công ty không thêm được dòng gõ tay mới."""
    from app.modules.payment_request import service

    world, pay_a, _pay_b, req = _setup(db)
    user = world.actor("b1").user
    with pytest.raises(HTTPException) as exc:
        service.ensure_company_in_scope(db, user, 0)
    assert exc.value.status_code == 400
    req.company_id = 0
    db.commit()
    world.grant("b1", "payment_request", "all", actions=("read", "write"))   # thấy được phiếu không công ty
    typed = LineIn(payable_id=0, po_code=pay_a.po_code, invoice_no=pay_a.invoice_no, amount=100)
    with pytest.raises(HTTPException) as exc:
        prc.update_(req.id, PRequestUpdate(lines=[typed]), db, user)
    assert exc.value.status_code == 400


def test_bm039_phieu_nhap_cu_them_dong_go_tay_cong_ty_khac_van_bi_loc(db):
    """Rà A1, Agent 4: không còn mốc ngày; phiếu lập trước 28/12 thêm dòng gõ tay số hóa đơn của công ty khác vẫn không khớp."""
    from datetime import datetime

    from app.modules.payment_request import service

    world, pay_a, _pay_b, req = _setup(db)
    req.created_at = datetime(2026, 12, 1)
    ln = PaymentRequestLine(request_id=req.id, payable_id=0, po_code=pay_a.po_code, invoice_no=pay_a.invoice_no,
                            amount=100)
    db.add(ln)
    db.commit()
    assert service.payables_of_line(db, req, ln) == []


def test_bm039_giu_payable_id_cu_doi_so_hoa_don_sang_cong_ty_khac_khong_khop(db):
    """Dòng giữ id khoản cũ (công ty B) mà sửa số đơn, số hóa đơn sang của công ty A: lọc theo công ty của khoản nên không
    khớp khoản công ty A, chỉ lùi về đúng khoản của dòng."""
    from app.modules.payment_request import service

    world, pay_a, pay_b, req = _setup(db)
    ln = db.query(PaymentRequestLine).filter_by(request_id=req.id).one()
    ln.po_code, ln.invoice_no = pay_a.po_code, pay_a.invoice_no
    db.commit()
    assert [p.id for p in service.payables_of_line(db, req, ln)] == [pay_b.id]


def test_bm039_phieu_cu_gom_hai_cong_ty_moi_hoa_don_hai_lan_giao_chi_du_bon_khoan(db):
    """Phiếu cũ (trước bao-CR-274) công ty B, hai dòng trỏ khoản của công ty A và công ty B; mỗi hóa đơn có hai lần giao.
    Lọc theo công ty của khoản trên dòng nên chi xong cả bốn khoản về 0, y như trước."""
    from app.modules.payment_request import service

    world, pay_a, pay_b, req = _setup(db)
    a, b = world.co["A"], world.co["B"]
    pay_a2 = Payable(source_type="goods", ref_type="delivery", ref_id=3, company_id=a, supplier_code="NCC1",
                     po_code="PO1", invoice_no="HD1", amount=50, total=50, remaining=50)
    pay_b2 = Payable(source_type="goods", ref_type="delivery", ref_id=4, company_id=b, supplier_code="NCC1",
                     po_code="PO2", invoice_no="HD2", amount=70, total=70, remaining=70)
    db.add_all([pay_a2, pay_b2])
    line_b = db.query(PaymentRequestLine).filter_by(request_id=req.id).one()
    line_b.amount = 270
    db.add(PaymentRequestLine(request_id=req.id, payable_id=pay_a.id, po_code="PO1", invoice_no="HD1", amount=150))
    req.status = "approved"
    req.total = 420
    db.commit()
    service.set_status(db, req.id, "paid", 1)
    db.expire_all()
    for p in (pay_a, pay_a2, pay_b, pay_b2):
        got = db.get(Payable, p.id)
        assert float(got.paid_amount) == float(got.total), (p.id, got.paid_amount, got.total)


def test_chi_phieu_co_dong_khong_khop_khoan_nao_bi_chan(db):
    """Rà Agent 4: phiếu công ty 0 đã duyệt theo luật cũ, dòng gõ tay không còn khớp khoản nào: không cho sang Đã chi âm thầm
    (công nợ không giảm, tiền cũng không thành tiền treo)."""
    from app.modules.payment_request import service

    world, pay_a, _pay_b, req = _setup(db)
    line = db.query(PaymentRequestLine).filter_by(request_id=req.id).one()
    line.payable_id, line.po_code, line.invoice_no = 0, pay_a.po_code, pay_a.invoice_no
    req.company_id, req.status = 0, "approved"
    db.commit()
    with pytest.raises(HTTPException) as exc:
        service.set_status(db, req.id, "paid", 1)
    assert exc.value.status_code == 400 and "PO1" in exc.value.detail
    db.rollback()
    assert db.get(PaymentRequest, req.id).status == "approved"

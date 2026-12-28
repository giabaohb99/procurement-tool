"""Công nợ nơi gia công (plan điều 23, 25, 49; hợp đồng 8.1; phiếu T36). Dùng thế giới của Agent 3 nên khoản đi theo phiếu
kho thật."""
from decimal import Decimal as D
from types import SimpleNamespace

from app.modules.payable.due_alerts import group_due_payables
from app.modules.payable.model import Payable
from app.modules.payment_request import service as pr_service
from app.modules.payment_request.model import PaymentRequest, PaymentRequestLine
from app.modules.production import payable_service
from app.modules.production.model import ProductionOrder, ProductionOrderLine, ProductionReceipt
from test_nhap_kho_don_san_xuat_lat_d import _batch
from test_dong_bo_lan_nhap_san_xuat_lat_d import build_world

USER = SimpleNamespace(id=1, employee_id=0)


def _payables(db):
    db.expire_all()
    return db.query(Payable).filter(Payable.source_type == "production").order_by(Payable.ref_id).all()


def test_t36_ba_loai_nhap_nhan_don_gia_va_bo_lan_mau_thi_khoan_mat(db):
    w = build_world(db)
    w.env.supplier.vat = 0   # T36 tính tiền trước thuế
    w.line.unit_price = D("1000")
    db.commit()
    today = w.today.isoformat()
    _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "3000", "invoice_no": "HD-GC"},
                      {"kind": 2, "doc_date": today, "qty": "20"},
                      {"kind": 3, "doc_date": today, "qty": "60"}])
    rows = _payables(db)
    assert [float(p.total) for p in rows] == [3_000_000.0, 20_000.0, 60_000.0]
    order = db.get(ProductionOrder, w.order.id)
    card = payable_service.card(db, order)
    assert card["payable"] == "3080000.0" and card["remaining"] == "3080000.0" and card["requested"] == "0.0"
    assert all(e["not_requested"] for e in card["entries"]) and order.amount_payable == D("3080000")
    assert rows[0].po_code == order.code and rows[0].company_id == order.company_id and rows[0].invoice_no == "HD-GC"
    sample = next(r for r in db.query(ProductionReceipt) if r.kind == 2)
    _batch(w, cancel=[sample.id])
    assert sorted(float(p.total) for p in _payables(db)) == [60_000.0, 3_000_000.0], "bỏ lần mẫu thì khoản bị gỡ"
    assert payable_service.card(db, db.get(ProductionOrder, w.order.id))["payable"] == "3060000.0"


def test_ghi_don_gia_sau_thi_tinh_lai_va_thue_theo_noi_gia_cong(db):
    w = build_world(db)
    w.env.supplier.vat = 0.08
    db.commit()
    _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "100"}])
    assert _payables(db) == [], "chưa có đơn giá thì chưa sinh khoản"
    order = db.get(ProductionOrder, w.order.id)
    line = db.get(ProductionOrderLine, w.line.id)
    payable_service.set_price(db, order, line, D("500"), USER)
    (p,) = _payables(db)
    assert (float(p.amount), float(p.vat), float(p.total)) == (50_000.0, 4_000.0, 54_000.0)
    w.env.supplier.vat = 0.1   # đổi thuế suất trên hồ sơ sau khi đã sinh khoản: khoản cũ giữ 8%
    db.commit()
    payable_service.set_price(db, db.get(ProductionOrder, w.order.id), db.get(ProductionOrderLine, w.line.id),
                              D("600"), USER)
    (p,) = _payables(db)
    assert (float(p.amount), float(p.vat)) == (60_000.0, 4_800.0)
    payable_service.set_price(db, db.get(ProductionOrder, w.order.id), db.get(ProductionOrderLine, w.line.id),
                              None, USER)
    assert _payables(db) == [], "xóa đơn giá, khoản chưa có gì thì gỡ hẳn"


def test_vat_rate_of_doc_ty_le_va_phan_tram(db):
    w = build_world(db)
    order = db.get(ProductionOrder, w.order.id)
    for raw, want in ((0.08, D("0.08")), (8, D("0.08")), (0, D("0"))):
        w.env.supplier.vat = raw
        db.commit()
        assert payable_service.vat_rate_of(db, order) == want


def _request(db, order, payables, status="submitted", invoice_no="HD1"):
    """Một yêu cầu thanh toán gom các khoản cùng (số đơn, số hóa đơn) như `create_requests`: dòng chỉ mang khoản đầu."""
    req = PaymentRequest(code="YCTT-T", supplier_code=payables[0].supplier_code, supplier_name=payables[0].supplier_name,
                         company_id=order.company_id, source_type="production", status=status,
                         total=sum(float(p.total) for p in payables))
    db.add(req)
    db.flush()
    db.add(PaymentRequestLine(request_id=req.id, payable_id=payables[0].id, po_code=order.code, invoice_no=invoice_no,
                              amount=sum(float(p.total) for p in payables)))
    db.commit()
    return req


def test_hai_lan_nhap_chung_hoa_don_mot_dong_yeu_cau_thi_ca_hai_da_de_nghi(db):
    w = build_world(db)
    w.env.supplier.vat = 0
    w.line.unit_price = D("100")
    db.commit()
    today = w.today.isoformat()
    _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "10", "invoice_no": "HD1"},
                      {"kind": 1, "doc_date": today, "qty": "20", "invoice_no": "HD1"},
                      {"kind": 1, "doc_date": today, "qty": "5", "invoice_no": "HD2"}])
    rows = _payables(db)
    order = db.get(ProductionOrder, w.order.id)
    _request(db, order, rows[:2])
    card = payable_service.card(db, db.get(ProductionOrder, w.order.id))
    assert [e["not_requested"] for e in card["entries"]] == [False, False, True], card["entries"]
    assert card["requested"] == "3000.0" and len(card["payment_requests"]) == 1
    assert payable_service.prefill(db, order)["payable_ids"] == [rows[2].id], "không mời lập yêu cầu lần hai cho HD1"


def test_khoan_da_co_yeu_cau_thanh_toan_thi_giu_so_va_nhac_o_luong_nhap_kho(db):
    w = build_world(db)
    w.env.supplier.vat = 0
    w.line.unit_price = D("100")
    db.commit()
    _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "10", "invoice_no": "HD1"}])
    (p,) = _payables(db)
    _request(db, db.get(ProductionOrder, w.order.id), [p])
    receipt = db.query(ProductionReceipt).one()
    out = _batch(w, cancel=[receipt.id])
    assert any(x["code"] == "payable_has_payment" for x in out["warnings"]), out["warnings"]
    (kept,) = _payables(db)
    assert float(kept.total) == 1000.0, "khoản đã có yêu cầu thanh toán thì giữ nguyên số"
    card = payable_service.card(db, db.get(ProductionOrder, w.order.id))
    assert card["entries"][0]["kept"] and card["entries"][0]["expected_amount"] == "0.0"
    assert [x["code"] for x in card["warnings"]] == ["payable_kept"], "thẻ báo đã đề nghị vượt số phải trả (điều 50)"


def test_tai_chinh_chi_tien_thi_don_cap_nhat_da_tra(db):
    w = build_world(db)
    w.env.supplier.vat = 0
    w.line.unit_price = D("100")
    db.commit()
    _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "10", "invoice_no": "HD1"}])
    (p,) = _payables(db)
    req = _request(db, db.get(ProductionOrder, w.order.id), [p], status="approved")
    pr_service.set_status(db, req.id, "paid", 1)
    db.expire_all()
    order = db.get(ProductionOrder, w.order.id)
    assert order.amount_paid == D("1000") and order.amount_payable == D("1000")
    assert payable_service.card(db, order)["remaining"] == "0.0"


def test_canh_bao_den_han_gom_theo_so_don_san_xuat():
    rows = [SimpleNamespace(id=i, due_date="2026-01-01", po_id=0, po_code=code, source_type="production",
                            supplier_code="GC1", supplier_name="Nơi GC", remaining=100)
            for i, code in ((1, "DHSX00001"), (2, "DHSX00002"), (3, "DHSX00002"))]
    groups = group_due_payables(rows)
    assert sorted((g.po_code, len(g.ids)) for g in groups) == [("DHSX00001", 1), ("DHSX00002", 2)]


def test_dh63_bo_lan_thu_hai_cua_hoa_don_gom_thi_giu_khoan_va_nhac(db):
    """Ca DH63 (Agent 3): yêu cầu thanh toán gom hai lần nhập chung số hóa đơn, dòng chỉ mang khoản đầu. Bỏ lần thứ hai thì
    khoản của nó vẫn nằm trong yêu cầu (theo luật lúc chi) nên phải giữ và nhắc, không xóa."""
    w = build_world(db)
    w.env.supplier.vat = 0
    w.line.unit_price = D("100")
    db.commit()
    today = w.today.isoformat()
    _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "20", "invoice_no": "HD1"},
                      {"kind": 1, "doc_date": today, "qty": "10", "invoice_no": "HD1"}])
    rows = _payables(db)
    _request(db, db.get(ProductionOrder, w.order.id), rows)
    second = db.get(ProductionReceipt, rows[1].ref_id)
    out = _batch(w, cancel=[second.id])
    assert any(x["code"] == "payable_has_payment" for x in out["warnings"]), out["warnings"]
    assert [float(p.total) for p in _payables(db)] == [2000.0, 1000.0], "khoản trong hóa đơn gom không bị xóa"


def test_nhat_ky_don_gia_va_so_dat_bo_duoi_000(db):
    """Số trong lịch sử thao tác đọc như trên màn: 1000.0000 -> 1.000, 5000.000 -> 6.000 (A1 giao 28/12)."""
    from app.modules.audit.model import AuditLog

    w = build_world(db)
    order = db.get(ProductionOrder, w.order.id)
    payable_service.set_price(db, order, db.get(ProductionOrderLine, w.line.id), D("1000"), USER)
    _batch(w, qty_ordered="6000")
    msgs = [m for (m,) in db.query(AuditLog.message).filter(AuditLog.entity_id == w.order.id)]
    assert any(m.endswith("(trống) -> 1.000") for m in msgs), msgs
    assert any("số đặt 5.000 -> 6.000" in m for m in msgs), msgs


def test_ngay_hoa_don_cua_khoan_gia_cong_lay_o_lan_nhap(db):
    """Rà Agent 4, Agent 2: ngày hóa đơn của khoản gia công là ô ghi ở lần nhập; chưa ghi thì rỗng, không lùi về ngày nhập.
    Bản Python (`invoice_date_map`) và bản SQL (`invoice_date_expr`) cùng luật."""
    from app.modules.payable import service as pay_service

    w = build_world(db)
    w.env.supplier.vat = 0
    w.line.unit_price = D("100")
    db.commit()
    today = w.today.isoformat()
    _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "10", "invoice_no": "HD1", "invoice_date": today},
                      {"kind": 1, "doc_date": today, "qty": "20", "invoice_no": "HD2"}])
    rows = _payables(db)
    assert pay_service.invoice_date_map(db, rows) == {rows[0].id: today, rows[1].id: ""}
    sql = dict(pay_service.join_invoice_date(db.query(Payable.id, pay_service.invoice_date_expr()))
               .filter(Payable.id.in_([p.id for p in rows])).all())
    assert (sql[rows[0].id] or "")[:10] == today and not sql[rows[1].id]

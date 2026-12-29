"""Plan Sản xuất điều 64 (hợp đồng 8.1 bản 0.6): thẻ Công nợ nơi gia công trả ba phần không chồng nhau, yêu cầu thanh toán
của từng khoản, dòng đã nhập mà chưa có đơn giá, cờ ẩn thẻ. Không đổi cách tính tiền. Dữ liệu giả, không giá thật."""
from decimal import Decimal as D

from app.modules.payment_request.model import PaymentRequest, PaymentRequestLine
from app.modules.production import payable_service
from app.modules.production.model import ProductionOrder, ProductionReceipt
from test_cong_no_gia_cong import _payables
from test_dong_bo_lan_nhap_san_xuat_lat_d import build_world
from test_nhap_kho_don_san_xuat_lat_d import _batch


def _world(db, price="1000"):
    w = build_world(db)
    w.env.supplier.vat = 0
    w.line.unit_price = D(price) if price is not None else None
    db.commit()
    return w


def _req(db, order, payable, amount, status="submitted", invoice_no="HD1", prepay=0, code="YCTT-T"):
    req = PaymentRequest(code=code, supplier_code=payable.supplier_code, supplier_name=payable.supplier_name,
                         company_id=order.company_id, source_type="production", status=status, total=amount,
                         prepay=prepay)
    db.add(req)
    db.flush()
    db.add(PaymentRequestLine(request_id=req.id, payable_id=payable.id, po_code=order.code, invoice_no=invoice_no,
                              amount=amount))
    db.commit()
    return req


def _card(db, w):
    db.expire_all()
    return payable_service.card(db, db.get(ProductionOrder, w.order.id))


def _sum_ok(card):
    split = {k: D(v) for k, v in card["split"].items()}
    assert sum(split.values()) == D(card["payable"]), card["split"]
    for e in card["entries"]:
        assert D(e["paid"]) + D(e["pending"]) + D(e["unrequested"]) == D(e["total"]), e
    return split


def test_tra_mot_phan_va_de_nghi_mot_phan_ba_phan_cong_dung_tong(db):
    w = _world(db)
    today = w.today.isoformat()
    _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "3000", "invoice_no": "HD1"},
                      {"kind": 1, "doc_date": today, "qty": "1000", "invoice_no": "HD2"}])
    a, b = _payables(db)
    a.paid_amount = 1_000_000
    a.remaining = 2_000_000
    db.commit()
    order = db.get(ProductionOrder, w.order.id)
    _req(db, order, b, 400_000, invoice_no="HD2")
    card = _card(db, w)
    assert _sum_ok(card) == {"paid": D("1000000"), "pending": D("400000"), "unrequested": D("2600000")}
    ea, eb = card["entries"]
    assert (D(ea["paid"]), D(ea["pending"]), D(ea["unrequested"])) == (D("1000000"), 0, D("2000000"))
    assert (D(eb["paid"]), D(eb["pending"]), D(eb["unrequested"])) == (0, D("400000"), D("600000"))
    assert ea["invoice_no"] == "HD1" and eb["payment_requests"][0]["code"] == "YCTT-T"
    assert D(eb["payment_requests"][0]["amount"]) == D("400000") and eb["payment_requests"][0]["status_label"]
    assert ea["payment_requests"] == [] and "receipt_creator_name" in ea
    assert "creator_name" in eb["payment_requests"][0], "người lập phiếu là người lập yêu cầu thanh toán (A1)"
    assert card["has_content"] is True and card["unpriced_lines"] == []


def test_yeu_cau_bi_tu_choi_va_phieu_tra_truoc_khong_tinh_dang_de_nghi(db):
    w = _world(db)
    _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "100", "invoice_no": "HD1"}])
    (p,) = _payables(db)
    order = db.get(ProductionOrder, w.order.id)
    _req(db, order, p, 100_000, status="cancelled", code="YCTT-HUY")
    _req(db, order, p, 50_000, status="approved", prepay=1, code="YCTT-TRUOC")
    card = _card(db, w)
    assert _sum_ok(card) == {"paid": 0, "pending": 0, "unrequested": D("100000")}
    labels = {r["code"]: r["status_label"] for r in card["entries"][0]["payment_requests"]}
    assert labels["YCTT-HUY"] == "Đã từ chối", "yêu cầu bị từ chối vẫn liệt kê kèm nhãn"


def test_mot_dong_yeu_cau_gom_hai_khoan_chia_theo_thu_tu_va_tran_tung_khoan(db):
    w = _world(db, price="100")
    today = w.today.isoformat()
    _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "10", "invoice_no": "HD1"},
                      {"kind": 1, "doc_date": today, "qty": "20", "invoice_no": "HD1"}])
    first, second = _payables(db)
    _req(db, db.get(ProductionOrder, w.order.id), first, 1_500)
    card = _card(db, w)
    by_id = {e["payable_id"]: e for e in card["entries"]}
    assert D(by_id[first.id]["pending"]) == D("1000") and D(by_id[second.id]["pending"]) == D("500")
    assert D(by_id[second.id]["payment_requests"][0]["amount"]) == D("500")
    assert _sum_ok(card)["unrequested"] == D("1500")


def test_khoan_giu_so_chia_theo_so_dang_ghi(db):
    w = _world(db, price="100")
    _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "10", "invoice_no": "HD1"}])
    (p,) = _payables(db)
    _req(db, db.get(ProductionOrder, w.order.id), p, 1_000)
    _batch(w, cancel=[db.query(ProductionReceipt).one().id])
    card = _card(db, w)
    assert card["entries"][0]["kept"] is True
    assert _sum_ok(card) == {"paid": 0, "pending": D("1000"), "unrequested": 0}


def test_da_nhap_chua_co_don_gia_thi_nhac_va_hien_the(db):
    w = _world(db, price=None)
    assert _card(db, w)["has_content"] is False, "chưa có khoản, chưa có yêu cầu: ẩn thẻ"
    _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "200"}])
    card = _card(db, w)
    assert card["entries"] == [] and card["has_content"] is True
    (row,) = card["unpriced_lines"]
    assert (row["product_code"], D(row["qty"])) == (w.line.product_code, D("200")) and "unit_name" in row
    assert _sum_ok(card) == {"paid": 0, "pending": 0, "unrequested": 0}

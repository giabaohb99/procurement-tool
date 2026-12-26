"""Công nợ nơi gia công (plan điều 23, 25, 49; hợp đồng 8.1; phiếu T36). Dùng thế giới của Agent 3 nên khoản đi theo phiếu
kho thật."""
from decimal import Decimal as D
from types import SimpleNamespace

from app.modules.payable.model import Payable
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
    assert card["payable"] == "3080000.0" and card["remaining"] == "3080000.0" and card["requested"] == "0"
    assert all(e["not_requested"] for e in card["entries"]) and order.amount_payable == D("3080000")
    assert rows[0].po_code == order.code and rows[0].company_id == order.company_id and rows[0].invoice_no == "HD-GC"
    sample = next(r for r in db.query(ProductionReceipt) if r.kind == 2)
    _batch(w, cancel=[sample.id])
    assert sorted(float(p.total) for p in _payables(db)) == [0.0, 60_000.0, 3_000_000.0], "bỏ lần mẫu thì khoản về 0"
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
    assert float(_payables(db)[0].total) == 0.0, "xóa đơn giá thì khoản về 0"


def test_vat_rate_of_doc_ty_le_va_phan_tram(db):
    w = build_world(db)
    order = db.get(ProductionOrder, w.order.id)
    for raw, want in ((0.08, D("0.08")), (8, D("0.08")), (0, D("0"))):
        w.env.supplier.vat = raw
        db.commit()
        assert payable_service.vat_rate_of(db, order) == want

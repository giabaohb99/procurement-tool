"""bao-CR-810 phần A, lỗi nhỏ của bản rà giá vòng 4 (`reports/ra-ma-d18-d19-vong4.md`) gộp vào cụm b lượt 4.

- N14: phiếu mã 3 giảm số trừ đúng dòng tồn hàng đã vào (thương hiệu của lần nhập gần nhất của lần giao), kể cả dòng nhập trống
  thương hiệu từ trước luật DEGO.
- N15: dòng điều chỉnh tăng gõ tay bỏ trống thương hiệu lấy thương hiệu của mã, không có thì DEGO; dòng đếm, dòng giảm giữ nguyên.
- N16: câu *chưa bật sổ* của nạp tồn ban đầu gọi kho con kèm kho vật lý.
- N17: một phiếu nhiều dòng mã chưa có thương hiệu tra DEGO một lần.
"""
from datetime import date
from decimal import Decimal

import pytest

from kho_factory import make_doc
from nhan_hang_factory import build_stock_env, make_po

D = Decimal


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _dego(env):
    from app.modules.product.model import ProductBrand

    dego = ProductBrand(code="DEGO", name="DEGO", default_company_id=env.company.id, is_active=True)
    env.db.add(dego)
    env.db.commit()
    return dego


def _set_received(env, po, delivery, qty):
    from app.core.stock_codes import ReceiptDeltaCause
    from app.modules.purchase_order.model import PODelivery
    from app.modules.stock import po_receipt_sync, receipt_delta

    before = receipt_delta.snapshot(env.db, po)
    env.db.query(PODelivery).filter(PODelivery.id == delivery.id).one().received_qty = qty
    env.db.flush()
    receipt_delta.capture(env.db, po, before, 7, ReceiptDeltaCause.PO_SAVE)
    env.db.commit()
    return po_receipt_sync.sync_po(env.db, po.id, 7)


def _rows(env):
    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    rows = env.db.query(StockBalance).filter(StockBalance.product_id == env.chai.id, StockBalance.warehouse_id == env.kho.id)
    return sorted((r.brand_id or 0, D(str(r.qty))) for r in rows)


def _line_brands(env, doc):
    from app.modules.stock.model import StockDocLine

    return [b for (b,) in env.db.query(StockDocLine.brand_id).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no)]


def test_n14_giam_so_tru_dung_dong_ton_trong_thuong_hieu_nhap_truoc_luat_dego(env):
    """Hàng vào bằng phiếu nhập theo lần giao (màn thủ kho) lúc danh mục chưa có DEGO: dòng trống thương hiệu. Thu mua giảm số
    nhận thì phiếu mã 3 giảm trừ dòng trống đó, không tìm dòng DEGO (không báo *không đủ tồn*)."""
    from kho_factory import post

    from app.modules.purchase_order.model import PODelivery

    assert env.chai.brand_id is None
    po, _, (d1,) = make_po(env)
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "6", "source_line_id": d1.id, "brand_id": None}], source_type=1,
                   source_id=po.id, source_code=po.code, partner_id=env.supplier.id)
    assert post(env, doc).posted and _line_brands(env, doc) == [None]
    assert _rows(env) == [(0, D(6))]
    dego = _dego(env)
    have = D(str(env.db.query(PODelivery.received_qty).filter(PODelivery.id == d1.id).scalar() or 0))
    assert _set_received(env, po, d1, have - 4) == []
    assert _rows(env) == [(0, D(2))]
    po_2, _, (d2,) = make_po(env)
    assert _set_received(env, po_2, d2, 5) == []                       # lần giao mới: theo luật, vào DEGO
    assert _rows(env) == [(0, D(2)), (dego.id, D(5))]


def test_n15_dieu_chinh_tang_go_tay_lay_thuong_hieu_cua_ma_hoac_dego(env):
    dego = _dego(env)
    up = make_doc(env, 4, "DC_KIEM_KE", [{"qty": "3", "brand_id": None}, {"qty": "-2", "brand_id": None},
                                         {"counted_qty": "4", "is_count_line": True, "brand_id": None}])
    assert _line_brands(env, up) == [dego.id, None, None]
    env.chai.brand_id = env.aba.id
    env.db.commit()
    assert _line_brands(env, make_doc(env, 4, "DC_KIEM_KE", [{"qty": "3", "brand_id": None}])) == [env.aba.id]


def test_n16_cau_chua_bat_so_goi_kho_con_kem_kho_vat_ly(env):
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.opening_import import OpeningRow, plan_opening

    site = Warehouse(code="NM", name="Kho NM", level=1, warehouse_type=1, is_group=True, is_active=True)
    env.db.add(site)
    env.db.flush()
    sub = Warehouse(code="NM1", name="Dùng được", level=2, parent_id=site.id, uses_stock_ledger=False, is_active=True)
    env.db.add(sub)
    env.db.commit()
    rows = [OpeningRow("TỒN KHO dòng 5", "NM1", "", env.chai.code, D(10), 1, date(2026, 6, 1))]
    plan = plan_opening(env.db, rows, default_company_id=env.company.id, suggest_price=False)
    assert plan.errors == [("TỒN KHO dòng 5", 'kho "Kho NM › Dùng được" chưa bật sổ kho sản xuất')]


def test_n17_phieu_nhieu_dong_tra_dego_mot_lan(env, monkeypatch):
    from app.modules.stock import receipt_brand

    dego = _dego(env)
    calls = []
    real = receipt_brand.find_default_brand_id
    monkeypatch.setattr(receipt_brand, "find_default_brand_id", lambda db: calls.append(1) or real(db))
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "brand_id": None} for _ in range(5)])
    assert _line_brands(env, doc) == [dego.id] * 5 and len(calls) == 1

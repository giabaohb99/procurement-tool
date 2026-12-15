"""bao-CR-810 phần A, D19 sửa theo bản rà `reports/ra-ma-d18-d19-vong4.md` C5 (A1 chọn hướng 2, 14/12/2026).

Mỗi lần sửa giá chia phần chênh CỦA LẦN ĐÓ theo dòng tồn đang có (thuật toán vòng 3); phần bị kẹp ghi riêng ở khóa của chính dòng
bị kẹp (`PO_CLAMP_NOTE`) và được hoàn về đúng dòng ở lần tăng sau. Hàng ra giữa hai lần sửa giá thì phần đã ghi đi theo hàng.
Bất biến: vào tồn + vào chi phí = phần chênh cộng dồn; không dòng âm; sổ khớp dòng tồn.
"""
from decimal import Decimal

import pytest

from kho_factory import assert_balance_matches_ledger, balance, issue, make_doc, post, receipt
from nhan_hang_factory import build_stock_env, make_po

D = Decimal


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _received(env, qty=60, price=1000):
    po, item, (d1,) = make_po(env, price=price)
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": str(qty), "source_line_id": d1.id}], source_type=1, source_id=po.id,
                   source_code=po.code, partner_id=env.supplier.id)
    assert post(env, doc).posted
    return po, item, doc


def _set_price(env, item, price):
    from app.modules.stock.po_price_sync import sync_po_prices

    item.price = price
    env.db.commit()
    written = sync_po_prices(env.db, item.po_id, 1)
    env.db.expire_all()
    return written


def _auto_totals(env, po):
    """(tổng vào tồn, tổng vào chi phí) của mọi phiếu ngầm theo ĐMH."""
    from app.modules.stock.model import StockDoc, StockDocLine

    env.db.expire_all()
    rows = (env.db.query(StockDocLine.amount, StockDocLine.expense_amount)
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDoc.is_auto.is_(True), StockDoc.source_id == po.id, StockDoc.doc_type == 4,
                    StockDoc.status == 2, StockDoc.reverses_doc_id.is_(None)).all())
    return (sum((D(str(a or 0)) for a, _ in rows), D(0)), sum((D(str(e or 0)) for _, e in rows), D(0)))


def _move(env, qty):
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": str(qty)}], to_warehouse_id=env.kho_2.id)
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]


def _issue(env, qty, reason="XUAT_KHAC"):
    _, result = issue(env, qty, reason=reason)
    assert result.posted, [i.message for i in result.errors]


def _return_to_supplier(env, po, doc, qty):
    """Trả nhà cung cấp theo ĐMH, trỏ dòng nhập gốc (như bài vòng 2)."""
    from app.modules.stock.model import StockDocLine

    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    back = make_doc(env, 2, "XUAT_TRA", [{"qty": str(qty), "source_line_id": line.source_line_id, "ref_line_id": line.id}],
                    source_type=1, source_id=po.id, source_code=po.code, partner_id=env.supplier.id)
    result = post(env, back)
    assert result.posted, [i.message for i in result.errors]


def test_xuat_mot_phan_giua_hai_lan_sua_thi_hang_con_lai_ve_dung_gia(env):
    """C5 ca 1: 60 cái giá 1.000 ở HL; sửa 1.200; xuất 50; sửa 1.000: 10 cái còn lại 10.000 (mã vòng 4 ra 0), chi phí -10.000."""
    po, item, _ = _received(env)
    assert _set_price(env, item, 1200) == 1
    assert balance(env)[:2] == (60, 72000)
    _issue(env, 50)
    assert balance(env)[:2] == (10, 12000)
    assert _set_price(env, item, 1000) == 1
    assert balance(env)[:2] == (10, 10000)
    assert _auto_totals(env, po) == (D(10000), D(-10000))
    assert_balance_matches_ledger(env)


def test_phan_chi_phi_cua_hang_da_di_khong_bi_hoan_nham_vao_dong_cua_lan_nhan(env):
    """Dòng chi phí của hàng đã xuất nằm ở khóa dòng tồn của chính lần nhận, không phải phần bị kẹp: lần tăng sau không hoàn nó
    vào dòng: 10 cái còn lại lên 1.200 là 12.000. Nếu đếm nhầm dòng chi phí đó là phần kẹp thì phần hoàn nuốt hết phần chia, dòng
    đứng ở 10.000 (bản rà vòng 5 N23)."""
    po, item, _ = _received(env)
    _set_price(env, item, 1200)
    _issue(env, 50)
    _set_price(env, item, 1000)
    assert balance(env)[:2] == (10, 10000)
    assert _set_price(env, item, 1200) == 1
    assert balance(env)[:2] == (10, 12000)
    assert _auto_totals(env, po) == (D(12000), D(0))
    assert_balance_matches_ledger(env)


def test_giam_nhe_sau_khi_xuat_mot_phan(env):
    """C5 ca 2: như ca 1 nhưng sửa về 1.100: 10 cái còn lại 11.000, chi phí -5.000 (mã vòng 4: 1.000 và +5.000)."""
    po, item, _ = _received(env)
    _set_price(env, item, 1200)
    _issue(env, 50)
    assert _set_price(env, item, 1100) == 1
    assert balance(env)[:2] == (10, 11000)
    stock, expense = _auto_totals(env, po)
    assert expense == D(-5000) and stock + expense == 100 * 60
    assert_balance_matches_ledger(env)


def test_chuyen_kho_giua_hai_lan_sua(env):
    """C5 ca 3: sửa 1.200; chuyển 20 HL -> BS; sửa 1.000: HL 40 cái 40.000. Hướng B (chủ dự án chốt 15/12/2026): 20 cái đã
    chuyển sang BS không lần theo, giữ 24.000; phần của chúng (-4.000) vào chi phí (bản vòng 5: BS 20.000)."""
    po, item, _ = _received(env)
    _set_price(env, item, 1200)
    _move(env, 20)
    assert balance(env)[:2] == (40, 48000) and balance(env, warehouse=env.kho_2)[:2] == (20, 24000)
    assert _set_price(env, item, 1000) == 1
    assert balance(env)[:2] == (40, 40000)
    assert balance(env, warehouse=env.kho_2)[:2] == (20, 24000)
    assert _auto_totals(env, po) == (D(4000), D(-4000))
    assert_balance_matches_ledger(env)


def test_ve_0_roi_ve_lai_khong_co_hang_ra_thi_ve_nhu_cu(env):
    """1.000 -> 0 -> 1.000, tồn không đổi: dòng HL về đúng 60.000, không còn gì trong chi phí."""
    po, item, _ = _received(env)
    assert _set_price(env, item, 0) == 1
    assert balance(env)[:2] == (60, 0)
    assert _set_price(env, item, 1000) == 1
    assert balance(env)[:2] == (60, 60000)
    assert _auto_totals(env, po) == (D(0), D(0))
    assert _set_price(env, item, 1000) == 0
    assert_balance_matches_ledger(env)


def test_phan_bi_kep_ghi_o_dong_cua_phieu_nhap_va_hoan_dung_dong(env):
    """Dòng HL có thêm 100 cái tặng giá 0 cùng khóa, xuất 100 cái: 60 cái còn lại mang 22.500. Về 0: phần chia -60.000 kẹp ở
    -22.500, phần vượt -37.500 ghi dòng kẹp ở khóa HL. Về 1.000: hoàn 37.500 trước, HL về đúng 22.500, chi phí về 0."""
    from app.modules.stock.model import StockDoc, StockDocLine
    from app.modules.stock.posting_service import PO_CLAMP_NOTE

    po, item, _ = _received(env)
    receipt(env, 100, cost=0, reason="NHAP_TANG")
    _issue(env, 100)
    assert balance(env)[:2] == (60, 22500)
    _set_price(env, item, 0)
    assert balance(env)[:2] == (60, 0)
    clamp = (env.db.query(StockDoc.warehouse_id, StockDocLine.expense_amount)
             .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
             .filter(StockDoc.is_auto.is_(True), StockDocLine.note == PO_CLAMP_NOTE).all())
    assert [(w, D(str(e))) for w, e in clamp] == [(env.kho.id, D(-37500))]
    _set_price(env, item, 1000)
    assert balance(env)[:2] == (60, 22500)
    assert _auto_totals(env, po) == (D(0), D(0))
    assert_balance_matches_ledger(env)


def test_hang_ngoai_dmh_cung_ma_o_kho_khac_khong_doi_gia_tri(env):
    """Hướng B (chủ dự án chốt 15/12/2026): BS 100 cái tồn ban đầu giá 100 cùng mã, cùng công ty, không thuộc ĐMH; sửa giá ĐMH
    lên, xuống, kể cả khi hàng của phiếu nhập đã xuất gần hết, BS vẫn 10.000."""
    receipt(env, 100, cost=100, warehouse_id=env.kho_2.id)
    po, item, _ = _received(env)
    _set_price(env, item, 1500)
    assert balance(env)[:2] == (60, 90000)
    _issue(env, 55)
    for price in (0, 2000, 700):
        _set_price(env, item, price)
        assert balance(env, warehouse=env.kho_2)[:2] == (100, 10000), price
        stock, expense = _auto_totals(env, po)
        assert stock + expense == (price - 1000) * 60, price
    assert_balance_matches_ledger(env)


@pytest.mark.parametrize("steps", [
    [("price", 1200), ("issue", 10), ("price", 0), ("move", 15), ("price", 1500), ("return", 5), ("price", 300),
     ("issue", 5), ("price", 1000), ("move", 5), ("price", 0), ("price", 2000), ("price", 1000)],
    [("price", 0), ("issue", 20), ("price", 1500), ("move", 30), ("price", 200), ("return", 10), ("price", 900)],
])
def test_chuoi_dai_co_xuat_chuyen_tra_ncc_xen_giua_giu_bat_bien(env, steps):
    """Chuỗi sửa giá xen xuất, chuyển kho, trả nhà cung cấp; có hàng tặng giá 0 ở BS: mỗi bước tổng vào tồn + vào chi phí bằng phần
    chênh cộng dồn, không dòng âm, sổ khớp dòng tồn."""
    receipt(env, 100, cost=0, reason="NHAP_TANG", warehouse_id=env.kho_2.id)
    po, item, doc = _received(env)
    for kind, value in steps:
        if kind == "price":
            _set_price(env, item, value)
            stock, expense = _auto_totals(env, po)
            assert stock + expense == (value - 1000) * 60, (kind, value)
        elif kind == "issue":
            _issue(env, value)
        elif kind == "return":
            _return_to_supplier(env, po, doc, value)
        else:
            _move(env, value)
        assert balance(env)[1] >= 0 and balance(env, warehouse=env.kho_2)[1] >= 0, (kind, value)
        assert_balance_matches_ledger(env)


def test_seed_khai_thuong_hieu_dego_khi_chua_co_va_khong_ghi_de(db):
    """N13: seed bảo đảm có thương hiệu DEGO để mã chưa có thương hiệu luôn nhận vào dòng DEGO; đã có (kể cả chữ thường, tên khác)
    thì không thêm, không sửa."""
    from app.modules.product.model import ProductBrand
    from app.modules.stock.receipt_brand import find_default_brand_id
    from app.seed import ensure_default_product_brand

    assert find_default_brand_id(db) is None
    assert ensure_default_product_brand(db) is True
    db.commit()
    brand_id = find_default_brand_id(db)
    assert brand_id is not None
    assert ensure_default_product_brand(db) is False
    assert db.query(ProductBrand).filter(ProductBrand.code == "DEGO").count() == 1

    brand = db.get(ProductBrand, brand_id)
    brand.code, brand.name = "dego", "Dego Organic"
    db.commit()
    assert ensure_default_product_brand(db) is False
    db.expire_all()
    assert (db.get(ProductBrand, brand_id).code, db.get(ProductBrand, brand_id).name) == ("dego", "Dego Organic")

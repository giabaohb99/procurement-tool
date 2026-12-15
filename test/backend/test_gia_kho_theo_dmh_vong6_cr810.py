"""bao-CR-810 phần A, D19 sửa theo bản rà `reports/ra-ma-d18-d19-vong6.md` (15/12/2026).

- C1: một dòng ĐMH giao nhiều lần (hai phiếu nhập, hoặc một phiếu hai dòng) cùng vào một dòng tồn thì các lần chia nhau hàng còn
  lại theo số nhập; mã vòng 5 cho mỗi lần coi trọn dòng tồn là của mình nên phần vào tồn bị đếm hai lần.
- N3: dòng kẹp ghi trước 15/12 (chữ cũ) vẫn được đọc để hoàn.
- N1: giới hạn đã biết của hướng B (hàng chuyển đi rồi chuyển về không về đúng giá ĐMH), bài ghim số để đổi luật thì thấy ngay.
"""
from decimal import Decimal

import pytest

from kho_factory import assert_balance_matches_ledger, balance, issue, make_doc, post, receipt
from nhan_hang_factory import build_stock_env, make_po

D = Decimal


@pytest.fixture
def env(db):
    return build_stock_env(db)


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


def _receive(env, po, lines):
    doc = make_doc(env, 1, "NHAP_MUA", lines, source_type=1, source_id=po.id, source_code=po.code,
                   partner_id=env.supplier.id)
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    return doc


def _issue(env, qty):
    _, result = issue(env, qty, reason="XUAT_KHAC")
    assert result.posted, [i.message for i in result.errors]


@pytest.mark.parametrize("one_doc", [False, True], ids=["hai-phieu", "mot-phieu-hai-dong"])
def test_hai_lan_nhan_cung_dong_ton_chia_nhau_hang_con_lai(env, one_doc):
    """Giá 1.000, giao 60 + 40 vào HL, xuất 50, sửa 1.100: phần chênh 10.000 chia 5.000 vào tồn, 5.000 vào chi phí; HL 50 cái
    = 55.000. Mã vòng 5 cho mỗi lần giữ min(số nhập, 50) nên ra +9.000 vào tồn (HL 59.000)."""
    po, item, (d1, d2) = make_po(env, deliveries=((60, 0, None), (40, 0, None)))
    if one_doc:
        _receive(env, po, [{"qty": "60", "source_line_id": d1.id}, {"qty": "40", "source_line_id": d2.id}])
    else:
        _receive(env, po, [{"qty": "60", "source_line_id": d1.id}])
        _receive(env, po, [{"qty": "40", "source_line_id": d2.id}])
    _issue(env, 50)
    assert balance(env)[:2] == (50, 50000)
    _set_price(env, item, 1100)
    assert balance(env)[:2] == (50, 55000)
    assert _auto_totals(env, po) == (D(5000), D(5000))
    _set_price(env, item, 1000)
    assert balance(env)[:2] == (50, 50000)
    assert _auto_totals(env, po) == (D(0), D(0))
    assert_balance_matches_ledger(env)


def test_dong_kep_ghi_chu_cu_truoc_1512_van_duoc_hoan(env):
    """Như bài kẹp vòng 5 nhưng dòng kẹp mang chữ cũ (ghi trước 15/12): về 1.000 vẫn hoàn 37.500, HL về 22.500, tổng (0, 0)."""
    from app.modules.stock.model import StockDoc, StockDocLine
    from app.modules.stock.po_price_sync import _CLAMP_NOTE_BEFORE_1512
    from app.modules.stock.posting_service import PO_CLAMP_NOTE

    po, item, (d1,) = make_po(env)
    _receive(env, po, [{"qty": "60", "source_line_id": d1.id}])
    receipt(env, 100, cost=0, reason="NHAP_TANG")
    _issue(env, 100)
    assert balance(env)[:2] == (60, 22500)
    _set_price(env, item, 0)
    clamp = (env.db.query(StockDocLine).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
             .filter(StockDoc.is_auto.is_(True), StockDocLine.note == PO_CLAMP_NOTE).one())
    clamp.note = _CLAMP_NOTE_BEFORE_1512
    env.db.commit()
    _set_price(env, item, 1000)
    assert balance(env)[:2] == (60, 22500)
    assert _auto_totals(env, po) == (D(0), D(0))
    assert_balance_matches_ledger(env)


def test_gioi_han_hang_chuyen_di_roi_chuyen_ve_khong_ve_dung_gia(env):
    """N1, giới hạn đã biết của hướng B (để hướng C): 60 cái HL chuyển hết sang BS, sửa 1.200 (12.000 vào chi phí), chuyển về HL
    (60.000), sửa về 1.000: HL 60 cái còn 48.000, chi phí +12.000. Bất biến và sổ khớp vẫn giữ."""
    po, item, (d1,) = make_po(env)
    _receive(env, po, [{"qty": "60", "source_line_id": d1.id}])
    move = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "60"}], to_warehouse_id=env.kho_2.id)
    assert post(env, move).posted
    _set_price(env, item, 1200)
    assert _auto_totals(env, po) == (D(0), D(12000))
    back = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "60"}], warehouse_id=env.kho_2.id, to_warehouse_id=env.kho.id)
    result = post(env, back)
    assert result.posted, [i.message for i in result.errors]
    assert balance(env)[:2] == (60, 60000)
    _set_price(env, item, 1000)
    assert balance(env)[:2] == (60, 48000)
    assert _auto_totals(env, po) == (D(-12000), D(12000))
    assert_balance_matches_ledger(env)

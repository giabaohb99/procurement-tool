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
    from app.modules.stock.posting_service import PO_CLAMP_NOTE

    po, item, (d1,) = make_po(env)
    _receive(env, po, [{"qty": "60", "source_line_id": d1.id}])
    receipt(env, 100, cost=0, reason="NHAP_TANG")
    _issue(env, 100)
    assert balance(env)[:2] == (60, 22500)
    _set_price(env, item, 0)
    clamp = (env.db.query(StockDocLine).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
             .filter(StockDoc.is_auto.is_(True), StockDocLine.note == PO_CLAMP_NOTE).one())
    clamp.note = "Phần giảm vượt giá trị dòng tồn: vào chi phí"     # chữ thật của dữ liệu trước 15/12 (bản rà vòng 7 G5)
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


def test_hai_dmh_khac_nhau_cung_dong_ton_chia_nhau_hang_con_lai(env):
    """Vòng 7 C1: ĐMH A 60 cái, ĐMH B 40 cái cùng vào HL, xuất 50, sửa cả hai lên 1.100: A giữ 30 cái (3.000 / 3.000), B giữ 20
    (2.000 / 2.000), HL 50 cái = 55.000. Mã vòng 6 cho mỗi ĐMH coi trọn 50 cái còn lại là của mình: HL 59.000."""
    po_a, item_a, (da,) = make_po(env)
    po_b, item_b, (db_,) = make_po(env)
    _receive(env, po_a, [{"qty": "60", "source_line_id": da.id}])
    _receive(env, po_b, [{"qty": "40", "source_line_id": db_.id}])
    _issue(env, 50)
    _set_price(env, item_a, 1100)
    assert _auto_totals(env, po_a) == (D(3000), D(3000))
    _set_price(env, item_b, 1100)
    assert _auto_totals(env, po_b) == (D(2000), D(2000))
    assert balance(env)[:2] == (50, 55000)
    _set_price(env, item_a, 1000)
    _set_price(env, item_b, 1000)
    assert balance(env)[:2] == (50, 50000)
    assert_balance_matches_ledger(env)


def _receive_two(env, po, d1, d2, one_doc):
    if one_doc:
        _receive(env, po, [{"qty": "60", "source_line_id": d1.id}, {"qty": "40", "source_line_id": d2.id}])
    else:
        _receive(env, po, [{"qty": "60", "source_line_id": d1.id}])
        _receive(env, po, [{"qty": "40", "source_line_id": d2.id}])


@pytest.mark.parametrize("one_doc", [False, True], ids=["hai-phieu", "mot-phieu-hai-dong"])
def test_phan_kep_cua_dong_ton_duoc_moi_dong_nhap_hoan(env, one_doc):
    """Vòng 7 C2 (Q10): giao 60 + 40 vào HL, tặng 100 cái giá 0, xuất 100 (HL 100 cái = 50.000). Sửa 2.000 (150.000), sửa 0 (HL 0,
    kẹp 50.000 ở khóa HL), về 1.000: hoàn trọn 50.000 trước rồi mới vào giá trị, HL về 50.000, tổng (0, 0). Mã vòng 6 hoàn theo
    từng dòng nhập nên còn treo 10.000: HL 60.000."""
    po, item, (d1, d2) = make_po(env, deliveries=((60, 0, None), (40, 0, None)))
    _receive_two(env, po, d1, d2, one_doc)
    receipt(env, 100, cost=0, reason="NHAP_TANG")
    _issue(env, 100)
    assert balance(env)[:2] == (100, 50000)
    _set_price(env, item, 2000)
    assert balance(env)[:2] == (100, 150000)
    _set_price(env, item, 0)
    assert balance(env)[:2] == (100, 0)
    assert _auto_totals(env, po) == (D(-50000), D(-50000))
    _set_price(env, item, 1000)
    assert balance(env)[:2] == (100, 50000)
    assert _auto_totals(env, po) == (D(0), D(0))
    assert_balance_matches_ledger(env)


def test_phan_kep_so_le_mot_phieu_hai_dong_va_phieu_khac_ve_dung_gia_tri(env):
    """Vòng 7 C2 (Q9, số lẻ): một phiếu 7 + 4, phiếu khác 2, tặng 5 giá 0, xuất 6 (HL 12 cái = 8.666,67); qua 0 / 333,33 /
    1.999,99 / 0 rồi về 1.000 thì HL về 8.666,67, tổng (0, 0); không bước nào âm. Mã vòng 6 ra 10.153,85."""
    po, item, ds = make_po(env, deliveries=((7, 0, None), (4, 0, None), (2, 0, None)))
    _receive(env, po, [{"qty": "7", "source_line_id": ds[0].id}, {"qty": "4", "source_line_id": ds[1].id}])
    _receive(env, po, [{"qty": "2", "source_line_id": ds[2].id}])
    receipt(env, 5, cost=0, reason="NHAP_TANG")
    _issue(env, 6)
    start = balance(env)[:2]
    assert start == (12, D("8666.67"))
    for price in (D("0"), D("333.33"), D("1999.99"), D("0")):
        _set_price(env, item, price)
        assert balance(env)[1] >= 0
        assert_balance_matches_ledger(env)
    _set_price(env, item, 1000)
    assert balance(env)[:2] == start
    assert _auto_totals(env, po) == (D(0), D(0))
    assert_balance_matches_ledger(env)

"""bao-CR-810 phần A, D19 sửa theo bản rà `reports/ra-ma-d18-d19-vong8.md` (15/12/2026).

- C1: phần kẹp còn treo tính theo (ĐMH, dòng tồn), không gộp qua ĐMH khác: ĐMH không gây kẹp sửa giá rồi sửa lại khi tồn không đổi
  thì dòng tồn về như cũ (mã vòng 7 để ĐMH đó hoàn phần kẹp của ĐMH khác nên dòng tồn mất tiền).
- C2: hủy phiếu nhập đã kẹp để lại dòng hoàn mồ côi; phần kẹp còn treo đi lại theo thứ tự ghi, không xuống dưới 0, nên dòng mồ côi
  không bù mất lần kẹp sau.
- N2: giới hạn đã biết (ĐMH đã kẹp, có hàng mới vào, rồi chính ĐMH đó đi một vòng giá), bài ghim số.
Bộ dựng chung `_two_pos`: ĐMH A 60 cái, ĐMH B 40 cái cùng vào HL, tặng 200 cái giá 0, xuất 150: HL 150 cái = 50.000.
"""
from decimal import Decimal

import pytest

from kho_factory import assert_balance_matches_ledger, balance, cancel, issue, make_doc, post, receipt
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


def _cancel(env, doc):
    result = cancel(env, doc)
    assert result.posted, [i.message for i in result.errors]


def _two_pos(env):
    po_a, item_a, (da,) = make_po(env)
    po_b, item_b, (db_,) = make_po(env)
    receipt_a = _receive(env, po_a, [{"qty": "60", "source_line_id": da.id}])
    _receive(env, po_b, [{"qty": "40", "source_line_id": db_.id}])
    receipt(env, 200, cost=0, reason="NHAP_TANG")
    _issue(env, 150)
    assert balance(env)[:2] == (150, 50000)
    return po_a, item_a, receipt_a, po_b, item_b


def test_dmh_khac_di_mot_vong_gia_khong_dung_phan_kep_cua_dmh_da_kep(env):
    """C1 (R6 B): A sửa 0 (HL 0, A kẹp 10.000); nhập tay 50 cái giá 1.000 (HL 200 cái = 50.000); B sửa 1.500 rồi về 1.000: HL
    70.000 rồi về 50.000, B (0, 0). Mã vòng 7 cho B hoàn phần kẹp của A: HL về 40.000, B (-10.000, 10.000)."""
    po_a, item_a, _, po_b, item_b = _two_pos(env)
    _set_price(env, item_a, 0)
    assert balance(env)[:2] == (150, 0)
    receipt(env, 50, cost=1000)
    assert balance(env)[:2] == (200, 50000)
    _set_price(env, item_b, 1500)
    assert balance(env)[:2] == (200, 70000)
    _set_price(env, item_b, 1000)
    assert balance(env)[:2] == (200, 50000)
    assert _auto_totals(env, po_b) == (D(0), D(0))
    assert _auto_totals(env, po_a) == (D(-50000), D(-10000))
    assert_balance_matches_ledger(env)


def test_dong_ton_het_hang_roi_dmh_moi_nhap_lai_di_mot_vong_gia_ve_nhu_cu(env):
    """C1 (R5): A 60 cái, tặng 100 giá 0, xuất 100 (HL 60 cái = 22.500); A sửa 0 (kẹp 37.500); xuất nốt 60; ĐMH B nhập 40 cái
    (HL 40.000). B sửa 1.100: giữ 16 cái (phiếu A vẫn tính vào tổng số nhập, giới hạn hướng B), HL 41.600; về 1.000: HL 40.000,
    B (0, 0). Mã vòng 7 ra 38.400."""
    po_a, item_a, (da,) = make_po(env)
    _receive(env, po_a, [{"qty": "60", "source_line_id": da.id}])
    receipt(env, 100, cost=0, reason="NHAP_TANG")
    _issue(env, 100)
    _set_price(env, item_a, 0)
    _issue(env, 60)
    po_b, item_b, (db_,) = make_po(env)
    _receive(env, po_b, [{"qty": "40", "source_line_id": db_.id}])
    assert balance(env)[:2] == (40, 40000)
    _set_price(env, item_b, 1100)
    assert balance(env)[:2] == (40, 41600)
    _set_price(env, item_b, 1000)
    assert balance(env)[:2] == (40, 40000)
    assert _auto_totals(env, po_b) == (D(0), D(0))
    assert_balance_matches_ledger(env)


def test_huy_phieu_nhap_da_kep_dong_hoan_mo_coi_khong_bu_lan_kep_sau(env):
    """C2 (R3c, một ĐMH): hai phiếu nhập 60 + 40, tặng 200 giá 0, xuất 150; sửa 0 (phiếu 1 kẹp 10.000, phiếu 2 kẹp 40.000), sửa
    500 (hoàn 30.000 rồi 20.000), hủy phiếu nhập 2, sửa 1.000 (HL 110 cái = 30.000). Tồn không đổi, sửa 0 rồi về 1.000: HL về
    30.000. Mã vòng 7 để dòng hoàn mồ côi bù lần kẹp sau: HL 50.000."""
    po, item, (d1, d2) = make_po(env, deliveries=((60, 0, None), (40, 0, None)))
    _receive(env, po, [{"qty": "60", "source_line_id": d1.id}])
    second = _receive(env, po, [{"qty": "40", "source_line_id": d2.id}])
    receipt(env, 200, cost=0, reason="NHAP_TANG")
    _issue(env, 150)
    _set_price(env, item, 0)
    _set_price(env, item, 500)
    _cancel(env, second)
    _set_price(env, item, 1000)
    start = balance(env)[:2]
    assert start == (110, 30000)
    _set_price(env, item, 0)
    assert balance(env)[:2] == (110, 0)
    _set_price(env, item, 1000)
    assert balance(env)[:2] == start
    assert_balance_matches_ledger(env)


def test_huy_phieu_nhap_cua_dmh_da_kep_dmh_khac_di_mot_vong_gia_ve_nhu_cu(env):
    """C2 (R3, hai ĐMH): A sửa 0 (HL 0, A kẹp 10.000), B sửa 1.100 (B +4.000 vào HL, không đụng phần kẹp của A), hủy phiếu nhập A
    (hủy luôn phiếu ngầm của A: HL 150 cái = 54.000, rút 60 cái theo giá bình quân: HL 90 cái = 32.400). B sửa 0 rồi về 1.100 (tồn
    không đổi): HL về 32.400. Mã vòng 7 (B hoàn phần kẹp của A, hủy A để lại dòng hoàn mồ côi): về 34.000, lệch 4.000."""
    po_a, item_a, receipt_a, po_b, item_b = _two_pos(env)
    _set_price(env, item_a, 0)
    _set_price(env, item_b, 1100)
    _cancel(env, receipt_a)
    start = balance(env)[:2]
    assert start == (90, 32400)
    _set_price(env, item_b, 0)
    _set_price(env, item_b, 1100)
    assert balance(env)[:2] == start
    assert_balance_matches_ledger(env)


def test_gioi_han_dmh_da_kep_co_hang_moi_vao_roi_di_mot_vong_gia(env):
    """N2 (R6 A), giới hạn đã biết, A1 quyết không sửa đợt này (để hướng C): A sửa 0 (kẹp 10.000), nhập tay 50 cái giá 1.000 (HL
    200 cái = 50.000), A sửa 500 (lần lên hoàn phần kẹp trước: HL 70.000) rồi về 0 (dòng còn giá trị nên không kẹp lại): HL 40.000,
    đúng ra 50.000. Bài ghim số để đổi luật thì thấy ngay."""
    _, item_a, _, _, _ = _two_pos(env)
    _set_price(env, item_a, 0)
    receipt(env, 50, cost=1000)
    _set_price(env, item_a, 500)
    assert balance(env)[:2] == (200, 70000)
    _set_price(env, item_a, 0)
    assert balance(env)[:2] == (200, 40000)
    assert_balance_matches_ledger(env)

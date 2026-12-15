"""bao-CR-810 phần A, D19 sửa theo bản rà `reports/ra-ma-d18-d19-vong3.md` (A1 chốt).

- N6: mỗi lần đồng bộ giá chia trên phần chênh CỘNG DỒN từ lúc nhập rồi chỉ ghi phần khác so với các phiếu ngầm đã ghi; sửa giá
  A -> B -> A khi tồn không đổi thì mọi dòng tồn và phần chi phí về đúng như cũ.
- N7: khóa dòng tồn theo cùng thứ tự với hàm xác nhận phiếu (`BalanceKey.order`), không theo id.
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
    return sync_po_prices(env.db, item.po_id, 1)


def _auto_totals(env, po):
    """(tổng vào tồn, tổng vào chi phí) của mọi phiếu ngầm theo ĐMH."""
    from app.modules.stock.model import StockDoc, StockDocLine

    env.db.expire_all()
    rows = (env.db.query(StockDocLine.amount, StockDocLine.expense_amount)
            .join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDoc.is_auto.is_(True), StockDoc.source_id == po.id, StockDoc.doc_type == 4,
                    StockDoc.status == 2, StockDoc.reverses_doc_id.is_(None)).all())
    return (sum((D(str(a or 0)) for a, _ in rows), D(0)), sum((D(str(e or 0)) for _, e in rows), D(0)))


def test_sua_gia_ve_0_roi_ve_lai_thi_moi_dong_ton_va_chi_phi_ve_nhu_cu(env):
    """Bản rà vòng 3 N6: BS 100 cái tồn trước giá 100; ĐMH 60 cái giá 1.000 nhập HL, đã xuất 50. Giá 1.000 -> 0 -> 1.000."""
    receipt(env, 100, cost=100, warehouse_id=env.kho_2.id)
    po, item, _ = _received(env)
    issue(env, 50)
    assert balance(env)[:2] == (10, 10000)
    assert _set_price(env, item, 0) == 1
    #  Hướng B (chủ dự án chốt 15/12/2026): BS là hàng ngoài ĐMH, không đổi; 50 cái đã xuất vào chi phí (bản vòng 4: BS kẹp ở 0).
    assert balance(env)[:2] == (10, 0) and balance(env, warehouse=env.kho_2)[:2] == (100, 10000)
    assert _auto_totals(env, po) == (D(-10000), D(-50000))
    assert _set_price(env, item, 1000) == 1
    assert balance(env)[:2] == (10, 10000)
    assert balance(env, warehouse=env.kho_2)[:2] == (100, 10000)          # vòng 3: 50.000
    assert _auto_totals(env, po) == (D(0), D(0))
    assert _set_price(env, item, 1000) == 0                               # giá không đổi: không lập phiếu nào
    assert_balance_matches_ledger(env)


def test_sua_gia_nhieu_lan_bat_bien_va_ve_gia_goc_thi_ve_dung_cho_cu(env):
    """Chuỗi tăng, giảm xen kẽ khi tồn không đổi: tổng luôn bằng phần chênh cộng dồn; về giá gốc thì các dòng về như cũ."""
    receipt(env, 100, cost=0, reason="NHAP_TANG", warehouse_id=env.kho_2.id)
    po, item, _ = _received(env)
    issue(env, 40)
    start = (balance(env)[:2], balance(env, warehouse=env.kho_2)[:2])
    for price in (1200, 0, 1500, 300, 1000):
        _set_price(env, item, price)
        stock, expense = _auto_totals(env, po)
        assert stock + expense == (price - 1000) * 60
        env.db.expire_all()
        assert balance(env)[1] >= 0 and balance(env, warehouse=env.kho_2)[1] >= 0
    assert (balance(env)[:2], balance(env, warehouse=env.kho_2)[:2]) == start
    assert _auto_totals(env, po) == (D(0), D(0))
    assert_balance_matches_ledger(env)


def test_khoa_dong_ton_theo_thu_tu_khoa_cua_ham_xac_nhan(env):
    """N7: dòng tồn tạo sau (id lớn) nhưng đứng trước theo `BalanceKey.order` (kho id nhỏ hơn) thì được khóa trước."""
    from app.modules.stock.po_price_sync import _lock_on_hand

    first, second = sorted((env.kho, env.kho_2), key=lambda w: w.id, reverse=True)
    receipt(env, 5, cost=100, warehouse_id=first.id)                      # id dòng tồn nhỏ, kho id lớn
    receipt(env, 5, cost=100, warehouse_id=second.id)
    from app.modules.stock.posting_service import BalanceKey

    keys = [BalanceKey(env.company.id, w.id, env.chai.id, env.ida.id, 1, None, 1, 0) for w in (first, second)]
    rows = _lock_on_hand(env.db, keys)[env.chai.id]
    assert [r.warehouse_id for r in rows] == sorted(r.warehouse_id for r in rows)
    assert rows[0].id > rows[1].id


def test_gia_mua_gan_nhat_don_khong_cong_ty_xet_kho_o_lan_giao_va_kho_vat_ly_cha(env):
    """N8: đơn không ghi công ty, dòng trống kho, kho ghi riêng ở lần giao là kho con không ghi công ty mà kho vật lý cha ghi."""
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.po_receipt_sync import last_purchase_costs

    site = Warehouse(code="NM", name="Kho NM", level=1, is_group=True, company_id=env.company.id, is_active=True)
    env.db.add(site)
    env.db.flush()
    env.db.add(Warehouse(code="NM1", name="Dùng được", level=2, parent_id=site.id, uses_stock_ledger=True, is_active=True))
    env.db.commit()
    make_po(env, price=1700, company_id=0, warehouse="", deliveries=((100, 0, "NM1"),))
    wanted = {env.chai.id: (env.chai.code, "Cái")}
    assert last_purchase_costs(env.db, wanted, env.company.id) == {env.chai.id: D("1700")}
    assert last_purchase_costs(env.db, wanted, env.company_b.id) == {}


def test_mot_ham_ten_kho_cho_cau_bao(env):
    """N11: câu báo gọi kho con là *Kho vật lý › Kho con*; kho con của kho hệ thống giữ tên; màn danh sách cùng một luật."""
    from app.modules.catalog.model import Warehouse
    from app.modules.catalog.warehouse_rules import list_site_names, warehouse_labels
    from app.modules.stock.model import StockPeriod
    from kho_factory import today

    site = Warehouse(code="NM", name="Kho NM", level=1, warehouse_type=1, is_group=True, is_active=True)
    transit = Warehouse(code="VANCHUYEN", name="Đang vận chuyển", level=1, warehouse_type=4, is_group=True, is_active=True)
    env.db.add_all([site, transit])
    env.db.flush()
    sub = Warehouse(code="NM1", name="Dùng được", level=2, parent_id=site.id, uses_stock_ledger=True, is_active=True)
    road = Warehouse(code="VANCHUYEN1", name="Hàng đang đi đường", level=2, parent_id=transit.id, uses_stock_ledger=True,
                     is_active=True)
    env.db.add_all([sub, road])
    env.db.flush()
    env.db.add(StockPeriod(warehouse_id=sub.id, period=f"{today():%Y%m}", status=2))
    env.db.commit()
    assert warehouse_labels(env.db, [sub.id, road.id, env.kho.id]) == {
        sub.id: "Kho NM › Dùng được", road.id: "Hàng đang đi đường", env.kho.id: env.kho.name}
    assert list_site_names(env.db, [sub.id, road.id]) == {sub.id: "Kho NM"}
    result = post(env, make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "10"}], warehouse_id=sub.id))
    assert not result.posted and any("Kho NM › Dùng được" in i.message and "chốt sổ" in i.message for i in result.errors)

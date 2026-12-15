"""bao-CR-810 phần A, D19 sửa theo bản rà `reports/ra-ma-d18-d19-vong2.md` và lần chạy thử 14/12 (A1 chốt).

- C3 + N1: phần còn tồn vào dòng tồn của chính phiếu nhập trước; giá giảm thì mỗi dòng chỉ giảm tới hết giá trị đang có, phần vượt
  vào chi phí. Bất biến: vào tồn + vào chi phí = phần chênh.
- N3: giá mua gần nhất, ĐMH không ghi công ty thì lấy công ty của kho trên dòng.
- N4: nhập theo đơn vị giao dịch, giá 0, chi phí kèm tính vào tồn: không mất chi phí kèm khi giá đổi.
- L2a / L2b: phiếu ngầm của một phiếu nhập không ghi được thì các phiếu nhập khác của ĐMH vẫn ghi; có dòng nhật ký trên ĐMH, câu báo người bấm Sửa giá nói rõ.
- L3: dòng nhập một luật thương hiệu ở mọi lối nhập: thương hiệu của mã, không có thì DEGO (bản rà vòng 3 C4, A1 chốt lại).
- L5: hủy phiếu nhập bị chặn thì câu báo nêu phiếu đã lấy hàng đi. L7: câu báo kho con kèm tên kho vật lý. L8: thẻ kho ghi phiếu hủy.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import assert_balance_matches_ledger, balance, cancel, issue, make_doc, post, receipt
from nhan_hang_factory import build_stock_env, grant, make_po, make_user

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


def _auto_lines(env, po):
    """(kho, vào tồn, vào chi phí) của mọi dòng phiếu ngầm theo ĐMH."""
    from app.modules.stock.model import StockDoc, StockDocLine

    env.db.expire_all()
    rows = (env.db.query(StockDoc.warehouse_id, StockDocLine.amount, StockDocLine.expense_amount)
            .join(StockDocLine, StockDocLine.doc_id == StockDoc.id)
            .filter(StockDoc.is_auto.is_(True), StockDoc.source_id == po.id, StockDoc.doc_type == 4,
                    StockDoc.status == 2, StockDoc.reverses_doc_id.is_(None)).all())
    return [(w, D(str(a or 0)), D(str(e or 0))) for w, a, e in rows]


def _total(lines):
    return sum((a + e for _, a, e in lines), D("0"))


def _no_negative(env):
    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    assert all(D(str(r.value)) >= 0 for r in env.db.query(StockBalance).all())


# ── C3 + N1 ──────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_gia_giam_co_hang_tang_gia_0_o_kho_khac_van_cap_nhat(env):
    """Bản rà vòng 2 C3 kịch bản 1, lần chạy thử 11b: BS có 100 cái cho tặng (giá 0)."""
    receipt(env, 100, reason="NHAP_TANG", warehouse_id=env.kho_2.id)
    po, item, _ = _received(env)
    assert _set_price(env, item, 500) == 1
    lines = _auto_lines(env, po)
    assert _total(lines) == -30000                                  # bất biến: (500 − 1.000) × 60
    assert balance(env)[:2] == (60, 30000)                          # hàng của ĐMH còn nguyên ở HL: HL nhận trọn
    assert balance(env, warehouse=env.kho_2)[:2] == (100, 0)
    _no_negative(env)
    assert_balance_matches_ledger(env)


def test_gia_giam_ton_ban_dau_gia_thap_o_kho_khac_khong_bi_dung(env):
    """C3 kịch bản 2: BS có 100 cái tồn ban đầu giá 100."""
    receipt(env, 100, cost=100, reason="NHAP_DAU", warehouse_id=env.kho_2.id)
    po, item, _ = _received(env)
    assert _set_price(env, item, 500) == 1
    assert balance(env)[:2] == (60, 30000)
    assert balance(env, warehouse=env.kho_2)[:2] == (100, 10000)
    assert _total(_auto_lines(env, po)) == -30000


def test_ton_lon_hon_so_nhap_hang_cua_phieu_con_nguyen_thi_vao_dong_cua_phieu(env):
    """N1: BS 940 cái của lần nhập khác; 60 cái của ĐMH còn nguyên ở HL thì HL nhận trọn phần chênh."""
    receipt(env, 940, cost=1000, warehouse_id=env.kho_2.id)
    po, item, _ = _received(env)
    assert _set_price(env, item, 1200) == 1
    assert balance(env)[:2] == (60, 72000)
    assert balance(env, warehouse=env.kho_2)[:2] == (940, 940000)


def test_gia_giam_dong_khac_khong_du_gia_tri_thi_phan_vuot_vao_chi_phi(env):
    """HL còn 10 cái của phiếu (đã xuất 50); BS có 100 cái ABA cho tặng: phần chia cho BS bị kẹp ở 0, phần vượt vào chi phí."""
    receipt(env, 100, reason="NHAP_TANG", warehouse_id=env.kho_2.id, line={"brand_id": env.aba.id})
    po, item, _ = _received(env)
    _, result = issue(env, 50)
    assert result.posted
    assert _set_price(env, item, 0) == 1                            # chênh −60.000
    lines = _auto_lines(env, po)
    assert _total(lines) == -60000
    assert balance(env)[:2] == (10, 0)
    assert balance(env, brand="aba", warehouse=env.kho_2)[:2] == (100, 0)
    assert sum((e for _, _, e in lines), D("0")) == -50000
    _no_negative(env)
    assert _set_price(env, item, 0) == 0                            # gọi lại không lập thêm


def test_chuyen_het_sang_kho_khac_thi_phan_chenh_vao_chi_phi(env):
    """Hướng B (chủ dự án chốt 15/12/2026): hàng đã chuyển đi không nhận phần chênh (bản vòng 3: BS 72.000)."""
    po, item, _ = _received(env)
    move = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "60"}], to_warehouse_id=env.kho_2.id)
    assert post(env, move).posted
    assert _set_price(env, item, 1200) == 1
    assert balance(env, warehouse=env.kho_2)[:2] == (60, 60000)
    assert _total(_auto_lines(env, po)) == 12000


# ── N3, N4 ───────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_gia_mua_gan_nhat_lay_don_khong_cong_ty_theo_cong_ty_cua_kho(env):
    from app.modules.stock.po_receipt_sync import last_purchase_costs

    env.kho.company_id = env.company.id
    env.db.commit()
    make_po(env, price=1500, company_id=0)                          # đơn không ghi công ty, kho HL thuộc công ty IDA
    costs = last_purchase_costs(env.db, {env.chai.id: (env.chai.code, "Cái")}, env.company.id)
    assert costs == {env.chai.id: D("1500")}
    assert last_purchase_costs(env.db, {env.chai.id: (env.chai.code, "Cái")}, env.company_b.id) == {}


def test_don_vi_giao_dich_gia_0_co_chi_phi_kem_khong_mat_chi_phi_kem(env):
    po, item, (d1,) = make_po(env, unit="Cuộn", qty=10, price=0)
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "240", "source_line_id": d1.id, "entry_unit_id": env.roll.id,
                                         "entry_qty": "10", "entry_factor": "24"}],
                   source_type=1, source_id=po.id, source_code=po.code, partner_id=env.supplier.id, extra_cost="1000",
                   extra_cost_in_stock=True)
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    assert balance(env)[:2] == (240, 1000)
    assert _set_price(env, item, 50000) == 1
    assert balance(env)[:2] == (240, 501000)                        # 10 cuộn × 50.000 + 1.000 chi phí kèm


# ── L2a, L2b ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def _fail_at(monkeypatch, warehouse_id):
    """Phiếu ngầm ở một kho không xác nhận được (như tháng đã chốt): giao dịch lùi, trả lỗi."""
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDoc
    from app.modules.stock.rules import BLOCK, Issue

    real = posting_service.post_stock_doc

    def fake(db, doc_id, *args, **kwargs):
        if db.get(StockDoc, doc_id).warehouse_id == warehouse_id:
            db.rollback()
            return posting_service.PostResult(posted=False, errors=[Issue(99, BLOCK, "Kho đang khóa sổ")])
        return real(db, doc_id, *args, **kwargs)

    monkeypatch.setattr(posting_service, "post_stock_doc", fake)


def _failure_logs(env, po):
    from app.modules.audit.model import AuditLog

    return env.db.query(AuditLog).filter(AuditLog.entity == "purchase_order", AuditLog.entity_id == po.id,
                                         AuditLog.action == "stock_sync_failed").all()


def test_kho_loi_thi_co_nhat_ky_tren_dmh_va_lan_sau_bu_du(env, monkeypatch):
    """Hướng B (15/12/2026): phiếu ngầm chỉ còn ở kho của phiếu nhập, nên kho đó lỗi thì lần này không ghi gì, ĐMH có nhật ký;
    lần lưu sau ghi đủ. (Bản vòng 3 thử *một kho lỗi, kho khác vẫn ghi*: nay mỗi phiếu nhập chỉ một kho.)"""
    po, item, _ = _received(env)
    move = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "30"}], to_warehouse_id=env.kho_2.id)
    assert post(env, move).posted
    _fail_at(monkeypatch, env.kho.id)
    assert _set_price(env, item, 1200) == 0
    assert _auto_lines(env, po) == []
    assert balance(env)[:2] == (30, 30000)
    (log,) = _failure_logs(env, po)
    assert "Kho đang khóa sổ" in log.message and env.kho.name in log.message
    monkeypatch.undo()
    assert _set_price(env, item, 1200) == 1                         # lần lưu sau bù đủ
    assert balance(env)[:2] == (30, 36000) and balance(env, warehouse=env.kho_2)[:2] == (30, 30000)
    assert _total(_auto_lines(env, po)) == 12000


def test_sua_gia_tra_cau_bao_khi_phan_kho_loi(env, client_as, monkeypatch):
    po, item, _ = _received(env)
    boss = make_user(env, "duyet_dmh")
    grant(env, boss, "purchase_order", "all", ("read", "write", "approve"))
    _fail_at(monkeypatch, env.kho.id)
    res = client_as(boss).post(f"/api/purchase-orders/{po.id}/reprice",
                               json={"items": [{"id": item.id, "qty_order": 100, "price": 1200, "vat": 0}]})
    assert res.status_code == 200, res.text
    assert "Chưa cập nhật được giá trị kho, xem Lịch sử của đơn." in res.json()["message"]
    monkeypatch.undo()
    res = client_as(boss).post(f"/api/purchase-orders/{po.id}/reprice",
                               json={"items": [{"id": item.id, "qty_order": 100, "price": 1300, "vat": 0}]})
    assert res.status_code == 200, res.text
    assert "giá trị kho" not in res.json()["message"]


# ── L3, L5, L7, L8 ───────────────────────────────────────────────────────────────────────────────────────────────────

def test_phieu_nhap_lap_tay_bo_trong_thuong_hieu_lay_thuong_hieu_cua_ma(env):
    from app.modules.stock.model import StockDocLine
    from app.modules.stock.po_receipt_sync import _brand_for

    env.chai.brand_id = env.ida.id
    env.db.commit()
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "brand_id": None}])
    assert env.db.query(StockDocLine.brand_id).filter(StockDocLine.doc_id == doc.id).scalar() == env.ida.id
    assert _brand_for(env.db, env.chai, env.kho.id) == env.ida.id
    env.chai.brand_id = None
    env.db.commit()
    assert _brand_for(env.db, env.chai, env.kho.id) is None          # danh mục chưa có DEGO: dòng không thương hiệu
    dego = _dego(env)
    assert _brand_for(env.db, env.chai, env.kho.id) == dego.id       # mã không thương hiệu: DEGO (C4)
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "brand_id": None}])
    assert env.db.query(StockDocLine.brand_id).filter(StockDocLine.doc_id == doc.id).scalar() == dego.id


def _dego(env):
    from app.modules.product.model import ProductBrand

    dego = ProductBrand(code="DEGO", name="DEGO", default_company_id=env.company.id, is_active=True)
    env.db.add(dego)
    env.db.commit()
    return dego


def test_ton_ban_dau_roi_nhan_theo_dmh_cung_ma_cung_kho_mot_dong_ton(env):
    """Bản rà vòng 3 C4: tồn ban đầu và nhận theo ĐMH của mã chưa có thương hiệu cùng về DEGO, không tách hai dòng tồn."""
    from datetime import date

    from app.core.stock_codes import ReceiptDeltaCause
    from app.modules.purchase_order.model import PODelivery
    from app.modules.stock import po_receipt_sync, receipt_delta
    from app.modules.stock.model import StockBalance, StockDoc
    from app.modules.stock.opening_import import OpeningRow, apply_opening, plan_opening

    dego = _dego(env)
    assert env.chai.brand_id is None
    rows = [OpeningRow("TỒN KHO dòng 5", env.kho.name, "", env.chai.code, D(10), 1, date(2026, 6, 1))]
    plan = plan_opening(env.db, rows, default_company_id=env.company.id, suggest_price=False)
    assert not plan.errors and not plan.new_brands
    assert [ln["brand_id"] for lines in plan.docs.values() for ln in lines] == [dego.id]
    apply_opening(env.db, plan, as_of=date(2026, 12, 1))
    assert post(env, env.db.query(StockDoc).one()).posted
    po, item, (d1,) = make_po(env)
    before = receipt_delta.snapshot(env.db, po)
    env.db.query(PODelivery).filter(PODelivery.id == d1.id).one().received_qty = 6
    env.db.flush()
    receipt_delta.capture(env.db, po, before, 7, ReceiptDeltaCause.PO_SAVE)
    env.db.commit()
    assert po_receipt_sync.sync_po(env.db, po.id, 7) == []
    env.db.expire_all()
    rows = env.db.query(StockBalance).filter(StockBalance.product_id == env.chai.id, StockBalance.warehouse_id == env.kho.id).all()
    assert [(r.brand_id, D(str(r.qty))) for r in rows] == [(dego.id, D(16))]


def test_huy_phieu_nhap_khi_hang_da_chuyen_cau_bao_neu_phieu_chuyen(env):
    doc = receipt(env, 10, cost=1000)
    move = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "6"}], to_warehouse_id=env.kho_2.id)
    assert post(env, move).posted
    env.db.refresh(move)
    result = cancel(env, doc)
    assert not result.posted
    assert f"hàng của phiếu đã chuyển hoặc xuất ở {move.doc_no or move.code}" in result.errors[0].message


def test_cau_bao_thieu_ton_ghi_kho_con_kem_kho_vat_ly(env):
    from app.modules.catalog.model import Warehouse

    site = Warehouse(code="HLVL", name="Hà Long (kho vật lý)", level=1, sub_kind=0, is_group=True, is_active=True)
    env.db.add(site)
    env.db.flush()
    env.kho.level, env.kho.parent_id = 2, site.id
    env.db.commit()
    _, result = issue(env, 5)
    assert not result.posted
    assert "Hà Long (kho vật lý) › Hà Long" in result.errors[0].message


def test_the_kho_ghi_dong_phieu_huy(env, client_as):
    from app.modules.catalog.model import Warehouse

    env.db.add(Warehouse(code="KHOTONG", name="Kho tổng", level=0, sub_kind=0, warehouse_type=0, is_group=True, is_active=True))
    env.db.commit()
    receipt(env, 10, cost=1000)
    out, result = issue(env, 4)
    assert result.posted
    assert cancel(env, out).posted
    env.db.refresh(out)
    viewer = make_user(env, "xem_kho")
    grant(env, viewer, "stock", "all", ("read",))
    grant(env, viewer, "stock_value", "all", ("read",))
    res = client_as(viewer).get(f"/api/stock/items/{env.chai.code}")
    assert res.status_code == 200, res.text
    moves = res.json()["data"]["moves"]
    rev = [m for m in moves if m["is_reversal"]]
    assert len(rev) == 1 and rev[0]["reason"] == f"Hủy phiếu {out.doc_no or out.code}" and D(str(rev[0]["in_qty"])) == 4
    assert rev[0]["reverses_doc_id"] == out.id                     # màn 7 nối sang phiếu gốc (Agent 4, L8)
    assert all(m["reverses_doc_id"] is None for m in moves if not m["is_reversal"])

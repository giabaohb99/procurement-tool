"""bao-CR-810 phần A, D18 + D19 sửa theo bản rà `reports/ra-ma-d18-d19-n4.md` (A1 chốt 14/12/2026).

- C1 (đã thay bằng hướng B, chủ dự án chốt 15/12/2026): phần chênh chỉ chia cho dòng tồn của chính phiếu nhập; hàng đã chuyển sang
  kho / kho con khác tính như đã đi, phần của nó vào chi phí. Các bài dưới đã sửa số theo luật mới.
- C2: giá mua gần nhất chỉ lấy ĐMH đã duyệt, cùng công ty với phiếu.
- Lỗi nhỏ: lệch dưới 1 đồng không lập phiếu ngầm (1); phiếu điều chỉnh lập tay không bị máy bù (2); sao chép phiếu bỏ ô tiền (3);
  không xếp theo cột tiền khi thiếu quyền (4); trả nhà cung cấp theo giá hiện tại (5); phiếu hủy của phiếu ngầm lấy ngày hôm nay (6);
  đường *Điều chỉnh giá* và vòng lập lại khi ghi trùng (9).
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import balance, cancel, days_ago, issue, ledger_rows, make_doc, post
from nhan_hang_factory import build_stock_env, grant, make_po, make_user

D = Decimal


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _purchase(env, po, delivery, qty, **over):
    return make_doc(env, 1, "NHAP_MUA", [{"qty": str(qty), "source_line_id": delivery.id}], source_type=1, source_id=po.id,
                    source_code=po.code, partner_id=env.supplier.id, **over)


def _received(env, qty=60, price=1000):
    po, item, (d1,) = make_po(env, price=price)
    doc = _purchase(env, po, d1, qty)
    assert post(env, doc).posted
    return po, item, doc


def _set_price(env, item, price):
    from app.modules.stock.po_price_sync import sync_po_prices

    item.price = price
    env.db.commit()
    return sync_po_prices(env.db, item.po_id, 1)


def _auto_docs(env, po):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).filter(StockDoc.is_auto.is_(True), StockDoc.source_id == po.id, StockDoc.doc_type == 4,
                                         StockDoc.reverses_doc_id.is_(None)).order_by(StockDoc.id).all()


def _lines(env, doc):
    from app.modules.stock.model import StockDocLine

    return env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()


def _receipt_line(env, doc):
    return _lines(env, doc)[0]


# ── C1: hàng đã chuyển vẫn là còn tồn ───────────────────────────────────────────────────────────────────────────────

def test_chuyen_het_sang_kho_khac_roi_sua_gia_vao_chi_phi(env):
    """Hướng B (chủ dự án chốt 15/12/2026): hàng đã chuyển hết sang kho khác tính như đã đi, phần chênh vào chi phí ở kho của
    phiếu nhập; dòng ở kho nhận giữ nguyên (bản vòng 2 cộng 12.000 vào BS)."""
    po, item, doc = _received(env)
    move = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "60"}], to_warehouse_id=env.kho_2.id)
    assert post(env, move).posted
    assert _set_price(env, item, 1200) == 1
    (adjust,) = _auto_docs(env, po)
    (line,) = _lines(env, adjust)
    assert adjust.warehouse_id == env.kho.id                       # phiếu ngầm lập ở kho của phiếu nhập
    assert (line.amount, line.expense_amount, line.ref_line_id) == (0, 12000, _receipt_line(env, doc).id)
    assert balance(env, warehouse=env.kho_2)[:2] == (60, 60000)
    assert balance(env)[:2] == (0, 0)


def test_chuyen_mot_phan_va_xuat_mot_phan_chia_theo_so_luong(env):
    po, item, doc = _received(env)
    move = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "30"}], to_warehouse_id=env.kho_2.id)
    assert post(env, move).posted
    _, result = issue(env, 20)                                     # HL còn 10, BS 30
    assert result.posted
    assert _set_price(env, item, 1300) == 1                        # chênh 60 × 300 = 18.000
    #  Hướng B (15/12/2026): chỉ 10 cái còn ở dòng của chính phiếu nhập nhận phần chênh; 30 cái đã chuyển và 20 cái đã xuất vào
    #  chi phí (bản vòng 2: BS +9.000, chi phí 6.000).
    (adjust,) = _auto_docs(env, po)
    assert adjust.warehouse_id == env.kho.id
    assert [(ln.amount, ln.expense_amount) for ln in _lines(env, adjust)] == [(3000, 0), (0, 15000)]
    assert balance(env)[:2] == (10, 13000) and balance(env, warehouse=env.kho_2)[:2] == (30, 30000)
    assert _set_price(env, item, 1300) == 0                        # gọi lại không cộng đôi


def test_huy_phieu_nhap_huy_luon_phieu_ngam(env):
    po, item, doc = _received(env)
    move = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "30"}], to_warehouse_id=env.kho_2.id)
    assert post(env, move).posted
    _set_price(env, item, 1200)
    adjusts = _auto_docs(env, po)
    assert len(adjusts) == 1                                       # hướng B: một phiếu ngầm ở kho của phiếu nhập
    assert cancel(env, move).posted                                # hàng về lại HL rồi mới hủy được phiếu nhập
    result = cancel(env, doc)
    assert result.posted, [i.message for i in result.errors]
    env.db.expire_all()
    assert all(int(a.status) == 3 for a in adjusts)
    assert balance(env)[:2] == (0, 0) and balance(env, warehouse=env.kho_2)[:2] == (0, 0)


def test_huy_phieu_nhap_theo_ngay_goc_phieu_huy_cua_phieu_ngam_lay_hom_nay(env):
    from app.modules.stock.model import StockDoc

    po, item, (d1,) = make_po(env)
    doc = _purchase(env, po, d1, 60, doc_date=str(days_ago(3)))
    assert post(env, doc).posted
    _set_price(env, item, 1200)
    (adjust,) = _auto_docs(env, po)
    assert cancel(env, doc, on_date=days_ago(3)).posted
    env.db.expire_all()
    (rev,) = env.db.query(StockDoc).filter(StockDoc.reverses_doc_id == adjust.id).all()
    assert rev.doc_date == days_ago(0)                             # không sớm hơn chính phiếu ngầm


# ── C2: giá mua gần nhất ─────────────────────────────────────────────────────────────────────────────────────────────

def test_gia_mua_gan_nhat_bo_don_bi_tra_lai_cho_duyet_va_cong_ty_khac(env):
    make_po(env, price=1500)
    make_po(env, price=9999, status="rejected")
    make_po(env, price=8888, status="submitted")
    make_po(env, price=7777, company_id=env.company_b.id)
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "10"}])
    assert post(env, doc).posted
    assert _lines(env, doc)[0].unit_cost == 1500
    other = make_doc(env, 1, "NHAP_KHAC", [{"qty": "2", "brand_id": env.aba.id}], company_id=env.company_b.id)
    assert post(env, other).posted
    assert _lines(env, other)[0].unit_cost == 7777


# ── Lỗi nhỏ ──────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_don_vi_giao_dich_co_chi_phi_kem_khong_lap_phieu_ngam_khi_gia_khong_doi(env):
    po, item, (d1,) = make_po(env, unit="Cuộn", qty=10000, price=50000)
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "70000", "source_line_id": d1.id, "entry_unit_id": env.roll.id,
                                         "entry_qty": "10000", "entry_factor": "7"}],
                   source_type=1, source_id=po.id, source_code=po.code, partner_id=env.supplier.id, extra_cost="1000",
                   extra_cost_in_stock=True)
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    assert _set_price(env, item, 50000) == 0                       # qty × đơn giá 4 số lẻ lệch gần 3 đồng: không tính
    assert _auto_docs(env, po) == []
    assert _set_price(env, item, 50001) == 1                       # đổi thật: 10.000 cuộn × 1 đồng
    (line,) = _lines(env, _auto_docs(env, po)[0])
    assert line.amount == 10000


def test_phieu_dieu_chinh_lap_tay_khong_bi_may_bu(env):
    po, item, doc = _received(env)
    manual = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "5000", "ref_line_id": _receipt_line(env, doc).id}])
    assert post(env, manual).posted
    assert _set_price(env, item, 1000) == 0                        # giá ĐMH không đổi: máy không lập phiếu -5.000
    assert balance(env)[:2] == (60, 65000)
    assert _set_price(env, item, 1100) == 1
    (adjust,) = _auto_docs(env, po)
    assert [ln.amount for ln in _lines(env, adjust)] == [6000]     # chỉ phần chênh của giá ĐMH
    assert balance(env)[:2] == (60, 71000)


def test_tra_nha_cung_cap_theo_gia_hien_tai_cua_dong_nhap(env):
    po, item, (d1,) = make_po(env)
    doc = _purchase(env, po, d1, 60)
    assert post(env, doc).posted
    _set_price(env, item, 1200)
    back = make_doc(env, 2, "XUAT_TRA", [{"qty": "10", "source_line_id": d1.id, "ref_line_id": _receipt_line(env, doc).id}],
                    source_type=1, source_id=po.id, source_code=po.code, partner_id=env.supplier.id)
    assert post(env, back).posted
    assert ledger_rows(env, back) == [(D("-10"), D("-12000"))]
    assert balance(env)[:2] == (50, 60000)


def _users(env):
    keeper = make_user(env, "thu_kho_gia")
    grant(env, keeper, "stock_doc", "all", ("read", "create", "write"))
    accountant = make_user(env, "ke_toan_gia")
    grant(env, accountant, "stock_doc", "all", ("read", "create", "write"))
    grant(env, accountant, "stock_value", "all", ("read",))
    return keeper, accountant


def test_sao_chep_phieu_nguoi_thieu_quyen_khong_mang_so_tien(env, client_as):
    from app.modules.stock.model import StockDoc, StockDocLine

    keeper, accountant = _users(env)
    body = {"doc_type": 2, "company_id": env.company.id, "warehouse_id": env.kho.id, "reason_id": env.reasons["XUAT_KHAC"],
            "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "5", "sale_price": "5000"}]}
    res = client_as(accountant).post("/api/stock/docs", json=body)
    assert res.status_code == 201, res.text
    res = client_as(keeper).post(f"/api/stock/docs/{res.json()['data']['id']}/copy")
    assert res.status_code == 201, res.text
    env.db.expire_all()
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == res.json()["data"]["id"]).one()
    assert line.sale_price is None and line.sale_amount is None
    res = client_as(accountant).post(f"/api/stock/docs/{env.db.query(StockDoc.id).order_by(StockDoc.id).first()[0]}/copy")
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == res.json()["data"]["id"]).one()
    assert line.sale_price == 5000                                 # người có quyền: chép đủ


def test_khong_xep_theo_cot_tien_khi_thieu_quyen(env, client_as):
    keeper, accountant = _users(env)
    ids = []
    for extra in ("300", "100", "200"):
        doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1"}], extra_cost=extra)
        ids.append(doc.id)
    params = {"sort_by": "extra_cost", "sort_dir": "asc"}
    seen = [r["id"] for r in client_as(accountant).get("/api/stock/docs", params=params).json()["data"]["items"]]
    assert seen == [ids[1], ids[2], ids[0]]
    res = client_as(keeper).get("/api/stock/docs", params=params)
    assert res.status_code == 200
    assert [r["id"] for r in res.json()["data"]["items"]] == sorted(ids, reverse=True)   # bỏ khóa, xếp mặc định


def test_duong_dieu_chinh_gia_dmh_cap_nhat_gia_tri_phieu_nhap(env):
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.schema import PriceAdjustIn

    po, item, doc = _received(env)
    po_service.adjust_prices(env.db, po.id, PriceAdjustIn(reason="Nhà cung cấp báo lại giá", items=[{"id": item.id,
                                                                                                    "price": 1100}]), 1)
    (adjust,) = _auto_docs(env, po)
    assert [ln.amount for ln in _lines(env, adjust)] == [6000]
    assert balance(env)[:2] == (60, 66000)


def test_ghi_trung_lap_lai_roi_thanh_cong(env, monkeypatch):
    from app.modules.stock import po_price_sync
    from app.modules.stock.posting_service import ConcurrentWrite

    po, item, doc = _received(env)
    real = po_price_sync._sync_doc
    calls = []

    def flaky(*args):
        calls.append(1)
        if len(calls) == 1:
            env.db.rollback()
            raise ConcurrentWrite()
        return real(*args)

    monkeypatch.setattr(po_price_sync, "_sync_doc", flaky)
    assert _set_price(env, item, 1200) == 1
    assert len(calls) == 2 and len(_auto_docs(env, po)) == 1
    assert balance(env)[:2] == (60, 72000)


def test_ghi_trung_qua_so_lan_thi_bo_qua_khong_loi(env, monkeypatch):
    from app.modules.stock import po_price_sync
    from app.modules.stock.posting_service import RETRIES, ConcurrentWrite

    po, item, doc = _received(env)
    calls = []

    def always(*args):
        calls.append(1)
        env.db.rollback()
        raise ConcurrentWrite()

    monkeypatch.setattr(po_price_sync, "_sync_doc", always)
    assert _set_price(env, item, 1200) == 0
    assert len(calls) == RETRIES and _auto_docs(env, po) == []

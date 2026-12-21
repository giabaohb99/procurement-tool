"""bao-CR-810 — rà độc lập mã lô cụm A, B (Agent 4, 21/12/2026): mỗi bài dựng một lỗi tìm được.

Biên bản: `doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md`. Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md`
mục 4.1.
"""
from datetime import timedelta
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import MAKER, make_doc, post, receipt, today


@pytest.fixture
def env(db):
    from kho_factory import build_stock_env

    return build_stock_env(db)


def _lot(env, lot_no, exp_days=None):
    from app.modules.stock import lot_service

    exp = today() + timedelta(days=exp_days) if exp_days is not None else None
    return lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": lot_no, "exp_date": exp}])[0]


def _lines(env, doc):
    from app.modules.stock.model import StockDocLine

    env.db.expire_all()
    return (env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id)
            .order_by(StockDocLine.line_no, StockDocLine.id).all())


def _entry_matches(line) -> bool:
    """Dòng còn đơn vị giao dịch thì `qty = entry_qty × entry_factor` (lần lưu sau tính lại `qty` từ `entry_qty`)."""
    if line.entry_qty is None:
        return True
    return D(line.entry_qty) * D(line.entry_factor) == abs(D(line.qty))


def test_r1_gop_dong_may_chon_khi_doi_kho_khong_giu_don_vi_giao_dich_cu(env):
    """R1: hai dòng máy chọn cùng một lô, dòng đầu gõ theo cuộn (5 cuộn x 10 = 50), dòng sau 30 cái. Đổi kho: máy gộp hai dòng
    thành 80 cái nhưng dòng gộp vẫn ghi 5 cuộn; lần lưu sau giao diện gửi lại 5 cuộn là số về 50, mất 30 cái không ai thấy."""
    from app.modules.stock import doc_service

    receipt(env, 120, 1000, line={"lot_id": _lot(env, "A1", 20).id})
    receipt(env, 200, 1000, line={"lot_id": _lot(env, "BS1", 50).id}, warehouse_id=env.kho_2.id)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "50", "entry_unit_id": env.roll.id, "entry_qty": "5", "entry_factor": "10"},
                                         {"qty": "30"}])
    assert [D(ln.qty) for ln in _lines(env, doc)] == [D(50), D(30)]

    doc_service.update_doc(env.db, doc, {"warehouse_id": env.kho_2.id}, MAKER)
    env.db.commit()

    lines = _lines(env, doc)
    assert sum(abs(D(ln.qty)) for ln in lines) == D(80)
    assert all(_entry_matches(ln) for ln in lines), [(ln.qty, ln.entry_qty, ln.entry_factor) for ln in lines]


def test_r2_chia_lai_luc_xac_nhan_tinh_ca_dong_nguoi_chon_cung_lo(env):
    """R2: dòng máy chọn lấy 60 lô gần hạn A1 (120), dòng người chọn 50 cùng lô A1. Phiếu khác xuất 30 của A1 (còn 90 < 110).
    Lô A1 không còn đủ cho cả phiếu, lô xa hạn A2 còn 300: lúc xác nhận máy phải chia lại dòng máy chọn, không để luật 7 chặn."""
    from app.modules.stock import lot_service

    a1, a2 = _lot(env, "A1", 20), _lot(env, "A2", 176)
    receipt(env, 120, 1000, line={"lot_id": a1.id})
    receipt(env, 300, 1000, line={"lot_id": a2.id})
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "60"}, {"qty": "50", "lot_id": a1.id}])
    assert [(ln.lot_id, D(ln.qty), int(ln.lot_source)) for ln in _lines(env, doc)] == [(a1.id, D(60), 2), (a1.id, D(50), 1)]
    assert post(env, make_doc(env, 2, "XUAT_KHAC", [{"qty": "30", "lot_id": a1.id}])).posted

    lot_service.refresh_auto_lots(env.db, doc.id)
    env.db.commit()
    result = post(env, doc)

    assert result.posted, [i.message for i in result.errors]


@pytest.mark.xfail(strict=True, reason="R3 chờ sửa cả máy chủ (chia lại thì không coi là đã đọc cảnh báo) lẫn hộp xác nhận "
                                       "(trả posted=false sau khi bấm Đồng ý phải giữ hộp mở); đã báo A1, Agent 2, Agent 5")
def test_r3_xac_nhan_da_doc_canh_bao_ma_may_chia_lai_sang_lo_het_han_thi_phai_hoi_lai(db, world, client_as):  # noqa: F811
    """R3: người xác nhận đọc cảnh báo của bản xem trước (lô còn hạn) rồi bấm Đồng ý (`acknowledged: true`). Lúc đó tồn đã đổi,
    máy chia lại sang lô HẾT HẠN: cảnh báo luật 14 mới chưa ai đọc thì không được ghi sổ luôn, phải trả cảnh báo để hỏi lại."""
    from test_kho_lo_chon_theo_han_cr810 import _api_world, _client

    kho, chai, body = _api_world(db, world)
    full = {"stock_doc": ("read", "create", "write", "delete", "approve", "cancel"), "stock": ("read",)}
    lap, duyet = _client(world, client_as, "a1", full), _client(world, client_as, "a2", full)
    con_han = lap.post("/api/stock/lots", json={"product_id": chai.id, "lot_no": "OK1",
                                               "exp_date": (today() + timedelta(days=30)).isoformat()}).json()["data"]
    het_han = lap.post("/api/stock/lots", json={"product_id": chai.id, "lot_no": "EXP1",
                                               "exp_date": (today() - timedelta(days=5)).isoformat()}).json()["data"]
    for lot, qty in ((con_han, 50), (het_han, 100)):
        nhap = lap.post("/api/stock/docs", json=body(1, "NHAP_KHAC", [{"qty": str(qty), "lot_id": lot["id"]}])).json()["data"]
        assert duyet.post(f"/api/stock/docs/{nhap['id']}/confirm", json={"acknowledged": True}).json()["data"]["posted"]
    xuat = lap.post("/api/stock/docs", json=body(2, "XUAT_KHAC", [{"qty": "50"}])).json()["data"]
    lines = lap.get(f"/api/stock/docs/{xuat['id']}").json()["data"]["lines"]
    assert [ln["lot_no"] for ln in lines] == ["OK1"]                       # lúc xem trước: lô còn hạn, không cảnh báo 14
    khac = lap.post("/api/stock/docs", json=body(2, "XUAT_KHAC", [{"qty": "45", "lot_id": con_han["id"]}])).json()["data"]
    assert duyet.post(f"/api/stock/docs/{khac['id']}/confirm", json={"acknowledged": True}).json()["data"]["posted"]

    res = duyet.post(f"/api/stock/docs/{xuat['id']}/confirm", json={"acknowledged": True})

    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["posted"] is False, "đã ghi sổ lô hết hạn mà người xác nhận chưa thấy cảnh báo luật 14"
    assert any(w["rule"] == 14 for w in data["warnings"]), data["warnings"]


@pytest.mark.xfail(strict=True, reason="R4 chờ Agent 5 sửa ở receiving_service (cụm C đang sửa cùng tệp): sửa số nhận trỏ thẳng "
                                       "id lô cũ thay vì tìm lại theo số lô + nhà cung cấp của ĐMH")
def test_r4_sua_so_nhan_giu_dung_lo_cu_khi_noi_lam_ra_cua_lo_da_sua(db, client_as):  # noqa: F811
    """R4: sửa số nhận dựng lại lô bằng SỐ LÔ + nhà cung cấp của ĐMH (`ensure_lots`). Lô đã được sửa nơi làm ra ở KB05 (PATCH
    /lots) thì không còn khớp: máy tạo một lô MỚI trùng số lô, hàng sửa số chuyển sang lô mới, lô cũ còn lại số âm hay 0."""
    from nhan_hang_factory import build_stock_env as build_receiving_env, keeper_env, make_po

    from app.modules.stock.model import StockDocLine, StockLot
    from app.modules.supplier.model import Supplier

    renv = build_receiving_env(db)
    po, item, (d1,) = make_po(renv)
    client = client_as(keeper_env(renv))
    payload = {"po_item_id": item.id, "delivery_id": d1.id, "warehouse_code": "HL", "qty": "60",
               "lots": [{"lot_no": "S1", "qty": "60"}]}
    first = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts", json=payload).json()["data"]
    lot = db.query(StockLot).filter(StockLot.lot_no == "S1").one()
    other = Supplier(code="NCC_KHAC", name="Nơi làm khác")
    db.add(other)
    db.flush()
    lot.supplier_id = other.id                    # người có stock.write sửa nơi làm ra ở KB05
    db.commit()

    res = client.post(f"/api/goods-receipt/receipts/{first['doc_id']}/correct", json={"qty": "45", "reason": "đếm lại"})

    assert res.status_code == 200, res.text
    db.expire_all()
    new_lines = db.query(StockDocLine).filter(StockDocLine.doc_id == res.json()["data"]["doc_id"]).all()
    assert [ln.lot_id for ln in new_lines] == [lot.id], "sửa số nhận đã chuyển hàng sang một lô mới trùng số lô"
    assert db.query(StockLot).filter(StockLot.lot_no == "S1").count() == 1

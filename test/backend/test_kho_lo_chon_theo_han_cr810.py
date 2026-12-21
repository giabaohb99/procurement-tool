"""bao-CR-810 — Lô, hạn dùng cụm A: tìm hoặc tạo lô, máy tự chọn lô khi xuất (luật tạm, chờ câu 9.1 vòng 3).

Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` mục 3.3, 4, 4.1; ví dụ số dùng đúng mục 3.3.
"""
from datetime import timedelta
from decimal import Decimal as D

import pytest
from fastapi import HTTPException

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import MAKER, make_doc, post, receipt, today


@pytest.fixture
def env(db):
    from kho_factory import build_stock_env

    return build_stock_env(db)


def _lot(env, lot_no, exp_days=None, mfg=None):
    from app.modules.stock import lot_service

    item = {"lot_no": lot_no, "mfg_date": mfg, "exp_date": today() + timedelta(days=exp_days) if exp_days is not None else None}
    return lot_service.ensure_lots(env.db, env.chai, None, [item])[0]


def _stock(env, lot, qty):
    receipt(env, qty, 1000, line={"lot_id": lot.id if lot else None})


def _lines(env, doc):
    from app.modules.stock.model import StockDocLine

    env.db.expire_all()
    return (env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id)
            .order_by(StockDocLine.line_no, StockDocLine.id).all())


def _shape(env, doc):
    return [(ln.line_no, ln.lot_id, D(ln.qty), int(ln.lot_source or 0)) for ln in _lines(env, doc)]


@pytest.fixture
def ba_lo(env):
    """Ví dụ 3.3: B0910 còn 20 ngày (120), B1015 (300), B1120 (300), tồn không lô 40, B0503 đã hết hạn (10)."""
    lots = {"B0910": _lot(env, "B0910", 20), "B1015": _lot(env, "B1015", 176), "B1120": _lot(env, "B1120", 334),
            "B0503": _lot(env, "B0503", -10)}
    _stock(env, lots["B0910"], 120)
    _stock(env, lots["B1015"], 300)
    _stock(env, lots["B1120"], 300)
    _stock(env, None, 40)
    _stock(env, lots["B0503"], 10)
    return lots


# ── Tìm hoặc tạo lô ─────────────────────────────────────────────────────────────────────────────────

def test_tim_hoac_tao_lo_chuan_hoa_va_tinh_han_tu_ngay_san_xuat(env):
    from app.modules.stock import lot_service

    env.chai.shelf_life_days = 730
    env.db.commit()
    mfg = today() - timedelta(days=16)
    first = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "  a2612-07 ", "mfg_date": mfg}])[0]
    assert first.lot_no == "a2612-07" and first.exp_date == mfg + timedelta(days=730)
    again = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "A2612-07"}])[0]
    assert again.id == first.id
    #  Không có ngày sản xuất thì không đoán hạn dùng.
    blank = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "X1"}])[0]
    assert blank.exp_date is None
    #  Cùng số lô, nơi làm ra khác là lô khác.
    other = lot_service.ensure_lots(env.db, env.chai, env.supplier.id, [{"lot_no": "A2612-07"}])[0]
    assert other.id != first.id


def test_tim_hoac_tao_lo_bat_trung_khoa_doc_lai_lo_vua_tao(env, monkeypatch):
    """Hai người cùng tạo một lô: bên sau gặp trùng khóa thì đọc lại, không lỗi 500 (biên bản rà C2b)."""
    from app.modules.stock import lot_service
    from app.modules.stock.model import StockLot

    calls = {"n": 0}
    real = lot_service._find_lot

    def racing_find(db, product_id, supplier_id, lot_no):
        calls["n"] += 1
        if calls["n"] == 1:      # lần đọc đầu: chưa thấy; ngay sau đó người khác chèn đúng lô đó
            db.add(StockLot(product_id=product_id, product_code="CHT9001", lot_no=lot_no, created_by=MAKER))
            db.commit()
            return None
        return real(db, product_id, supplier_id, lot_no)

    monkeypatch.setattr(lot_service, "_find_lot", racing_find)
    lot = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "r1"}])[0]
    assert lot.lot_no == "r1"
    assert env.db.query(StockLot).filter(StockLot.product_id == env.chai.id).count() == 1


def test_tim_hoac_tao_lo_bo_so_lo_trong_va_qua_dai(env):
    from app.modules.stock import lot_service

    with pytest.raises(HTTPException) as exc:
        lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "   "}])
    assert exc.value.status_code == 400
    with pytest.raises(HTTPException):
        lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "x" * 51}])


# ── Máy chọn lô khi xuất ─────────────────────────────────────────────────────────────────────────────

def test_vi_du_3_3_xuat_250_khong_chon_lo_may_lay_120_va_130(env, ba_lo):
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "250", "note": "giao đại lý"}])
    assert _shape(env, doc) == [(1, ba_lo["B0910"].id, D(120), 2), (2, ba_lo["B1015"].id, D(130), 2)]
    assert all(ln.note == "giao đại lý" for ln in _lines(env, doc))
    assert post(env, doc).posted


def test_thu_tu_con_han_roi_khong_lo_roi_het_han(env, ba_lo):
    """Cần 765: lấy hết ba lô còn hạn (720), rồi tồn không lô (40), lô hết hạn sau cùng (5)."""
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "765"}])
    assert [(lot, qty) for _, lot, qty, _ in _shape(env, doc)] == [
        (ba_lo["B0910"].id, D(120)), (ba_lo["B1015"].id, D(300)), (ba_lo["B1120"].id, D(300)), (None, D(40)),
        (ba_lo["B0503"].id, D(5))]
    result = post(env, doc)
    assert result.posted and 14 in [w.rule for w in result.warnings]      # lô hết hạn vẫn đi, kèm cảnh báo luật 14


def test_lo_khong_han_dung_xep_sau_lo_con_han_truoc_ton_khong_lo(env):
    co_han, khong_han = _lot(env, "H1", 400), _lot(env, "K1")
    _stock(env, None, 10)
    _stock(env, khong_han, 10)
    _stock(env, co_han, 10)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "25"}])
    assert [(lot, qty) for _, lot, qty, _ in _shape(env, doc)] == [(co_han.id, D(10)), (khong_han.id, D(10)), (None, D(5))]


def test_tong_ton_khong_du_thi_phan_thieu_don_vao_dong_cuoi_luat_7_chan(env, ba_lo):
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "800"}])
    shape = _shape(env, doc)
    assert shape[-1][1] == ba_lo["B0503"].id and shape[-1][2] == D(40)       # tổng 770, thiếu 30 dồn vào lô cuối (còn 10)
    assert sum(q for _, _, q, _ in shape) == D(800)
    result = post(env, doc)
    assert not result.posted and 7 in [e.rule for e in result.errors]


def test_ma_khong_co_lo_nao_o_ngan_thi_dong_giu_khong_lo(env):
    _stock(env, None, 50)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "20"}])
    assert _shape(env, doc) == [(1, None, D(20), 0)]
    assert post(env, doc).posted


def test_nguoi_da_chon_lo_thi_may_khong_dung(env, ba_lo):
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "50", "lot_id": ba_lo["B1120"].id}])
    assert _shape(env, doc) == [(1, ba_lo["B1120"].id, D(50), 1)]
    #  Chọn *không lô* (lot_source = 1, lô trống) cũng là người chọn.
    doc2 = make_doc(env, 2, "XUAT_KHAC", [{"qty": "30", "lot_source": 1}])
    assert _shape(env, doc2) == [(1, None, D(30), 1)]


def test_luu_lai_khong_tach_lai_va_lo_nguoi_khac_dang_dung_tren_phieu(env, ba_lo):
    from app.modules.stock import doc_service

    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "100", "lot_id": ba_lo["B0910"].id}, {"qty": "50"}])
    #  Dòng 1 người chọn đã giữ 100 / 120 của B0910: dòng 2 máy lấy 20 còn lại rồi sang B1015.
    assert _shape(env, doc) == [(1, ba_lo["B0910"].id, D(100), 1), (2, ba_lo["B0910"].id, D(20), 2),
                                (3, ba_lo["B1015"].id, D(30), 2)]
    lines = [{"id": ln.id, "product_id": ln.product_id, "brand_id": ln.brand_id, "lot_id": ln.lot_id, "qty": str(ln.qty)}
             for ln in _lines(env, doc)]
    doc_service.update_doc(env.db, doc, {"lines": lines, "note": "sửa ghi chú"}, MAKER)
    env.db.commit()
    assert [s[3] for s in _shape(env, doc)] == [1, 2, 2] and len(_shape(env, doc)) == 3


def test_doi_kho_cua_phieu_thi_may_chon_lai(env, ba_lo):
    from app.modules.stock import doc_service

    lot_bs = _lot(env, "BS01", 50)
    receipt(env, 80, 1000, line={"lot_id": lot_bs.id}, warehouse_id=env.kho_2.id)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "100"}])
    assert len(_shape(env, doc)) == 1
    doc_service.update_doc(env.db, doc, {"warehouse_id": env.kho_2.id}, MAKER)
    env.db.commit()
    assert [(lot, qty) for _, lot, qty, _ in _shape(env, doc)] == [(lot_bs.id, D(100))]   # kho mới chỉ có 80: thiếu dồn vào


def test_tach_dong_bo_don_vi_giao_dich_va_chia_tien_ban(env, ba_lo):
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "250", "qty_requested": "250", "sale_amount": "1000000",
                                          "entry_unit_id": env.roll.id, "entry_qty": "25", "entry_factor": "10"}])
    lines = _lines(env, doc)
    assert [D(ln.qty) for ln in lines] == [D(120), D(130)]
    assert all(ln.entry_unit_id is None and ln.entry_qty is None and D(ln.entry_factor) == 1 for ln in lines)
    assert "đơn vị tồn khi tách lô" in lines[0].note
    assert sum(D(ln.sale_amount) for ln in lines) == D(1000000)
    assert sum(D(ln.qty_requested) for ln in lines) == D(250)


def test_mot_lo_du_thi_giu_don_vi_giao_dich(env, ba_lo):
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "100", "entry_unit_id": env.roll.id, "entry_qty": "10",
                                          "entry_factor": "10"}])
    [line] = _lines(env, doc)
    assert line.lot_id == ba_lo["B0910"].id and line.entry_unit_id == env.roll.id and D(line.entry_qty) == 10


def test_tra_nha_cung_cap_lay_lo_cua_dong_goc(env):
    lot = _lot(env, "T1", 100)
    goc = receipt(env, 30, 1000, line={"lot_id": lot.id})
    _stock(env, _lot(env, "T0", 5), 30)          # lô hạn gần hơn: máy không được lấy lô này
    ref_id = _lines(env, goc)[0].id
    doc = make_doc(env, 2, "XUAT_TRA", [{"qty": "10", "ref_line_id": ref_id}], partner_id=env.supplier.id)
    assert _shape(env, doc) == [(1, lot.id, D(10), 1)]


def test_dong_dem_va_phieu_dieu_chinh_tang_khong_tach(env, ba_lo):
    doc = make_doc(env, 4, "DC_KHAC", [{"qty": "5"}])
    assert _shape(env, doc) == [(1, None, D(5), 0)]
    giam = make_doc(env, 4, "DC_KHAC", [{"qty": "-130"}])
    assert [(lot, qty) for _, lot, qty, _ in _shape(env, giam)] == [(ba_lo["B0910"].id, D(-120)), (ba_lo["B1015"].id, D(-10))]


def test_phieu_chuyen_lo_nhan_theo_lo_di_va_doi_lo_khong_bi_tach(env, ba_lo):
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "150"}], to_warehouse_id=env.kho_2.id)
    lines = _lines(env, doc)
    assert [(ln.lot_id, ln.to_lot_id) for ln in lines] == [(ba_lo["B0910"].id, ba_lo["B0910"].id),
                                                            (ba_lo["B1015"].id, ba_lo["B1015"].id)]
    #  Đổi lô: lấy tồn không lô gán vào lô B1120, máy không đụng.
    doi = make_doc(env, 3, "DOI_LO", [{"qty": "40", "to_lot_id": ba_lo["B1120"].id}])
    assert [(ln.lot_id, ln.to_lot_id) for ln in _lines(env, doi)] == [(None, ba_lo["B1120"].id)]


def test_ton_doi_giua_luu_va_xac_nhan_thi_chia_lai_tong_du_khong_bi_chan(env, ba_lo):
    from app.modules.stock import lot_service

    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "250"}])
    other, result = make_doc(env, 2, "XUAT_KHAC", [{"qty": "100", "lot_id": ba_lo["B0910"].id}]), None
    assert post(env, other).posted               # B0910 còn 20
    lot_service.refresh_auto_lots(env.db, doc.id)
    env.db.commit()
    assert [(lot, qty) for _, lot, qty, _ in _shape(env, doc)] == [(ba_lo["B0910"].id, D(20)), (ba_lo["B1015"].id, D(230))]
    result = post(env, doc)
    assert result.posted


def test_chia_lai_khong_dung_khi_lo_may_chon_van_du(env, ba_lo):
    from app.modules.stock import lot_service

    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "250"}])
    ids = [ln.id for ln in _lines(env, doc)]
    lot_service.refresh_auto_lots(env.db, doc.id)
    env.db.commit()
    assert [ln.id for ln in _lines(env, doc)] == ids


# ── Đường API ────────────────────────────────────────────────────────────────────────────────────────

def _api_world(db, world):
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons

    kho = Warehouse(code="HL", name="Hà Long", warehouse_type=2, uses_stock_ledger=True)
    chai = Product(code="CHT9001", name="Chai thử", unit="Cái")
    db.add_all([kho, chai, Unit(code="DVT01", name="Cái")])
    ensure_stock_reasons(db)
    db.commit()
    reasons = {r.code: r.id for r in db.query(StockReason).all()}

    def body(doc_type, reason, lines):
        return {"doc_type": doc_type, "company_id": world.co["A"], "warehouse_id": kho.id, "reason_id": reasons[reason],
                "lines": [{"product_id": chai.id, **ln} for ln in lines]}
    return kho, chai, body


def _client(world, client_as, key, grants):  # noqa: F811
    actor = world.actor(key)
    for entity, actions in grants.items():
        actor.grant(entity, "company", actions=actions)
    return client_as(actor)


def test_goi_y_lo_loc_theo_nha_cung_cap_cua_don(db, world, client_as):  # noqa: F811
    """G1 rà lô 21/12: màn Nhận hàng hỏi lô theo `supplier_code` của ĐMH, đúng khóa lô của lần nhận (mã + NCC + số lô)."""
    from app.modules.supplier.model import Supplier

    _, chai, _ = _api_world(db, world)
    ncc_a, ncc_b = Supplier(code="NCCA", name="Nhà cung cấp A"), Supplier(code="NCCB", name="Nhà cung cấp B")
    db.add_all([ncc_a, ncc_b])
    db.commit()
    lap = _client(world, client_as, "a1", {"stock_doc": ("read", "create")})
    for lot_no, supplier_id in (("L1", ncc_a.id), ("L2", ncc_b.id), ("L3", None)):
        body = {"product_id": chai.id, "lot_no": lot_no, **({"supplier_id": supplier_id} if supplier_id else {})}
        assert lap.post("/api/stock/lots", json=body).status_code == 200

    def names(query):
        return sorted(x["lot_no"] for x in lap.get(f"/api/stock/lots?product_id={chai.id}{query}").json()["data"])

    assert names("") == ["L1", "L2", "L3"]
    assert names("&supplier_code=NCCA") == ["L1"]
    #  Đơn không có NCC, hoặc mã NCC không có trong danh mục: lô không ghi NCC (như `_lot_parts` lúc ghi lần nhận).
    assert names("&supplier_code=") == ["L3"]
    assert names("&supplier_code=KHONGCO") == ["L3"]


def test_duong_api_lo_va_xac_nhan_chia_lai_theo_ton_moi(db, world, client_as):  # noqa: F811
    """POST, GET /lots; phiếu xuất lưu qua API máy chọn lô, trả `lot_source`, `exp_date`; xác nhận chia lại khi tồn đổi."""
    kho, chai, body = _api_world(db, world)
    full = {"stock_doc": ("read", "create", "write", "delete", "approve", "cancel"), "stock": ("read",)}
    lap = _client(world, client_as, "a1", full)
    duyet = _client(world, client_as, "a2", full)

    gan = (today() + timedelta(days=20)).isoformat()
    xa = (today() + timedelta(days=176)).isoformat()
    res = lap.post("/api/stock/lots", json={"product_id": chai.id, "lot_no": " B0910 ", "exp_date": gan})
    assert res.status_code == 200, res.text
    lo_gan = res.json()["data"]
    assert lo_gan["lot_no"] == "B0910"
    lo_xa = lap.post("/api/stock/lots", json={"product_id": chai.id, "lot_no": "B1015", "exp_date": xa}).json()["data"]
    #  Lô vừa tạo chưa có dòng sổ: chỉ người tạo thấy trong gợi ý.
    assert [x["lot_no"] for x in lap.get(f"/api/stock/lots?product_id={chai.id}").json()["data"]] == ["B0910", "B1015"]
    assert duyet.get(f"/api/stock/lots?product_id={chai.id}").json()["data"] == []
    assert lap.post("/api/stock/lots", json={"product_id": chai.id, "lot_no": "x" * 51}).status_code == 422

    for lot, qty in ((lo_gan, 120), (lo_xa, 300)):
        nhap = lap.post("/api/stock/docs", json=body(1, "NHAP_KHAC", [{"qty": str(qty), "lot_id": lot["id"]}])).json()["data"]
        assert duyet.post(f"/api/stock/docs/{nhap['id']}/confirm", json={"acknowledged": True}).json()["data"]["posted"]
    assert [x["lot_no"] for x in duyet.get(f"/api/stock/lots?product_id={chai.id}&q=B09").json()["data"]] == ["B0910"]

    xuat = lap.post("/api/stock/docs", json=body(2, "XUAT_KHAC", [{"qty": "250"}])).json()["data"]
    lines = lap.get(f"/api/stock/docs/{xuat['id']}").json()["data"]["lines"]
    assert [(ln["lot_no"], D(str(ln["qty"])), ln["lot_source"], str(ln["exp_date"])) for ln in lines] == [
        ("B0910", D(120), 2, gan), ("B1015", D(130), 2, xa)]
    #  Phiếu khác lấy mất 100 của B0910 trước: lúc xác nhận máy chia lại 20 + 230, tổng đủ nên không bị chặn.
    khac = lap.post("/api/stock/docs", json=body(2, "XUAT_KHAC", [{"qty": "100", "lot_id": lo_gan["id"]}])).json()["data"]
    assert duyet.post(f"/api/stock/docs/{khac['id']}/confirm", json={"acknowledged": True}).json()["data"]["posted"]
    res = duyet.post(f"/api/stock/docs/{xuat['id']}/confirm", json={"acknowledged": True})
    assert res.status_code == 200, res.text
    assert res.json()["data"]["posted"] is True
    lines = lap.get(f"/api/stock/docs/{xuat['id']}").json()["data"]["lines"]
    assert [(ln["lot_no"], D(str(ln["qty"]))) for ln in lines] == [("B0910", D(20)), ("B1015", D(230))]


def test_sua_lo_can_quyen_ton_phu_moi_phap_nhan_dang_giu_hang(db, world, client_as):  # noqa: F811
    from app.modules.stock.model import StockLot

    kho, chai, body = _api_world(db, world)
    lap = _client(world, client_as, "a1", {"stock_doc": ("read", "create", "approve"), "stock": ("read", "write")})
    duyet = _client(world, client_as, "a2", {"stock_doc": ("read", "approve")})
    lot = lap.post("/api/stock/lots", json={"product_id": chai.id, "lot_no": "L1"}).json()["data"]
    lap.post("/api/stock/lots", json={"product_id": chai.id, "lot_no": "L2"})
    nhap = lap.post("/api/stock/docs", json=body(1, "NHAP_KHAC", [{"qty": "10", "lot_id": lot["id"]}])).json()["data"]
    assert duyet.post(f"/api/stock/docs/{nhap['id']}/confirm", json={"acknowledged": True}).json()["data"]["posted"]

    assert duyet.patch(f"/api/stock/lots/{lot['id']}", json={"lab_note": "x"}).status_code == 403    # không có stock.write
    res = lap.patch(f"/api/stock/lots/{lot['id']}", json={"lab_note": "đạt", "exp_date": "2027-06-30", "is_usable": False})
    assert res.status_code == 200, res.text
    db.expire_all()
    saved = db.get(StockLot, lot["id"])
    assert saved.lab_note == "đạt" and str(saved.exp_date) == "2027-06-30" and saved.is_usable is False
    res = lap.patch(f"/api/stock/lots/{lot['id']}", json={"lot_no": " l2 "})
    assert res.status_code == 409 and "gộp bằng phiếu Đổi lô" in res.text
    assert lap.patch(f"/api/stock/lots/{lot['id']}", json={"bogus": 1}).status_code == 422
    #  Người có stock.write chỉ ở công ty B: lô đang có hàng ở công ty A nên bị chặn (N9).
    chi_b = world.actor("b1")
    chi_b.grant("stock", "company", actions=("read", "write"))
    res = client_as(chi_b).patch(f"/api/stock/lots/{lot['id']}", json={"lab_note": "y"})
    assert res.status_code == 403 and "ngoài phạm vi" in res.text

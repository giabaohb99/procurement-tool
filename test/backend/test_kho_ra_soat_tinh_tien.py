"""bao-CR-810 — bài kiểm canh từ lượt rà độc lập ngày 11/12/2026, phần ghi sổ kho và tiền (bước L1 đến L3).

Mỗi bài từng ĐỎ trên mã trước khi sửa: dòng phiếu gốc không được kiểm, hủy phiếu chuyển làm đổi tổng giá trị, hủy điều chỉnh
giá trị khi hết hàng, phần lẻ chi phí kèm rơi vào dòng giá 0, đơn vị giao dịch lệch tổng tiền, lưới cuối báo nhầm, câu báo và
phiếu hủy lộ giá. Giữ lại để lỗi không quay lại.
"""
from decimal import Decimal

from kho_factory import (CHECKER, MAKER, balance, build_stock_env, cancel, days_ago, issue, ledger_rows, make_doc,
                         post, receipt)

from hdld_factory import client_as  # noqa: F401

D = Decimal


def _doc_line(env, doc, line_no=1):
    from app.modules.stock.model import StockDocLine
    return env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id, StockDocLine.line_no == line_no).one()


def _total_value(env):
    from app.modules.stock.model import StockBalance
    return sum(D(str(b.value)) for b in env.db.query(StockBalance).all())


# ── 1. Hủy phiếu chuyển làm đổi tổng giá trị tồn của công ty ──────────────────────────────────────

def test_huy_phieu_chuyen_giu_tong_gia_tri(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000)
    tr = make_doc(env, 3, "PHAT_HIEN_LOI", [{"qty": "10", "to_brand_id": env.ida.id, "to_condition": 2}],
                  to_warehouse_id=env.kho.id)
    assert post(env, tr).posted
    #  dòng tồn lỗi nhận thêm 10 cái giá 3.000 từ một phiếu nhập: bình quân bên lỗi thành 2.500
    receipt(env, 10, 3000, line={"condition": 2})
    before = _total_value(env)
    assert before == D("230000")
    res = cancel(env, tr)
    assert res.posted, [i.message for i in res.errors]
    after = _total_value(env)
    #  số lượng toàn công ty không đổi, hàng chỉ dời chỗ trong kho: tổng giá trị phải giữ nguyên
    assert after == before, f"tổng giá trị tồn đổi từ {before} thành {after}: {ledger_rows(env, res.doc)}"


# ── 2. Hủy phiếu điều chỉnh giá trị âm khi hàng đã xuất hết: dòng tồn 0 cái mà còn giá trị ──────────

def test_huy_dieu_chinh_gia_tri_khi_het_hang_khong_de_gia_tri_ma(db):
    env = build_stock_env(db)
    rec = receipt(env, 1000, 2000)
    ref_line = _doc_line(env, rec)
    issue(env, 600)
    adj = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "-100000", "ref_line_id": ref_line.id}])
    res = post(env, adj)
    assert res.posted, [i.message for i in res.errors]
    assert balance(env)[:2] == (D("400"), D("760000"))      # 800.000 - 40.000
    _, r = issue(env, 400)
    assert r.posted
    assert balance(env)[:2] == (D("0"), D("0"))
    res = cancel(env, adj)
    qty, value, _ = balance(env)
    if res.posted:
        assert not (qty == 0 and value != 0), f"dòng tồn còn {qty} cái mà giá trị {value}"


# ── 3. Trả nhà cung cấp trỏ dòng nhập chưa xác nhận: lấy giá 0 ───────────────────────────────────────

def test_tra_ncc_tro_dong_nhap_nhap_khong_lay_gia_0(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000)
    nhap_nhap = make_doc(env, 1, "NHAP_KHAC", [{"qty": "10", "unit_cost": "9999"}])   # để nháp, chưa xác nhận
    ref = _doc_line(env, nhap_nhap)
    doc, res = issue(env, 50, reason="XUAT_TRA", line={"ref_line_id": ref.id}, source_type=7, source_code="PN-x")
    if res.posted:
        rows = ledger_rows(env, doc)
        assert rows[0][1] != 0, f"trả 50 cái mà dòng sổ tiền {rows[0][1]}; tồn còn {balance(env)}"


def test_tra_ncc_tro_dong_nhap_cua_ma_khac(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000)
    nhan = receipt(env, 10, 1, line={"product_id": env.nhan.id})                      # nhãn giá 1 đồng
    ref = _doc_line(env, nhan)
    doc, res = issue(env, 50, reason="XUAT_TRA", line={"ref_line_id": ref.id}, source_type=7, source_code="PN-x")
    #  dòng nhập gốc là của mã khác: phải bị chặn, hoặc ít nhất không lấy giá 1 đồng của nhãn
    if res.posted:
        rows = ledger_rows(env, doc)
        assert rows[0][1] == D("-100000"), f"trả 50 chai lấy giá của nhãn: {rows[0][1]}; tồn còn {balance(env)}"


# ── 4. Điều chỉnh giá trị trỏ dòng nhập của mã khác: tỷ lệ còn tồn sai ───────────────────────────────

def test_dieu_chinh_gia_tri_tro_dong_nhap_ma_khac(db):
    env = build_stock_env(db)
    rec = receipt(env, 1000, 2000)
    issue(env, 600)
    nhan = receipt(env, 1, 1, line={"product_id": env.nhan.id})
    adj = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "100000", "ref_line_id": _doc_line(env, nhan).id}])
    res = post(env, adj)
    assert not res.posted or _doc_line(env, adj).amount == D("40000"), \
        f"trỏ dòng nhập của mã khác vẫn xác nhận; vào giá trị tồn {_doc_line(env, adj).amount} thay vì 40.000"
    del rec


# ── 5. Đơn vị giao dịch: tổng tiền lệch so với số thùng × giá một thùng ──────────────────────────────

def test_don_vi_giao_dich_giu_dung_tong_tien(db):
    env = build_stock_env(db)
    doc = make_doc(env, 1, "NHAP_KHAC", [{"entry_qty": "10000", "entry_factor": "24", "entry_unit_cost": "50000",
                                          "entry_unit_id": env.roll.id}])
    assert post(env, doc).posted
    assert balance(env)[:2] == (D("240000"), D("500000000")), balance(env)


# ── 6. Chia chi phí kèm: dòng cuối giá 0 nhận phần lẻ âm, phiếu bị chặn với câu báo sai ───────────────

def test_chi_phi_kem_dong_cuoi_gia_0_khong_bi_chan(db):
    env = build_stock_env(db)
    lines = [{"qty": "1", "unit_cost": "1000"},
             {"qty": "1", "unit_cost": "1000", "brand_id": env.aba.id},
             {"qty": "1", "unit_cost": "1000", "condition": 2},
             {"qty": "10", "unit_cost": "0", "product_id": env.nhan.id}]               # hàng tặng kèm, giá 0
    doc = make_doc(env, 1, "NHAP_KHAC", lines, extra_cost="200000")
    res = post(env, doc)
    assert res.posted, [i.message for i in res.errors]
    amounts = [a for _, a in ledger_rows(env, doc)]
    assert sum(amounts) == D("203000")
    assert min(amounts) >= 0, amounts


# ── 7. Nháp gửi kèm expense_amount: tổng chênh lệch bị cộng thêm ─────────────────────────────────────

def test_dieu_chinh_gia_tri_bo_qua_expense_nguoi_lap_gui(db):
    env = build_stock_env(db)
    rec = receipt(env, 1000, 2000)
    issue(env, 600)
    adj = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "100000", "expense_amount": "50000",
                                           "ref_line_id": _doc_line(env, rec).id}])
    assert post(env, adj).posted
    line = _doc_line(env, adj)
    assert (D(str(line.amount)), D(str(line.expense_amount))) == (D("40000"), D("60000")), (line.amount, line.expense_amount)


# ── 8. Điều chỉnh giá trị thường: NT-31, NT-99 ──────────────────────────────────────────────────────

def test_nt31_nt99_dieu_chinh_gia_tri_chia_ton_va_chi_phi(db):
    env = build_stock_env(db)
    rec = receipt(env, 1000, 2000)
    issue(env, 600)
    adj = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "100000", "ref_line_id": _doc_line(env, rec).id}])
    assert post(env, adj).posted
    line = _doc_line(env, adj)
    assert (D(str(line.amount)), D(str(line.expense_amount))) == (D("40000"), D("60000"))
    assert balance(env) == (D("400"), D("840000"), D("2100.0000"))
    issue(env, 400)
    adj2 = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "100000", "ref_line_id": _doc_line(env, rec).id}])
    assert post(env, adj2).posted
    line = _doc_line(env, adj2)
    assert (D(str(line.amount)), D(str(line.expense_amount))) == (D("0"), D("100000"))
    assert ledger_rows(env, adj2) == []


# ── 9. Hủy phiếu nhập nhiều dòng cùng dòng tồn khi đã xuất một phần: bị chặn, không để lại gì ─────────

def test_huy_bi_chan_khong_de_lai_phieu_huy_do_dang(db):
    from app.modules.stock.model import StockDoc, StockLedger
    env = build_stock_env(db)
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "100", "unit_cost": "2000"}, {"qty": "100", "unit_cost": "3000"}])
    assert post(env, doc).posted
    issue(env, 50)
    n_docs, n_ledger = db.query(StockDoc).count(), db.query(StockLedger).count()
    res = cancel(env, doc)
    assert not res.posted
    assert any(i.rule == 7 for i in res.errors)
    db.expire_all()
    origin = db.get(StockDoc, doc.id)
    assert int(origin.status) == 2 and origin.doc_no
    assert db.query(StockDoc).count() == n_docs and db.query(StockLedger).count() == n_ledger
    assert balance(env)[:2] == (D("150"), D("375000"))


def test_huy_nhieu_dong_cung_dong_ton_theo_binh_quan(db):
    env = build_stock_env(db)
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "100", "unit_cost": "2000"}, {"qty": "100", "unit_cost": "3000"}])
    assert post(env, doc).posted
    receipt(env, 100, 4000)                    # tồn 300, giá trị 900.000
    res = cancel(env, doc)
    assert res.posted
    assert balance(env)[:2] == (D("100"), D("300000"))
    assert sorted(a for _, a in ledger_rows(env, res.doc)) == [D("-300000"), D("-300000")]


# ── 10. Kiểm tồn theo ngày: nhiều phiếu cùng ngày, hủy lấy ngày gốc ──────────────────────────────────

def test_ghi_lui_cung_ngay_voi_phieu_xuat_da_co_bi_chan(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000, doc_date=days_ago(10))
    issue(env, 100, doc_date=days_ago(8))
    receipt(env, 100, 2000, doc_date=days_ago(5))
    doc, res = issue(env, 50, doc_date=days_ago(8))      # ngày 8: 100 - 100 - 50 = -50
    assert not res.posted and any(i.rule == 7 for i in res.errors), [i.message for i in res.errors]


def test_huy_phieu_nhap_lay_ngay_goc_lam_am_giua_ky_bi_chan(db):
    env = build_stock_env(db)
    a = receipt(env, 100, 2000, doc_date=days_ago(10))
    issue(env, 100, doc_date=days_ago(8))
    receipt(env, 100, 2000, doc_date=days_ago(5))
    res = cancel(env, a, on_date=days_ago(10))
    assert not res.posted and any(i.rule == 7 for i in res.errors), [i.message for i in res.errors]
    res = cancel(env, a)                                 # lấy ngày hủy: tồn hiện tại 100 đủ
    assert res.posted


def test_ghi_lui_phieu_tang_giam_cung_dong_ton(db):
    env = build_stock_env(db)
    receipt(env, 100, 2000, doc_date=days_ago(10))
    issue(env, 100, doc_date=days_ago(6))
    receipt(env, 100, 2000, doc_date=days_ago(2))
    ok = make_doc(env, 4, "DC_KHAC", [{"qty": "-100"}, {"qty": "100", "unit_cost": "2000"}], doc_date=days_ago(8))
    r = post(env, ok)
    assert r.posted, [i.message for i in r.errors]
    bad = make_doc(env, 4, "DC_KHAC", [{"qty": "-100"}, {"qty": "50", "unit_cost": "2000"}], doc_date=days_ago(8))
    r = post(env, bad)                                   # ngày 8: 100 - 50 = 50; ngày 6: 50 - 100 = -50
    assert not r.posted and any(i.rule == 7 for i in r.errors), [i.message for i in r.errors]


# ── 11. Số chính thức liên tục, phiếu bị chặn không ăn số, phiếu hủy có số riêng ──────────────────────

def test_so_chinh_thuc_lien_tuc_va_phieu_huy_co_so_rieng(db):
    from app.modules.stock.model import StockDoc
    env = build_stock_env(db)
    d1 = receipt(env, 10, 1000)
    canh_bao = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5"}])          # chưa giá: có cảnh báo
    r = post(env, canh_bao, ack=False)
    assert not r.posted and r.warnings
    db.expire_all()
    assert int(db.get(StockDoc, canh_bao.id).status) == 1 and db.get(StockDoc, canh_bao.id).doc_no is None
    d2 = receipt(env, 10, 1000)
    res = cancel(env, d2)
    assert res.posted
    db.expire_all()
    yy = f"{d1.doc_date.year % 100:02d}"
    nos = [db.get(StockDoc, d.id).doc_no for d in (d1, d2)] + [res.doc.doc_no]
    assert nos == [f"PN{yy}-00001", f"PN{yy}-00002", f"PN{yy}-00003"], nos
    assert int(db.get(StockDoc, d2.id).status) == 3


# ── 12. Phiếu chuyển đổi tình trạng trong cùng kho, hủy; ngày nhập / xuất cuối; bình quân khi về 0 ─────

def test_nt55_kiem_dat_lay_het_gia_tri_va_huy_ve_so_cu(db):
    from app.modules.stock.model import StockBalance
    env = build_stock_env(db)
    receipt(env, 30000, "66.6667", line={"condition": 4})              # 30.000 × 66,6667 = 2.000.001
    tr = make_doc(env, 3, "KIEM_DAT", [{"qty": "30000", "condition": 4, "to_brand_id": env.ida.id, "to_condition": 1}],
                  to_warehouse_id=env.kho.id)
    assert post(env, tr).posted
    assert balance(env, condition=4)[:2] == (D("0"), D("0"))
    assert balance(env, condition=1)[:2] == (D("30000"), D("2000001"))
    src = db.query(StockBalance).filter(StockBalance.condition == 4).one()
    dst = db.query(StockBalance).filter(StockBalance.condition == 1).one()
    assert src.last_out_date is None and dst.last_in_date is not None
    assert D(str(src.avg_cost)) == D("66.6667")
    res = cancel(env, tr)
    assert res.posted
    assert balance(env, condition=4)[:2] == (D("30000"), D("2000001"))
    assert balance(env, condition=1)[:2] == (D("0"), D("0"))


# ── 13. API: che giá với người thiếu stock_value.read ────────────────────────────────────────────────

def _api_env(db, world):
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product, ProductBrand
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons
    kho = Warehouse(code="HL", name="Kho Hà Long", warehouse_type=2, uses_stock_ledger=True)
    chai = Product(code="CPT0001", name="Chai PET", unit="Cái")
    brand = ProductBrand(code="DEGO", name="DEGO", default_company_id=world.co["A"])
    db.add_all([kho, Unit(code="DVT01", name="Cái"), chai, brand])
    ensure_stock_reasons(db)
    db.commit()
    reasons = {r.code: r.id for r in db.query(StockReason).all()}
    return kho, chai, brand, reasons


def _grant(world, key, actions, value=False):
    actor = world.actor(key)
    actor.grant("stock_doc", "company", actions=actions)
    if value:
        actor.grant("stock_value", "company", actions=("read",))
    return actor


def _body(world, kho, chai, brand, reasons, doc_type, reason, lines):
    return {"doc_type": doc_type, "company_id": world.co["A"], "warehouse_id": kho.id, "reason_id": reasons[reason],
            "lines": [{"product_id": chai.id, "brand_id": brand.id, **ln} for ln in lines]}


def test_api_che_gia_phieu_huy_cua_phieu_nhap_va_cau_bao_loi(db, world, client_as):
    kho, chai, brand, reasons = _api_env(db, world)
    full = client_as(_grant(world, "a1", ("read", "create", "write", "approve", "cancel"), value=True))
    blind = client_as(_grant(world, "a2", ("read", "create", "write")))
    ids = []
    for cost in ("2000", "3000"):
        res = full.post("/api/stock/docs", json=_body(world, kho, chai, brand, reasons, 1, "NHAP_KHAC",
                                                       [{"qty": "100", "unit_cost": cost}]))
        doc_id = res.json()["data"]["id"]
        ids.append(doc_id)
        r = full.post(f"/api/stock/docs/{doc_id}/confirm", json={"acknowledged": True})
        assert r.status_code == 200 and r.json()["success"] and r.json()["data"]["posted"], r.json()
    #  hủy phiếu nhập thứ nhất: dòng xuất của phiếu hủy theo bình quân 2.500
    cancel_by = client_as(_grant(world, "a3", ("read", "cancel"), value=True)) if "a3" in world._actors else None
    from app.modules.stock import posting_service
    result = posting_service.cancel_stock_doc(db, ids[0], world.user_id("a2"), "lập nhầm")
    assert result.posted
    db.commit()
    del cancel_by
    rev = blind.get(f"/api/stock/docs/{result.doc.id}").json()["data"]
    leaked = [(ln["unit_cost"], ln["amount"]) for ln in rev["lines"]]
    #  người không có stock_value.read: không được thấy giá bình quân hệ thống điền vào phiếu hủy
    assert all(u is None and a is None for u, a in leaked), f"lộ giá bình quân qua phiếu hủy: {leaked}"


def test_api_xem_truoc_dieu_chinh_lo_gia_tri_ton_trong_cau_bao(db, world, client_as):
    kho, chai, brand, reasons = _api_env(db, world)
    full = client_as(_grant(world, "a1", ("read", "create", "write", "approve"), value=True))
    blind = client_as(_grant(world, "a2", ("read", "create", "write")))
    res = full.post("/api/stock/docs", json=_body(world, kho, chai, brand, reasons, 1, "NHAP_KHAC",
                                                   [{"qty": "100", "unit_cost": "1234"}]))
    full.post(f"/api/stock/docs/{res.json()['data']['id']}/confirm", json={"acknowledged": True})
    adj = blind.post("/api/stock/docs", json=_body(world, kho, chai, brand, reasons, 4, "DC_GIA_TRI",
                                                    [{"qty": "0", "amount": "-999999999"}])).json()["data"]
    #  người lập khác người xem trước để luật 21 không chặn trước phép tính
    pv = full.post(f"/api/stock/docs/{adj['id']}/preview")
    assert pv.status_code == 200
    blind_pv = client_as(_grant(world, "b1", ("read",))) if False else blind
    text = str(blind_pv.post(f"/api/stock/docs/{adj['id']}/preview").json())
    assert "123400" not in text, f"người không có quyền xem giá đọc được giá trị tồn: {text[:400]}"


def test_api_phieu_dieu_chinh_giam_lo_gia_binh_quan(db, world, client_as):
    kho, chai, brand, reasons = _api_env(db, world)
    full = client_as(_grant(world, "a1", ("read", "create", "write", "approve"), value=True))
    blind = client_as(_grant(world, "a2", ("read", "create", "write")))
    res = full.post("/api/stock/docs", json=_body(world, kho, chai, brand, reasons, 1, "NHAP_KHAC",
                                                   [{"qty": "100", "unit_cost": "1234"}]))
    full.post(f"/api/stock/docs/{res.json()['data']['id']}/confirm", json={"acknowledged": True})
    adj = blind.post("/api/stock/docs", json=_body(world, kho, chai, brand, reasons, 4, "DC_KHAC",
                                                    [{"qty": "-5"}])).json()["data"]
    r = full.post(f"/api/stock/docs/{adj['id']}/confirm", json={"acknowledged": True})
    assert r.json()["data"]["posted"], r.json()
    line = blind.get(f"/api/stock/docs/{adj['id']}").json()["data"]["lines"][0]
    assert line["unit_cost"] is None, f"phiếu điều chỉnh giảm lộ giá bình quân: {line['unit_cost']}, {line['amount']}"


def test_api_ma_http_va_phong_bi(db, world, client_as):
    kho, chai, brand, reasons = _api_env(db, world)
    full = client_as(_grant(world, "a1", ("read", "create", "write", "approve"), value=True))
    doc = full.post("/api/stock/docs", json=_body(world, kho, chai, brand, reasons, 2, "XUAT_KHAC",
                                                   [{"qty": "5"}])).json()["data"]
    r = full.post(f"/api/stock/docs/{doc['id']}/confirm", json={})
    body = r.json()
    assert r.status_code == 400 and body["success"] is False and body["error"]["code"] == "stock_doc_blocked", body
    warn = full.post("/api/stock/docs", json=_body(world, kho, chai, brand, reasons, 1, "NHAP_KHAC",
                                                    [{"qty": "5"}])).json()["data"]
    r = full.post(f"/api/stock/docs/{warn['id']}/confirm", json={})
    assert r.status_code == 200 and r.json()["data"]["posted"] is False and r.json()["data"]["warnings"]
    r = full.post(f"/api/stock/docs/{warn['id']}/confirm", json={"acknowledged": True})
    assert r.json()["data"]["posted"] is True and r.json()["data"]["doc"]["doc_no"]
    r = full.post(f"/api/stock/docs/{warn['id']}/confirm", json={"acknowledged": True})
    assert r.status_code == 409 and r.json()["success"] is False




def _four_lines(env):
    return [{"qty": "1", "unit_cost": "1000"},
            {"qty": "1", "unit_cost": "1000", "brand_id": env.aba.id},
            {"qty": "1", "unit_cost": "1000", "condition": 2},
            {"qty": "10", "unit_cost": "0", "product_id": env.nhan.id}]


def test_luoi_cuoi_check_lan_dau_trong_nam_bao_loi_chan_khong_bao_409(db, monkeypatch):
    """Ép ràng buộc giá trị không âm của bảng tồn nổ ở phiếu ĐẦU TIÊN trong năm: phải trả lỗi chặn đúng lý do, không phải 409.

    (Bản nháp của người rà mượn lỗi chia phần lẻ chi phí kèm để tạo tình huống; lỗi đó đã sửa nên ở đây ép bằng cách làm
    phép tính trả dòng xuất lớn hơn giá trị đang có.)
    """
    from app.modules.stock import posting_service

    env = build_stock_env(db)
    receipt(env, 10, 1000)
    monkeypatch.setattr(posting_service, "_out_amount", lambda need, qty, value: value + D("1"))
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "5"}], company_id=env.company.id, doc_date=days_ago(0))
    res = post(env, doc)
    assert not res.posted and "giá trị tồn âm" in res.errors[0].message, [i.message for i in res.errors]
    env.db.refresh(doc)
    assert doc.status == 1 and doc.doc_no is None


def test_luoi_cuoi_check_khi_da_co_bo_dem(db):
    env = build_stock_env(db)
    receipt(env, 1, 1000, line={"product_id": env.nhan.id, "brand_id": env.aba.id})
    doc = make_doc(env, 1, "NHAP_KHAC", _four_lines(env), extra_cost="200000")
    res = post(env, doc)
    assert res.posted, [i.message for i in res.errors]


def test_api_xem_truoc_lo_gia_tri_ton_khi_nguoi_xem_khong_phai_nguoi_lap(db, world, client_as):
    kho, chai, brand, reasons = _api_env(db, world)
    full = client_as(_grant(world, "a1", ("read", "create", "write", "approve"), value=True))
    blind = client_as(_grant(world, "a2", ("read",)))
    res = full.post("/api/stock/docs", json=_body(world, kho, chai, brand, reasons, 1, "NHAP_KHAC",
                                                   [{"qty": "100", "unit_cost": "1234"}]))
    full.post(f"/api/stock/docs/{res.json()['data']['id']}/confirm", json={"acknowledged": True})
    adj = full.post("/api/stock/docs", json=_body(world, kho, chai, brand, reasons, 4, "DC_GIA_TRI",
                                                   [{"qty": "0", "amount": "-999999999"}])).json()["data"]
    body = blind.post(f"/api/stock/docs/{adj['id']}/preview").json()
    assert "123400" not in str(body), f"người không có quyền xem giá đọc được giá trị tồn: {body['data']['errors']}"

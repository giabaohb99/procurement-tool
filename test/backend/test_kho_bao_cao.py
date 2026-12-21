"""bao-CR-810 — Kho sản xuất, bước L7: báo cáo kho (KB02, KB03, KB05..KB08, KB12..KB16) qua đường API chung.

Số mong đợi tính tay từ các phiếu dựng trong từng bài. Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/02-bao-cao-va-bo-loc.md`.
"""
from datetime import date, timedelta
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import build_stock_env, cancel, days_ago, make_doc, post, receipt


def _env(db, world):
    from app.modules.company.model import Company

    env = build_stock_env(db)
    env.company = db.query(Company).filter(Company.id == world.co["A"]).one()
    env.company_b = db.query(Company).filter(Company.id == world.co["B"]).one()
    return env


def _client(world, client_as, key="a1", *, value=True, export=True, scope="all"):
    actor = world.actor(key)
    actor.grant("stock", scope, actions=("read", "export") if export else ("read",))
    if value:
        actor.grant("stock_value", scope, actions=("read",))
    return client_as(actor)


def _report(client, code, **params):
    res = client.get(f"/api/stock/reports/{code}", params={"page_size": 500, **params})
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _n(value):
    return None if value is None else D(str(value))


def test_danh_sach_bao_cao_va_o_loc_bat_buoc(db, world, client_as):
    _env(db, world)
    client = _client(world, client_as)
    items = client.get("/api/stock/reports").json()["data"]["items"]
    assert [r["code"] for r in items] == ["KB02", "KB03", "KB05", "KB06", "KB07", "KB08", "KB12", "KB13", "KB14", "KB15",
                                          "KB16"]
    kb02 = items[0]
    assert kb02["filters"][0]["key"] == "date_from" and kb02["filters"][0]["required"]
    kb13 = next(r for r in items if r["code"] == "KB13")
    assert kb13["filters"][0]["type"] == "warehouse_group"
    res = client.get("/api/stock/reports/KB13")
    assert res.status_code == 400 and "Kho tổng" in res.json()["error"]["message"]
    assert client.get("/api/stock/reports/KB02", params={"date_from": "12/2026"}).status_code == 400
    assert client.get("/api/stock/reports/KB03", params={"group_by": "khac"}).status_code == 400
    assert client.get("/api/stock/reports/KB99").status_code == 404
    assert client_as(world.actor("a3")).get("/api/stock/reports").status_code == 403


def test_kb02_so_giao_dich_ton_sau_tinh_tu_dau_ky_va_dong_loc_khong_lam_lech(env_kb, client_as, world):
    env = env_kb
    receipt(env, 100, 2000, doc_date=days_ago(40))
    receipt(env, 50, 2000, doc_date=days_ago(5))
    xuat = make_doc(env, 2, "XUAT_KHAC", [{"qty": "30"}], doc_date=days_ago(3))
    assert post(env, xuat).posted
    assert cancel(env, xuat).posted
    client = _client(world, client_as)
    data = _report(client, "KB02", date_from=str(days_ago(10)))
    rows = data["items"]
    assert [(_n(r["qty"]), _n(r["balance_after"])) for r in rows] == [(D("50"), D("150")), (D("-30"), D("120")),
                                                                     (D("30"), D("150"))]
    assert rows[2]["doc_type_label"].endswith("(phiếu hủy)") and rows[0]["doc_id"]
    #  Lọc theo loại phiếu chỉ ẩn dòng, tồn sau giao dịch vẫn tính đủ.
    only_out = _report(client, "KB02", date_from=str(days_ago(10)), doc_type=2)["items"]
    assert [(_n(r["qty"]), _n(r["balance_after"])) for r in only_out] == [(D("-30"), D("120")), (D("30"), D("150"))]
    #  Người không có quyền xem giá: không có cột tiền.
    no_value = _client(world, client_as, "a2", value=False)
    cols = {c["key"] for c in _report(no_value, "KB02", date_from=str(days_ago(10)))["columns"]}
    assert "amount" not in cols and "unit_cost" not in cols and "balance_after" in cols


@pytest.fixture
def env_kb(db, world):
    return _env(db, world)


def test_kb03_xuat_nhap_ton_theo_ky(env_kb, client_as, world):
    env = env_kb
    receipt(env, 100, 1000, reason="NHAP_DAU", doc_date=days_ago(60))            # trước kỳ: đầu kỳ 100
    receipt(env, 40, 1000, doc_date=days_ago(5))                                  # nhập khác 40
    receipt(env, 10, 1000, reason="NHAP_DAU", warehouse_id=env.kho_2.id, doc_date=days_ago(5))   # tồn ban đầu trong kỳ
    xuat = make_doc(env, 2, "XUAT_HAO", [{"qty": "15"}], doc_date=days_ago(4))   # xuất khác 15, trong đó hao hụt 15
    assert post(env, xuat).posted
    chuyen = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "20", "to_brand_id": env.ida.id, "to_condition": 1}],
                      to_warehouse_id=env.kho_2.id, doc_date=days_ago(3))
    assert post(env, chuyen).posted
    dieu_chinh = make_doc(env, 4, "DC_KIEM_KE", [{"qty": "-5"}], doc_date=days_ago(2))
    assert post(env, dieu_chinh).posted
    receipt(env, 7, 1000, line={"condition": 2}, doc_date=days_ago(2))           # hàng lỗi: dòng riêng ở mặc định
    client = _client(world, client_as)

    #  Plan 261216 mục 3.2 (16/12/2026): mặc định đổi từ *Dùng được* sang *mọi tình trạng, tách riêng* (kế toán cần giá trị sổ
    #  sách gồm cả hàng lỗi, hàng chờ hủy), nên dòng tách theo tình trạng và khóa của bài thêm cột tình trạng.
    data = _report(client, "KB03", date_from=str(days_ago(10)))
    assert "condition_label" in {c["key"] for c in data["columns"]}
    rows = {(r["warehouse_name"], r["product_code"], r["condition_label"]): r for r in data["items"]}
    assert (_n(rows[("Hà Long", "CHT9001", "Lỗi")]["in_other_qty"]), _n(rows[("Hà Long", "CHT9001", "Lỗi")]["closing_qty"])) \
        == (D("7"), D("7"))
    rows = {(k[0], k[1]): r for k, r in rows.items() if k[2] == "Dùng được"}
    hl = rows[("Hà Long", "CHT9001")]
    got = {k: _n(hl[f"{k}_qty"]) for k in ("opening", "in_purchase", "in_other", "out_production", "out_other", "loss",
                                            "transfer_in", "transfer_out", "adjust", "closing")}
    assert got == {"opening": D("100"), "in_purchase": D("0"), "in_other": D("40"), "out_production": D("0"),
                   "out_other": D("15"), "loss": D("15"), "transfer_in": D("0"), "transfer_out": D("20"),
                   "adjust": D("-5"), "closing": D("100")}
    assert _n(hl["closing_value"]) == D("100000")
    bs = rows[("Basel", "CHT9001")]
    assert (_n(bs["opening_qty"]), _n(bs["transfer_in_qty"]), _n(bs["closing_qty"])) == (D("10"), D("20"), D("30"))
    #  Gộp theo mã: chuyển giữa hai kho vào bằng ra. Chọn riêng *Dùng được* để số không lẫn hàng lỗi.
    merged = _report(client, "KB03", date_from=str(days_ago(10)), group_by="product", condition_view="1")["items"]
    one = next(r for r in merged if r["product_code"] == "CHT9001")
    assert _n(one["transfer_in_qty"]) == _n(one["transfer_out_qty"]) == D("20") and _n(one["closing_qty"]) == D("130")
    #  Xem riêng hàng lỗi.
    defect = _report(client, "KB03", date_from=str(days_ago(10)), condition_view="2")["items"]
    assert [(_n(r["in_other_qty"]), _n(r["closing_qty"])) for r in defect] == [(D("7"), D("7"))]


def test_kb06_muc_o_kho_cu_chua_xep_khong_tinh_va_bao_lai(env_kb, client_as, world):
    """Plan 261216 mục 3.1: KB06 (*Cần đặt thêm*) dựng trên bảng tồn của màn Kho vật lý / Kho tổng, nên chỉ đọc mức đặt ở kho vật
    lý hoặc Kho tổng. Bài cũ (đề xuất đặt ở kho cũ chưa xếp ba cấp) thay bằng bài này; số của KB06 kiểm ở
    `test_bao_cao_kho_cum_d_cr810.py`."""
    from app.modules.stock.model import StockLevel

    env = env_kb
    receipt(env, 30, 1000)
    env.db.add(StockLevel(warehouse_id=env.kho.id, product_id=env.chai.id, product_code=env.chai.code, min_qty=D("100"),
                          moq=D("25")))
    env.db.commit()
    data = _report(_client(world, client_as), "KB06")
    assert data["items"] == []
    assert any("kho con hoặc kho cũ chưa xếp" in n for n in data["notes"])
    #  plan 261216 (rút gọn kho con theo Loại mã): KB06 thêm cột *Loại mã* ngay sau *Tên hàng*
    assert [c["key"] for c in data["columns"]][:7] == ["warehouse_name", "product_code", "product_name", "item_role_label",
                                                       "unit_name", "brand_name", "min_qty"]


def test_kb07_tuoi_ton_nhom_va_chi_phi_luu_kho(env_kb, client_as, world, monkeypatch):
    from app.core.config import settings

    env = env_kb
    monkeypatch.setattr(settings, "STOCK_STORAGE_COST_PCT", "1.5")
    receipt(env, 10, 1000, doc_date=days_ago(200))                       # không động: 200 ngày
    receipt(env, 10, 1000, doc_date=days_ago(100), line={"product_id": env.nhan.id})      # chậm
    client = _client(world, client_as)
    rows = {r["product_code"]: r for r in _report(client, "KB07")["items"]}
    assert rows["CHT9001"]["age_group"] == "Không động" and rows["NHD9001"]["age_group"] == "Chậm"
    #  10.000 × 1,5% × 200/30 tháng = 1.000
    assert _n(rows["CHT9001"]["storage_cost"]) == D("1000.00")
    assert [r["product_code"] for r in _report(client, "KB07", age_group="slow")["items"]] == ["NHD9001"]


def test_kb08_ton_tai_noi_gia_cong_theo_tinh_trang_va_theo_ma(env_kb, client_as, world):
    env = env_kb
    receipt(env, 10, 1000)
    receipt(env, 4, 1000, line={"condition": 4})
    receipt(env, 3, 1000, line={"condition": 2})
    receipt(env, 6, 1000, warehouse_id=env.kho_2.id)
    client = _client(world, client_as)
    rows = _report(client, "KB08")["items"]
    hl = next(r for r in rows if r["warehouse_name"] == "Hà Long")
    assert (_n(hl["normal"]), _n(hl["pending"]), _n(hl["defect"])) == (D("10"), D("4"), D("3"))
    assert hl["processor"] == "Hà Long"
    by_product = _report(client, "KB08", group_by="product")["items"]
    assert len(by_product) == 1 and _n(by_product[0]["normal"]) == D("16")
    assert {k: _n(v) for k, v in by_product[0]["breakdown"].items()} == {"Hà Long": D("17"), "Basel": D("6")}


def _delivery(env, received, received_date, *, price="2000"):
    from app.modules.purchase_order.model import PODelivery, POItem, PurchaseOrder

    po = PurchaseOrder(code=f"DMH-{received_date}", status="approved", company_id=env.company.id)
    env.db.add(po)
    env.db.flush()
    item = POItem(po_id=po.id, product_code="CHT9001", product_name="x", price=D(price), warehouse_code="HL")
    env.db.add(item)
    env.db.flush()
    delivery = PODelivery(po_id=po.id, po_item_id=item.id, warehouse_code="HL", received_qty=D(received),
                          received_date=received_date.isoformat())
    env.db.add(delivery)
    env.db.commit()
    return delivery


def test_kb12_so_phieu_nhap_voi_don_mua_hang(env_kb, client_as, world):
    from app.modules.purchase_order.model import PODelivery

    env = env_kb
    receipt(env, 1, 1, reason="NHAP_DAU", doc_date=days_ago(30))            # kho bắt đầu dùng sổ mới từ 30 ngày trước
    _delivery(env, "50", days_ago(40))                                     # trước tồn ban đầu: không xét
    missing = _delivery(env, "10", days_ago(10))
    qty_gap = _delivery(env, "20", days_ago(9))
    price_gap = _delivery(env, "5", days_ago(8))
    deleted = _delivery(env, "7", days_ago(7))

    def purchase(delivery, qty, cost):
        #  bao-CR-810: KB12 đối chiếu phiếu CŨ (mã 0, lập trước khi phiếu theo ĐMH tự cộng số nhận). Phiếu lập bây giờ mang mã 1,
        #  không mang giá lúc nháp và cộng vào ĐMH khi xác nhận, nên dựng lại đúng hình dạng phiếu cũ: mã 0, giá gõ tay.
        from app.modules.stock.model import StockDocLine

        doc = make_doc(env, 1, "NHAP_MUA", [{"qty": str(qty), "source_line_id": delivery.id}],
                       source_type=1, source_id=delivery.po_id, source_code="DMH")
        doc.po_sync_mode = 0
        env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).update({"unit_cost": D(cost)})
        env.db.commit()
        assert post(env, doc).posted

    purchase(qty_gap, 15, "2000")
    purchase(price_gap, 5, "2500")
    purchase(deleted, 7, "2000")
    env.db.query(PODelivery).filter(PODelivery.id == deleted.id).delete()
    env.db.commit()
    client = _client(world, client_as)
    rows = _report(client, "KB12")["items"]
    got = sorted((r["gap_label"], _n(r["received_qty"]), _n(r["stocked_qty"])) for r in rows)
    assert got == sorted([("Chưa có phiếu nhập", D("10"), D("0")), ("Số lượng khác", D("20"), D("15")),
                          ("Giá khác", D("5"), D("5")), ("Lần giao đã bị xóa", None, D("7"))])
    assert missing.id
    only = _report(client, "KB12", gap_kind="price")["items"]
    assert [(r["gap_label"], _n(r["po_price"]), _n(r["doc_price"])) for r in only] == [("Giá khác", D("2000"), D("2500"))]


def test_kb13_so_tong_kho_tong_va_dong_kiem(env_kb, client_as, world):
    from app.modules.catalog.model import Warehouse

    env = env_kb
    tong = Warehouse(code="NM", name="Nhà máy", is_group=True)
    env.db.add(tong)
    env.db.flush()
    di_duong = Warehouse(code="DD", name="Hàng đi đường", warehouse_type=4, uses_stock_ledger=True, parent_id=tong.id)
    env.db.add(di_duong)
    env.db.query(Warehouse).filter(Warehouse.id.in_([env.kho.id, env.kho_2.id])).update({"parent_id": tong.id})
    env.db.commit()
    receipt(env, 100, 1000, doc_date=days_ago(5))
    gui = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "30", "to_brand_id": env.ida.id, "to_condition": 1}],
                   to_warehouse_id=di_duong.id, doc_date=days_ago(4))    # kho cũ chưa xếp: chọn tay kho đi đường, một bước
    assert post(env, gui).posted
    client = _client(world, client_as)
    data = _report(client, "KB13", warehouse_id=tong.id, date_from=str(days_ago(10)))
    row = data["items"][0]
    assert (_n(row["total"]), _n(row["transit"]), row["transit_days"]) == (D("100"), D("30"), 4)
    assert {k: _n(v) for k, v in row["breakdown"].items()} == {"Hà Long": D("70"), "Hàng đi đường": D("30")}
    assert data["summary"]["items"][-1]["value"].startswith("Khớp")
    assert _n(data["summary"]["items"][0]["value"]) == D("0")
    assert _report(client, "KB13", warehouse_id=tong.id, only_transit=1)["total"] == 1
    assert client.get("/api/stock/reports/KB13", params={"warehouse_id": env.kho.id}).status_code == 400


def test_kb14_bang_ke_ke_toan_phieu_huy_so_am_va_che_gia_theo_cong_ty(env_kb, client_as, world):
    env = env_kb
    nhap = receipt(env, 10, 1000, doc_date=days_ago(3))
    assert cancel(env, nhap).posted
    receipt(env, 5, 3000, doc_date=days_ago(2), company_id=env.company_b.id, line={"brand_id": env.aba.id})
    client = _client(world, client_as)
    rows = _report(client, "KB14", date_from=str(days_ago(10)))["items"]
    a_rows = [r for r in rows if r["company_name"] == "Công ty A"]
    assert sorted((_n(r["qty"]), _n(r["amount"])) for r in a_rows) == [(D("-10"), D("-10000")), (D("10"), D("10000"))]
    assert any(r["note"].startswith("Phiếu hủy của") for r in a_rows) and any(r["note"] == "Đã hủy" for r in a_rows)
    assert sorted(r["is_reversal"] for r in a_rows) == [False, True]
    assert len(_report(client, "KB14", date_from=str(days_ago(10)), company_id=world.co["B"])["items"]) == 1
    #  Xem giá chỉ công ty A: dòng công ty B có cột tiền nhưng ô trống.
    a_only = world.actor("a2")
    a_only.grant("stock", "all", actions=("read",))
    a_only.grant("stock_value", "company", actions=("read",))
    rows = _report(client_as(a_only), "KB14", date_from=str(days_ago(10)))["items"]
    b_row = next(r for r in rows if r["company_name"] == "Công ty B")
    assert b_row["amount"] is None and b_row["unit_cost"] is None
    assert all(r["amount"] is not None for r in rows if r["company_name"] == "Công ty A")


def test_xep_trang_va_xuat_excel_dung_bo_loc(env_kb, client_as, world):
    import io

    from openpyxl import load_workbook

    env = env_kb
    receipt(env, 10, 1000, doc_date=days_ago(3))
    receipt(env, 30, 1000, doc_date=days_ago(2), line={"product_id": env.nhan.id})
    client = _client(world, client_as)
    rows = _report(client, "KB07", sort_by="qty", sort_dir="desc")["items"]
    assert [r["product_code"] for r in rows] == ["NHD9001", "CHT9001"]
    page = client.get("/api/stock/reports/KB07", params={"page_size": 1, "page": 2, "sort_by": "qty"}).json()["data"]
    assert page["total"] == 2 and [r["product_code"] for r in page["items"]] == ["NHD9001"]

    res = client.get("/api/stock/reports/KB07/export", params={"sort_by": "qty", "sort_dir": "desc"})
    assert res.status_code == 200 and res.content[:2] == b"PK"
    sheet = load_workbook(io.BytesIO(res.content)).active
    head = int(sheet.freeze_panes[1:]) - 1          # khối đầu tệp ở trên, dòng Tổng ở dưới (soát Báo cáo kho 21/12/2026)
    assert sheet.cell(head, 1).value == "Kho" and sheet.cell(head + 1, 3).value == "NHD9001" and sheet.max_row == head + 3
    no_export = _client(world, client_as, "a2", export=False)
    assert no_export.get("/api/stock/reports/KB07/export").status_code == 403
    #  Người không xem được giá: tệp xuất cũng không có cột tiền.
    no_value = world.actor("b1")
    no_value.grant("stock", "all", actions=("read", "export"))
    sheet = load_workbook(io.BytesIO(client_as(no_value).get("/api/stock/reports/KB07/export").content)).active
    headers = [sheet.cell(int(sheet.freeze_panes[1:]) - 1, i).value for i in range(1, sheet.max_column + 1)]
    assert "Giá trị" not in headers and "Chi phí lưu kho ước tính" not in headers


def test_pham_vi_cong_ty_bao_cao_khong_lo_dong_cong_ty_khac(env_kb, client_as, world):
    env = env_kb
    receipt(env, 10, 1000)
    receipt(env, 5, 1000, company_id=env.company_b.id, line={"brand_id": env.aba.id})
    chi_a = _client(world, client_as, "a1", scope="company")
    rows = _report(chi_a, "KB07")["items"]
    assert [_n(r["qty"]) for r in rows] == [D("10")]
    assert len(_report(chi_a, "KB14", date_from=str(date.today() - timedelta(days=1)))["items"]) == 1

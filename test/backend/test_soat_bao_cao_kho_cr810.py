"""bao-CR-810 soát màn Báo cáo kho (biên bản `doc/erp/kho/kiem-thu/261221-soat-bao-cao-kho.md`).

Cụm 1: tên kho chỉ một ngăn ghi gọn (*Đang vận chuyển*, không ghép *› Hàng đang đi đường*); KB03 ẩn dòng hàng chỉ đi ngang kho
Đang vận chuyển trong kỳ (đầu kỳ, cuối kỳ bằng 0, chuyển đến bằng chuyển đi), có câu ghi số dòng đã ẩn.
"""
from decimal import Decimal

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import CHECKER, days_ago, make_doc, post, receipt
from test_bao_cao_kho_cum_d_cr810 import _bal, _report, env  # noqa: F401 — fixture `env` dùng chung

D = Decimal


def _send(env, qty, *, receive: bool):
    """Gửi `qty` từ NM1 sang TM1 qua Đang vận chuyển; `receive` thì nhận đủ ở TM1."""
    from app.modules.stock.model import StockDocLine
    from app.modules.stock.schema import TransitReceiveIn
    from app.modules.stock.transit_receive_service import receive_once

    nm1, tm1 = env.nm_subs["NM1"], env.tm_subs["TM1"]
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": qty}], warehouse_id=nm1.id, to_warehouse_id=env.transit_sub.id,
                   dest_warehouse_id=tm1.id, doc_date=days_ago(3))
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    if receive:
        line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
        data = TransitReceiveIn(doc_date=days_ago(2), to_sub_id=tm1.id, lines=[{"line_id": line.id, "usable_qty": qty}])
        receive_once(env.db, doc.id, data, CHECKER)
        env.db.commit()
    return doc


def test_kb03_an_dong_hang_chi_di_ngang_kho_dang_van_chuyen(env, client_as):
    receipt(env, "100", "1000", warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(20))
    _send(env, "30", receive=True)
    data = _report(client_as(env.viewer), "KB03", date_from=str(days_ago(10)))
    names = {r["warehouse_name"] for r in data["items"]}
    assert "Đang vận chuyển" not in names and not any("›" in n and "vận chuyển" in n for n in names)
    assert names == {"Nhà máy thử", "Kho thương mại"}
    assert any("Đã ẩn 1 dòng hàng chỉ đi ngang kho Đang vận chuyển" in n for n in data["notes"])


def test_kb03_hang_con_tren_duong_van_hien_ten_kho_gon(env, client_as):
    receipt(env, "100", "1000", warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(20))
    _send(env, "30", receive=False)
    data = _report(client_as(env.viewer), "KB03", date_from=str(days_ago(10)))
    rows = {r["warehouse_name"]: r for r in data["items"]}
    #  Kho Đang vận chuyển chỉ có một ngăn: ghi tên kho, không ghép tên ngăn (ô dài từng tràn đè cột Thương hiệu).
    transit = rows["Đang vận chuyển"]
    assert (D(str(transit["transfer_in_qty"])), D(str(transit["closing_qty"]))) == (D("30"), D("30"))
    assert not any("Đã ẩn" in n for n in data["notes"])
    #  KB02 ghi tên kho cùng luật KB03 (trước ghi tên ngăn trần, *Hàng đang đi đường*, *Lỗi* không biết của kho nào).
    kb02 = _report(client_as(env.viewer), "KB02", date_from=str(days_ago(10)))
    assert {r["warehouse_name"] for r in kb02["items"]} == {"Nhà máy thử", "Đang vận chuyển"}


def test_kb03_chuyen_hai_buoc_co_hao_hut_hien_o_trong_do_hao_hut(env, client_as):
    """N15 (kịch bản demo 21/12): gửi 1.000, nhận 980, 20 ghi hao hụt. Dòng Đang vận chuyển đầu, cuối bằng 0 nhưng có xuất hao
    hụt nên không được ẩn; tổng chuyển đi = chuyển đến + hao hụt, ô Xuất khớp biểu đồ."""
    from app.core.stock_codes import TransitShortageAction
    from app.modules.stock.model import StockDocLine
    from app.modules.stock.schema import TransitReceiveIn
    from app.modules.stock.transit_receive_service import receive_once

    nm1, tm1 = env.nm_subs["NM1"], env.tm_subs["TM1"]
    receipt(env, "1000", "1000", warehouse_id=nm1.id, doc_date=days_ago(20))
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1000"}], warehouse_id=nm1.id, to_warehouse_id=env.transit_sub.id,
                   dest_warehouse_id=tm1.id, doc_date=days_ago(3))
    assert post(env, doc).posted
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    receive_once(env.db, doc.id, TransitReceiveIn(doc_date=days_ago(2), to_sub_id=tm1.id, lines=[
        {"line_id": line.id, "usable_qty": "980", "shortage_action": int(TransitShortageAction.LOSS)}]), CHECKER)
    env.db.commit()
    data = _report(client_as(env.viewer), "KB03", date_from=str(days_ago(10)))
    rows = {r["warehouse_name"]: r for r in data["items"]}
    transit = rows["Đang vận chuyển"]
    assert (D(str(transit["transfer_in_qty"])), D(str(transit["transfer_out_qty"])), D(str(transit["out_other_qty"])),
            D(str(transit["loss_qty"])), D(str(transit["closing_qty"]))) == (D("1000"), D("980"), D("20"), D("20"), D("0"))
    assert D(str(rows["Nhà máy thử"]["transfer_out_qty"])) == D("1000")
    assert D(str(rows["Kho thương mại"]["transfer_in_qty"])) == D("980")
    assert not any("Đã ẩn" in n for n in data["notes"])
    tiles = {t["key"]: t for t in data["tiles"]}
    chart_out = sum(D(str(p["out"])) for p in data["chart"]["points"])
    assert D(str(tiles["out"]["value"])) == chart_out == D("20000")


#  Cụm 4 Excel (A1 giao 21/12/2026): khối đầu tệp ghi bộ lọc bằng tên, dòng Tổng, cố định khung ở dòng tiêu đề cột; KB14 phẳng.

def _sheet(res):
    import io

    from openpyxl import load_workbook

    assert res.status_code == 200, res.text
    return load_workbook(io.BytesIO(res.content)).active


def _head_row(sheet) -> int:
    return int(sheet.freeze_panes[1:]) - 1


def test_xuat_excel_kb03_co_khoi_dau_tep_va_dong_tong(env, client_as):
    receipt(env, "100", "1000", warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(20))
    receipt(env, "50", "1000", warehouse_id=env.tm_subs["TM1"].id, doc_date=days_ago(5))
    params = {"date_from": str(days_ago(10)), "date_to": str(days_ago(0)), "company_id": env.company.id,
              "warehouse_id": env.nm.id}
    sheet = _sheet(client_as(env.viewer).get("/api/stock/reports/KB03/export", params=params))
    head = _head_row(sheet)
    top = [sheet.cell(r, 1).value for r in range(1, head)]
    assert top[0].startswith("KB03 ")
    assert f"Kỳ: {days_ago(10).strftime('%d/%m/%Y')} đến {days_ago(0).strftime('%d/%m/%Y')}" in top
    filters = next(t for t in top if t and t.startswith("Bộ lọc: "))
    #  Bộ lọc ghi TÊN, không ghi id; nhãn bỏ phần giải thích trong ngoặc.
    assert "Công ty: Công ty IDA" in filters and "Kho: Nhà máy thử" in filters and f"#{env.nm.id}" not in filters
    assert any(t and t.startswith("Người xuất: ") for t in top) and any(t and t.startswith("Giờ xuất: ") for t in top)
    labels = [sheet.cell(head, i).value for i in range(1, sheet.max_column + 1)]
    assert labels[0] == "Mã" and "Kho" in labels
    #  Một dòng dữ liệu (kho NM) rồi dòng Tổng; vùng lọc tự động không gồm dòng Tổng.
    assert sheet.max_row == head + 2 and sheet.cell(head + 2, 1).value == "Tổng"
    assert sheet.auto_filter.ref.startswith(f"A{head}:") and sheet.auto_filter.ref.endswith(str(head + 1))
    qty_cols = [i + 1 for i, lb in enumerate(labels) if lb and lb.endswith("(SL)")]
    assert sheet.cell(head + 2, labels.index("Cuối kỳ (SL)") + 1).value == 100
    for col in qty_cols:
        assert sheet.cell(head + 2, col).value == sheet.cell(head + 1, col).value
    #  Số tròn không hiện dấu chấm thừa (`#,##0.###` làm Excel hiện `100.`).
    assert all(sheet.cell(head + 1, c).number_format == "#,##0" for c in qty_cols if sheet.cell(head + 1, c).value)


def test_xuat_excel_bo_loc_ma_da_xoa_khong_ghi_id_tron(env, client_as):
    """Soát dev 21/12: bộ lọc trỏ tới thương hiệu không còn trong danh mục ghi *đã xóa (mã N)*, không ghi `#N`."""
    params = {"date_from": str(days_ago(10)), "date_to": str(days_ago(0)), "company_id": env.company.id,
              "brand_id": 987654}
    sheet = _sheet(client_as(env.viewer).get("/api/stock/reports/KB03/export", params=params))
    top = [sheet.cell(r, 1).value for r in range(1, _head_row(sheet))]
    filters = next(t for t in top if t and t.startswith("Bộ lọc: "))
    assert "Thương hiệu: đã xóa (mã 987654)" in filters and "#987654" not in filters


def test_xuat_excel_kb16_khong_cong_hai_lan_dong_kho_tong(env, client_as):
    """KB16 đã có dòng cuối Kho tổng: tệp không thêm dòng Tổng (bản đầu cộng cả dòng Kho tổng, ra gấp đôi)."""
    receipt(env, "100", "1000", warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(3))
    sheet = _sheet(client_as(env.viewer).get("/api/stock/reports/KB16/export"))
    head = _head_row(sheet)
    assert sheet.cell(head, 1).value == "Kho" and sheet.cell(sheet.max_row, 1).value == "Kho tổng"
    assert all(sheet.cell(r, 1).value != "Tổng" for r in range(head, sheet.max_row + 1))


def test_xuat_excel_kb14_co_khoi_dau_tep_va_dong_tong(env, client_as):
    """KB14 như mọi mẫu: khối đầu tệp + dòng Tổng (chủ dự án chốt chưa cần nạp thẳng tệp vào Misa, 21/12/2026)."""
    receipt(env, "100", "1000", warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(3))
    sheet = _sheet(client_as(env.viewer).get("/api/stock/reports/KB14/export",
                                             params={"date_from": str(days_ago(10))}))
    assert str(sheet.cell(1, 1).value).startswith("KB14")
    head = _head_row(sheet)
    assert head > 1 and sheet.auto_filter.ref.startswith(f"A{head}:")
    labels = [sheet.cell(head, c).value for c in range(1, sheet.max_column + 1)]
    total = [r for r in range(head + 1, sheet.max_row + 1) if "Tổng" in [sheet.cell(r, c).value for c in range(1, 4)]]
    assert len(total) == 1
    qty_col = labels.index("Số lượng") + 1
    assert sheet.cell(total[0], qty_col).value == 100


def test_xlsx_response_mac_dinh_giu_nguyen_tep_cu():
    """Màn khác của hệ thống gọi `xlsx_response` không truyền tham số mới: tệp y như trước (tiêu đề cột ở dòng 1)."""
    import io

    from openpyxl import load_workbook

    from app.core.export_xlsx import Col, xlsx_response

    cols = [Col("name", "Tên"), Col("qty", "Số lượng", "qty")]
    res = xlsx_response("thu", cols, [{"name": "=A1", "qty": D("100")}, {"name": "b", "qty": D("1.5")}])
    sheet = load_workbook(io.BytesIO(res.body)).active
    assert sheet.freeze_panes == "A2" and sheet.auto_filter.ref == "A1:B3" and sheet.max_row == 3
    assert sheet.cell(1, 1).value == "Tên" and sheet.cell(2, 1).value == "=A1" and sheet.cell(2, 1).data_type == "s"
    assert sheet.cell(2, 2).number_format == "#,##0.###"

    res = xlsx_response("thu", cols, [{"name": "a", "qty": D("100")}, {"name": "b", "qty": D("1.5")}],
                        header_lines=["Tiêu đề", "=HYPERLINK(1)"], total_keys=["qty"], tidy_numbers=True)
    sheet = load_workbook(io.BytesIO(res.body)).active
    assert sheet.freeze_panes == "A5" and sheet.auto_filter.ref == "A4:B6"
    assert sheet.cell(2, 1).data_type == "s"                      # chữ bộ lọc không chạy như công thức
    assert (sheet.cell(7, 1).value, sheet.cell(7, 2).value) == ("Tổng", 101.5)
    assert sheet.cell(5, 2).number_format == "#,##0" and sheet.cell(6, 2).number_format == "#,##0.###"


#  Cụm 3 bộ lọc (biên bản mục 3 cột 3): mỗi mẫu có thêm ô lọc người dùng cần.

def test_cum3_moi_mau_co_o_loc_da_hen(env, client_as):
    items = {r["code"]: r for r in client_as(env.viewer).get("/api/stock/reports").json()["data"]["items"]}
    keys = {code: {f["key"] for f in r["filters"]} for code, r in items.items()}
    wanted = {"KB02": {"item_group"}, "KB05": {"item_group"}, "KB06": {"brand_id", "product_id"},
              "KB07": {"company_id", "item_role"}, "KB08": {"company_id"}, "KB12": {"company_id", "supplier_id"},
              "KB14": {"reason_id"}, "KB15": {"brand_id"}, "KB16": {"date_to", "warehouse_id"}}
    assert {code: need - keys[code] for code, need in wanted.items() if need - keys[code]} == {}
    kb16 = {f["key"]: f for f in items["KB16"]["filters"]}
    assert (kb16["date_to"]["label"], kb16["warehouse_id"]["type"]) == ("Tính đến ngày", "warehouse_group")
    assert not any(f["type"] == "date_from" for f in items["KB16"]["filters"])
    kb13 = items["KB13"]["filters"][0]
    assert kb13["label"] == "Kho vật lý hoặc Kho tổng"


def test_cum3_kb14_loc_loai_nhap_xuat_kb15_loc_thuong_hieu(env, client_as):
    nm1 = env.nm_subs["NM1"]
    receipt(env, "10", "1000", warehouse_id=nm1.id, doc_date=days_ago(3))
    receipt(env, "5", "1000", reason="NHAP_DU", warehouse_id=nm1.id, doc_date=days_ago(3))
    client = client_as(env.viewer)
    period = {"date_from": str(days_ago(10))}
    every = _report(client, "KB14", **period)["items"]
    only = _report(client, "KB14", reason_id=env.reasons["NHAP_DU"], **period)["items"]
    assert len(every) == 2 and [D(str(r["qty"])) for r in only] == [D("5")]
    _bal(env, env.nm_subs["NML"], "4", "400", condition=2)                              # hàng IDA ở ngăn Lỗi
    kb15 = _report(client, "KB15", brand_id=env.ida.id)
    assert len(kb15["items"]) == 1
    #  Bỏ cột *Loại ngăn* (trùng chữ với *Ngăn*); ô lọc Ngăn hai giá trị Lỗi / Chờ hủy.
    labels = [c["label"] for c in kb15["columns"]]
    assert "Loại ngăn" not in labels and labels[:2] == ["Kho vật lý", "Ngăn"] and kb15["items"][0]["sub_name"] == "Lỗi"
    sheet = _sheet(client.get("/api/stock/reports/KB15/export"))
    assert "Loại ngăn" not in [sheet.cell(_head_row(sheet), c).value for c in range(1, sheet.max_column + 1)]
    catalog = {r["code"]: r for r in client.get("/api/stock/reports").json()["data"]["items"]}
    spec = next(f for f in catalog["KB15"]["filters"] if f["key"] == "sub_kind")
    assert (spec["label"], [o["label"] for o in spec["options"]]) == ("Ngăn", ["Lỗi", "Chờ hủy"])
    assert _report(client, "KB15", brand_id=env.aba.id)["items"] == []


def _kb16(client, **params):
    data = _report(client, "KB16", **params)
    return {r["site_name"]: (D(str(r["usable_value"])), D(str(r["scrap_value"]))) for r in data["items"]}, data


def test_cum3_kb16_tinh_den_ngay_truoc_va_sau_phieu_lui_ngay(env, client_as):
    """Giá trị hôm nay trừ biến động sau ngày chọn. Phiếu ngày 15 ngày trước xác nhận SAU phiếu ngày 5 ngày trước (lùi ngày):
    chọn ngày trước phiếu đó thì không có, chọn ngày sau thì có."""
    nm1, tm1 = env.nm_subs["NM1"], env.tm_subs["TM1"]
    receipt(env, "100", "1000", warehouse_id=nm1.id, doc_date=days_ago(20))
    receipt(env, "50", "1000", warehouse_id=tm1.id, doc_date=days_ago(5))
    receipt(env, "10", "1000", warehouse_id=nm1.id, doc_date=days_ago(15))            # lùi ngày
    scrap = make_doc(env, 3, "CHUYEN_HUY", [{"qty": "30"}], warehouse_id=nm1.id, to_warehouse_id=env.nm_subs["NMH"].id,
                     note="Hàng hỏng", doc_date=days_ago(3))
    assert post(env, scrap).posted
    client = client_as(env.viewer)
    today, data = _kb16(client)
    assert today == {"Nhà máy thử": (D("80000"), D("30000")), "Kho thương mại": (D("50000"), D("0")),
                     "Kho tổng": (D("130000"), D("30000"))}
    assert not any("tính đến hết ngày" in n for n in data["notes"])
    assert _kb16(client, date_to=str(days_ago(0)))[0] == today
    before, data = _kb16(client, date_to=str(days_ago(17)))
    assert before == {"Nhà máy thử": (D("100000"), D("0")), "Kho tổng": (D("100000"), D("0"))}
    assert any("tính đến hết ngày" in n for n in data["notes"])
    after, _ = _kb16(client, date_to=str(days_ago(10)))
    assert after == {"Nhà máy thử": (D("110000"), D("0")), "Kho tổng": (D("110000"), D("0"))}
    assert _kb16(client, date_to=str(days_ago(4)))[0]["Kho tổng"] == (D("160000"), D("0"))
    #  Ô Kho vật lý: chỉ kho đó và dòng Kho tổng cộng đúng kho đó.
    only_tm, _ = _kb16(client, warehouse_id=env.tm.id)
    assert only_tm == {"Kho thương mại": (D("50000"), D("0")), "Kho tổng": (D("50000"), D("0"))}
    assert _kb16(client, warehouse_id=env.tm.id, date_to=str(days_ago(10)))[0] == {"Kho tổng": (D("0"), D("0"))}


def test_cum3_kb16_tinh_den_ngay_mot_truy_van_so_kho(env, client_as):
    """A1: tính lùi từ sổ kho bằng MỘT truy vấn, không truy vấn từng kho."""
    from sqlalchemy import event

    for sub in (env.nm_subs["NM1"], env.tm_subs["TM1"]):
        receipt(env, "10", "1000", warehouse_id=sub.id, doc_date=days_ago(2))
    seen = []
    engine = env.db.get_bind()

    def count(conn, cursor, statement, *args):
        if "tab_stock_ledger" in statement:
            seen.append(statement)

    event.listen(engine, "before_cursor_execute", count)
    try:
        _report(client_as(env.viewer), "KB16", date_to=str(days_ago(5)))
    finally:
        event.remove(engine, "before_cursor_execute", count)
    assert len([s for s in seen if "doc_date >" in s.replace("\n", " ")]) == 1


def test_cum3_xuat_excel_kb16_ghi_tinh_den_ngay(env, client_as):
    receipt(env, "10", "1000", warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(2))
    sheet = _sheet(client_as(env.viewer).get("/api/stock/reports/KB16/export", params={"date_to": str(days_ago(1))}))
    texts = [str(sheet.cell(r, 1).value) for r in range(1, _head_row(sheet))]
    assert f"Tính đến ngày: {days_ago(1):%d/%m/%Y}" in texts and not any(t.startswith("Kỳ:") for t in texts)


# ── KB08: tên kho như các báo cáo khác (A1 thấy trên dev 22/12) ──────────────────────────────────────

def _processor_site(db, code, name, supplier_id):
    """Kho vật lý ở nơi gia công có ngăn Dùng được và ngăn Lỗi, tên ngăn theo mẫu chung nên giống nhau ở mọi nơi."""
    from app.modules.catalog.model import Warehouse

    site = Warehouse(code=code, name=name, level=1, sub_kind=0, warehouse_type=2, is_group=True, is_active=True, supplier_id=supplier_id)
    db.add(site)
    db.flush()
    subs = [Warehouse(code=f"{code}{i}", name=sub_name, level=2, sub_kind=kind, warehouse_type=2, parent_id=site.id,
                      supplier_id=supplier_id, uses_stock_ledger=True, is_active=True, is_defect=kind == 3)
            for i, (sub_name, kind) in enumerate((("Hàng DEGO", 1), ("Lỗi", 3)), 1)]
    db.add_all(subs)
    db.commit()
    return subs


def test_kb08_cot_kho_ghi_ten_kho_vat_ly_man_va_excel(db, client_as):  # noqa: F811
    from decimal import Decimal

    from app.modules.stock.model import StockBalance
    from nhan_hang_factory import build_stock_env, grant, make_user

    env = build_stock_env(db)
    viewer = make_user(env, "xem_bao_cao")
    grant(env, viewer, "stock", "all", ("read", "export"))
    usable, defect = _processor_site(db, "AGM", "Gia công Agama", env.supplier.id)
    loose, _ = _processor_site(db, "TLN", "Gia công Thu Loan", None)               # chưa gắn nhà cung cấp
    for warehouse, qty, condition in ((usable, 10, 1), (defect, 2, 2), (loose, 7, 1)):
        db.add(StockBalance(company_id=env.company.id, warehouse_id=warehouse.id, product_id=env.chai.id, product_code=env.chai.code,
                            brand_id=env.ida.id, condition=condition, owner_type=1, owner_id=0, qty=Decimal(qty), value=Decimal(0),
                            avg_cost=Decimal(0)))
    db.commit()
    client = client_as(viewer)
    expected = {"Gia công Agama", "Gia công Agama › Lỗi", "Gia công Thu Loan"}

    rows = client.get("/api/stock/reports/KB08", params={"page_size": 100}).json()["data"]["items"]
    assert {r["warehouse_name"] for r in rows} == expected
    sheet = _sheet(client.get("/api/stock/reports/KB08/export"))
    cells = {str(cell) for row in sheet.iter_rows(values_only=True) for cell in row if cell is not None}
    assert expected <= cells and "Hàng DEGO" not in cells

    #  Gom theo mã: nơi chưa gắn nhà cung cấp ghi tên kho vật lý.
    params = {"group_by": "product"}
    (row,) = client.get("/api/stock/reports/KB08", params=params).json()["data"]["items"]
    assert set(row["breakdown"]) == {env.supplier.name, "Gia công Thu Loan"}
    sheet = _sheet(client.get("/api/stock/reports/KB08/export", params=params))
    assert not any("Hàng DEGO" in str(cell) for row in sheet.iter_rows(values_only=True) for cell in row)

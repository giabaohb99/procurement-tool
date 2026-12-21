"""bao-CR-810 soát màn Báo cáo kho (biên bản `doc/erp/kho/kiem-thu/261221-soat-bao-cao-kho.md`).

Cụm 1: tên kho chỉ một ngăn ghi gọn (*Đang vận chuyển*, không ghép *› Hàng đang đi đường*); KB03 ẩn dòng hàng chỉ đi ngang kho
Đang vận chuyển trong kỳ (đầu kỳ, cuối kỳ bằng 0, chuyển đến bằng chuyển đi), có câu ghi số dòng đã ẩn.
"""
from decimal import Decimal

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import CHECKER, days_ago, make_doc, post, receipt
from test_bao_cao_kho_cum_d_cr810 import _report, env  # noqa: F401 — fixture `env` dùng chung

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


def test_xuat_excel_kb14_giu_bang_phang_de_nap_misa(env, client_as):
    receipt(env, "100", "1000", warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(3))
    sheet = _sheet(client_as(env.viewer).get("/api/stock/reports/KB14/export",
                                             params={"date_from": str(days_ago(10))}))
    assert sheet.freeze_panes == "A2" and sheet.auto_filter.ref.startswith("A1:")
    assert all(sheet.cell(r, 1).value != "Tổng" for r in range(1, sheet.max_row + 1))
    assert not str(sheet.cell(1, 1).value).startswith("KB14")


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

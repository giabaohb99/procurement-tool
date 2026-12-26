"""G6 bản cơ bản: in đơn gửi nơi gia công (mẫu mặc định 18 cột, T30) và Danh sách hàng cần nhận (T33).

Thiết kế: thiet-ke-mau-in.md 0.3 mục 3, 4, 7, 10. Dữ liệu giả (`san_xuat_factory`). Đường lập đơn dùng API thật của lát c.
"""
from datetime import date, timedelta
from decimal import Decimal
from io import BytesIO

from openpyxl import load_workbook

from app.core.production_codes import ProductionApprovalState
from app.modules.production import print_service
from app.modules.production.dept_seed import ensure_production_depts
from app.modules.production.model import (ProductionDept, ProductionOrder, ProductionOrderDeptInfo,
                                          ProductionOrderLine, ProductionReceipt)
from san_xuat_factory import (ORDER_URL, client_as, coordinator, data, lines_of, request_body,  # noqa: F401
                              sales, selects_during, sx)
from test_don_hang_san_xuat_lat_c import _approved_request, _create_order, _order

D = Decimal
PREVIEW = "/print-preview"


def _make_order(sx, qty="5000", who="a2"):
    _rid, line_ids = _approved_request(sx)
    out = _create_order(sx, line_ids, qty, who=who)
    order = _order(sx, out["id"])
    line = sx.db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id).one()
    line.pack_size, line.qty_sample, line.unit_price = 100, D("20"), D("1250")
    sx.db.commit()
    return order, line


def _write_dept(sx, line, code, values):
    ensure_production_depts(sx.db)
    sx.db.commit()
    dept = sx.db.query(ProductionDept).filter(ProductionDept.code == code).one()
    row = (sx.db.query(ProductionOrderDeptInfo)
           .filter(ProductionOrderDeptInfo.order_line_id == line.id, ProductionOrderDeptInfo.dept_id == dept.id).first())
    if row is None:
        row = ProductionOrderDeptInfo(order_line_id=line.id, dept_id=dept.id, state=1)
        sx.db.add(row)
    row.data = values
    sx.db.commit()


def _sheet(res):
    assert res.status_code == 200, res.text[:300]
    assert res.headers["content-type"].startswith("application/vnd.openxmlformats")
    return load_workbook(BytesIO(res.content)).active


def _find_row(ws, first_cell: str) -> int:
    for r in range(1, ws.max_row + 1):
        if ws.cell(row=r, column=1).value == first_cell:
            return r
    raise AssertionError(f"Không thấy hàng {first_cell}")


def test_p1_mau_mac_dinh_18_cot_dung_so_thung_va_thanh_pham(sx):
    order, line = _make_order(sx)
    _write_dept(sx, line, "NVL", {"formula": "CT-01", "semi_color": "Xanh", "comp_internal_own": "70%",
                                   "comp_internal_processor": "30%", "comp_tax_own": "100%"})
    _write_dept(sx, line, "VTBB", {"pkg_label": "Nhãn A v3", "pkg_carton": "Thùng 5 lớp", "comp_internal_customer": "Nắp"})
    c = sx.client_as(coordinator(sx.world, "a2"))
    ws = _sheet(c.get(f"{ORDER_URL}/{order.id}/print"))

    head = _find_row(ws, "Mã sản phẩm")
    labels = [ws.cell(row=head, column=i).value for i in range(1, 19)]
    assert labels == [col.label for col in print_service.LINE_COLUMNS] and len(labels) == 18
    row = {labels[i - 1]: ws.cell(row=head + 1, column=i).value for i in range(1, 19)}
    assert row["Mã sản phẩm"] == "SXA01" and row["Tên pháp lý"] == "Tên pháp lý A01"
    assert row["Số lượng thùng"].startswith("50 thùng 20"), "thùng và lẻ (A1 chốt Q1 B)"
    assert row["Số lượng thành phẩm kể cả mẫu"] == 5020, "ô số là số thật"
    assert row["Quy cách thùng"] == 100
    assert row["Công thức"] == "CT-01" and row["Màu bán thành phẩm"] == "Xanh"
    assert row["Cấu thành nội bộ"] == "NVL: bên mình 70%; nơi gia công 30% | VTBB: khách hàng Nắp"
    assert row["Cấu thành thuế"] == "NVL: bên mình 100%"
    assert row["Nhãn hoặc túi"] == "Nhãn A v3" and row["Thùng"] == "Thùng 5 lớp"
    assert row["Chai hoặc xô hoặc can"] in ("", None), "VTBB chưa ghi thì để trống (plan điều 25)"
    assert isinstance(row["Ngày yêu cầu sẵn kho"], date), "ngày cần của dòng yêu cầu, ô ngày thật"


def test_p3_khong_co_khoa_gia_va_khong_in_don_gia(sx):
    keys = [col.key for col in print_service.LINE_COLUMNS] + [k for k, _ in print_service.HEADER_FIELDS]
    #  "noi_gia_cong" (nơi gia công) là tên, không phải giá: chặn các khóa giá thật.
    assert not [k for k in keys if any(bad in k for bad in ("don_gia", "gia_von", "gia_ban", "price", "amount"))]
    order, _line = _make_order(sx)
    c = sx.client_as(coordinator(sx.world, "a2"))
    ws = _sheet(c.get(f"{ORDER_URL}/{order.id}/print"))
    cells = [ws.cell(row=r, column=col).value for r in range(1, ws.max_row + 1) for col in range(1, 19)]
    assert 1250 not in cells and "1250" not in [str(v) for v in cells if v is not None]


def test_p4_chua_du_duyet_co_ban_nhap_du_duyet_thi_khong(sx):
    order, _line = _make_order(sx)
    c = sx.client_as(coordinator(sx.world, "a2"))
    ws = _sheet(c.get(f"{ORDER_URL}/{order.id}/print"))
    assert ws.cell(row=1, column=1).value == print_service.DRAFT_BANNER
    assert data(c.get(f"{ORDER_URL}/{order.id}{PREVIEW}"))["draft"] is True

    order.approval_state = int(ProductionApprovalState.APPROVED)
    sx.db.commit()
    ws = _sheet(c.get(f"{ORDER_URL}/{order.id}/print"))
    assert ws.cell(row=1, column=1).value != print_service.DRAFT_BANNER
    assert data(c.get(f"{ORDER_URL}/{order.id}{PREVIEW}"))["banner"] == ""


def test_p5_don_ngoai_pham_vi_404_nhu_don_khong_ton_tai(sx):
    order, _line = _make_order(sx)
    outsider = sx.world.actor("b1")
    sx.world.grant("b1", "production_order", "own", actions=("read", "print"))
    c = sx.client_as(outsider)
    far = c.get(f"{ORDER_URL}/{order.id}/print")
    missing = c.get(f"{ORDER_URL}/999999/print")
    assert far.status_code == missing.status_code == 404
    assert far.json()["error"]["message"] == missing.json()["error"]["message"]


def test_p5b_thieu_quyen_in_bi_chan(sx):
    order, _line = _make_order(sx)
    sx.world.grant("a3", "production_order", "company", actions=("read",))
    c = sx.client_as(sx.world.actor("a3"))
    assert c.get(f"{ORDER_URL}/{order.id}/print").status_code == 403


def test_p13_xem_truoc_va_excel_cung_cot_cung_gia_tri(sx):
    order, line = _make_order(sx)
    _write_dept(sx, line, "VTBB", {"pkg_bottle": "Chai 500ml"})
    c = sx.client_as(coordinator(sx.world, "a2"))
    pre = data(c.get(f"{ORDER_URL}/{order.id}{PREVIEW}"))
    ws = _sheet(c.get(f"{ORDER_URL}/{order.id}/print"))
    head = _find_row(ws, "Mã sản phẩm")
    assert [col["label"] for col in pre["columns"]] == [ws.cell(row=head, column=i).value for i in range(1, 19)]
    first = pre["rows"][0]
    assert first["so_thanh_pham"] == "5.020" and first["vtbb_chai"] == "Chai 500ml"
    assert first["ma_san_pham"] == ws.cell(row=head + 1, column=1).value
    assert pre["template_name"] == "Mẫu mặc định" and pre["is_custom"] is False
    header = {h["key"]: h["value"] for h in pre["header"]}
    assert header["so_don"] == order.code and header["tong_thanh_pham"] == "5.020"


def test_p2_so_truy_van_khong_tang_theo_so_dong(sx):
    order, line = _make_order(sx)
    _ctx, one = selects_during(sx.db, lambda: print_service.build_print_context(sx.db, order))
    for i in range(2, 31):
        sx.db.add(ProductionOrderLine(order_id=order.id, line_no=i, product_id=line.product_id,
                                      product_code=line.product_code, pack_size=100, qty_ordered=D("100")))
    sx.db.commit()
    ctx, many = selects_during(sx.db, lambda: print_service.build_print_context(sx.db, order))
    assert len(ctx["rows"]) == 30 and many == one and many <= 10


def test_p6_danh_sach_hang_can_nhan(sx):
    order, line = _make_order(sx)
    line.qty_produced, line.qty_received = D("5020"), D("3000")
    for no, (kind, mfg) in enumerate(((1, date.today() - timedelta(days=5)), (1, date.today() - timedelta(days=2)),
                                      (4, date.today())), start=1):
        sx.db.add(ProductionReceipt(order_id=order.id, order_line_id=line.id, receipt_no=no, kind=kind,
                                    doc_date=date.today(), qty=D("1"), posted_qty=D("1"), mfg_date=mfg, state=2))
    sx.db.commit()
    c = sx.client_as(coordinator(sx.world, "a2"))
    out = data(c.get(f"{ORDER_URL}/{order.id}/receiving-list?format=json"))
    (item,) = out["items"]
    assert item["cartons"] == "20" and item["loose"] == "20" and item["total"] == "2020"
    assert item["latest_mfg_date"] == (date.today() - timedelta(days=2)).isoformat(), "ngày mới nhất của lần nhập loại 1-3"
    assert [col["label"] for col in out["columns"]] == [col.label for col in print_service.RECEIVING_COLUMNS]
    assert len(out["columns"]) == 10 and out["header"]["so_don"] == order.code

    ws = _sheet(c.get(f"{ORDER_URL}/{order.id}/receiving-list"))
    head = _find_row(ws, "STT")
    assert ws.cell(row=head + 1, column=2).value == "SXA01" and ws.cell(row=head + 1, column=8).value == 2020


def test_p6b_dong_da_nhan_het_khong_in(sx):
    order, line = _make_order(sx)
    line.qty_produced, line.qty_received = D("3000"), D("3000")
    sx.db.commit()
    c = sx.client_as(coordinator(sx.world, "a2"))
    assert data(c.get(f"{ORDER_URL}/{order.id}/receiving-list?format=json"))["items"] == []


def test_dinh_dang_so_in():
    assert print_service._fmt_qty(D("5020")) == "5.020"
    assert print_service._fmt_qty(D("12.500")) == "12,5"
    assert print_service._carton_text(50, D("20"), "Gói") == "50 thùng 20 gói"
    assert print_service._carton_text(50, D("0"), "Gói") == "50 thùng"

"""T37 — màn Tiến độ sản xuất `/api/production-progress` (hop-dong-api 7.4, phiếu kiểm 5.10, 8.4, 8.5). Dữ liệu giả.

a1 Kinh doanh lập yêu cầu (phạm vi của mình), a2 Chuyên viên (đơn phạm vi công ty), b1 người công ty khác.
"""
from datetime import date, timedelta
from decimal import Decimal
from io import BytesIO

from openpyxl import load_workbook

from app.core.production_codes import ProductionOrderStatus
from app.modules.catalog.model import Warehouse
from app.modules.production.model import ProductionOrderLine, ProductionReceipt
from app.modules.stock.model import StockDoc
from san_xuat_factory import client_as, coordinator, data, request_body, sales, selects_during, sx  # noqa: F401
from test_don_hang_san_xuat_lat_c import _approved_request, _create_order, _order

D = Decimal
URL = "/api/production-progress"


def _order_with(sx, qty="5000", who="a2", **kw):
    _rid, line_ids = _approved_request(sx)
    order = _order(sx, _create_order(sx, line_ids, qty, who=who, **kw)["id"])
    line = sx.db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id).one()
    return order, line


def _receipt(sx, order, line, no=1, kind=1, qty="1000", doc_date=None, doc_code=None, cancelled=False, **kw):
    doc_id = None
    if doc_code:
        wh = sx.db.query(Warehouse).first() or Warehouse(code="KTT", name="Kho thử")
        sx.db.add(wh)
        sx.db.flush()
        doc = StockDoc(code=doc_code, doc_type=1, status=2, doc_date=doc_date or date.today(), warehouse_id=wh.id,
                       company_id=order.company_id, source_type=8, source_id=order.id)
        sx.db.add(doc)
        sx.db.flush()
        doc_id = doc.id
    row = ProductionReceipt(order_id=order.id, order_line_id=line.id, receipt_no=no, kind=kind,
                            doc_date=doc_date or date.today(), qty=D(qty), posted_qty=D(qty), state=2,
                            stock_doc_id=doc_id, is_cancelled=cancelled, **kw)
    sx.db.add(row)
    sx.db.commit()
    return row


def test_moi_lan_nhap_mot_dong_dong_chua_nhap_van_co_mot_dong(sx):
    o1, l1 = _order_with(sx)
    _receipt(sx, o1, l1, no=1, qty="1000")
    _receipt(sx, o1, l1, no=2, qty="500")
    removed = _receipt(sx, o1, l1, no=3, qty="9", cancelled=True)
    removed.posted_qty = D("0")                                            # đã gỡ khỏi sổ kho
    sx.db.commit()
    o2, _l2 = _order_with(sx)
    c = sx.client_as(coordinator(sx.world, "a2"))
    out = data(c.get(URL, params={"page_size": 50}))

    assert out["total"] == 3
    by_order = {}
    for row in out["items"]:
        by_order.setdefault(row["order_code"], []).append(row)
    assert sorted(r["receipt_qty"] for r in by_order[o1.code]) == ["1000.000", "500.000"]
    (empty,) = by_order[o2.code]
    assert empty["receipt_id"] is None and empty["stock_doc_code"] == "" and empty["product_code"] == "SXA01"
    first = by_order[o1.code][0]
    assert first["request_code"] and first["processor_name"] == "Nơi gia công một"
    assert first["status_label"] and first["receive_state"] == "none" and first["receive_state_label"] == "Chưa nhận"


def test_loc_ket_hop_va_tong_khop(sx):
    o1, l1 = _order_with(sx)
    _receipt(sx, o1, l1, no=1, qty="1000", doc_date=date(2026, 12, 5), doc_code="PNSX0001")
    _receipt(sx, o1, l1, no=2, qty="700", doc_date=date(2026, 11, 20), doc_code="PNSX0002")
    o2, l2 = _order_with(sx)
    l2.qty_received = D("10")
    sx.db.commit()
    c = sx.client_as(coordinator(sx.world, "a2"))

    def total(**params):
        return data(c.get(URL, params=params))["total"]

    assert total(q="PNSX0002") == 1, "tìm theo số phiếu"
    assert total(q="SXA01") == 3, "tìm theo mã hàng"
    assert total(processor_id=sx.cat.ngc.id) == 3
    assert total(company_id=sx.world.co["B"]) == 0
    assert total(date_field="doc_date", date_from="2026-12-01", date_to="2026-12-31") == 1
    assert total(receive_state="partial") == 1 and total(receive_state="none") == 2
    assert total(status=str(int(o1.status))) == 3
    assert total(status=str(int(ProductionOrderStatus.CANCELLED)) if hasattr(ProductionOrderStatus, "CANCELLED")
                 else "999") == 0
    assert total(q="PNSX0001", receive_state="none", date_field="doc_date", date_from="2026-12-01") == 1


def test_sap_xep_moi_cot_va_phan_trang_khong_lap(sx):
    o1, l1 = _order_with(sx)
    for no, qty in enumerate(("300", "100", "200"), start=1):
        _receipt(sx, o1, l1, no=no, qty=qty)
    c = sx.client_as(coordinator(sx.world, "a2"))
    asc = [r["receipt_qty"] for r in data(c.get(URL, params={"sort": "receipt_qty", "order": "asc"}))["items"]]
    desc = [r["receipt_qty"] for r in data(c.get(URL, params={"sort": "receipt_qty", "order": "desc"}))["items"]]
    assert asc == ["100.000", "200.000", "300.000"] and desc == list(reversed(asc))
    for key in ("order_code", "request_code", "company_name", "brand_name", "processor_name", "owner_name",
                "order_date", "product_code", "product_name", "unit_name", "qty_ordered", "status_label", "sent_date",
                "expected_date", "receipt_kind", "stock_doc_code", "doc_date", "lot_no", "lab_result", "invoice_no",
                "invoice_date", "line_qty_produced", "line_qty_received", "receive_state", "warning", "file_count"):
        assert c.get(URL, params={"sort": key, "order": "asc"}).status_code == 200, key
    pages = [r["receipt_id"] for p in (1, 2, 3)
             for r in data(c.get(URL, params={"page": p, "page_size": 1, "sort": "order_code"}))["items"]]
    assert len(set(pages)) == 3


def test_kinh_doanh_chi_thay_dong_thuoc_yeu_cau_cua_minh(sx):
    mine, _l = _order_with(sx)                      # a1 lập yêu cầu trong _approved_request
    c_sales = sx.client_as(sales(sx.world, "a1"))
    rows = data(c_sales.get(URL))["items"]
    assert [r["order_code"] for r in rows] == [mine.code]
    assert rows[0]["order_id"] is None, "Kinh doanh không mở được đơn: không trả id để màn khỏi hiện liên kết"
    assert data(sx.client_as(coordinator(sx.world, "a2")).get(URL))["items"][0]["order_id"] == mine.id

    sx.world.grant("a3", "production_request", "own", actions=("read",))
    other = sx.client_as(sx.world.actor("a3"))
    assert data(other.get(URL))["total"] == 0, "Kinh doanh khác không thấy yêu cầu của a1"


def test_khong_quyen_thi_403(sx):
    c = sx.client_as(sx.world.actor("b1"))
    assert c.get(URL).status_code == 403
    assert c.get(f"{URL}/export").status_code == 403


def test_so_cau_truy_van_khong_tang_theo_so_dong(sx):
    from app.core.auth import get_perm_profile
    from app.modules.production import progress_query
    from app.modules.user.model import User

    o1, l1 = _order_with(sx)
    user = sx.db.get(User, coordinator(sx.world, "a2").user.id)
    profile = get_perm_profile(sx.db, user)
    filters = {"q": "", "company_id": None, "processor_id": None, "statuses": [], "receive_state": None,
               "date_field": "order_date", "date_from": None, "date_to": None}
    page = {"offset": 0, "limit": 20}
    _r, few = selects_during(sx.db, lambda: progress_query.list_progress(sx.db, user, profile, filters, page, ("", "desc")))
    for no in range(1, 16):
        _receipt(sx, o1, l1, no=no, qty="10")
    out, many = selects_during(sx.db, lambda: progress_query.list_progress(sx.db, user, profile, filters, page, ("", "desc")))
    assert out["total"] == 15 and many == few and many <= 6


def test_xuat_excel_dung_tap_loc_du_27_cot(sx):
    o1, l1 = _order_with(sx)
    _receipt(sx, o1, l1, no=1, qty="1000", lot_no="L1")
    _receipt(sx, o1, l1, no=2, qty="500", lot_no="L2")
    _order_with(sx)
    c = sx.client_as(coordinator(sx.world, "a2"))
    res = c.get(f"{URL}/export", params={"q": o1.code})
    assert res.status_code == 200, res.text[:300]
    ws = load_workbook(BytesIO(res.content)).active
    header = [ws.cell(row=1, column=i).value for i in range(1, 28)]
    assert header[0] == "Mã ĐHSX" and header[-1] == "Hồ sơ CT" and len([h for h in header if h]) == 27
    codes = [ws.cell(row=r, column=1).value for r in range(2, ws.max_row + 1) if ws.cell(row=r, column=1).value]
    assert codes == [o1.code, o1.code], "đúng tập dòng đang lọc, không chỉ trang đang xem"
    qty_col = header.index("SL phiếu") + 1
    assert all(isinstance(ws.cell(row=r, column=qty_col).value, (int, float)) for r in (2, 3)), "ô số là số, cộng được"


def test_lan_bo_ma_phieu_chua_go_van_ra_dong_va_nhan_lab(sx):
    o1, l1 = _order_with(sx)
    _receipt(sx, o1, l1, no=1, qty="100", cancelled=True)                 # bỏ mà phiếu chưa gỡ: posted_qty vẫn 100
    gone = _receipt(sx, o1, l1, no=2, qty="50", cancelled=True)
    gone.posted_qty = D("0")
    _receipt(sx, o1, l1, no=3, qty="10", lab_result=1)                     # có kết quả, chưa ghi ngày gửi
    _receipt(sx, o1, l1, no=4, qty="20", lab_sent_date=date.today())       # đã gửi, chờ kết quả
    sx.db.commit()
    c = sx.client_as(coordinator(sx.world, "a2"))
    rows = {r["receipt_qty"]: r for r in data(c.get(URL, params={"page_size": 50}))["items"]}
    assert set(rows) == {"100.000", "10.000", "20.000"}, "lần bỏ mà còn trong sổ kho vẫn ra; lần đã gỡ xong thì không"
    assert rows["10.000"]["lab_result_label"] == "Đạt" and rows["20.000"]["lab_result_label"] == "Chờ kết quả"


def test_tham_so_sai_bi_chan(sx):
    c = sx.client_as(coordinator(sx.world, "a2"))
    assert c.get(URL, params={"receive_state": "x"}).status_code == 400
    assert c.get(URL, params={"date_field": "x"}).status_code == 400
    assert c.get(URL, params={"page_size": 500}).status_code == 422
    assert data(c.get(URL, params={"date_from": (date.today() + timedelta(days=1)).isoformat()}))["total"] == 0

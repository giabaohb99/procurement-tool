"""Đơn hàng KD theo sổ "Cập nhật dữ liệu Drive đặt hàng KD" — một đơn nhiều dòng hàng (10/12/2026).

Công ty đặt hàng quyết chữ đầu mã đơn (`tab_company.order_letter`, chưa khai thì chữ đầu mã công ty; mã đơn mới không trùng mã YC
của dòng). Mỗi dòng hàng mang các trường của sổ (lưu / xóa được, tên pháp lý theo mã, NCC đề xuất quyết chuyên viên SX phụ
trách); sửa đơn giữ id dòng nên các lần sản xuất của dòng còn nguyên. Cờ *Đơn gấp* tick tay được và tự BẬT (không tự tắt) khi
ngày sẵn kho gần hơn số ngày quy định của một mã. Dòng công thức chọn theo tên pháp lý, KHÔNG lộ mã ruột (bảo mật cấp 2). Đơn chỉ
đặt được mã đã duyệt và đang dùng. Phía sản xuất mới ghi được nội dung bổ sung và các lần sản xuất; xuất Excel cần `export`.
"""
from datetime import date, timedelta
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.modules.catalog.model import ItemGroup
from app.modules.company.model import Company
from app.modules.company.schema import CompanyCreate
from app.modules.employee.model import Employee
from app.modules.finished_bom.model import FinishedBom, FinishedBomLine
from app.modules.product.model import Product
from app.modules.sales_order.core_material import parse_core_name
from app.modules.supplier.model import Supplier
from app.modules.user.model import User
from hdld_factory import client_as  # noqa: F401  (fixture)

DAY = date(2026, 1, 20)


@pytest.fixture
def k(db, seed, cap_quyen, client_as):  # noqa: F811
    aba = Company(code="ABA", name="Cty ABA", order_letter="A", is_active=True)
    icare = Company(code="ICARE", name="Cty iCare", is_active=True)
    drx = Company(code="NPP DR.XANH", name="NPP Dr.Xanh", order_letter="X", is_active=True)
    ngoc = Employee(code="NSU227", full_name="Nhân Viên A", is_active=True)
    db.add_all([aba, icare, drx, ngoc,
                ItemGroup(name="Túi trục", std_days="21", std_days_unavail="21"),
                Product(code="HH4690", name="SẢN PHẨM MẪU 15gr", unit="Túi", legal_name="TENPL 35WG", item_group="Túi trục"),
                Product(code="HH4700", name="SẢN PHẨM MẪU 30gr", unit="Túi", legal_name="TENPL 35WG",
                        item_group="Nhóm chưa khai"),
                Product(code="HH9999", name="Mã đã ngưng", unit="Túi", is_active=False),
                Product(code="BTPM9001", name="BTPM - Thuốc trừ sâu - TENPL 35WG - V1 - Cốm - Trắng ngà", unit="kg"),
                Product(code="BTPM9031", name="BTPM - Thuốc trừ sâu - TENPL 35WG - V2 - Cốm - Xanh lá", unit="kg"),
                Product(code="BTPR9099", name="BTPR - Thuốc trừ bệnh - GENOL 1.2SL - V2 - Nước - Đỏ", unit="kg")])
    db.flush()
    halong = Supplier(code="Hà Long", name="Cty Hà Long", supplier_type="goods", is_active=True,
                      coordinator_employee_id=ngoc.id)
    db.add(halong)
    bom = FinishedBom(fg_code="HH4690")
    db.add(bom)
    db.flush()
    db.add(FinishedBomLine(bom_id=bom.id, line_no=1, material_code="BTPM9001", role=1))
    db.commit()
    me = seed.u_req_id
    cap_quyen(me, "customer", scope="all", read=True, create=True, write=True)
    cap_quyen(me, "sales_order", scope="all", read=True, create=True, write=True, export=True)
    nv = db.query(User).filter_by(email="DEMONV").one()
    cap_quyen(nv.id, "sales_order", scope="all", read=True)
    return SimpleNamespace(c=client_as(db.get(User, me)), nv=client_as(nv), me=me, nv_user=nv, aba=aba.id,
                           icare=icare.id, drx=drx.id, halong=halong.id)


def ok(r):
    assert r.status_code == 200, r.text
    return r.json()["data"]


def err(r, code):
    assert r.status_code == code, r.text
    return r.json()["error"]["message"]


def _customer(k):
    return ok(k.c.post("/api/customers", json={"name": "HKD Khách Mẫu"}))["id"]


def _line(**over):
    return {"product_code": "HH4690", "qty": 6000, "unit_price": 3900, **over}


def _order(k, cust, **over):
    body = {"order_date": DAY.isoformat(), "customer_id": cust, "company_id": k.aba, "lines": [_line()], **over}
    return ok(k.c.post("/api/sales-orders", json=body))


def test_ma_don_theo_chu_cong_ty_dat_hang_va_khong_trung_ma_yc_dong(k):
    cust = _customer(k)
    first = _order(k, cust)
    assert first["code"] == "ATP20012601" and first["company_name"] == "Cty ABA"
    #  Đơn gộp giữ mã YC từng dòng (ATP20012602, 03): đơn mới cùng ngày phải nhảy qua các mã đó.
    _order(k, cust, lines=[_line(line_code="ATP20012602"), _line(line_code="ATP20012603")])
    assert _order(k, cust)["code"] == "ATP20012605"
    icare = _order(k, cust, company_id=k.icare)
    assert icare["code"] == "ITP20012601"
    moved = ok(k.c.patch(f"/api/sales-orders/{icare['id']}", json={"company_id": k.drx}))
    assert moved["code"] == "XTP20012601"
    with pytest.raises(ValidationError):
        CompanyCreate(code="ZZ", name="Cty ZZ", order_letter="x1")


def test_truong_so_dat_hang_theo_tung_dong_va_chuyen_vien_theo_ncc(k):
    so = _order(k, _customer(k), production_due=(DAY + timedelta(days=14)).isoformat(), lines=[
        _line(line_code="ATP20012611", formula_line="Dòng V1", btp_color="Dạng cốm màu trắng ngà", sample_note="1 túi mẫu",
              other_requirements="Đóng tròn thùng", customer_materials="Thùng", extra_packaging="Tem chống giả",
              proposed_supplier_id=k.halong, expected_collect_date="2026-02-20", sellout_date="2026-03-01", stock_qty=120,
              stock_sellout_date="2026-02-10"),
        _line(product_code="HH4700", qty=10, unit_price=1)])
    detail = ok(k.c.get(f"/api/sales-orders/{so['id']}"))
    first, second = detail["lines"]
    assert first["legal_name"] == "TENPL 35WG" and first["customer_materials"] == "Thùng"
    assert first["extra_packaging"] == "Tem chống giả" and first["stock_qty"] == 120
    assert first["proposed_supplier_name"] == "Hà Long" and first["coordinator_name"] == "Nhân Viên A"
    assert second["coordinator_name"] == "" and detail["production_days"] == 14
    #  Sửa đơn: gửi id dòng 1 (đổi dữ liệu), bỏ dòng 2 — dòng 1 giữ id, dòng 2 bị xóa.
    kept = ok(k.c.patch(f"/api/sales-orders/{so['id']}", json={"lines": [
        _line(id=first["id"], expected_collect_date=None, proposed_supplier_id=0)]}))
    assert [x["id"] for x in kept["lines"]] == [first["id"]]
    assert kept["lines"][0]["expected_collect_date"] is None and kept["lines"][0]["coordinator_name"] == ""
    err(k.c.patch(f"/api/sales-orders/{so['id']}", json={"lines": [_line(other_requirements="x" * 1001)]}), 422)
    err(k.c.patch(f"/api/sales-orders/{so['id']}", json={"lines": [_line(id=999999)]}), 422)


def test_don_gap_tick_tay_duoc_va_tu_bat_theo_ma_cham_nhat(k):
    cust = _customer(k)
    #  HH4690 thuộc phân loại Túi trục = 21 ngày: sẵn kho sau 14 ngày là gấp, sau 21 ngày thì không.
    rush = _order(k, cust, production_due=(DAY + timedelta(days=14)).isoformat())
    assert rush["standard_production_days"] == 21 and rush["is_urgent"] is True and rush["schedule_urgent"] is True
    calm = _order(k, cust, production_due=(DAY + timedelta(days=21)).isoformat())
    assert calm["is_urgent"] is False
    assert ok(k.c.patch(f"/api/sales-orders/{calm['id']}", json={"is_urgent": True}))["is_urgent"] is True
    assert ok(k.c.patch(f"/api/sales-orders/{calm['id']}", json={"is_urgent": False}))["is_urgent"] is False
    #  Lịch gấp thì bỏ tick cũng tự bật lại; dời ngày sẵn kho xa ra rồi mới bỏ được.
    assert ok(k.c.patch(f"/api/sales-orders/{rush['id']}", json={"is_urgent": False}))["is_urgent"] is True
    moved = ok(k.c.patch(f"/api/sales-orders/{rush['id']}", json={
        "is_urgent": False, "production_due": (DAY + timedelta(days=30)).isoformat()}))
    assert moved["is_urgent"] is False
    #  Hai mã: lấy mốc dài nhất (21 của HH4690, 15 của HH4700).
    both = _order(k, cust, production_due=(DAY + timedelta(days=18)).isoformat(),
                  lines=[_line(product_code="HH4700", qty=1), _line()])
    assert both["standard_production_days"] == 21 and both["is_urgent"] is True
    assert ok(k.c.get("/api/sales-orders/lead-days", params={"product_code": "HH4690"}))["standard_production_days"] == 21


def test_dong_cong_thuc_theo_ten_phap_ly_khong_lo_ma_ruot(k):
    out = ok(k.c.get("/api/sales-orders/formula-lines", params={"legal_name": "TENPL 35WG", "product_code": "HH4690"}))
    assert out["default_line"] == "Dòng V1"
    assert out["items"] == [
        {"line": "Dòng V1", "btp_color": "Dạng cốm màu trắng ngà", "used_by": ["HH4690"]},
        {"line": "Dòng V2", "btp_color": "Dạng cốm màu xanh lá", "used_by": []},
    ]
    assert "BTPM" not in str(out), "mã ruột là bảo mật cấp 2, kinh doanh không được thấy"
    assert parse_core_name("BTPR - Thuốc trừ bệnh - GENOL 1.2SL - V2 - Nước - Đỏ") == ("Dòng V2", "Nước đỏ")
    assert parse_core_name("[BTPC] - ICARE - Anti Coro - 100ml") == ("", "")
    assert ok(k.c.get("/api/sales-orders/formula-lines", params={"legal_name": ""}))["items"] == []


def test_chi_dat_ma_hang_da_duyet_va_dang_dung(k):
    cust = _customer(k)
    msg = err(k.c.post("/api/sales-orders", json={"order_date": DAY.isoformat(), "customer_id": cust, "company_id": k.aba,
                                                   "lines": [_line(product_code="HH9999", qty=1)]}), 422)
    assert "HH9999" in msg and "chưa được duyệt" in msg
    so = _order(k, cust)
    assert k.c.post(f"/api/sales-orders/{so['id']}/new-item-code", json={}).status_code in (404, 405)


def test_cac_lan_san_xuat_va_noi_dung_bo_sung_chi_phia_san_xuat_ghi(db, k, cap_quyen):
    from app.modules.production_order import service as po_service
    from app.modules.sales_order.model import SalesOrder

    so = _order(k, _customer(k), production_due=(DAY + timedelta(days=14)).isoformat())
    line_id = so["lines"][0]["id"]
    batches = {"batches": [{"ready_date": "2026-02-01", "ready_qty": 4000, "received_date": "2026-02-03",
                            "received_qty": 3990, "note": "Nhận 40 thùng", "warehouse_code": "Dego Cần Thơ",
                            "carrier_code": "Grab", "carrier_name": "Grab", "ship_qty": 2, "ship_unit": "Chuyến",
                            "shipping_unit_price": 500000, "shipping_amount": 1000000, "other_cost": 50000,
                            "invoice_no": "25710", "invoice_date": "2026-02-03", "committed_date": "2026-02-02",
                            "std_days": 14},
                           {"ready_date": "2026-02-05", "ready_qty": 2000}]}
    #  Kinh doanh (không có production_order.write) không ghi được.
    err(k.c.put(f"/api/sales-orders/{so['id']}/lines/{line_id}/batches", json=batches), 403)
    cap_quyen(k.me, "production_order", scope="all", read=True, write=True)
    #  Đơn chưa gửi sản xuất: 404.
    err(k.c.put(f"/api/sales-orders/{so['id']}/lines/{line_id}/batches", json=batches), 404)
    po_service.create_from_sales_order(db, db.get(SalesOrder, so["id"]), SimpleNamespace(id=k.me))
    db.commit()
    out = ok(k.c.put(f"/api/sales-orders/{so['id']}/lines/{line_id}/batches", json=batches))
    got = out["lines"][0]["batches"]
    assert [(b["batch_no"], b["ready_qty"], b["received_qty"]) for b in got] == [(1, 4000, 3990), (2, 2000, 0)]
    assert got[0]["shipping_amount"] == 1000000 and got[0]["invoice_no"] == "25710" and got[0]["std_days"] == 14
    assert got[0]["updated_by_name"] and got[0]["updated_at"]
    #  Kinh doanh (không có production_order.read) chỉ thấy phần tiến độ, không thấy vận chuyển / chi phí / hóa đơn.
    seen_by_sales = ok(k.nv.get(f"/api/sales-orders/{so['id']}"))["lines"][0]["batches"][0]
    assert seen_by_sales["received_qty"] == 3990 and seen_by_sales["committed_date"] == "2026-02-02"
    assert not {"shipping_amount", "other_cost", "invoice_no", "carrier_name", "warehouse_code"} & set(seen_by_sales)
    #  Ghi lại theo id: lần 1 giữ id (phiếu giao đính kèm không mất), lần 2 bị bỏ.
    kept_batch = ok(k.c.put(f"/api/sales-orders/{so['id']}/lines/{line_id}/batches", json={"batches": [
        {**batches["batches"][0], "id": got[0]["id"], "received_qty": 4000}]}))["lines"][0]["batches"]
    assert [(b["id"], b["received_qty"]) for b in kept_batch] == [(got[0]["id"], 4000)]
    ok(k.c.put(f"/api/sales-orders/{so['id']}/lines/{line_id}/batches", json=batches))
    too_much = {"batches": [{"ready_qty": 10, "received_qty": 11}]}
    assert "lớn hơn" in err(k.c.put(f"/api/sales-orders/{so['id']}/lines/{line_id}/batches", json=too_much), 422)
    note = ok(k.c.put(f"/api/sales-orders/{so['id']}/lines/{line_id}/production-note",
                      json={"production_note": "Bổ sung file nhãn"}))
    assert note["lines"][0]["production_note"] == "Bổ sung file nhãn"
    #  Sửa đơn giữ id dòng: các lần sản xuất còn nguyên.
    kept = ok(k.c.patch(f"/api/sales-orders/{so['id']}", json={"lines": [_line(id=line_id, qty=6100)]}))
    assert len(kept["lines"][0]["batches"]) == 2
    err(k.c.put(f"/api/sales-orders/{so['id']}/lines/999999/batches", json=batches), 404)


def test_xuat_excel_can_quyen(k):
    _order(k, _customer(k), lines=[_line(line_code="ATP20012690")])
    r = k.c.get("/api/sales-orders/export/xlsx")
    assert r.status_code == 200 and r.headers["content-type"].startswith(
        "application/vnd.openxmlformats-officedocument.spreadsheetml")
    err(k.nv.get("/api/sales-orders/export/xlsx"), 403)

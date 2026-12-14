"""Chuỗi Đơn hàng CRM → điều phối sản xuất gia công (kế hoạch doc/plans/261207, P8 → P15).

Một đơn đi trọn: khách hàng → đơn hàng (tiền tính ở máy chủ, TBP duyệt trong hạn mức) → gửi yêu cầu sản xuất → đơn sản xuất
`ITP…` (bảng kiểm 7 nhóm, QLSX xác nhận chọn NCC) → kế hoạch NVL (thiếu thì lập YCMH nháp) → lệnh gia công (chụp định mức) →
phiếu chuyển vật tư sang kho NCC (TBP duyệt, ghi sổ) → gửi NCC (cờ đủ vật tư) → NCC báo có hàng (trừ vật tư theo định mức, dung
sai) → KCS → nhập kho thành phẩm (đạt vào tồn thực tế, lỗi vào tồn lỗi) → lệnh, đơn sản xuất, đơn CRM hoàn thành.
"""
import sys
from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from app.core.production_codes import (OutsourceOrderStatus as OS, ProductionRequestStatus as PR, ProductionStatus,
                                       SalesOrderStatus as SS)
from app.modules.catalog.model import Warehouse
from app.modules.company.model import Company
from app.modules.department.model import Department
from app.modules.inventory.model import Inventory
from app.modules.packaging_cost.model import PackagingBom, PackagingBomPart
from app.modules.product.model import Product
from app.modules.sales_order.model import SalesApprovalLimit
from app.modules.stock_doc.model import StockTxnType
from app.modules.supplier.model import Supplier
from app.modules.user.model import User
from hdld_factory import client_as  # noqa: F401  (fixture)

TODAY = date.today()
FG = "HH0001"
MATS = {"CHAI01": 1, "NAP01": 2, "NHAN01": 3, "THUNG01": 5}   # mã vật tư → PackagingRole


@pytest.fixture
def k(db, seed, cap_quyen, client_as):  # noqa: F811
    sys.path.insert(0, "scripts")
    from nap_loai_giao_dich_kho import TYPES

    for i, (code, name, d, b, g, flags, scope, desc, *_src) in enumerate(TYPES, start=1):
        db.add(StockTxnType(code=code, name=name, direction=int(d), bucket=int(b), txn_group=int(g), item_scope=scope,
                            description=desc, sort_order=i, is_active=True, **flags))
    ida = Company(code="IDA", name="Cty IDA", is_active=True)
    sup = Supplier(code="HALONG", name="NCC Hà Long")
    db.add_all([ida, sup, Warehouse(code="KHOTONG", name="Kho tổng"), Warehouse(code="NCCHL", name="Kho tại Hà Long"),
                Product(code=FG, name="Thuốc A 500ml", unit="Chai"),
                *[Product(code=c, name=f"Vật tư {c}", unit="Cái") for c in MATS]])
    db.flush()
    bom = PackagingBom(fg_code=FG, fg_name="Thuốc A 500ml", carton_qty=24)
    db.add(bom)
    db.flush()
    db.add_all([PackagingBomPart(bom_id=bom.id, part_type=role, part_code=code) for code, role in MATS.items()])
    db.get(Department, seed.dept_id).manager_id = seed.emp_tp_id
    db.commit()
    me = seed.u_req_id
    #  Điều phối sản xuất (10/12/2026): người lập chạy trọn hai bước duyệt và bấm được cả bảy nhóm kiểm (vai trò Quản trị).
    from app.modules.role.model import Role
    from app.modules.user.model import UserRole

    admin_role = db.query(Role).filter(Role.code == "admin").first() or Role(code="admin", name="Quản trị hệ thống")
    db.add(admin_role)
    db.flush()
    db.add(UserRole(user_id=me, role_id=admin_role.id))
    cap_quyen(me, "production_dispatch", scope="all", read=True, write=True, approve=True)
    for entity, acts in {"customer": dict(read=True, create=True, write=True, delete=True),
                         "sales_order": dict(read=True, create=True, write=True, cancel=True),
                         "production_order": dict(read=True, write=True, approve=True, cancel=True),
                         "outsource_order": dict(read=True, create=True, write=True, cancel=True),
                         "qc_inspection": dict(read=True, create=True, write=True, approve=True),
                         "stock_doc": dict(read=True, create=True, write=True, cancel=True),
                         "inventory": dict(read=True), "purchase_request": dict(read=True, create=True),
                         "production_price": dict(read=True)}.items():
        cap_quyen(me, entity, scope="all", **acts)
    tp = db.query(User).filter_by(email="DEMOTP").one()
    cap_quyen(tp.id, "sales_order", scope="all", read=True, approve=True)
    cap_quyen(tp.id, "stock_doc", scope="all", read=True, approve=True)
    nv = db.query(User).filter_by(email="DEMONV").one()
    cap_quyen(nv.id, "production_order", scope="all", read=True)
    return SimpleNamespace(c=client_as(db.get(User, me)), boss=client_as(tp), boss_id=tp.id, nv=client_as(nv),
                           ida=ida.id, sup=sup.id, t={t.code: t.id for t in db.query(StockTxnType)}, seed=seed)


def ok(r):
    assert r.status_code == 200, r.text
    return r.json()["data"]


def err(r, code):
    assert r.status_code == code, r.text
    return r.json()["error"]["message"]


def _stock_doc(k, type_code, lines, **over):
    d = ok(k.c.post("/api/stock-docs", json={"doc_date": TODAY.isoformat(), "txn_type_id": k.t[type_code],
                                             "company_id": k.ida, "approver_user_id": k.boss_id, "lines": lines, **over}))
    return d


def _run_doc(k, doc_id):
    ok(k.c.post(f"/api/stock-docs/{doc_id}/submit"))
    ok(k.boss.post(f"/api/stock-docs/{doc_id}/approve"))
    return k.c.post(f"/api/stock-docs/{doc_id}/post")


def _inv(db, code, wh, company):
    db.expire_all()
    return db.query(Inventory).filter_by(company_id=company, warehouse_code=wh, product_code=code).first()


def _order(k, **over):
    cust = ok(k.c.post("/api/customers", json={"name": "Đại lý Bảo Nguyên", "tax_code": "0312345678", "payment_days": 30,
                                               "contacts": [{"name": "Chị Lan", "is_primary": True}],
                                               "addresses": [{"address": "12 Lê Lợi, Q1", "is_default": True}]}))
    body = {"order_date": TODAY.isoformat(), "customer_id": cust["id"], "company_id": k.ida, "payment_term": 2,
            "payment_days": 30, "production_due": (TODAY + timedelta(days=20)).isoformat(),
            "lines": [{"product_code": FG, "qty": 100, "unit_price": 50000, "discount_pct": 10, "vat_pct": 8}], **over}
    return cust, ok(k.c.post("/api/sales-orders", json=body))


def test_khach_hang_trung_ma_so_thue_va_noi_bo(k):
    cust = ok(k.c.post("/api/customers", json={"name": "Chuỗi ABC", "tax_code": "0101"}))
    assert cust["code"].startswith("KH") and cust["owner_user_id"] == k.seed.u_req_id
    assert "Mã số thuế 0101" in err(k.c.post("/api/customers", json={"name": "Khác", "tax_code": "0101"}), 409)
    warn = ok(k.c.post("/api/customers", json={"name": "chuỗi abc"}))["warnings"]
    assert any("Trùng tên" in w for w in warn)
    assert "công ty" in err(k.c.post("/api/customers", json={"name": "IDA nội bộ", "customer_group": 4}), 422)
    ok(k.c.post("/api/customers", json={"name": "IDA nội bộ", "customer_group": 4, "internal_company_id": k.ida}))


def test_don_hang_tinh_tien_duyet_han_muc_va_gui_san_xuat(db, k):
    cust, so = _order(k)
    #  100 × 50.000 = 5.000.000; CK 10% = 500.000; thuế 8% trên 4.500.000 = 360.000; thành tiền 4.860.000.
    assert so["amount"] == 4860000 and so["discount_amount"] == 500000 and so["vat_amount"] == 360000
    assert so["approver_user_id"] == k.boss_id and so["contact_name"] == "Chị Lan"
    assert so["payment_due"] == (TODAY + timedelta(days=30)).isoformat()
    assert "chưa được duyệt" in err(k.c.post(f"/api/sales-orders/{so['id']}/request-production"), 400)
    #  Hạn mức người duyệt 1.000.000 thì không trình được.
    db.add(SalesApprovalLimit(user_id=k.boss_id, max_amount=1000000))
    db.commit()
    assert "vượt hạn mức" in err(k.c.post(f"/api/sales-orders/{so['id']}/submit"), 422)
    db.query(SalesApprovalLimit).delete()
    db.commit()
    ok(k.c.post(f"/api/sales-orders/{so['id']}/submit"))
    assert k.c.post(f"/api/sales-orders/{so['id']}/approve").status_code == 403   # người lập đã chọn TP
    assert ok(k.boss.post(f"/api/sales-orders/{so['id']}/approve"))["status"] == SS.APPROVED
    so = ok(k.c.post(f"/api/sales-orders/{so['id']}/request-production"))
    assert so["production_request_status"] == PR.UNCONFIRMED and so["production_order_id"]
    #  Thu hồi khi chưa xác nhận → về Chưa gửi; gửi lại được.
    so = ok(k.c.post(f"/api/sales-orders/{so['id']}/withdraw-production"))
    assert so["production_request_status"] == PR.NOT_SENT
    so = ok(k.c.post(f"/api/sales-orders/{so['id']}/request-production"))
    po = ok(k.c.get(f"/api/production-orders/{so['production_order_id']}"))
    assert po["code"].startswith(f"ITP{date.today():%d%m%y}") and po["lines"][0]["qty_needed"] == 102   # 100 + 2 mẫu
    assert po["lines"][0]["unit_price"] == 50000                       # có production_price
    assert "unit_price" not in ok(k.nv.get(f"/api/production-orders/{po['id']}"))["lines"][0]   # không có thì không thấy giá



def test_ma_don_hang_theo_so_dat_hang_va_don_san_xuat_dung_lai_ma(db, k):
    """Mã đơn = chữ đầu mã công ty + TP + ddmmyy ngày đặt + stt (khuôn ATP20012605, 09/12/2026); đơn sản xuất mang lại mã đó."""
    from app.modules.production_order.model import ProductionOrder

    day = date(2026, 1, 20)
    _, first = _order(k, order_date=day.isoformat())

    def again_same_day():
        return ok(k.c.post("/api/sales-orders", json={
            "order_date": day.isoformat(), "customer_id": first["customer_id"], "company_id": k.ida, "payment_term": 2,
            "lines": [{"product_code": FG, "qty": 1, "unit_price": 1000, "discount_pct": 0, "vat_pct": 0}]}))

    second = again_same_day()
    assert (first["code"], second["code"]) == ("ITP20012601", "ITP20012602")
    #  Đơn sản xuất cũ đã giữ số 03 của ngày đó (mã theo ngày tiếp nhận) thì đơn hàng mới nhảy qua, không cấp trùng.
    db.add(ProductionOrder(code="ITP20012603", sales_order_code="DH26999"))
    db.commit()
    third = again_same_day()
    assert third["code"] == "ITP20012604"
    #  Đơn nháp đổi ngày đặt thì cấp lại mã cho khớp ngày; sửa chỗ khác thì giữ mã.
    moved = ok(k.c.patch(f"/api/sales-orders/{second['id']}", json={"order_date": "2026-01-21"}))
    assert moved["code"] == "ITP21012601"
    assert ok(k.c.patch(f"/api/sales-orders/{moved['id']}", json={"description": "Ghi chú"}))["code"] == "ITP21012601"
    #  Gửi sản xuất: đơn sản xuất dùng đúng mã đơn hàng; thu hồi rồi gửi lại thì mã đó đã dùng, cấp mã mới.
    ok(k.c.post(f"/api/sales-orders/{first['id']}/submit"))
    ok(k.boss.post(f"/api/sales-orders/{first['id']}/approve"))
    so = ok(k.c.post(f"/api/sales-orders/{first['id']}/request-production"))
    assert ok(k.c.get(f"/api/production-orders/{so['production_order_id']}"))["code"] == "ITP20012601"
    ok(k.c.post(f"/api/sales-orders/{first['id']}/withdraw-production"))
    so = ok(k.c.post(f"/api/sales-orders/{first['id']}/request-production"))
    again = ok(k.c.get(f"/api/production-orders/{so['production_order_id']}"))
    assert again["code"] != "ITP20012601" and again["code"].startswith(f"ITP{date.today():%d%m%y}")
    assert again["sales_order_code"] == "ITP20012601"

def _confirmed(k, db):
    _, so = _order(k)
    ok(k.c.post(f"/api/sales-orders/{so['id']}/submit"))
    ok(k.boss.post(f"/api/sales-orders/{so['id']}/approve"))
    so = ok(k.c.post(f"/api/sales-orders/{so['id']}/request-production"))
    po_id = so["production_order_id"]
    #  Điều phối sản xuất (một vòng, 11/12/2026): TBP sản xuất duyệt và giao chuyên viên trước khi các bên kiểm (người lập giữ đủ
    #  quyền + vai trò).
    line_id = ok(k.c.get(f"/api/production-orders/{po_id}"))["lines"][0]["id"]
    ok(k.c.post(f"/api/production-orders/{po_id}/dispatch/approve", json={
        "assignments": [{"line_id": line_id, "coordinator_employee_id": k.seed.emp_tp_id}]}))
    assert "còn nhóm chưa Duyệt" in err(k.c.post(f"/api/production-orders/{po_id}/confirm", json={"supplier_id": k.sup}), 409)
    assert "phải ghi lý do" in err(k.c.put(f"/api/production-orders/{po_id}/checks/1", json={"status": 3}), 422)
    for g in range(1, 8):
        ok(k.c.put(f"/api/production-orders/{po_id}/checks/{g}", json={"status": 2, "note": "ok"}))
    po = ok(k.c.post(f"/api/production-orders/{po_id}/confirm", json={"supplier_id": k.sup}))
    assert po["supplier_id"] == k.sup and po["ready"]
    so = ok(k.c.get(f"/api/sales-orders/{so['id']}"))
    assert so["production_request_status"] == PR.CONFIRMED and so["status"] == SS.IN_PROGRESS
    assert "chưa xác nhận" in err(k.c.post(f"/api/sales-orders/{so['id']}/withdraw-production"), 409)
    return so, po


def test_ke_hoach_nvl_thieu_thi_lap_ycmh(db, k):
    so, po = _confirmed(k, db)
    #  Có 50 chai ở kho tổng: cần 102 → thiếu 52.
    assert _run_doc(k, _stock_doc(k, "NHAP_KHAC", [{"product_code": "CHAI01", "qty": 50, "unit_price": 3000}],
                                  to_warehouse_code="KHOTONG")["id"]).status_code == 200
    plan = ok(k.c.get(f"/api/production-orders/{po['id']}/materials"))
    rows = {r["material_code"]: r for r in plan["rows"]}
    assert rows["CHAI01"]["required"] == 102 and rows["CHAI01"]["available"] == 50 and rows["CHAI01"]["shortage"] == 52
    assert rows["THUNG01"]["required"] == pytest.approx(4.25)      # 102 / 24 thùng
    res = ok(k.c.post(f"/api/production-orders/{po['id']}/purchase-requests",
                      json={"items": [{"material_code": "CHAI01", "qty": 52}]}))
    assert res["pr_code"].startswith("PYC")
    rows = {r["material_code"]: r for r in ok(k.c.get(f"/api/production-orders/{po['id']}/materials"))["rows"]}
    assert rows["CHAI01"]["requested"] == 52 and rows["CHAI01"]["suggest_buy"] == 0
    assert rows["CHAI01"]["purchase_tracking"][0]["pr_status"] == "draft"
    assert "không nằm trong nhu cầu" in err(k.c.post(f"/api/production-orders/{po['id']}/purchase-requests",
                                                     json={"items": [{"material_code": "LA", "qty": 1}]}), 422)


def test_tron_chuoi_lenh_gia_cong_den_nhap_kho(db, k):
    so, po = _confirmed(k, db)
    ok(k.c.put(f"/api/production-orders/supplier-profiles/{k.sup}",
               json={"warehouse_code": "NCCHL", "require_materials_before_send": True, "tolerance_pct": 5}))
    _run_doc(k, _stock_doc(k, "NHAP_KHAC", [{"product_code": c, "qty": 200, "unit_price": 1000} for c in MATS],
                           to_warehouse_code="KHOTONG")["id"])
    line = po["lines"][0]
    assert "chỉ còn 102" in err(k.c.post("/api/outsource-orders", json={"production_order_line_id": line["id"],
                                                                      "qty": 200}), 422)
    lgc = ok(k.c.post("/api/outsource-orders", json={"production_order_line_id": line["id"], "qty": 102}))
    mats = {m["material_code"]: m for m in lgc["materials"]}
    assert mats["CHAI01"]["qty_required"] == 102 and mats["THUNG01"]["qty_required"] == 5   # 4,25 thùng làm tròn lên
    assert lgc["supplier_warehouse_code"] == "NCCHL"
    #  NCC đòi đủ vật tư mới gửi đơn.
    assert "đủ vật tư" in err(k.c.post(f"/api/outsource-orders/{lgc['id']}/send"), 409)
    tr = ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/transfer",
                     json={"from_warehouse_code": "KHOTONG", "approver_user_id": k.boss_id}))
    assert {m["qty_requested"] for m in tr["materials"]} == {102, 5}
    assert _run_doc(k, tr["stock_doc_id"]).status_code == 200
    lgc = ok(k.c.get(f"/api/outsource-orders/{lgc['id']}"))
    assert lgc["materials_ready"] and _inv(db, "CHAI01", "NCCHL", k.ida).qty == 102
    #  Hàng đang giữ cho lệnh: phiếu xuất khác ở kho NCC bị chặn lúc ghi sổ.
    x = _stock_doc(k, "XUAT_KHAC", [{"product_code": "CHAI01", "qty": 10}], from_warehouse_code="NCCHL")
    assert "đang giữ cho sản xuất" in err(_run_doc(k, x["id"]), 409)
    ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/send"))
    lgc = ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/progress",
                      json={"expected_date": (TODAY + timedelta(days=10)).isoformat()}))
    assert lgc["status"] == OS.IN_PRODUCTION
    #  Lần 1: 60 chai → trừ 60 chai, 2,5 thùng tại kho NCC.
    lgc = ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/receipts",
                      json={"report_date": TODAY.isoformat(), "qty": 60, "lot_no": "L01"}))
    assert lgc["status"] == OS.READY and lgc["qty_produced"] == 60
    assert float(_inv(db, "CHAI01", "NCCHL", k.ida).qty) == 42 and float(_inv(db, "THUNG01", "NCCHL", k.ida).qty) == 2.5
    assert ok(k.c.get(f"/api/sales-orders/{so['id']}"))["lines"][0]["qty_produced"] == 60
    #  Vượt dung sai (60 + 60 > 102 × 1,05) phải bấm nhận dư.
    assert "vượt dung sai" in err(k.c.post(f"/api/outsource-orders/{lgc['id']}/receipts",
                                           json={"report_date": TODAY.isoformat(), "qty": 60}), 409)
    lgc = ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/receipts",
                      json={"report_date": TODAY.isoformat(), "qty": 42, "lot_no": "L02"}))
    r1, r2 = lgc["receipts"]
    #  Cổng KCS: chưa có phiếu KCS thì chưa nhập kho.
    assert "KCS" in err(k.c.post(f"/api/qc-requests/receipts/{r1['id']}/stock-in", json={"warehouse_code": "KHOTONG"}), 409)
    req = ok(k.c.post("/api/qc-requests", json={"receipt_id": r1["id"], "kind": 1}))
    assert req["qty_requested"] == 60
    assert "vượt SL thực nhận" in err(k.c.post(f"/api/qc-requests/{req['id']}/inspections", json={
        "inspected_at": TODAY.isoformat(), "qty_received": 60, "qty_passed": 59, "qty_failed": 2}), 422)
    req = ok(k.c.post(f"/api/qc-requests/{req['id']}/inspections", json={
        "inspected_at": TODAY.isoformat(), "qty_received": 60, "qty_passed": 58, "qty_failed": 2, "complete": True}))
    assert req["status"] == 3 and req["inspections"][0]["conclusion"] == 2   # có lỗi → Không đạt, nhưng vẫn nhập phần đạt
    res = ok(k.c.post(f"/api/qc-requests/receipts/{r1['id']}/stock-in", json={"warehouse_code": "KHOTONG"}))
    assert res["qty_stocked"] == 58 and res["qty_defect"] == 2
    fg = _inv(db, FG, "KHOTONG", k.ida)
    assert float(fg.qty) == 58 and float(fg.qty_defect) == 2
    assert "đã nhập kho" in err(k.c.post(f"/api/qc-requests/receipts/{r1['id']}/stock-in",
                                         json={"warehouse_code": "KHOTONG"}), 400)
    req2 = ok(k.c.post("/api/qc-requests", json={"receipt_id": r2["id"]}))
    ok(k.c.post(f"/api/qc-requests/{req2['id']}/inspections", json={
        "inspected_at": TODAY.isoformat(), "qty_received": 42, "qty_passed": 42, "complete": True}))
    ok(k.c.post(f"/api/qc-requests/receipts/{r2['id']}/stock-in", json={"warehouse_code": "KHOTONG"}))
    lgc = ok(k.c.get(f"/api/outsource-orders/{lgc['id']}"))
    assert lgc["status"] == OS.DONE and lgc["qty_stocked"] == 100            # 100 ≥ 102 × 0,95
    po = ok(k.c.post(f"/api/production-orders/{po['id']}/all-orders-created", json={"value": True}))
    assert po["production_status"] == ProductionStatus.DONE
    so = ok(k.c.get(f"/api/sales-orders/{so['id']}"))
    assert so["status"] == SS.COMPLETED and so["lines"][0]["qty_stocked"] == 100


def test_huy_lenh_da_gui_can_ncc_dong_y_va_tu_choi_khi_da_co_lenh(db, k):
    so, po = _confirmed(k, db)
    lgc = ok(k.c.post("/api/outsource-orders", json={"production_order_line_id": po["lines"][0]["id"], "qty": 50,
                                                      "supplier_warehouse_code": "NCCHL"}))
    assert "đã có lệnh gia công" in err(k.c.post(f"/api/production-orders/{po['id']}/reject",
                                                 json={"reason": "không làm"}), 409)
    ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/send"))
    assert "NCC chấp nhận hủy" in err(k.c.post(f"/api/outsource-orders/{lgc['id']}/cancel",
                                               json={"reason": "KD hủy"}), 409)
    assert ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/cancel",
                       json={"reason": "KD hủy", "supplier_accepted": True}))["status"] == OS.CANCELLED
    po = ok(k.c.post(f"/api/production-orders/{po['id']}/cancel", json={"reason": "KD hủy đơn"}))
    assert po["confirm_status"] == 4
    so = ok(k.c.get(f"/api/sales-orders/{so['id']}"))
    assert so["production_request_status"] == PR.CANCELLED and "KD hủy đơn" in so["production_reject_reason"]


def test_vat_tu_ncc_tu_lo_khong_con_phai_chuyen(db, k):
    """Dòng BTP do NCC tự lo (đơn mẫu ATP09112601, 08/12/2026) không được hiện "còn phải chuyển" như vật tư công ty cấp."""
    from decimal import Decimal

    from app.core.production_codes import SupplySource
    from app.modules.outsource_order.model import OutsourceOrderMaterial

    _, po = _confirmed(k, db)
    lgc = ok(k.c.post("/api/outsource-orders", json={"production_order_line_id": po["lines"][0]["id"], "qty": 102,
                                                      "supplier_warehouse_code": "NCCHL"}))
    db.add(OutsourceOrderMaterial(order_id=lgc["id"], material_code="BTP01", material_name="BTP ruột", unit="Kg",
                                  role="BTP ruột", qty_per_unit=Decimal("0.015"), supply_source=int(SupplySource.SUPPLIER),
                                  qty_required=Decimal("1.53"), created_by=1, updated_by=1))
    db.commit()
    mats = {m["material_code"]: m for m in ok(k.c.get(f"/api/outsource-orders/{lgc['id']}"))["materials"]}
    assert mats["BTP01"]["qty_remaining_transfer"] == 0
    assert mats["CHAI01"]["qty_remaining_transfer"] == 102


def test_tru_theo_thung_chan_cong_don_qua_cac_lan_bao(db, k):
    """NCC bật Trừ theo thùng chẵn (08/12/2026): thùng 1/24 trừ số thùng chẵn của TỔNG đã làm, phần lẻ dồn sang lần sau."""
    _, po = _confirmed(k, db)
    ok(k.c.put(f"/api/production-orders/supplier-profiles/{k.sup}",
               json={"warehouse_code": "NCCHL", "consume_whole_packs": True, "require_materials_before_send": False}))
    assert ok(k.c.get(f"/api/production-orders/supplier-profiles/{k.sup}"))["consume_whole_packs"] is True
    _run_doc(k, _stock_doc(k, "NHAP_KHAC", [{"product_code": c, "qty": 200, "unit_price": 1000} for c in MATS],
                           to_warehouse_code="KHOTONG")["id"])
    lgc = ok(k.c.post("/api/outsource-orders", json={"production_order_line_id": po["lines"][0]["id"], "qty": 102}))
    tr = ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/transfer",
                     json={"from_warehouse_code": "KHOTONG", "approver_user_id": k.boss_id}))
    _run_doc(k, tr["stock_doc_id"])
    ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/send"))

    def consumed(code):
        mats = {m["material_code"]: m for m in ok(k.c.get(f"/api/outsource-orders/{lgc['id']}"))["materials"]}
        return mats[code]["qty_consumed"]

    ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/receipts", json={"report_date": TODAY.isoformat(), "qty": 30}))
    assert consumed("THUNG01") == 1 and consumed("CHAI01") == 30          # 30 / 24 = 1 thùng chẵn, chai vẫn theo tỷ lệ
    ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/receipts", json={"report_date": TODAY.isoformat(), "qty": 20}))
    assert consumed("THUNG01") == 2                                        # tổng 50 → 2 thùng, lần này trừ thêm 1
    ok(k.c.post(f"/api/outsource-orders/{lgc['id']}/receipts", json={"report_date": TODAY.isoformat(), "qty": 10}))
    assert consumed("THUNG01") == 2 and float(_inv(db, "THUNG01", "NCCHL", k.ida).qty) == 3   # tổng 60 → vẫn 2 thùng

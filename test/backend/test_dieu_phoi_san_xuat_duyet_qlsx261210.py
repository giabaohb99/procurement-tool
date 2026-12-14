"""Điều phối sản xuất: một vòng duyệt (TBP sản xuất duyệt, Admin SX duyệt thay), tự gán chuyên viên theo bảng phân công, các bên
kiểm QT5–QT9, sổ điều phối theo dòng, ba bảng Tiến độ sản xuất / Tiến độ gia công / Quản lý nhập kho (migration `qlsx261210b`,
`qlsx261211b`; người chủ chốt một vòng duyệt 11/12/2026).

Dựng trên fixture `k` của bài chuỗi đơn hàng → điều phối (`test_don_hang_dieu_phoi_qlsx261207.py`): người lập (TESTREQ) là
Kinh doanh và giữ vai trò Quản trị (chạy được mọi nhóm, như C-06); DEMOTP duyệt đơn hàng và làm Admin sản xuất (duyệt thay);
BACKUP01 làm Trưởng bộ phận sản xuất; DEMONV giữ vai trò Pháp lý sản xuất và là chuyên viên phân công của NCC gia công.
"""
from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from app.core.production_codes import (CheckStatus, ProductionCheckGroup as G, ProductionDispatchStatus as D,
                                       ProductionRequestStatus as PR)
from app.modules.role.model import Role
from app.modules.user.model import User, UserRole
from hdld_factory import client_as  # noqa: F401  (fixture)
from test_don_hang_dieu_phoi_qlsx261207 import _order, err, k, ok  # noqa: F401  (k là fixture)


def _give_role(db, user_id: int, code: str) -> None:
    from app.core.auth import perm_cache_clear

    role = db.query(Role).filter(Role.code == code).first()
    if role is None:
        role = Role(code=code, name=code)
        db.add(role)
        db.flush()
    db.add(UserRole(user_id=user_id, role_id=role.id))
    db.flush()
    perm_cache_clear(user_id)


@pytest.fixture
def f(db, k, cap_quyen, client_as):  # noqa: F811
    admin = db.query(User).filter_by(email="DEMOTP").one()
    manager = db.query(User).filter_by(email="BACKUP01").one()
    legal = db.query(User).filter_by(email="DEMONV").one()
    cap_quyen(admin.id, "production_dispatch", scope="all", read=True, write=True)
    cap_quyen(admin.id, "production_order", scope="all", read=True, write=True)
    cap_quyen(manager.id, "production_dispatch", scope="all", read=True, approve=True)
    cap_quyen(manager.id, "production_order", scope="all", read=True, write=True, approve=True)
    cap_quyen(legal.id, "production_dispatch", scope="all", read=True)
    cap_quyen(legal.id, "production_order", scope="all", read=True)
    _give_role(db, legal.id, "prod_legal")
    _give_role(db, manager.id, "prod_manager")
    db.commit()
    c = SimpleNamespace(admin=client_as(admin), manager=client_as(manager), legal=client_as(legal), legal_id=legal.id)
    #  Bảng phân công: NCC gia công của fixture → DEMONV (TBP sản xuất lưu; chép sang CVSX phụ trách của NCC).
    ok(c.manager.put(f"/api/production/coordinator-assignments/{k.sup}", json={"employee_id": k.seed.emp_nstm_id}))
    return c


_CUSTOMER: dict = {}


def _sent(k):
    """Đơn hàng một dòng NCC gia công của fixture, đã duyệt và gửi sản xuất. Khách tạo một lần mỗi bài (mã số thuế không trùng)."""
    line = [{"product_code": "HH0001", "qty": 100, "unit_price": 50000, "discount_pct": 0, "vat_pct": 8,
             "proposed_supplier_id": k.sup}]
    key = id(k)
    if key not in _CUSTOMER:
        cust, so = _order(k, lines=line)
        _CUSTOMER[key] = cust["id"]
    else:
        so = ok(k.c.post("/api/sales-orders", json={
            "order_date": date.today().isoformat(), "customer_id": _CUSTOMER[key], "company_id": k.ida, "payment_term": 2,
            "payment_days": 30, "production_due": (date.today() + timedelta(days=20)).isoformat(), "lines": line}))
    ok(k.c.post(f"/api/sales-orders/{so['id']}/submit"))
    ok(k.boss.post(f"/api/sales-orders/{so['id']}/approve"))
    so = ok(k.c.post(f"/api/sales-orders/{so['id']}/request-production"))
    return so, ok(k.c.get(f"/api/production-orders/{so['production_order_id']}"))


def test_bang_phan_cong_va_tu_gan_khi_nhan_don(db, k, f):
    from app.modules.supplier.model import Supplier

    rows = ok(f.legal.get("/api/production/coordinator-assignments"))
    row = next(r for r in rows["items"] if r["supplier_id"] == k.sup)
    #  Phòng phụ trách bỏ trống = phòng của người chính; CVSX phụ trách của NCC chép theo.
    assert row["employee_name"] == "NSTM Chính" and row["department_id"] == k.seed.dept_id
    assert db.get(Supplier, k.sup).coordinator_employee_id == k.seed.emp_nstm_id
    #  Pháp lý chỉ xem, không sửa; người dự phòng trùng người chính bị chặn.
    assert f.legal.put(f"/api/production/coordinator-assignments/{k.sup}",
                       json={"employee_id": k.seed.emp_tp_id}).status_code == 403
    assert "khác người chính" in err(f.admin.put(f"/api/production/coordinator-assignments/{k.sup}", json={
        "employee_id": k.seed.emp_nstm_id, "backup_employee_id": k.seed.emp_nstm_id}), 422)
    _, po = _sent(k)
    assert po["dispatch_status"] == D.PENDING_APPROVAL and po["dispatch_status_label"] == "Chờ TBP sản xuất duyệt"
    line = po["lines"][0]
    assert line["actual_supplier_id"] == k.sup and line["coordinator_employee_id"] == k.seed.emp_nstm_id
    #  Người chính nghỉ thì lấy người dự phòng.
    from app.modules.employee.model import Employee

    ok(f.manager.put(f"/api/production/coordinator-assignments/{k.sup}", json={
        "employee_id": k.seed.emp_nstm_id, "backup_employee_id": k.seed.emp_tp_id}))
    db.get(Employee, k.seed.emp_nstm_id).is_active = False
    db.commit()
    _, po2 = _sent(k)
    assert po2["lines"][0]["coordinator_employee_id"] == k.seed.emp_tp_id
    ok(f.manager.delete(f"/api/production/coordinator-assignments/{k.sup}"))
    assert ok(f.manager.post("/api/production/coordinator-assignments/auto"))["created"]   # dựng lại từ CVSX của NCC


def test_mot_vong_duyet_tbp_va_admin_duyet_thay(k, f):
    _, po = _sent(k)
    url = f"/api/production-orders/{po['id']}/dispatch"
    line = po["lines"][0]
    #  Đơn chưa duyệt: bảng kiểm và sổ điều phối khóa; mẫu Lab vẫn sửa được.
    assert "chưa duyệt điều phối" in err(f.legal.put(f"/api/production-orders/{po['id']}/checks/{int(G.LEGAL)}",
                                                     json={"status": 2}), 409)
    assert "chưa duyệt điều phối" in err(k.c.patch(f"/api/production-orders/{po['id']}/lines/{line['id']}",
                                                   json={"stage": 3}), 409)
    ok(k.c.patch(f"/api/production-orders/{po['id']}/lines/{line['id']}", json={"qty_sample": 2}))
    #  Pháp lý không có quyền duyệt; Admin SX duyệt thay được.
    assert f.legal.post(f"{url}/approve", json={}).status_code == 403
    po = ok(f.admin.post(f"{url}/approve", json={"note": "Duyệt thay chị Ngân"}))
    assert po["dispatch_status"] == D.ASSIGNED and po["approved_on_behalf"] is True
    assert po["manager_note"] == "Duyệt thay chị Ngân" and po["coordinator_names"] == ["NSTM Chính"]
    assert "không duyệt được nữa" in err(f.manager.post(f"{url}/approve", json={}), 409)
    #  Đổi chuyên viên sau khi duyệt: TBP hoặc Admin SX; Pháp lý thì không.
    po = ok(f.manager.put(f"{url}/coordinators", json={
        "assignments": [{"line_id": line["id"], "coordinator_employee_id": k.seed.emp_tp_id}]}))
    assert po["lines"][0]["coordinator_name"] == "Trưởng Phòng"
    assert f.legal.put(f"{url}/coordinators", json={"assignments": [
        {"line_id": line["id"], "coordinator_employee_id": k.seed.emp_tp_id}]}).status_code == 403
    #  TBP duyệt thì không phải duyệt thay.
    _, po = _sent(k)
    po = ok(f.manager.post(f"/api/production-orders/{po['id']}/dispatch/approve", json={}))
    assert po["approved_on_behalf"] is False and po["manager_approved_by_name"]


def test_yeu_cau_chinh_sua_gui_lai_va_huy_bo(k, f):
    so, po = _sent(k)
    url = f"/api/production-orders/{po['id']}/dispatch"
    assert f.admin.post(f"{url}/return", json={"reason": "  "}).status_code == 422
    assert f.legal.post(f"{url}/return", json={"reason": "Thiếu"}).status_code == 403
    received_at = po["received_at"]
    po = ok(f.manager.post(f"{url}/return", json={"reason": "Thiếu dòng công thức"}))
    assert po["dispatch_status"] == D.RETURNED and po["return_reason"] == "Thiếu dòng công thức"
    sale = ok(k.c.get(f"/api/sales-orders/{so['id']}"))
    assert sale["production_request_status"] == PR.UNCONFIRMED
    assert sale["production_reject_reason"] == "Sản xuất yêu cầu chỉnh sửa: Thiếu dòng công thức"
    assert f.manager.post(f"{url}/resubmit", json={"note": "x"}).status_code == 403
    assert ok(k.c.post(f"{url}/resubmit", json={"note": "Đã bổ sung trên Zalo"}))["dispatch_status"] == D.PENDING_APPROVAL
    po = ok(k.c.get(f"/api/production-orders/{po['id']}"))
    #  Gửi lại không tính lại mốc Lưu ý / Trễ.
    assert po["received_at"] == received_at and po["resubmit_note"] == "Đã bổ sung trên Zalo"
    assert ok(k.c.get(f"/api/sales-orders/{so['id']}"))["production_reject_reason"] == ""
    po = ok(f.admin.post(f"{url}/reject", json={"reason": "Mã đang sự cố"}))
    assert po["confirm_status_label"] == "Từ chối"
    sale = ok(k.c.get(f"/api/sales-orders/{so['id']}"))
    assert sale["production_request_status"] == PR.REJECTED and sale["production_reject_reason"] == "Mã đang sự cố"


def _assigned(k, f):
    so, po = _sent(k)
    return so, ok(f.manager.post(f"/api/production-orders/{po['id']}/dispatch/approve", json={}))


def test_moi_ben_chi_duyet_nhom_cua_minh_va_du_dieu_kien_gui_ncc(db, k, f):
    _, po = _assigned(k, f)
    base = f"/api/production-orders/{po['id']}/checks"
    flags = {c["check_group"]: c["can_edit"] for c in ok(f.legal.get(f"/api/production-orders/{po['id']}"))["checks"]}
    assert flags == {int(g): g == G.LEGAL for g in G}
    checks = po["checks"]
    assert [c["check_group"] for c in checks][:2] == [int(G.LEGAL), int(G.INCIDENT)]
    assert checks[0]["process"] == "QT5 Pháp lý sản xuất"
    assert "do Điều phối NL/BTP duyệt" in err(f.legal.put(f"{base}/{int(G.NL_BTP)}", json={"status": 2}), 403)
    #  Admin SX có production_order.write nhưng không phải bên kiểm nào.
    assert f.admin.put(f"{base}/{int(G.LEGAL)}", json={"status": 2}).status_code == 403
    done = ok(f.legal.put(f"{base}/{int(G.LEGAL)}", json={"status": 2, "note": "Giấy ĐK còn hạn"}))
    legal = next(c for c in done["checks"] if c["check_group"] == G.LEGAL)
    assert legal["status"] == CheckStatus.PASSED and legal["checked_by_name"] and legal["checked_at"]
    assert done["eligible_to_send"] is False
    for code in ("prod_incident", "prod_nl_btp", "prod_vtbb", "prod_cost", "prod_data_admin"):
        _give_role(db, db.query(User).filter_by(email="BACKUP01").one().id, code)
    db.commit()
    for g in G:
        if g != G.LEGAL:
            ok(f.manager.put(f"{base}/{int(g)}", json={"status": 2}))
    po = ok(f.manager.get(f"/api/production-orders/{po['id']}"))
    assert po["ready"] and po["eligible_to_send"]
    assert ok(f.manager.post(f"/api/production-orders/{po['id']}/confirm", json={"supplier_id": k.sup}))["confirm_status"] == 2


def test_so_dieu_phoi_va_ba_bang_theo_doi(db, k, f):
    so, po = _assigned(k, f)
    line = po["lines"][0]
    body = {"stage": 3, "materials_ready_date": "2026-12-12", "qty_materials_ready": 80, "supplier_ready_date": "2026-12-20",
            "plan_note": "Thiếu nhãn, chờ in", "invoice_status": 2, "qty_sent_to_supplier": 102,
            "receive_plan_date": "2026-12-22", "receive_vehicle": "51C-123.45 anh Tài", "lot_no": "L01",
            "lot_date": "2026-12-19", "stock_out_no": "PXK-01", "btp_source": 3, "coordinator_note": "Gọi NCC 2 ngày/lần"}
    po = ok(k.c.patch(f"/api/production-orders/{po['id']}/lines/{line['id']}", json=body))
    got = po["lines"][0]
    assert got["stage_label"] == "Đã gửi đơn NCC" and got["btp_source_label"] == "BTP NCC"
    assert k.c.patch(f"/api/production-orders/{po['id']}/lines/{line['id']}",
                     json={"lot_no": "x" * 101}).status_code == 422
    ok(k.c.put(f"/api/sales-orders/{so['id']}/lines/{line['sales_order_line_id']}/batches", json={"batches": [
        {"ready_date": "2026-12-19", "ready_qty": 60, "received_date": "2026-12-22", "received_qty": 40,
         "warehouse_code": "KHOTONG", "carrier_name": "Xe Dego", "shipping_amount": 150000},
        {"ready_date": "2026-12-21", "ready_qty": 30, "committed_date": "2026-01-02"}]}))
    got = ok(k.c.get(f"/api/production-orders/{po['id']}"))["lines"][0]
    assert (got["qty_ready_total"], got["qty_received_total"]) == (90, 40)
    assert got["qty_ready_not_received"] == 50 and got["qty_not_produced"] == 12
    #  Các lần trả kèm id và đủ cột để ghi lại theo id.
    assert got["batches"][0]["id"] and got["batches"][0]["warehouse_code"] == "KHOTONG"
    #  Tiến độ sản xuất chỉ có đơn đã xác nhận: chưa xác nhận thì trống.
    assert ok(k.c.get("/api/production/progress"))["total"] == 0
    from app.modules.production_order.model import ProductionOrder

    db.get(ProductionOrder, po["id"]).confirm_status = 2
    db.commit()
    progress = ok(k.c.get("/api/production/progress", params={"sort_by": "order_code"}))["items"]
    assert [r["line_id"] for r in progress] == [line["id"]] and progress[0]["qty_ready_total"] == 90
    assert ok(k.c.get("/api/production/progress", params={"mine": 1}))["total"] == 0
    assert ok(f.legal.get("/api/production/progress", params={"mine": 1}))["total"] == 1   # DEMONV là chuyên viên
    #  Tiến độ gia công: mỗi lần một dòng; lọc lần chưa nhận đủ.
    batches = ok(k.c.get("/api/production/batches", params={"sort_by": "ready_date"}))["items"]
    assert [b["batch_no"] for b in batches] == [1, 2] and batches[0]["carrier_name"] == "Xe Dego"
    assert batches[1]["late_committed_days"] > 0
    assert ok(k.c.get("/api/production/batches", params={"state": "pending"}))["total"] == 2
    assert ok(k.c.get("/api/production/batches", params={"from": "2026-12-20"}))["total"] == 1
    #  Quản lý nhập kho: tổng theo dòng và chi tiết có đủ các lần.
    rows = ok(k.c.get("/api/production/stock-in", params={"state": "open"}))["items"]
    assert rows[0]["qty_at_supplier"] == 50 and rows[0]["warehouses"] == ["KHOTONG"] and rows[0]["shipping_total"] == 150000
    detail = ok(k.c.get(f"/api/production/stock-in/{line['id']}"))
    assert len(detail["batches"]) == 2 and detail["sales_unit_price"] == 50000 and detail["sales_qty"] == 100
    assert detail["sales_unit_price"] is not None
    assert ok(f.legal.get(f"/api/production/stock-in/{line['id']}"))["sales_unit_price"] is None   # không có giá

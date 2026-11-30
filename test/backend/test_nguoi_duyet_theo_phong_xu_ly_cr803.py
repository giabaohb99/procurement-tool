"""duoc-CR-803 lượt 7 — ô "Trưởng phòng phê duyệt" của YCMH đã lưu đổi theo Phòng xử lý đang chọn trên form.

Ca kiểm thử trên dev 30/11/2026 (PYC30112603): đổi Phòng xử lý Dego Organic → Sản xuất - Thu mua, danh sách người
duyệt vẫn là của phòng cũ (hỏi theo dữ liệu đã lưu), chọn anh Khôi (chỉ duyệt Dego Organic) rồi Lưu; tải lại thì ô hiện
số id 27 vì người đó không còn trong danh sách. Nay: danh sách tính theo ô đang sửa; Gửi duyệt chặn người không duyệt được.
"""
from types import SimpleNamespace

import pytest
from fastapi import BackgroundTasks, HTTPException

from app.modules.department.model import Department
from app.modules.purchase_request import controller as pr_ctl
from app.modules.purchase_request import service as pr_service
from app.modules.purchase_request.model import PurchaseRequest, PurchaseRequestItem


@pytest.fixture
def world(db, seed, cap_quyen, monkeypatch):
    """Hai phòng xử lý; người duyệt A thuộc phòng 1, người duyệt B thuộc phòng 2, cùng bậc phạm vi `dept`."""
    monkeypatch.setattr(pr_ctl, "trigger_notification", lambda **kw: None)
    cap_quyen(1, "purchase_request", scope="all", read=True, write=True, approve=True)
    from app.modules.employee.model import Employee
    from app.modules.user.model import User
    d1 = Department(name="Phòng XL một", code="XL1", company_id=seed.company_id, is_active=True)
    d2 = Department(name="Phòng XL hai", code="XL2", company_id=seed.company_id, is_active=True)
    db.add_all([d1, d2])
    db.flush()
    people = {}
    for key, dept in (("a", d1), ("b", d2)):
        emp = Employee(code=f"NV-{key}", full_name=f"Người duyệt {key.upper()}", department_id=dept.id,
                       company_id=seed.company_id)
        db.add(emp)
        db.flush()
        user = User(email=f"{key}@x.vn", employee_id=emp.id, is_active=True)
        db.add(user)
        db.flush()
        #  Bậc `dept` tính cả phòng được nhờ xử lý (`handler_dept_id`, bao-CR-414).
        cap_quyen(user.id, "purchase_request", scope="dept", read=True, approve=True)
        people[key] = emp
    pr = PurchaseRequest(code="PYC-NGD", company_id=seed.company_id, requester="Người YC", status="draft",
                         department="Phòng Test", handler_dept_id=d1.id, approver_employee_id=people["a"].id,
                         created_by=seed.u_req_id, updated_by=seed.u_req_id)
    db.add(pr)
    db.flush()
    db.add(PurchaseRequestItem(pr_id=pr.id, product_code="SP01", product_name="SP01", qty=1, unit="cái", price=1,
                               created_by=seed.u_req_id, updated_by=seed.u_req_id))
    db.commit()
    return SimpleNamespace(pr=pr, d1=d1, d2=d2, a=people["a"], b=people["b"])


def _ids(resp):
    import json
    return {c["employee_id"] for c in json.loads(resp.body)["data"]["items"]}


ADMIN = SimpleNamespace(id=1)


def test_candidates_follow_the_handler_dept_being_edited(db, world, monkeypatch):
    monkeypatch.setattr(pr_ctl, "_in_scope", lambda db, pid, user, action: db.get(PurchaseRequest, pid))
    saved = _ids(pr_ctl.approver_candidates_(world.pr.id, db=db, user=ADMIN))
    edited = _ids(pr_ctl.approver_candidates_(world.pr.id, handler_dept_id=world.d2.id, db=db, user=ADMIN))
    assert world.a.id in saved and world.b.id not in saved
    assert world.b.id in edited and world.a.id not in edited
    #  Chỉ tính thử — dữ liệu đã lưu không đổi.
    db.expire_all()
    assert db.get(PurchaseRequest, world.pr.id).handler_dept_id == world.d1.id


def test_submit_blocks_an_approver_who_cannot_approve_the_new_handler_dept(db, world, monkeypatch):
    monkeypatch.setattr(pr_ctl, "_ensure_submit_owner", lambda *a, **kw: None, raising=False)
    monkeypatch.setattr(pr_service, "ensure_submit_ready", lambda *a, **kw: None)
    pr = db.get(PurchaseRequest, world.pr.id)
    pr.handler_dept_id = world.d2.id   # đổi phòng, giữ người duyệt A của phòng cũ
    db.commit()
    with pytest.raises(HTTPException) as error:
        pr_ctl.submit_pr(pr.id, BackgroundTasks(), db=db, user=ADMIN)
    assert error.value.status_code == 400 and "không duyệt được" in error.value.detail

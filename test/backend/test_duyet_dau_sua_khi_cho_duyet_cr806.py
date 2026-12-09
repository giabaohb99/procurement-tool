"""Duyệt dấu — người yêu cầu sửa phiếu đang Chờ duyệt (duoc-CR-806).

Ca gốc: phiếu DD872 trên deverp, Nhân sự gửi duyệt xong thấy sai mà không sửa được.
Luật: chỉ người yêu cầu, chỉ khi chưa ai duyệt, lưu xong là trình duyệt lại từ đầu.
"""
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.modules.approval import action_service, instance_service
from app.modules.approval.flow_model import (APPROVER_EMPLOYEE, SKIP_NONE,
                                             ApprovalFlow, ApprovalNode,
                                             ApprovalSwitch)
from app.modules.approval.instance_model import (INSTANCE_RUNNING,
                                                 INSTANCE_WITHDRAWN,
                                                 TASK_PENDING, ApprovalInstance)
from app.modules.attachment.model import FileLink
from app.modules.employee.model import Employee
from app.modules.seal_request import approval_bridge as bridge
from app.modules.seal_request import model as m
from app.modules.seal_request.pending_edit import can_edit_pending
from app.modules.seal_request.schema import SealRequestCreate, SealRequestUpdate
from app.modules.seal_request.service import (create_seal_request,
                                              submit_seal_request,
                                              update_seal_request)
from app.modules.user.model import User


def _account(db, code: str) -> tuple[Employee, User]:
    emp = Employee(code=code, full_name=f"Người {code}", email=f"{code}@dego.vn",
                   department_id=7, company_id=3, is_active=True)
    db.add(emp)
    db.flush()
    user = User(email=f"{code.lower()}@dego.vn", password_hash="x",
                employee_id=emp.id, is_active=True)
    db.add(user)
    db.flush()
    return emp, user


def _two_step_flow(db, first_emp_id: int, second_emp_id: int) -> None:
    db.add(ApprovalSwitch(entity="seal_request", is_enabled=True))
    flow = ApprovalFlow(entity="seal_request", code="DD-2", name="Hai bước", is_active=True)
    db.add(flow)
    db.flush()
    for seq, emp_id in ((1, first_emp_id), (2, second_emp_id)):
        db.add(ApprovalNode(flow_id=flow.id, seq=seq, name=f"Bước {seq}",
                            approver_kind=APPROVER_EMPLOYEE, approver_ref=str(emp_id),
                            skip_duplicate=SKIP_NONE))
    db.commit()


def _submitted(db, requester: User, approver_user_id: int = 500):
    req = create_seal_request(
        db, SealRequestCreate(purpose="HĐ 20261205", company_ids=[3],
                              first_approver_id=approver_user_id),
        requester, submit=False)
    db.add(FileLink(file_id=1, entity="seal_request", entity_id=req.id, doc_type="signed_doc"))
    db.flush()
    submit_seal_request(db, req, requester)
    return req


@pytest.fixture()
def people(db):
    _, requester = _account(db, "NSU235")
    approver1, approver1_user = _account(db, "TP01")
    approver2, _ = _account(db, "PL01")
    return SimpleNamespace(requester=requester, a1=approver1, a1_user=approver1_user,
                           a2=approver2)


# ── Đường duyệt nhiều bước ────────────────────────────────────────────────────

def test_requester_edits_pending_and_flow_restarts(db, people):
    _two_step_flow(db, people.a1.id, people.a2.id)
    req = _submitted(db, people.requester)
    old = bridge.running_instance(db, req.id)
    assert old is not None and req.status == m.SEAL_PENDING

    update_seal_request(db, req, SealRequestUpdate(purpose="HĐ 20261205 bản sửa"),
                        people.requester, submit=False)

    db.refresh(req)
    db.refresh(old)
    assert req.status == m.SEAL_PENDING
    assert req.purpose == "HĐ 20261205 bản sửa"
    assert old.status == INSTANCE_WITHDRAWN
    new = bridge.running_instance(db, req.id)
    assert new is not None and new.id != old.id and new.status == INSTANCE_RUNNING
    #  Phiên mới mở lại từ chặng 1, giao lại đúng người duyệt chặng 1.
    pending = [t for t in instance_service.tasks_of_instance(db, new.id)
               if t.status == TASK_PENDING]
    assert [t.assignee_employee_id for t in pending] == [people.a1.id]


def test_cannot_edit_after_first_step_approved(db, people):
    _two_step_flow(db, people.a1.id, people.a2.id)
    req = _submitted(db, people.requester)
    instance = bridge.running_instance(db, req.id)
    action_service.approve(db, instance, people.a1.id, people.a1_user.id,
                           bridge.entity_context(req))
    db.refresh(req)
    assert req.status == m.SEAL_PENDING  # còn chặng 2

    assert can_edit_pending(db, req, people.requester) is False
    with pytest.raises(HTTPException) as exc:
        update_seal_request(db, req, SealRequestUpdate(purpose="Đổi sau khi đã ký"),
                            people.requester, submit=False)
    assert exc.value.status_code == 400
    db.rollback()
    db.refresh(req)
    assert req.purpose == "HĐ 20261205"


def test_other_user_cannot_edit_pending(db, people):
    _two_step_flow(db, people.a1.id, people.a2.id)
    req = _submitted(db, people.requester)
    assert can_edit_pending(db, req, people.a1_user) is False
    with pytest.raises(HTTPException) as exc:
        update_seal_request(db, req, SealRequestUpdate(purpose="Người duyệt tự sửa"),
                            people.a1_user, submit=False)
    assert exc.value.status_code == 403


def test_invalid_edit_keeps_running_instance(db, people):
    """Bỏ hết công ty → kiểm gửi duyệt hỏng TRƯỚC khi rút phiên: phiên cũ còn nguyên."""
    _two_step_flow(db, people.a1.id, people.a2.id)
    req = _submitted(db, people.requester)
    old = bridge.running_instance(db, req.id)
    with pytest.raises(HTTPException) as exc:
        update_seal_request(db, req, SealRequestUpdate(company_ids=[]),
                            people.requester, submit=False)
    assert exc.value.status_code == 400
    db.rollback()
    db.refresh(old)
    assert old.status == INSTANCE_RUNNING
    assert db.query(ApprovalInstance).filter(
        ApprovalInstance.entity == "seal_request",
        ApprovalInstance.entity_id == req.id).count() == 1


# ── Đường duyệt một bước cũ (cờ tắt) ──────────────────────────────────────────

def test_legacy_path_edit_pending_stays_pending(db, people):
    req = _submitted(db, people.requester)
    assert bridge.running_instance(db, req.id) is None
    assert can_edit_pending(db, req, people.requester) is True

    update_seal_request(db, req, SealRequestUpdate(first_approver_id=people.a1_user.id),
                        people.requester, submit=False)
    db.refresh(req)
    assert req.status == m.SEAL_PENDING
    assert req.first_approver_id == people.a1_user.id


@pytest.mark.parametrize("status", [m.SEAL_APPROVED, m.SEAL_COMPLETED, m.SEAL_REJECTED,
                                    m.SEAL_CANCELLED])
def test_closed_statuses_still_locked(db, people, status):
    req = _submitted(db, people.requester)
    req.status = status
    db.flush()
    assert can_edit_pending(db, req, people.requester) is False
    with pytest.raises(HTTPException) as exc:
        update_seal_request(db, req, SealRequestUpdate(purpose="x"),
                            people.requester, submit=False)
    assert exc.value.status_code == 400


# ── Hai ca lủng tìm ra khi rà mã ──────────────────────────────────────────────

def test_requester_edits_when_someone_else_submitted(db, people):
    """Người có quyền ghi rộng bấm Gửi duyệt HỘ: phiên ghi người trình là họ, không
    phải người yêu cầu. Trước bản vá cờ nói "sửa được" mà lưu ra 403 của `withdraw`."""
    _two_step_flow(db, people.a1.id, people.a2.id)
    _, helper = _account(db, "HC01")
    req = create_seal_request(
        db, SealRequestCreate(purpose="HĐ gửi hộ", company_ids=[3], first_approver_id=500),
        people.requester, submit=False)
    db.add(FileLink(file_id=1, entity="seal_request", entity_id=req.id, doc_type="signed_doc"))
    db.flush()
    submit_seal_request(db, req, helper)
    old = bridge.running_instance(db, req.id)
    assert old.started_by_employee_id != people.requester.employee_id

    assert can_edit_pending(db, req, people.requester) is True
    update_seal_request(db, req, SealRequestUpdate(purpose="HĐ gửi hộ đã sửa"),
                        people.requester, submit=False)
    db.refresh(old)
    assert old.status == INSTANCE_WITHDRAWN
    assert bridge.running_instance(db, req.id) is not None
    assert req.status == m.SEAL_PENDING


def test_flow_without_steps_blocks_before_withdraw(db, people):
    """Luồng khớp nội dung mới chưa khai bước: phải chặn TRƯỚC khi rút phiên cũ, không
    thì phiếu đứng Chờ duyệt không có phiên và nút duyệt một bước mở lại."""
    _two_step_flow(db, people.a1.id, people.a2.id)
    req = _submitted(db, people.requester)
    old = bridge.running_instance(db, req.id)
    db.query(ApprovalNode).delete()
    db.commit()

    with pytest.raises(HTTPException) as exc:
        update_seal_request(db, req, SealRequestUpdate(purpose="Đổi"),
                            people.requester, submit=False)
    assert exc.value.status_code == 400
    db.rollback()
    db.refresh(old)
    assert old.status == INSTANCE_RUNNING


# ── Lượt 2: người yêu cầu tự hủy phiếu ────────────────────────────────────────

from app.modules.seal_request.requester_cancel import can_cancel, cancel_by_requester  # noqa: E402


def test_requester_cancels_pending_and_flow_is_withdrawn(db, people):
    _two_step_flow(db, people.a1.id, people.a2.id)
    req = _submitted(db, people.requester)
    old = bridge.running_instance(db, req.id)
    assert can_cancel(db, req, people.requester) is True

    cancel_by_requester(db, req, people.requester, "Không cần đóng dấu nữa")
    db.refresh(old)
    assert req.status == m.SEAL_CANCELLED
    assert old.status == INSTANCE_WITHDRAWN
    #  Không còn việc treo nào cho người duyệt.
    assert not [t for t in instance_service.tasks_of_instance(db, old.id)
                if t.status == TASK_PENDING]
    assert bridge.running_instance(db, req.id) is None


def test_cancel_requires_reason(db, people):
    req = _submitted(db, people.requester)
    with pytest.raises(HTTPException) as exc:
        cancel_by_requester(db, req, people.requester, "   ")
    assert exc.value.status_code == 400
    assert req.status == m.SEAL_PENDING


def test_cancel_blocked_after_someone_approved(db, people):
    _two_step_flow(db, people.a1.id, people.a2.id)
    req = _submitted(db, people.requester)
    instance = bridge.running_instance(db, req.id)
    action_service.approve(db, instance, people.a1.id, people.a1_user.id,
                           bridge.entity_context(req))
    assert can_cancel(db, req, people.requester) is False
    with pytest.raises(HTTPException) as exc:
        cancel_by_requester(db, req, people.requester, "Đổi ý")
    assert exc.value.status_code == 400


def test_only_requester_can_cancel(db, people):
    req = _submitted(db, people.requester)
    assert can_cancel(db, req, people.a1_user) is False
    with pytest.raises(HTTPException) as exc:
        cancel_by_requester(db, req, people.a1_user, "Hủy hộ")
    assert exc.value.status_code == 403


@pytest.mark.parametrize("status", [m.SEAL_DRAFT, m.SEAL_RETURNED])
def test_requester_cancels_draft_and_returned(db, people, status):
    req = _submitted(db, people.requester)
    req.status = status
    db.flush()
    cancel_by_requester(db, req, people.requester, "Không dùng nữa")
    assert req.status == m.SEAL_CANCELLED


@pytest.mark.parametrize("status", [m.SEAL_APPROVED, m.SEAL_COMPLETED, m.SEAL_REJECTED,
                                    m.SEAL_CANCELLED])
def test_closed_statuses_cannot_be_cancelled(db, people, status):
    req = _submitted(db, people.requester)
    req.status = status
    db.flush()
    assert can_cancel(db, req, people.requester) is False
    with pytest.raises(HTTPException) as exc:
        cancel_by_requester(db, req, people.requester, "x")
    assert exc.value.status_code == 400


# ── Lượt 3: lý do Từ chối / Yêu cầu chỉnh sửa tối thiểu 10 ký tự ──────────────

from app.modules.seal_request.schema import ReasonIn  # noqa: E402
from app.modules.seal_request.service import reject_seal, return_seal  # noqa: E402


@pytest.mark.parametrize("action", [return_seal, reject_seal])
@pytest.mark.parametrize("reason", ["", "   ", "Thiếu ký", "  123456789  "])
def test_decision_reason_shorter_than_10_is_rejected(db, people, action, reason):
    """Khoảng trắng hai đầu không được tính — "  123456789  " chỉ có 9 ký tự."""
    req = _submitted(db, people.requester)
    with pytest.raises(HTTPException) as exc:
        action(db, req, ReasonIn(reason=reason), people.a1_user)
    assert exc.value.status_code == 400
    assert req.status == m.SEAL_PENDING


@pytest.mark.parametrize("action, status", [(return_seal, m.SEAL_RETURNED),
                                            (reject_seal, m.SEAL_REJECTED)])
def test_decision_reason_of_exactly_10_passes(db, people, action, status):
    req = _submitted(db, people.requester)
    action(db, req, ReasonIn(reason="1234567890"), people.a1_user)
    assert req.status == status


# ── Xóa phiếu phải dọn phiên duyệt (lộ ra khi chạy e2e: việc treo trong hộp người duyệt) ──

def test_delete_removes_pending_approval_tasks(db, people, monkeypatch):
    from app.modules.approval.instance_model import ApprovalTask
    from app.modules.seal_request import controller

    _two_step_flow(db, people.a1.id, people.a2.id)
    req = _submitted(db, people.requester)
    instance_id = bridge.running_instance(db, req.id).id
    assert db.query(ApprovalTask).filter(ApprovalTask.instance_id == instance_id,
                                         ApprovalTask.status == TASK_PENDING).count() == 1

    monkeypatch.setattr(controller, "_scoped_or_404", lambda db_, rid, user, action: req)
    monkeypatch.setattr(controller, "audit_record", lambda *a, **k: None)
    controller.delete_seal_request(req.id, db=db, user=people.requester)

    assert req.is_deleted is True
    assert bridge.running_instance(db, req.id) is None
    assert db.query(ApprovalTask).filter(ApprovalTask.instance_id == instance_id).count() == 0


# ── Lượt 4: thẻ Tiến trình đi đủ các chặng của luồng + tên văn thư ─────────────

def _clerk(db, company_id: int, *, is_head=False, code="VT01"):
    from app.modules.seal_clerk.model import CLERK_ACTIVE, SealClerk

    emp, user = _account(db, code)
    db.add(SealClerk(employee_id=emp.id, company_id=company_id, is_head=is_head,
                     status=CLERK_ACTIVE))
    db.flush()
    return emp


def test_detail_lists_every_flow_step_with_who_and_state(db, people):
    from app.modules.seal_request.service import serialize_seal_request

    _two_step_flow(db, people.a1.id, people.a2.id)
    req = _submitted(db, people.requester)
    instance = bridge.running_instance(db, req.id)
    action_service.approve(db, instance, people.a1.id, people.a1_user.id,
                           bridge.entity_context(req))

    steps = serialize_seal_request(db, req)["approval_steps"]
    assert [(s["seq"], s["name"], s["state"]) for s in steps] == [
        (1, "Bước 1", "done"), (2, "Bước 2", "current")]
    assert steps[0]["assignee_names"] == [people.a1.full_name] and steps[0]["decided_at"]
    assert steps[1]["assignee_names"] == [people.a2.full_name] and steps[1]["decided_at"] == ""


def test_detail_names_the_clerk_who_will_stamp(db, people):
    from app.modules.seal_request.service import serialize_seal_request

    clerk = _clerk(db, 3)
    _clerk(db, 9, code="VT09")  # văn thư công ty khác — không được ghi tên
    req = _submitted(db, people.requester)  # phiếu một công ty (id 3)
    out = serialize_seal_request(db, req)
    assert out["stamp_clerk_names"] == [clerk.full_name]
    assert out["approval_steps"] == []  # đường một bước: không có chặng luồng


def test_no_clerk_assigned_gives_empty_names(db, people):
    from app.modules.seal_request.service import serialize_seal_request

    req = _submitted(db, people.requester)
    assert serialize_seal_request(db, req)["stamp_clerk_names"] == []


def test_any_of_step_signed_by_one_person_counts_as_done(db, people):
    """Ca thật DD869 trên deverp: chặng Pháp lý giao HAI người, một người ký là đủ. Ký xong
    thì việc của người kia bị hủy, `steps_service` kết luận chặng "cancelled" — thẻ Tiến
    trình vẽ chặng đó như chưa ai duyệt."""
    from app.modules.seal_request.service import serialize_seal_request

    other_legal, _ = _account(db, "PL02")
    db.add(ApprovalSwitch(entity="seal_request", is_enabled=True))
    flow = ApprovalFlow(entity="seal_request", code="DD-ANY", name="Một người là đủ", is_active=True)
    db.add(flow)
    db.flush()
    db.add(ApprovalNode(flow_id=flow.id, seq=1, name="Trưởng bộ phận",
                        approver_kind=APPROVER_EMPLOYEE, approver_ref=str(people.a1.id),
                        skip_duplicate=SKIP_NONE))
    db.add(ApprovalNode(flow_id=flow.id, seq=2, name="Pháp lý kiểm tra",
                        approver_kind=APPROVER_EMPLOYEE,
                        approver_ref=f"{people.a2.id},{other_legal.id}",
                        skip_duplicate=SKIP_NONE))
    db.commit()
    req = _submitted(db, people.requester)
    instance = bridge.running_instance(db, req.id)
    action_service.approve(db, instance, people.a1.id, people.a1_user.id, bridge.entity_context(req))
    action_service.approve(db, instance, people.a2.id, 0, bridge.entity_context(req))
    db.refresh(req)
    assert req.status == m.SEAL_APPROVED

    steps = serialize_seal_request(db, req)["approval_steps"]
    assert [(s["name"], s["state"], s["assignee_names"]) for s in steps] == [
        ("Trưởng bộ phận", "done", [people.a1.full_name]),
        ("Pháp lý kiểm tra", "done", [people.a2.full_name]),
    ]
    assert steps[1]["decided_at"]

"""Phân hệ Duyệt — `action_service.close_by_source` (bao-CR-810 phase-02 mục 12.4) và chặn trả lại theo loại chứng từ (G15).

Đóng phiên vì chứng từ gốc đã đổi: không đòi người trình, cho cả khi đã có người ký, trạng thái Đã rút, một dòng dấu vết rút,
không gọi hook; phiên đã kết thúc thì không làm gì.
"""
import pytest
from fastapi import HTTPException

from app.modules.approval import action_service, entity_hooks, instance_service
from app.modules.approval.flow_model import APPROVER_EMPLOYEE, SKIP_NONE, ApprovalFlow, ApprovalNode
from app.modules.approval.instance_model import (ACTION_WITHDRAW, INSTANCE_APPROVED, INSTANCE_RUNNING, INSTANCE_WITHDRAWN,
                                                 TASK_APPROVED, TASK_CANCELLED, ApprovalAction, ApprovalTask)
from app.modules.employee.model import Employee

ENTITY = "thu_dong_phien"
CALLS: list[str] = []


@pytest.fixture(autouse=True)
def _hooks(monkeypatch):
    """Loại chứng từ giả chỉ sống trong bài của tệp này. Trước 21/12 tệp đăng ký lúc nạp (cấp tệp) vào sổ hook toàn cục, không
    gỡ: chạy `-n 3` chung cả bộ thì loại giả không có hàm kiểm quyền đọc lọt sang `test_pham_vi_luat_bat_bien.py::test_bb1`
    cùng tiến trình và làm bài đó đỏ. Thay sổ bằng bản chép cho mỗi bài, monkeypatch tự trả sổ cũ."""
    monkeypatch.setattr(entity_hooks, "_HOOKS", dict(entity_hooks._HOOKS))
    monkeypatch.setattr(entity_hooks, "_NO_RETURN", dict(entity_hooks._NO_RETURN))
    entity_hooks.register(ENTITY, on_approved=lambda db, i, inst: CALLS.append("approved"),
                          on_withdrawn=lambda db, i, inst: CALLS.append("withdrawn"))


def _people(db, n=3):
    ids = []
    for k in range(n):
        emp = Employee(code=f"NV_DP{k}", full_name=f"Người {k}", is_active=True)
        db.add(emp)
        db.flush()
        ids.append(emp.id)
    db.commit()
    return ids


def _start(db, approvers, submitter, entity=ENTITY, entity_id=501):
    flow = ApprovalFlow(entity=entity, code=f"DP-{entity}", name="Luồng thử", is_active=True, created_by=1, updated_by=1)
    db.add(flow)
    db.flush()
    for seq, emp in enumerate(approvers, start=1):
        db.add(ApprovalNode(flow_id=flow.id, seq=seq, name=f"Bước {seq}", approver_kind=APPROVER_EMPLOYEE,
                            approver_ref=str(emp), skip_duplicate=SKIP_NONE, created_by=1, updated_by=1))
    db.commit()
    return instance_service.start(db, entity, entity_id, {}, submitter, 1, entity_code="PX0001")


def test_dong_phien_dang_chay_da_co_nguoi_ky_khong_goi_hook(db):
    submitter, a, b = _people(db)
    instance = _start(db, [a, b], submitter)
    action_service.approve(db, instance, a, 7, {})
    CALLS.clear()
    closed = action_service.close_by_source(db, instance, "Phiếu kho đã hủy: PX0001, lý do lập nhầm", 9)
    assert closed is not None and closed.status == INSTANCE_WITHDRAWN and closed.finished_at is not None
    assert closed.finish_reason == "Phiếu kho đã hủy: PX0001, lý do lập nhầm" and closed.updated_by == 9
    assert CALLS == []                                               # không gọi hook
    tasks = {t.assignee_employee_id: t.status for t in db.query(ApprovalTask).filter(ApprovalTask.instance_id == instance.id)}
    assert tasks == {a: TASK_APPROVED, b: TASK_CANCELLED}
    last = db.query(ApprovalAction).filter(ApprovalAction.instance_id == instance.id).order_by(ApprovalAction.id.desc()).first()
    assert last.action == ACTION_WITHDRAW and last.comment == closed.finish_reason
    assert instance_service.running_instance(db, ENTITY, 501) is None
    again = instance_service.start(db, ENTITY, 501, {}, submitter, 1)          # khe phiên đang chạy đã trống
    assert again.status == INSTANCE_RUNNING


def test_dong_phien_da_ket_thuc_thi_khong_lam_gi(db):
    submitter, a = _people(db, 2)
    instance = _start(db, [a], submitter, entity_id=502)
    action_service.approve(db, instance, a, 7, {})
    assert instance.status == INSTANCE_APPROVED
    count = db.query(ApprovalAction).filter(ApprovalAction.instance_id == instance.id).count()
    assert action_service.close_by_source(db, instance, "Phiếu kho đã hủy", 9) is None
    db.refresh(instance)
    assert instance.status == INSTANCE_APPROVED
    assert db.query(ApprovalAction).filter(ApprovalAction.instance_id == instance.id).count() == count


def test_ly_do_trong_van_ghi_cau_mac_dinh(db):
    submitter, a = _people(db, 2)
    instance = _start(db, [a], submitter, entity_id=503)
    assert action_service.close_by_source(db, instance, "  ", 9).finish_reason == "Chứng từ gốc đã đổi"


def test_loai_khong_khai_chan_tra_lai_van_tra_lai_duoc(db):
    submitter, a = _people(db, 2)
    instance = _start(db, [a], submitter, entity_id=504)
    returned = action_service.send_back(db, instance, a, 7, "Sửa lại", {})
    assert returned.status != INSTANCE_RUNNING


def test_loai_da_khai_chan_tra_lai_truoc_khi_chiem_viec(db):
    entity_hooks.register_no_return("thu_khong_tra", "Không có bước trả lại")
    submitter, a = _people(db, 2)
    instance = _start(db, [a], submitter, entity="thu_khong_tra", entity_id=505)
    with pytest.raises(HTTPException) as err:
        action_service.send_back(db, instance, a, 7, "Sửa lại", {})
    assert err.value.status_code == 400 and err.value.detail == "Không có bước trả lại"
    db.rollback()
    task = db.query(ApprovalTask).filter(ApprovalTask.instance_id == instance.id).one()
    assert task.status != TASK_CANCELLED and instance_service.running_instance(db, "thu_khong_tra", 505) is not None

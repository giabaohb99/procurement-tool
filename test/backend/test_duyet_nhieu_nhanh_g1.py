"""G1 — LUỒNG PHÊ DUYỆT NHIỀU NHÁNH CHẠY CÙNG LÚC (Yêu cầu / Đơn hàng sản xuất, 26/12/2026).

Thiết kế: doc/erp/san-xuat/plans/261225-yeu-cau-va-don-hang-san-xuat/thiet-ke-luong-phe-duyet-nhieu-nhanh.md.
Hai nhóm bài:

  * canh CÁCH CŨ cho cả tám loại chứng từ đang dùng bộ máy (chặng nhiều nhánh chọn một, bản chụp cũ thiếu khóa mới);
  * B1–B18 cho cách *chạy mọi nhánh cùng lúc* và cờ *giữ kết quả khi gửi lại*. B19 (đua hai nhánh cuối) chạy trên
    MySQL thật ở `test_duyet_nhieu_nhanh_dong_thoi_g1_mysql.py`.
"""
import json
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.modules.approval import (action_service, entity_hooks, flow_controller,
                                  flow_service, flow_sync_service, instance_service,
                                  serializer, steps_service)
from app.modules.approval.flow_model import (APPROVER_EMPLOYEE, BRANCH_ALL,
                                             MULTI_ALL, MULTI_ANY, MULTI_SEQUENTIAL,
                                             NO_APPROVER_FALLBACK, NODE_CC, SKIP_NONE,
                                             ApprovalFlow, ApprovalNode)
from app.modules.approval.instance_model import (ACTION_BRANCH_DONE, ACTION_KEEP,
                                                 INSTANCE_APPROVED, INSTANCE_BLOCKED,
                                                 INSTANCE_REJECTED, INSTANCE_RETURNED,
                                                 INSTANCE_RUNNING, TASK_APPROVED,
                                                 TASK_CANCELLED, TASK_KEPT, TASK_PENDING,
                                                 TASK_WAITING, ApprovalAction, ApprovalTask)
from app.modules.employee.model import Employee

ACTOR = 1
ENTITY = "g1_thu"
EIGHT_ENTITIES = ("document", "leave_request", "leave_comp_request", "leave_encashment",
                  "room_booking", "seal_request", "stock_doc", "vehicle_booking")


# ── Dựng cảnh ───────────────────────────────────────────────────────────────

@pytest.fixture()
def person(db, seed):
    ids = {"nop": seed.emp_req_id}
    for name in ("pl", "a", "b", "c", "d", "e", "f"):
        employee = Employee(code=f"G1_{name.upper()}", full_name=f"Người {name.upper()}",
                            company_id=seed.company_id, department_id=seed.dept_id, is_active=True)
        db.add(employee)
        db.flush()
        ids[name] = employee.id
    db.commit()
    return ids


class _Log(list):
    """Danh sách sự kiện hook, kèm `hooks_for(entity)` để gắn bộ đếm cho loại chứng từ khác."""


@pytest.fixture()
def fired(monkeypatch):
    """Thay hook của loại chứng từ thử bằng bộ đếm: kết cục + nhánh xong theo thứ tự."""
    log = _Log()

    def hooks_for(entity):
        monkeypatch.setitem(entity_hooks._HOOKS, entity, {
            outcome: (lambda o: lambda db, entity_id, instance: log.append(o))(outcome)
            for outcome in ("approved", "rejected", "returned", "withdrawn")
        } | {"branch": lambda db, entity_id, instance, code: log.append(f"branch:{code}")})
        return log

    hooks_for(ENTITY)
    log.hooks_for = hooks_for
    return log


def _flow(db, entity=ENTITY, keep=False, code="G1-01") -> ApprovalFlow:
    flow = ApprovalFlow(entity=entity, code=code, name="Luồng G1", is_active=True,
                        keep_approved_on_resubmit=keep, created_by=ACTOR, updated_by=ACTOR)
    db.add(flow)
    db.commit()
    db.refresh(flow)
    return flow


def _step(db, flow, seq, employees, *, branch_key="", mode=0, code="", **kw) -> ApprovalNode:
    if isinstance(employees, int):
        employees = [employees]
    node = ApprovalNode(
        flow_id=flow.id, seq=seq, branch_key=branch_key, name=kw.pop("name", code or f"Bước {seq}"),
        approver_kind=kw.pop("approver_kind", APPROVER_EMPLOYEE),
        approver_ref=",".join(str(e) for e in employees),
        skip_duplicate=kw.pop("skip_duplicate", SKIP_NONE),
        branch_mode=mode, branch_code=code, created_by=ACTOR, updated_by=ACTOR, **kw)
    db.add(node)
    db.commit()
    db.refresh(node)
    return node


def _order_flow(db, person, keep=False, **branch_kw):
    """Như Đơn hàng sản xuất: chặng 1 Pháp lý, chặng 2 ba bộ phận chạy cùng lúc."""
    flow = _flow(db, keep=keep)
    _step(db, flow, 1, person["pl"], code="PHAP_LY", name="Pháp lý")
    nodes = {
        "NVL": _step(db, flow, 2, person["a"], branch_key="n1", mode=BRANCH_ALL, code="NVL", **branch_kw),
        "VTBB": _step(db, flow, 2, [person["b"], person["c"]], branch_key="n2", mode=BRANCH_ALL, code="VTBB",
                      multi_mode=MULTI_ANY),
        "GIA_VON": _step(db, flow, 2, person["d"], branch_key="n3", mode=BRANCH_ALL, code="GIA_VON"),
    }
    return flow, nodes


def _start(db, subject=None, submitter=None, entity=ENTITY, entity_id=501):
    return instance_service.start(db, entity, entity_id, subject or {}, submitter, ACTOR,
                                  entity_code="DHSX-0001", entity_title="Đơn thử")


def _tasks(db, instance, status=None):
    rows = instance_service.tasks_of_instance(db, instance.id)
    return [row for row in rows if status is None or row.status == status]


def _approve(db, instance, employee_id, code=None):
    return action_service.approve(db, instance, employee_id, ACTOR, {}, branch_code=code)


# ── Canh cách cũ: tám loại chứng từ ─────────────────────────────────────────

@pytest.mark.parametrize("entity", EIGHT_ENTITIES)
def test_cach_cu_tam_loai_chung_tu_chay_nhu_truoc(db, seed, person, fired, entity):
    """Chặng hai nhánh CHỌN MỘT theo điều kiện + nhánh mặc định: đúng một nhánh mở, đủ chữ ký thì xong, hook một lần."""
    log = fired.hooks_for(entity)
    flow = _flow(db, entity=entity)
    _step(db, flow, 1, person["a"])
    _step(db, flow, 2, person["b"], branch_key="n1",
          condition=json.dumps([{"field": "total", "op": "gte", "value": 100}]))
    _step(db, flow, 2, person["c"], branch_key="n2", is_default_branch=True)

    instance = _start(db, {"total": 5}, person["nop"], entity=entity)
    _approve(db, instance, person["a"])
    pending = _tasks(db, instance, TASK_PENDING)
    assert [t.assignee_employee_id for t in pending] == [person["c"]], "rẽ nhánh mặc định như cũ"
    assert pending[0].node_id is not None
    _approve(db, instance, person["c"])

    assert instance.status == INSTANCE_APPROVED
    assert log == ["approved"], "luồng không bật cờ giữ kết quả thì không có hook nhánh"
    assert not db.query(ApprovalAction).filter(ApprovalAction.action == ACTION_BRANCH_DONE).count()


@pytest.mark.parametrize("entity", EIGHT_ENTITIES)
def test_b10_ban_chup_cu_thieu_khoa_moi_van_chay(db, seed, person, fired, entity):
    """Phiếu đang chạy lúc lên bản: bản chụp không có `branch_mode`, `branch_code`, cờ giữ kết quả."""
    fired.hooks_for(entity)
    flow = _flow(db, entity=entity)
    _step(db, flow, 1, person["a"])
    _step(db, flow, 2, person["b"])
    instance = _start(db, {}, person["nop"], entity=entity)

    data = json.loads(instance.flow_snapshot)
    data.pop("keep_approved_on_resubmit", None)
    for node in data["nodes"]:
        node.pop("branch_mode", None)
        node.pop("branch_code", None)
    instance.flow_snapshot = json.dumps(data, ensure_ascii=False)
    for task in _tasks(db, instance):
        task.node_id = None          # việc mở trước khi có cột
    db.commit()

    _approve(db, instance, person["a"])
    _approve(db, instance, person["b"])
    assert instance.status == INSTANCE_APPROVED
    flow_view = steps_service.steps_of_entities(db, entity, [501])[501]
    assert [s["total_branches"] for s in flow_view["steps"]] == [1, 1]


# ── B1–B9: chạy mọi nhánh cùng lúc ─────────────────────────────────────────

def test_b1_chang_cung_luc_mo_viec_moi_nhanh(db, seed, person, fired):
    _order_flow(db, person)
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["pl"])

    pending = _tasks(db, instance, TASK_PENDING)
    assert sorted((t.branch_code, t.assignee_employee_id) for t in pending) == sorted(
        [("NVL", person["a"]), ("VTBB", person["b"]), ("VTBB", person["c"]), ("GIA_VON", person["d"])])
    assert all(t.node_id for t in pending)
    assert instance.current_seq == 2


def test_b2_du_moi_nhanh_moi_qua_chang_hook_mot_lan(db, seed, person, fired):
    _order_flow(db, person)
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["pl"])
    _approve(db, instance, person["a"])
    _approve(db, instance, person["d"])
    assert instance.status == INSTANCE_RUNNING, "còn nhánh VTBB"
    _approve(db, instance, person["b"])

    assert instance.status == INSTANCE_APPROVED
    assert fired.count("approved") == 1
    assert sorted(x for x in fired if x.startswith("branch:")) == ["branch:GIA_VON", "branch:NVL", "branch:VTBB"]


def test_b3_nhanh_mot_nguoi_la_du_chi_huy_viec_cua_nhanh_do(db, seed, person, fired):
    _order_flow(db, person)
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["pl"])
    _approve(db, instance, person["b"])

    by_person = {t.assignee_employee_id: t.status for t in _tasks(db, instance) if t.node_seq == 2}
    assert by_person[person["c"]] == TASK_CANCELLED
    assert by_person[person["a"]] == TASK_PENDING and by_person[person["d"]] == TASK_PENDING


def test_b4_nhanh_lan_luot_chi_mo_nguoi_ke_cua_nhanh(db, seed, person, fired):
    flow = _flow(db)
    _step(db, flow, 1, [person["a"], person["b"]], branch_key="n1", mode=BRANCH_ALL, code="NVL",
          multi_mode=MULTI_SEQUENTIAL)
    _step(db, flow, 1, [person["c"], person["d"]], branch_key="n2", mode=BRANCH_ALL, code="VTBB",
          multi_mode=MULTI_SEQUENTIAL)
    instance = _start(db, submitter=person["nop"])
    assert sorted(t.assignee_employee_id for t in _tasks(db, instance, TASK_PENDING)) == sorted(
        [person["a"], person["c"]])

    _approve(db, instance, person["a"])
    status = {t.assignee_employee_id: t.status for t in _tasks(db, instance)}
    assert status[person["b"]] == TASK_PENDING
    assert status[person["d"]] == TASK_WAITING, "người kế của nhánh khác không được mở"


def test_b5_nhanh_khong_khop_dieu_kien_khong_chay(db, seed, person, fired):
    flow = _flow(db)
    _step(db, flow, 1, person["a"], branch_key="n1", mode=BRANCH_ALL, code="NVL")
    _step(db, flow, 1, person["b"], branch_key="n2", mode=BRANCH_ALL, code="SU_CO",
          condition=json.dumps([{"field": "has_incident", "op": "eq", "value": 1}]))
    instance = _start(db, {"has_incident": 0}, person["nop"])
    assert [t.branch_code for t in _tasks(db, instance)] == ["NVL"]
    _approve(db, instance, person["a"])
    assert instance.status == INSTANCE_APPROVED


def test_b6_nhanh_khong_ra_nguoi_thi_ket_nhanh_khac_van_ky_va_go_bang_sua_luong(db, seed, person, fired):
    flow = _flow(db)
    _step(db, flow, 1, person["a"], branch_key="n1", mode=BRANCH_ALL, code="NVL", name="Nguyên vật liệu")
    empty = _step(db, flow, 1, [], branch_key="n2", mode=BRANCH_ALL, code="QLSX", name="Quản lý sản xuất")
    instance = _start(db, submitter=person["nop"])

    assert instance.status == INSTANCE_BLOCKED
    assert "Quản lý sản xuất" in instance.finish_reason
    _approve(db, instance, person["a"])
    assert instance.status == INSTANCE_BLOCKED, "nhánh kẹt chưa có ai ký thì chặng chưa xong"

    empty.approver_ref = str(person["e"])
    db.flush()
    flow_sync_service.sync_after_step_edit(db, empty, ACTOR, lambda entity, entity_id: {})
    db.commit()
    assert instance.status == INSTANCE_RUNNING
    _approve(db, instance, person["e"])
    assert instance.status == INSTANCE_APPROVED


def test_b6b_nhanh_rong_co_nguoi_du_phong(db, seed, person, fired):
    flow = _flow(db)
    _step(db, flow, 1, person["a"], branch_key="n1", mode=BRANCH_ALL, code="NVL")
    _step(db, flow, 1, [], branch_key="n2", mode=BRANCH_ALL, code="QLSX",
          on_no_approver=NO_APPROVER_FALLBACK, fallback_employee_id=person["f"])
    instance = _start(db, submitter=person["nop"])
    fallback = [t for t in _tasks(db, instance) if t.assignee_employee_id == person["f"]]
    assert instance.status == INSTANCE_RUNNING and fallback[0].branch_code == "QLSX"


def test_b7_nhanh_nhan_ban_sao_khong_chan(db, seed, person, fired):
    flow = _flow(db)
    _step(db, flow, 1, person["a"], branch_key="n1", mode=BRANCH_ALL, code="NVL")
    _step(db, flow, 1, person["b"], branch_key="n2", mode=BRANCH_ALL, code="CC", node_kind=NODE_CC)
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["a"])
    assert instance.status == INSTANCE_APPROVED


def test_b8_mot_nguoi_hai_nhanh_duyet_theo_ma_nhanh(db, seed, person, fired):
    flow = _flow(db)
    _step(db, flow, 1, person["a"], branch_key="n1", mode=BRANCH_ALL, code="NVL")
    _step(db, flow, 1, person["a"], branch_key="n2", mode=BRANCH_ALL, code="GIA_VON")
    instance = _start(db, submitter=person["nop"])

    _approve(db, instance, person["a"], code="GIA_VON")
    status = {t.branch_code: t.status for t in _tasks(db, instance)}
    assert status == {"NVL": TASK_PENDING, "GIA_VON": TASK_APPROVED}
    with pytest.raises(HTTPException) as caught:
        _approve(db, instance, person["a"], code="GIA_VON")
    assert caught.value.status_code == 403


def test_b9_tu_choi_mot_nhanh_dung_ca_phieu(db, seed, person, fired):
    _order_flow(db, person)
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["pl"])
    _approve(db, instance, person["a"])
    action_service.reject(db, instance, person["d"], ACTOR, "Giá vốn sai", branch_code="GIA_VON")

    assert instance.status == INSTANCE_REJECTED
    assert not _tasks(db, instance, TASK_PENDING)
    assert fired[-1] == "rejected"


# ── B11–B14: giữ kết quả khi gửi lại ────────────────────────────────────────

def _return_to_submitter(db, instance, employee_id, code=None):
    return action_service.send_back(db, instance, employee_id, ACTOR, "Sửa số lượng", {}, branch_code=code)


def test_b11_gui_lai_giu_nhanh_da_duyet_chi_mo_nhanh_chua_xong(db, seed, person, fired):
    _order_flow(db, person, keep=True)
    first = _start(db, submitter=person["nop"])
    _approve(db, first, person["pl"])
    _approve(db, first, person["a"])
    _return_to_submitter(db, first, person["d"], code="GIA_VON")
    assert first.status == INSTANCE_RETURNED

    fired.clear()
    second = _start(db, submitter=person["nop"])
    assert second.previous_instance_id == first.id
    assert second.current_seq == 2, "Pháp lý đã ký lần trước, được giữ"
    kept = {t.branch_code for t in _tasks(db, second, TASK_KEPT)}
    assert kept == {"PHAP_LY", "NVL"}
    assert sorted(t.branch_code for t in _tasks(db, second, TASK_PENDING)) == ["GIA_VON", "VTBB", "VTBB"]
    assert db.query(ApprovalAction).filter(ApprovalAction.instance_id == second.id,
                                           ApprovalAction.action == ACTION_KEEP).count() == 2
    assert "branch:NVL" in fired and "branch:PHAP_LY" in fired

    stage2 = steps_service.stages_of_instance(db, second)[1]
    states = {b["branch_code"]: b["state"] for b in stage2["branches"]}
    assert states == {"NVL": "kept", "VTBB": "current", "GIA_VON": "current"}

    _approve(db, second, person["c"])
    _approve(db, second, person["d"])
    assert second.status == INSTANCE_APPROVED


def test_b12_khong_bat_co_thi_gui_lai_duyet_lai_tu_dau(db, seed, person, fired):
    _order_flow(db, person, keep=False)
    first = _start(db, submitter=person["nop"])
    _approve(db, first, person["pl"])
    _return_to_submitter(db, first, person["a"], code="NVL")
    second = _start(db, submitter=person["nop"])
    assert second.previous_instance_id is None
    assert [t.assignee_employee_id for t in _tasks(db, second, TASK_PENDING)] == [person["pl"]]


def test_b13_co_giu_ket_qua_thi_khong_tra_ve_chang_giua(db, seed, person, fired):
    _order_flow(db, person, keep=True)
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["pl"])
    with pytest.raises(HTTPException) as caught:
        action_service.send_back(db, instance, person["a"], ACTOR, "Sửa", {}, to_step=1, branch_code="NVL")
    assert caught.value.status_code == 400


def test_b14_bi_tu_choi_thi_khong_giu(db, seed, person, fired):
    _order_flow(db, person, keep=True)
    first = _start(db, submitter=person["nop"])
    _approve(db, first, person["pl"])
    action_service.reject(db, first, person["a"], ACTOR, "Không làm")
    second = _start(db, submitter=person["nop"])
    assert second.previous_instance_id is None and not _tasks(db, second, TASK_KEPT)


def test_b14b_chang_mot_nhanh_co_co_giu_cung_duoc_giu(db, seed, person, fired):
    """Chặng cách cũ (một bước) trong luồng bật cờ: xong chặng thì có dấu nhánh xong, gửi lại được giữ."""
    flow = _flow(db, keep=True)
    _step(db, flow, 1, person["a"], code="PHAP_LY")
    _step(db, flow, 2, person["b"])
    first = _start(db, submitter=person["nop"])
    _approve(db, first, person["a"])
    _return_to_submitter(db, first, person["b"])
    second = _start(db, submitter=person["nop"])
    assert [t.assignee_employee_id for t in _tasks(db, second, TASK_PENDING)] == [person["b"]]


# ── B15: hook nhánh ─────────────────────────────────────────────────────────

def test_b15_hook_nhanh_loi_khong_mat_chu_ky(db, seed, person, monkeypatch):
    def boom(db, entity_id, instance, code):
        raise RuntimeError("chứng từ hỏng")
    monkeypatch.setitem(entity_hooks._HOOKS, ENTITY, {"branch": boom})
    flow = _flow(db)
    _step(db, flow, 1, person["a"], branch_key="n1", mode=BRANCH_ALL, code="NVL")
    _step(db, flow, 1, person["b"], branch_key="n2", mode=BRANCH_ALL, code="VTBB")
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["a"])
    assert {t.branch_code: t.status for t in _tasks(db, instance)}["NVL"] == TASK_APPROVED


# ── B16: khối chặng / nhánh cho màn hình ───────────────────────────────────

def test_b16_khoi_nhanh_va_cau_tom_tat(db, seed, person, fired):
    _order_flow(db, person)
    instance = _start(db, submitter=person["nop"])
    view = steps_service.steps_of_entities(db, ENTITY, [501])[501]
    stage2 = view["steps"][1]
    assert stage2["mode"] == BRANCH_ALL and stage2["name"] == "3 nhánh cùng lúc"
    assert [b["state"] for b in stage2["branches"]] == ["todo", "todo", "todo"]

    _approve(db, instance, person["pl"])
    _approve(db, instance, person["a"])
    view = steps_service.steps_of_entities(db, ENTITY, [501])[501]
    assert view["steps"][1]["done_branches"] == 1 and view["steps"][1]["total_branches"] == 3
    assert view["summary"] == "Đang ở chặng 2/2 · 1/3 nhánh đã duyệt"

    detail = serializer.instance_out(db, instance, with_details=True)
    assert detail["stages"][1]["branches"][0]["state"] == "done"
    assert {t["branch_code"] for t in detail["tasks"]} >= {"PHAP_LY", "NVL"}


# ── B17: khai luồng ─────────────────────────────────────────────────────────

def test_b17_ma_nhanh_khong_trung_trong_chang_va_theo_danh_sach(db, seed, person, monkeypatch):
    flow, _nodes = _order_flow(db, person)
    with pytest.raises(HTTPException):
        flow_controller._checked_branch_code(db, flow, 2, "NVL", None)
    assert flow_controller._checked_branch_code(db, flow, 1, "NVL", None) == "NVL"

    monkeypatch.setitem(entity_hooks._BRANCH_CODES, ENTITY, lambda db: [{"code": "NVL", "label": "Nguyên vật liệu"}])
    assert entity_hooks.branch_codes(db, ENTITY) == [{"code": "NVL", "label": "Nguyên vật liệu"}]
    with pytest.raises(HTTPException):
        flow_controller._checked_branch_code(db, flow, 3, "KHAC", None)


def test_b17b_man_cu_khong_gui_o_moi_thi_giu_gia_tri(db, seed, person):
    flow, nodes = _order_flow(db, person)
    data = flow_controller.NodeIn(seq=2, branch_key="n1", name="NVL đổi tên", approver_ref=str(person["a"]))
    values = flow_controller._checked_node_values(db, flow, data, nodes["NVL"].id)
    assert "branch_mode" not in values and "branch_code" not in values
    assert "keep_approved_on_resubmit" not in flow_controller.FlowIn(entity=ENTITY, name="x").values()


def test_b17c_doi_cach_chay_ca_chang(db, seed, person):
    flow, nodes = _order_flow(db, person)
    user = SimpleNamespace(id=ACTOR)
    assert flow_controller._set_stage_mode(db, flow, 2, 0, user.id) == 3
    db.flush()
    assert {node.branch_mode for node in flow_service.nodes_of(db, flow.id) if node.seq == 2} == {0}
    assert flow_service.stage_mode(flow_service.snapshot(db, flow), 2) == 0


# ── B18: sửa người duyệt một nhánh ──────────────────────────────────────────

def test_b18_sua_nguoi_duyet_mot_nhanh_chi_dung_nhanh_do(db, seed, person, fired):
    _flow_obj, nodes = _order_flow(db, person)
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["pl"])
    _approve(db, instance, person["a"])          # NVL xong

    vtbb = nodes["VTBB"]
    vtbb.approver_ref = f"{person['b']},{person['e']}"
    db.flush()
    flow_sync_service.sync_after_step_edit(db, vtbb, ACTOR, lambda entity, entity_id: {})
    db.commit()

    live = sorted((t.branch_code, t.assignee_employee_id) for t in _tasks(db, instance, TASK_PENDING))
    assert live == sorted([("VTBB", person["b"]), ("VTBB", person["e"]), ("GIA_VON", person["d"])])

    nvl = nodes["NVL"]
    nvl.approver_ref = str(person["f"])
    db.flush()
    flow_sync_service.sync_after_step_edit(db, nvl, ACTOR, lambda entity, entity_id: {})
    db.commit()
    assert not [t for t in _tasks(db, instance, TASK_PENDING) if t.branch_code == "NVL"], \
        "nhánh đã đủ duyệt không bị mở lại việc"


def test_b18b_ca_tat_ca_phai_duyet_trong_nhanh(db, seed, person, fired):
    flow = _flow(db)
    _step(db, flow, 1, [person["a"], person["b"]], branch_key="n1", mode=BRANCH_ALL, code="NVL",
          multi_mode=MULTI_ALL)
    _step(db, flow, 1, person["c"], branch_key="n2", mode=BRANCH_ALL, code="VTBB")
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["c"])
    _approve(db, instance, person["a"])
    assert instance.status == INSTANCE_RUNNING
    _approve(db, instance, person["b"])
    assert instance.status == INSTANCE_APPROVED


def test_b17d_doi_thu_tu_roi_sua_nguoi_duyet_ban_chup_giu_chang_cu(db, seed, person, fired):
    flow = _flow(db)
    first = _step(db, flow, 1, person["a"])
    second = _step(db, flow, 2, person["b"])
    instance = _start(db, submitter=person["nop"])

    second.seq, first.seq = -1, -2             # quản trị kéo đổi thứ tự trên màn (hai lượt như `reorder_nodes`)
    db.flush()
    second.seq, first.seq = 1, 2
    second.approver_ref = str(person["c"])
    db.flush()
    flow_sync_service.sync_after_step_edit(db, second, ACTOR, lambda entity, entity_id: {})
    db.commit()

    patched = flow_service.node_by_id(instance.flow_snapshot, second.id)
    assert patched.seq == 2 and patched.approver_ref == str(person["c"])
    _approve(db, instance, person["a"])
    assert [t.assignee_employee_id for t in _tasks(db, instance, TASK_PENDING)] == [person["c"]]


def test_b12b_chung_tu_yeu_cau_duyet_lai_tu_dau_khi_gui_lai(db, seed, person, fired):
    """Cờ giữ kết quả bật nhưng chứng từ truyền `restart_approvals=True` (đổi nơi gia công): duyệt lại từ đầu."""
    _order_flow(db, person, keep=True)
    first = _start(db, submitter=person["nop"])
    _approve(db, first, person["pl"])
    _approve(db, first, person["a"])
    _return_to_submitter(db, first, person["d"], code="GIA_VON")
    second = instance_service.start(db, ENTITY, 501, {}, person["nop"], ACTOR, restart_approvals=True)
    assert second.previous_instance_id is None and not _tasks(db, second, TASK_KEPT)
    assert [t.assignee_employee_id for t in _tasks(db, second, TASK_PENDING)] == [person["pl"]]


# ── Việc chờ duyệt mở đúng chứng từ, lọc Chờ tôi duyệt (plan sản xuất mục 15 điều 11, 14) ─────────────────

def test_link_viec_cho_duyet_theo_loai_chung_tu():
    from app.modules.dashboard.controller import sign_task_link

    assert sign_task_link({"entity": "production_order", "entity_id": 7}) == "/production/orders/7"
    assert sign_task_link({"entity": "production_request", "entity_id": 3}) == "/production/requests/3"
    assert sign_task_link({"entity": "document", "entity_id": 3}) == "/document/pending-approval", \
        "loại đang chạy giữ đường cũ"


def test_loc_cho_toi_duyet_theo_bo_may(db, seed, person, fired):
    from sqlalchemy import literal_column

    _order_flow(db, person)
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["pl"])

    #  "Bảng chứng từ" giả một dòng id = 501 (entity_id của phiếu thử).
    probe = db.query(literal_column("501").label("id"))
    fake = SimpleNamespace(id=literal_column("501"))
    assert steps_service.filter_pending_for_me(probe, fake, ENTITY, person["a"]).count() == 1
    assert steps_service.filter_pending_for_me(probe, fake, ENTITY, person["pl"]).count() == 0
    assert steps_service.filter_pending_for_me(probe, fake, ENTITY, 0).count() == 0


def test_ma_nhanh_nguoi_xem_dang_duoc_giao(db, seed, person, fired):
    flow = _flow(db)
    _step(db, flow, 1, person["a"], branch_key="n1", mode=BRANCH_ALL, code="QLDL")
    _step(db, flow, 1, person["a"], branch_key="n2", mode=BRANCH_ALL, code="QLSX")
    _step(db, flow, 1, person["b"], branch_key="n3", mode=BRANCH_ALL, code="NVL")
    instance = _start(db, submitter=person["nop"])
    assert steps_service.my_branch_codes(db, ENTITY, 501, person["a"]) == ["QLDL", "QLSX"]
    _approve(db, instance, person["a"], code="QLDL")
    assert steps_service.my_branch_codes(db, ENTITY, 501, person["a"]) == ["QLSX"]
    assert steps_service.my_branch_codes(db, ENTITY, 501, 0) == []


def test_mot_nhanh_tra_lai_chi_nhanh_do_hien_tra_lai(db, seed, person, fired):
    """Agent 6 góp ý 26/12: Giá vốn trả lại thì chỉ ô Giá vốn là *returned*; nhánh đã duyệt vẫn *done*, nhánh khác *todo*."""
    _order_flow(db, person)
    instance = _start(db, submitter=person["nop"])
    _approve(db, instance, person["pl"])
    _approve(db, instance, person["a"])
    _return_to_submitter(db, instance, person["d"], code="GIA_VON")

    stage2 = steps_service.stages_of_instance(db, instance)[1]
    assert {b["branch_code"]: b["state"] for b in stage2["branches"]} == {
        "NVL": "done", "VTBB": "todo", "GIA_VON": "returned"}
    assert stage2["state"] == "returned"

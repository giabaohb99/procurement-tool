"""bao-CR-810 phase-02 mục 12 — duyệt phiếu kho sau khi xác nhận (`stock/approval_bridge.py`).

Tiêu chí: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-02-chuyen-hai-buoc-va-mau-in.md` mục 12 và tiêu chí
kiểm *Duyệt*: công tắc tắt / không luồng không mở phiên; mở hỏng không làm hỏng xác nhận; chuyến xong mới mở một phiên gắn
phiếu gửi; ghi nhận nội bộ, phiếu hủy không có phiên; kết cục không đổi phiếu; hủy phiếu đóng phiên đang chạy; phiên đã duyệt
+ hủy phiếu nhận báo dữ liệu đổi và chuyến xong lại mở phiên mới; trả lại bị chặn cả hai đường; G17; người ngoài không đọc
được phiên.
"""
import json

import pytest
from fastapi import HTTPException

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc
from nhan_hang_factory import grant, make_user
from test_chuyen_hai_buoc_cr810 import KEEP, _api_send, _bells, _doc, _people, _stock, env  # noqa: F401

ENTITY = "stock_doc"


# ---------------------------------------------------------------- khung

def _employee(env, user, name):  # noqa: F811
    from app.modules.employee.model import Employee

    emp = Employee(code=f"NV_{name}", full_name=f"Người {name}", company_id=env.company.id, is_active=True)
    env.db.add(emp)
    env.db.flush()
    user.employee_id = emp.id
    env.db.commit()
    return emp.id


def _switch(env, on=True):  # noqa: F811
    from app.modules.approval.flow_model import ApprovalSwitch

    row = env.db.query(ApprovalSwitch).filter(ApprovalSwitch.entity == ENTITY).first()
    if row is None:
        env.db.add(ApprovalSwitch(entity=ENTITY, is_enabled=on))
    else:
        row.is_enabled = on
    env.db.commit()


def _flow(env, approver_emp_ids, *, condition=None, code="KHO-01"):  # noqa: F811
    """Luồng `stock_doc` dùng chung, mỗi người một bước; `approver_emp_ids` rỗng: luồng chưa khai bước."""
    from app.modules.approval.flow_model import APPROVER_EMPLOYEE, SKIP_NONE, ApprovalFlow, ApprovalNode

    flow = ApprovalFlow(entity=ENTITY, code=code, name="Kế toán xem phiếu kho", is_active=True, created_by=1, updated_by=1,
                        condition=json.dumps(condition) if condition else "")
    env.db.add(flow)
    env.db.flush()
    for seq, emp_id in enumerate(approver_emp_ids, start=1):
        env.db.add(ApprovalNode(flow_id=flow.id, seq=seq, name=f"Bước {seq}", approver_kind=APPROVER_EMPLOYEE,
                                approver_ref=str(emp_id), skip_duplicate=SKIP_NONE, created_by=1, updated_by=1))
    env.db.commit()
    return flow


def _world(env):  # noqa: F811
    """Người của chuyến (`_people`) có hồ sơ nhân sự, thêm hai kế toán chỉ đọc phiếu."""
    who = _people(env)
    for key in ("boss", "dst", "src", "maker"):
        _employee(env, who[key], key)
    for key in ("kt1", "kt2"):
        who[key] = make_user(env, f"ke_toan_{key}")
        grant(env, who[key], "stock_doc", "all", ("read",))
        _employee(env, who[key], key)
    who["out"] = make_user(env, "nguoi_ngoai")
    _employee(env, who["out"], "out")
    return who


def _latest(env, doc_id):  # noqa: F811
    from app.modules.approval import instance_service

    env.db.expire_all()
    return instance_service.latest_instance(env.db, ENTITY, doc_id)


def _instances(env, doc_id):  # noqa: F811
    from app.modules.approval.instance_model import ApprovalInstance

    env.db.expire_all()
    return env.db.query(ApprovalInstance).filter(ApprovalInstance.entity == ENTITY,
                                                 ApprovalInstance.entity_id == doc_id).order_by(ApprovalInstance.id).all()


def _receipt_draft(env, who, qty="5"):  # noqa: F811
    return make_doc(env, 1, "NHAP_KHAC", [{"qty": qty, "unit_cost": "10"}], actor=who["maker"].id,
                    warehouse_id=env.nms["NM1"].id)


def _confirm(client, doc_id):
    res = client.post(f"/api/stock/docs/{doc_id}/confirm", json={"acknowledged": True})
    assert res.status_code == 200 and res.json()["data"]["posted"], res.text
    return res.json()["data"]


def _review(client, doc_id):
    res = client.get(f"/api/stock/docs/{doc_id}")
    assert res.status_code == 200, res.text
    return res.json()["data"]["review"]


def _approve(env, instance, user):  # noqa: F811
    from app.modules.approval import action_service, entity_hooks

    subject = entity_hooks.entity_context(env.db, ENTITY, instance.entity_id)
    return action_service.approve(env.db, instance, user.employee_id, user.id, subject)


@pytest.fixture
def world(env):  # noqa: F811
    who = _world(env)
    _stock(env, 20, 10)
    return who


def _receive_api(client, send_id, line_id, usable, action=None, to_sub_id=None):
    line = {"line_id": line_id, "usable_qty": str(usable)}
    if action is not None:
        line["shortage_action"] = action
    res = client.post(f"/api/stock/docs/{send_id}/receive", json={"to_sub_id": to_sub_id, "lines": [line]})
    assert res.status_code == 200, res.text
    return res.json()["data"]


# ---------------------------------------------------------------- công tắc, không luồng, mở hỏng

def test_cong_tac_tat_hoac_khong_luong_thi_khong_mo_phien(env, world, client_as):  # noqa: F811
    boss = client_as(world["boss"])
    _flow(env, [world["kt1"].employee_id])
    doc = _receipt_draft(env, world)
    _confirm(boss, doc.id)                                           # công tắc chưa khai: tắt
    assert _latest(env, doc.id) is None
    assert _review(boss, doc.id) == {"instance_id": None, "send_doc_id": None, "state": None, "can_restart": False,
                                     "my_task_id": None, "changed_after_approval": False,
                                     #  plan 261216 mục 7 điểm 8: khối review thêm khóa phiếu gốc của nhóm phiếu nhập
                                     "group_root_id": None}
    assert _review(boss, _receipt_draft(env, world).id) is None       # phiếu nháp: không thuộc diện
    res = boss.post(f"/api/stock/docs/{doc.id}/start-review")
    assert res.status_code == 400 and "công tắc" in res.json()["error"]["message"].lower(), res.text


def test_bat_cong_tac_ma_khong_luong_thi_khong_mo_phien(env, world, client_as):  # noqa: F811
    boss = client_as(world["boss"])
    _switch(env)
    doc2 = _receipt_draft(env, world)
    _confirm(boss, doc2.id)
    assert _latest(env, doc2.id) is None
    assert _review(boss, doc2.id)["can_restart"] is False              # không luồng khớp thì không hiện nút
    res = boss.post(f"/api/stock/docs/{doc2.id}/start-review")
    assert res.status_code == 400 and "Không luồng" in res.json()["error"]["message"], res.text


def test_dieu_kien_luong_khong_khop_loai_phieu_thi_khong_mo(env, world, client_as):  # noqa: F811
    boss = client_as(world["boss"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id], condition=[{"field": "doc_type", "op": "in", "value": [3]}])
    doc = _receipt_draft(env, world)
    _confirm(boss, doc.id)
    assert _latest(env, doc.id) is None


def test_mo_phien_hong_khong_lam_hong_xac_nhan_va_hien_nut_gui_lai(env, world, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    boss = client_as(world["boss"])
    _switch(env)
    flow = _flow(env, [])                                            # luồng chưa khai bước: `start` ném 400
    doc = _receipt_draft(env, world)
    _confirm(boss, doc.id)
    assert int(_doc(env, doc.id).status) == int(StockDocStatus.POSTED)
    assert _latest(env, doc.id) is None
    assert _review(boss, doc.id)["can_restart"] is True
    res = boss.post(f"/api/stock/docs/{doc.id}/start-review")
    assert res.status_code == 400 and "chưa khai bước" in res.json()["error"]["message"], res.text
    from app.modules.approval.flow_model import APPROVER_EMPLOYEE, ApprovalNode

    env.db.add(ApprovalNode(flow_id=flow.id, seq=1, name="Kế toán", approver_kind=APPROVER_EMPLOYEE,
                            approver_ref=str(world["kt1"].employee_id), created_by=1, updated_by=1))
    env.db.commit()
    res = boss.post(f"/api/stock/docs/{doc.id}/start-review")
    assert res.status_code == 200, res.text
    assert res.json()["data"]["instance_id"] == _latest(env, doc.id).id


# ---------------------------------------------------------------- phiếu một bước, bối cảnh, kết cục

def test_phieu_mot_buoc_mo_phien_khi_xac_nhan_ket_cuc_khong_doi_phieu(env, world, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.modules.approval import entity_hooks
    from app.modules.approval.instance_model import INSTANCE_APPROVED, INSTANCE_RUNNING

    boss, kt1 = client_as(world["boss"]), client_as(world["kt1"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id], condition=[{"field": "doc_type", "op": "in", "value": [1, 2]}])
    doc = _receipt_draft(env, world)
    _confirm(boss, doc.id)
    instance = _latest(env, doc.id)
    assert instance is not None and instance.status == INSTANCE_RUNNING
    assert instance.started_by_employee_id == world["boss"].employee_id          # người nộp = người bấm xác nhận
    subject = entity_hooks.entity_context(env.db, ENTITY, doc.id)
    assert subject["doc_type"] == 1 and subject["warehouse_id"] == env.nm["id"]
    assert subject["sub_warehouse_id"] == env.nms["NM1"].id and subject["total_amount"] == 50.0
    assert subject["company_id"] == env.company.id and subject["reason_id"] == env.reasons["NHAP_KHAC"]
    review = _review(kt1, doc.id)
    assert review["my_task_id"] is not None and review["can_restart"] is False
    assert _review(boss, doc.id)["my_task_id"] is None
    _approve(env, instance, world["kt1"])
    assert _latest(env, doc.id).status == INSTANCE_APPROVED
    assert int(_doc(env, doc.id).status) == int(StockDocStatus.POSTED)
    review = _review(boss, doc.id)
    assert review["state"] == INSTANCE_APPROVED and review["changed_after_approval"] is False and review["can_restart"] is False
    res = boss.post(f"/api/stock/docs/{doc.id}/start-review")
    assert res.status_code == 400 and "chưa đổi" in res.json()["error"]["message"], res.text


def test_tu_choi_khong_doi_phieu_bao_nguoi_lap_va_nguoi_huy_duoc(env, world, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.modules.approval import action_service
    from app.modules.approval.instance_model import INSTANCE_REJECTED

    boss = client_as(world["boss"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    doc = _receipt_draft(env, world)
    _confirm(boss, doc.id)
    before = {k: _bells(env, world[k]) for k in ("maker", "boss", "kt1", "dst")}
    action_service.reject(env.db, _latest(env, doc.id), world["kt1"].employee_id, world["kt1"].id, "Sai đơn giá")
    assert _latest(env, doc.id).status == INSTANCE_REJECTED
    assert int(_doc(env, doc.id).status) == int(StockDocStatus.POSTED)
    after = {k: _bells(env, world[k]) for k in before}
    assert after["maker"] == before["maker"] + 1                    # người lập
    assert after["boss"] == before["boss"] + 1                      # người hủy được phiếu (stock_doc.cancel phủ phiếu)
    assert after["kt1"] == before["kt1"]                            # không báo chính người từ chối
    assert after["dst"] == before["dst"]                            # thủ kho kho khác: không phủ phiếu
    review = _review(boss, doc.id)
    assert review["state"] == INSTANCE_REJECTED and review["can_restart"] is False


def test_rut_xong_gui_kiem_duyet_lai(env, world, client_as):  # noqa: F811
    from app.modules.approval import action_service
    from app.modules.approval.instance_model import INSTANCE_RUNNING, INSTANCE_WITHDRAWN

    boss = client_as(world["boss"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    doc = _receipt_draft(env, world)
    _confirm(boss, doc.id)
    action_service.withdraw(env.db, _latest(env, doc.id), world["boss"].employee_id, world["boss"].id, "Gửi nhầm")
    review = _review(boss, doc.id)
    assert review["state"] == INSTANCE_WITHDRAWN and review["can_restart"] is True
    res = boss.post(f"/api/stock/docs/{doc.id}/start-review")
    assert res.status_code == 200, res.text
    assert res.json()["data"]["state"] == INSTANCE_RUNNING and len(_instances(env, doc.id)) == 2
    assert boss.post(f"/api/stock/docs/{doc.id}/start-review").status_code == 400      # đang chạy


# ---------------------------------------------------------------- trả lại bị chặn (G15)

@pytest.mark.parametrize("to_step", [None, 1])
def test_tra_lai_bi_chan_ca_hai_duong_phien_van_chay(env, world, client_as, to_step):  # noqa: F811
    from app.modules.approval import action_service, entity_hooks, instance_service
    from app.modules.approval.instance_model import INSTANCE_RUNNING, TASK_PENDING

    boss = client_as(world["boss"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id, world["kt2"].employee_id])
    doc = _receipt_draft(env, world)
    _confirm(boss, doc.id)
    instance = _latest(env, doc.id)
    if to_step is not None:
        _approve(env, instance, world["kt1"])
        instance = _latest(env, doc.id)
    who = world["kt2"] if to_step is not None else world["kt1"]
    subject = entity_hooks.entity_context(env.db, ENTITY, doc.id)
    with pytest.raises(HTTPException) as err:
        action_service.send_back(env.db, instance, who.employee_id, who.id, "Xem lại", subject, to_step=to_step)
    env.db.rollback()
    assert err.value.status_code == 400 and "không có bước trả lại" in err.value.detail
    instance = _latest(env, doc.id)
    assert instance.status == INSTANCE_RUNNING
    pending = [t for t in instance_service.tasks_of_instance(env.db, instance.id) if t.status == TASK_PENDING]
    assert [t.assignee_employee_id for t in pending] == [who.employee_id]
    res = client_as(who).post(f"/api/approvals/{instance.id}/return", json={"reason": "Xem lại"})
    assert res.status_code == 400, res.text


def test_hook_tra_lai_van_chan_neu_lot_qua_cua_tren(env, world):  # noqa: F811
    from app.modules.approval import entity_hooks
    from app.modules.stock import approval_bridge

    with pytest.raises(entity_hooks.HookVeto):
        approval_bridge._on_returned(env.db, 1, None)


# ---------------------------------------------------------------- phiếu không có phiên

def test_ghi_nhan_noi_bo_va_phieu_huy_khong_co_phien(env, world, client_as):  # noqa: F811
    from app.modules.stock import approval_bridge
    from app.modules.stock.model import StockDoc

    boss = client_as(world["boss"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    res = boss.post("/api/stock/docs/internal-move", json={
        "company_id": env.company.id, "from_sub_id": env.nms["NM1"].id, "to_sub_id": env.nms["NM2"].id,
        "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "1"}]})
    assert res.status_code in (200, 201), res.text
    move_id = res.json()["data"]["doc"]["id"]
    assert _latest(env, move_id) is None
    assert _review(boss, move_id) is None
    assert approval_bridge.start_review(env.db, move_id, world["boss"].id) is None
    assert boss.post(f"/api/stock/docs/{move_id}/start-review").json()["error"]["message"] == approval_bridge.NO_SESSION_KIND

    doc = _receipt_draft(env, world)
    _confirm(boss, doc.id)
    res = boss.post(f"/api/stock/docs/{doc.id}/cancel", json={"reason": "Lập nhầm"})
    assert res.status_code == 200, res.text
    env.db.expire_all()
    reversal = env.db.query(StockDoc).filter(StockDoc.reverses_doc_id == doc.id).one()
    assert _latest(env, reversal.id) is None
    assert _review(boss, reversal.id) is None                          # phiếu hủy: không thuộc diện, không có phiên
    review = _review(boss, doc.id)                                    # phiếu gốc đã có phiên: vẫn trả khối để xem lịch sử
    assert review["state"] == 5 and review["can_restart"] is False
    assert approval_bridge.start_review(env.db, reversal.id, world["boss"].id) is None


# ---------------------------------------------------------------- hủy phiếu khi phiên đang chạy

def test_huy_phieu_dong_phien_dang_chay_ke_ca_da_co_nguoi_ky(env, world, client_as):  # noqa: F811
    from app.modules.approval.instance_model import (ACTION_WITHDRAW, INSTANCE_WITHDRAWN, TASK_CANCELLED, ApprovalAction,
                                                     ApprovalTask)

    boss = client_as(world["boss"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id, world["kt2"].employee_id])
    doc = _receipt_draft(env, world)
    _confirm(boss, doc.id)
    instance = _latest(env, doc.id)
    _approve(env, instance, world["kt1"])                            # kế toán đã ký bước đầu
    res = boss.post(f"/api/stock/docs/{doc.id}/cancel", json={"reason": "Sai kho"})
    assert res.status_code == 200, res.text
    instance = _latest(env, doc.id)
    assert instance.status == INSTANCE_WITHDRAWN
    assert "Phiếu kho đã hủy" in instance.finish_reason and "Sai kho" in instance.finish_reason
    last = env.db.query(ApprovalAction).filter(ApprovalAction.instance_id == instance.id).order_by(ApprovalAction.id.desc()).first()
    assert last.action == ACTION_WITHDRAW and last.comment == instance.finish_reason
    tasks = env.db.query(ApprovalTask).filter(ApprovalTask.instance_id == instance.id).all()
    assert [t.status for t in tasks if t.assignee_employee_id == world["kt2"].employee_id] == [TASK_CANCELLED]
    review = _review(boss, doc.id)
    assert review["state"] == INSTANCE_WITHDRAWN and review["can_restart"] is False      # phiếu đã hủy


# ---------------------------------------------------------------- chuyến hai bước

def test_chuyen_mo_mot_phien_khi_xong_gan_phieu_gui(env, world, client_as):  # noqa: F811
    from app.modules.approval.instance_model import INSTANCE_RUNNING

    boss, dst = client_as(world["boss"]), client_as(world["dst"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    data = _api_send(env, client_as(world["maker"]), "4")
    send_id, line_id = data["id"], data["lines"][0]["id"]
    _confirm(boss, send_id)
    assert _latest(env, send_id) is None                             # xác nhận xuất: chưa mở
    review = _review(boss, send_id)
    assert review["can_restart"] is False
    res = boss.post(f"/api/stock/docs/{send_id}/start-review")
    assert res.status_code == 400 and "chưa nhận xong" in res.json()["error"]["message"], res.text      # G17
    first = _receive_api(dst, send_id, line_id, 1, action=KEEP, to_sub_id=env.tms["TM1"].id)
    assert _latest(env, send_id) is None                             # còn đang đi
    second = _receive_api(dst, send_id, line_id, 3, to_sub_id=env.tms["TM1"].id)
    instances = _instances(env, send_id)
    assert len(instances) == 1 and instances[0].status == INSTANCE_RUNNING
    assert instances[0].started_by_employee_id == world["dst"].employee_id        # người bấm nhận lần cuối
    for doc in first["docs"] + second["docs"]:
        assert _latest(env, doc["id"]) is None                      # phiếu nhận không có phiên riêng
        review = _review(boss, doc["id"])
        assert review["instance_id"] == instances[0].id and review["send_doc_id"] == send_id
        res = boss.post(f"/api/stock/docs/{doc['id']}/start-review")
        assert res.status_code == 400, res.text                      # đang chạy trên phiếu gửi


def test_chuyen_da_duyet_huy_phieu_nhan_bao_doi_du_lieu_xong_lai_mo_phien_moi(env, world, client_as):  # noqa: F811
    from app.modules.approval.instance_model import INSTANCE_APPROVED, INSTANCE_RUNNING

    boss, dst = client_as(world["boss"]), client_as(world["dst"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    data = _api_send(env, client_as(world["maker"]), "4")
    send_id, line_id = data["id"], data["lines"][0]["id"]
    _confirm(boss, send_id)
    got = _receive_api(dst, send_id, line_id, 4, to_sub_id=env.tms["TM1"].id)
    _approve(env, _latest(env, send_id), world["kt1"])
    assert _latest(env, send_id).status == INSTANCE_APPROVED
    res = boss.post(f"/api/stock/docs/{got['docs'][0]['id']}/cancel", json={"reason": "Nhận nhầm kho"})
    assert res.status_code == 200, res.text
    assert _latest(env, send_id).status == INSTANCE_APPROVED         # phiên đã duyệt giữ nguyên
    review = _review(boss, send_id)
    assert review["changed_after_approval"] is True and review["can_restart"] is False      # chuyến đang mở lại
    _receive_api(dst, send_id, line_id, 4, to_sub_id=env.tms["TM1"].id)
    instances = _instances(env, send_id)
    assert [i.status for i in instances] == [INSTANCE_APPROVED, INSTANCE_RUNNING]
    assert _review(boss, send_id)["changed_after_approval"] is False


def test_huy_phieu_nhan_khi_phien_chuyen_dang_chay_dong_phien(env, world, client_as):  # noqa: F811
    from app.modules.approval.instance_model import INSTANCE_WITHDRAWN

    boss, dst = client_as(world["boss"]), client_as(world["dst"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    data = _api_send(env, client_as(world["maker"]), "4")
    send_id, line_id = data["id"], data["lines"][0]["id"]
    _confirm(boss, send_id)
    got = _receive_api(dst, send_id, line_id, 4, to_sub_id=env.tms["TM1"].id)
    number = got["docs"][0]["doc_no"]
    res = boss.post(f"/api/stock/docs/{got['docs'][0]['id']}/cancel", json={"reason": "Nhận nhầm kho"})
    assert res.status_code == 200, res.text
    instance = _latest(env, send_id)
    assert instance.status == INSTANCE_WITHDRAWN and f"Chuyến mở lại do hủy phiếu {number}" in instance.finish_reason


# ---------------------------------------------------------------- quyền đọc phiên

def test_nguoi_ngoai_khong_doc_duoc_phien_nguoi_duyet_doc_duoc(env, world, client_as):  # noqa: F811
    boss = client_as(world["boss"])
    _switch(env)
    _flow(env, [world["out"].employee_id])                          # người duyệt không có quyền đọc phiếu kho
    doc = _receipt_draft(env, world)
    _confirm(boss, doc.id)
    instance_id = _latest(env, doc.id).id
    approver = client_as(world["out"])
    assert approver.get(f"/api/approvals/of/stock_doc/{doc.id}").json()["data"]["id"] == instance_id   # đang có việc
    outsider = make_user(env, "nguoi_ngoai_2")
    _employee(env, outsider, "out2")
    assert client_as(outsider).get(f"/api/approvals/of/stock_doc/{doc.id}").json()["data"] is None
    assert boss.get(f"/api/approvals/of/stock_doc/{doc.id}").json()["data"]["id"] == instance_id

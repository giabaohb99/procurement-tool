"""bao-CR-810 phase-02 mục 12: sửa theo bản rà duyệt phiếu kho (reports/ra-ma-duyet-phieu-kho.md).

C1: hủy lần nhận ở màn Nhận hàng đóng phiên đang chạy. N1: lần nhận theo ĐMH ghi sổ ngoài /confirm cũng mở phiên.
N2: Web Push của chuông từ chối đẩy SAU commit, cuộn thì bỏ. N3: nút và đường start-review dùng một luật, gọi qua phiếu
nhận hay phiếu gửi ra cùng kết quả. H3: chuông từ chối chỉ tới người hủy được phiếu. H5: lỗi dựng chuông không làm hỏng
lượt từ chối.
"""
import pytest

from hdld_factory import client_as  # noqa: F401
from nhan_hang_factory import build_stock_env, keeper_env, make_po
from test_chuyen_hai_buoc_cr810 import _api_send, _bells, env  # noqa: F401
from test_duyet_phieu_kho_cr810 import (_confirm, _flow, _latest, _receipt_draft, _receive_api, _review,  # noqa: F401
                                        _switch, world)

ENTITY = "stock_doc"


# ---------------------------------------------------------------- C1, N1: màn Nhận hàng theo ĐMH

@pytest.fixture
def po_env(db):
    return build_stock_env(db)


def _po_flow(env):  # noqa: F811
    from app.modules.approval.flow_model import (APPROVER_EMPLOYEE, SKIP_NONE, ApprovalFlow, ApprovalNode,
                                                 ApprovalSwitch)
    from app.modules.employee.model import Employee

    emp = Employee(code="NV_KT", full_name="Ke toan", company_id=env.company.id, is_active=True)
    env.db.add(emp)
    env.db.add(ApprovalSwitch(entity=ENTITY, is_enabled=True))
    flow = ApprovalFlow(entity=ENTITY, code="KHO-DMH", name="Kho theo DMH", is_active=True, created_by=1, updated_by=1,
                        condition="")
    env.db.add(flow)
    env.db.flush()
    env.db.add(ApprovalNode(flow_id=flow.id, seq=1, name="Ke toan", approver_kind=APPROVER_EMPLOYEE,
                            approver_ref=str(emp.id), skip_duplicate=SKIP_NONE, created_by=1, updated_by=1))
    env.db.commit()
    return emp.id


def _po_docs(env, po):  # noqa: F811
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).filter(StockDoc.source_id == po.id).order_by(StockDoc.id).all()


def test_nhan_hang_dmh_mo_phien_va_huy_lan_nhan_dong_phien(po_env, client_as):  # noqa: F811
    from app.modules.approval import instance_service
    from app.modules.approval.instance_model import INSTANCE_OPEN_STATUSES, INSTANCE_WITHDRAWN
    from app.modules.approval.steps_service import has_pending_task

    env = po_env  # noqa: F811
    approver = _po_flow(env)
    po, item, (d1,) = make_po(env)
    client = client_as(keeper_env(env))
    res = client.post(f"/api/goods-receipt/purchase-orders/{po.id}/receipts",
                      json={"po_item_id": item.id, "warehouse_code": "HL", "qty": "60", "delivery_id": d1.id})
    assert res.status_code == 200, res.text
    (doc,) = _po_docs(env, po)
    opened = instance_service.latest_instance(env.db, ENTITY, doc.id)
    assert opened is not None and int(opened.status) in INSTANCE_OPEN_STATUSES       # N1
    assert has_pending_task(env.db, ENTITY, doc.id, approver)

    res = client.post(f"/api/goods-receipt/receipts/{doc.id}/cancel", json={"reason": "dem nham"})
    assert res.status_code == 200, res.text
    env.db.expire_all()
    closed = instance_service.latest_instance(env.db, ENTITY, doc.id)
    assert closed.id == opened.id and int(closed.status) == INSTANCE_WITHDRAWN        # C1
    assert "dem nham" in (closed.finish_reason or "")
    assert not has_pending_task(env.db, ENTITY, doc.id, approver)


# ---------------------------------------------------------------- N3: một luật cho nút và đường

def _trip_withdrawn(env, world, client_as):  # noqa: F811
    from app.modules.approval import action_service
    from app.modules.approval.instance_model import INSTANCE_WITHDRAWN

    boss, dst = client_as(world["boss"]), client_as(world["dst"])
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    data = _api_send(env, client_as(world["maker"]), "4")
    send_id, line_id = data["id"], data["lines"][0]["id"]
    _confirm(boss, send_id)
    got = _receive_api(dst, send_id, line_id, 4, to_sub_id=env.tms["TM1"].id)
    recv_id = got["docs"][0]["id"]
    inst = _latest(env, send_id)
    assert inst.started_by_employee_id == world["dst"].employee_id
    action_service.withdraw(env.db, inst, world["dst"].employee_id, world["dst"].id, "rut thu")
    assert _latest(env, send_id).status == INSTANCE_WITHDRAWN
    return dst, send_id, recv_id


def test_n3_nguoi_nop_chuyen_thay_nut_va_goi_qua_phieu_nhan(env, world, client_as):  # noqa: F811
    dst, send_id, recv_id = _trip_withdrawn(env, world, client_as)
    assert _review(dst, recv_id)["can_restart"] is True
    assert _review(dst, send_id)["can_restart"] is True
    res = dst.post(f"/api/stock/docs/{recv_id}/start-review")
    assert res.status_code == 200, res.text
    block = res.json()["data"]
    assert block["send_doc_id"] == send_id and block["can_restart"] is False
    assert _latest(env, send_id).id == block["instance_id"]


def test_n3_goi_qua_phieu_gui_cung_ket_qua(env, world, client_as):  # noqa: F811
    dst, send_id, _recv_id = _trip_withdrawn(env, world, client_as)
    res = dst.post(f"/api/stock/docs/{send_id}/start-review")
    assert res.status_code == 200, res.text
    assert res.json()["data"]["send_doc_id"] is None


def test_n3_nguoi_khong_nop_khong_quyen_duyet_bi_chan(env, world, client_as):  # noqa: F811
    _dst, send_id, recv_id = _trip_withdrawn(env, world, client_as)
    maker = client_as(world["maker"])                # người lập: đọc được, không nộp phiên, không có quyền duyệt
    for doc_id in (send_id, recv_id):
        assert _review(maker, doc_id)["can_restart"] is False
        res = maker.post(f"/api/stock/docs/{doc_id}/start-review")
        assert res.status_code == 403, res.text
    assert _latest(env, send_id).status != 1


# ---------------------------------------------------------------- H3, N2, H5: chuông từ chối

class _SyncThread:
    def __init__(self, target, daemon=None):
        self.target = target

    def start(self):
        self.target()


@pytest.fixture
def pushes(monkeypatch):
    from app.modules.push import service as push_service

    sent = []
    monkeypatch.setattr("threading.Thread", _SyncThread)
    monkeypatch.setattr(push_service, "send_to_users",
                        lambda _factory, targets, title, *_a, **_k: sent.append((list(targets), title)))
    return sent


def _rejected(pushes):
    return [targets for targets, title in pushes if "bị từ chối duyệt" in title]


def test_h3_n2_chuong_tu_choi_chi_toi_nguoi_huy_duoc_va_day_sau_commit(env, world, client_as, pushes):  # noqa: F811
    from app.modules.approval import action_service

    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    doc = _receipt_draft(env, world)                 # người lập: maker; kho của thủ kho kho đi
    _confirm(client_as(world["boss"]), doc.id)
    before = {k: _bells(env, world[k]) for k in ("maker", "boss", "src")}
    action_service.reject(env.db, _latest(env, doc.id), world["kt1"].employee_id, world["kt1"].id, "Sai")
    after = {k: _bells(env, world[k]) for k in before}
    assert after["boss"] == before["boss"] + 1
    assert after["src"] == before["src"]             # H3: thủ kho kho đi không hủy được phiếu này
    assert client_as(world["src"]).post(f"/api/stock/docs/{doc.id}/cancel", json={"reason": "x"}).status_code in (403, 404)
    (targets,) = _rejected(pushes)
    assert world["boss"].id in targets and world["src"].id not in targets


def test_n2_cuon_giao_dich_thi_khong_day(env, world, client_as, pushes):  # noqa: F811
    from app.modules.stock import notify_service

    doc = _receipt_draft(env, world)
    _confirm(client_as(world["boss"]), doc.id)
    assert notify_service.notify_review_rejected(env.db, doc.id, world["kt1"].id, "Sai") > 0
    assert _rejected(pushes) == []                   # chưa commit: chưa đẩy
    env.db.rollback()
    env.db.commit()
    assert _rejected(pushes) == []


def test_h5_loi_dung_chuong_khong_hong_luot_tu_choi(env, world, client_as, pushes, monkeypatch):  # noqa: F811
    from app.modules.approval import action_service
    from app.modules.approval.instance_model import INSTANCE_REJECTED
    from app.modules.stock import notify_service

    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    doc = _receipt_draft(env, world)
    _confirm(client_as(world["boss"]), doc.id)
    before = _bells(env, world["boss"])

    def boom(*_a, **_k):
        raise RuntimeError("hỏng dựng chuông")

    monkeypatch.setattr(notify_service, "_describe_doc", boom)
    action_service.reject(env.db, _latest(env, doc.id), world["kt1"].employee_id, world["kt1"].id, "Sai")
    assert int(_latest(env, doc.id).status) == INSTANCE_REJECTED
    assert _bells(env, world["boss"]) == before and _rejected(pushes) == []


def test_h_b_savepoint_commit_hay_cuon_khong_day_som_khong_bo_tin(env, world, client_as, pushes):  # noqa: F811
    from app.modules.stock import notify_service

    doc = _receipt_draft(env, world)
    _confirm(client_as(world["boss"]), doc.id)
    assert notify_service.notify_review_rejected(env.db, doc.id, world["kt1"].id, "Sai") > 0
    with env.db.begin_nested():                      # SAVEPOINT khác commit: chưa đẩy
        pass
    assert _rejected(pushes) == []
    try:
        with env.db.begin_nested():                  # SAVEPOINT khác cuộn: không bỏ tin đã hẹn
            raise ValueError
    except ValueError:
        pass
    env.db.commit()
    assert len(_rejected(pushes)) == 1

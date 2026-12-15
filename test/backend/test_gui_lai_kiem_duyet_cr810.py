"""bao-CR-810 phase-02 (bấm thử lớn lượt 2): gửi kiểm duyệt lại.

H-a: chuyến xong mà chưa mở được phiên (công tắc hay luồng chưa sẵn): thủ kho kho đến (người nhận được chuyến) vẫn thấy nút và
gửi được. Đường start-review gác bằng `stock_doc.read`, quyền gửi lại do `approval_bridge.may_restart` quyết: người nộp lần
cuối chỉ có quyền đọc vẫn gửi lại được.
"""
from hdld_factory import client_as  # noqa: F401
from test_chuyen_hai_buoc_cr810 import _api_send, env  # noqa: F401
from test_duyet_phieu_kho_cr810 import (_confirm, _flow, _latest, _receipt_draft, _receive_api, _review,  # noqa: F401
                                        _switch, world)


def test_h_a_chuyen_xong_chua_co_phien_thu_kho_den_gui_lai_duoc(env, world, client_as):  # noqa: F811
    boss, dst = client_as(world["boss"]), client_as(world["dst"])
    data = _api_send(env, client_as(world["maker"]), "4")
    send_id, line_id = data["id"], data["lines"][0]["id"]
    _confirm(boss, send_id)
    recv_id = _receive_api(dst, send_id, line_id, 4, to_sub_id=env.tms["TM1"].id)["docs"][0]["id"]
    assert _latest(env, send_id) is None                    # công tắc tắt lúc chuyến xong: chưa có phiên
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    assert _review(dst, recv_id)["can_restart"] is True
    assert _review(dst, send_id)["can_restart"] is True
    res = dst.post(f"/api/stock/docs/{recv_id}/start-review")
    assert res.status_code == 200, res.text
    assert _latest(env, send_id).started_by_employee_id == world["dst"].employee_id


def test_nguoi_nop_chi_co_quyen_doc_van_gui_lai_duoc(env, world, client_as):  # noqa: F811
    from app.modules.approval import action_service
    from app.modules.stock import approval_bridge
    from app.modules.stock.model import StockDoc

    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    doc = _receipt_draft(env, world)
    _confirm(client_as(world["boss"]), doc.id)
    first = _latest(env, doc.id)
    action_service.withdraw(env.db, first, world["boss"].employee_id, world["boss"].id, "rut")
    reader = world["kt2"]                                   # chỉ có stock_doc.read
    inst = approval_bridge.open_review(env.db, env.db.get(StockDoc, doc.id), reader.id)
    action_service.withdraw(env.db, inst, reader.employee_id, reader.id, "rut lan hai")
    client = client_as(reader)
    assert _review(client, doc.id)["can_restart"] is True
    res = client.post(f"/api/stock/docs/{doc.id}/start-review")
    assert res.status_code == 200, res.text
    other = client_as(world["kt1"])                         # chỉ đọc, không nộp: không gửi được
    assert other.post(f"/api/stock/docs/{doc.id}/start-review").status_code in (400, 403)

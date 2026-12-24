"""bao-CR-810 công cụ AI Kho phần 2: duyệt phiếu kho qua `propose_approval` (công cụ 4) và xác nhận phiếu Nháp qua
`propose_stock_confirm` (công cụ 5).

Tiêu chí: `doc/erp/kho/plans/261223-cong-cu-ai-kho/plan.md` mục 6, 8.1, 11 và các mục phải sửa K1, K2, K4 ở mục 14.1:
- duyệt không đổi trạng thái phiếu; người nộp phiên bị gạt ở bước suy ra, bước khai đích danh vẫn duyệt được (như web);
- phiếu nhận của chuyến duyệt đúng phiên của phiếu gửi; số phiếu trùng giữa nhiều phiếu thì hỏi lại;
- xác nhận đi đúng route `confirm_stock_doc`: lỗi chặn không có mã ký, phiếu đổi giữa hai bước thì 409, luật 21 trả câu nút mờ.
"""
import json
from decimal import Decimal

import pytest
from fastapi import HTTPException

from app.modules.assistant import tools as T
from app.modules.assistant.tools.update_tool import confirm_update
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc
from nhan_hang_factory import grant
from test_chuyen_hai_buoc_cr810 import KEEP, _api_send, _bells, _doc, env  # noqa: F401
from test_duyet_phieu_kho_cr810 import (_confirm, _flow, _latest, _receipt_draft, _receive_api, _switch,  # noqa: F401
                                        world)

ENTITY = "stock_doc"


def _audit(env, doc_id):
    from app.modules.audit.model import AuditLog

    env.db.expire_all()
    return [r.message or "" for r in env.db.query(AuditLog).filter(AuditLog.entity == ENTITY, AuditLog.entity_id == doc_id)]


def _propose(env, user, **kw):
    return T.run_tool(env.db, user, "propose_approval", {"entity": ENTITY, "action": "approve", **kw})


def _posted_receipt(env, world, client_as):  # noqa: F811
    """Phiếu nhập do người lập lập, quản lý kho xác nhận trên web: phiên duyệt mở, người nộp là quản lý kho."""
    doc = _receipt_draft(env, world)
    _confirm(client_as(world["boss"]), doc.id)
    env.db.expire_all()
    return _doc(env, doc.id)


def _role(env, code, users):
    from app.modules.role.model import Role
    from app.modules.user.model import UserRole

    role = Role(code=code, name="Duyệt phiếu kho")
    env.db.add(role)
    env.db.flush()
    for user in users:
        env.db.add(UserRole(user_id=user.id, role_id=role.id))
    env.db.commit()


# ---------------------------------------------------------------- công cụ 4: duyệt

def test_duyet_phieu_kho_khong_doi_trang_thai_ghi_nhat_ky_qua_ai(env, world, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.modules.approval.instance_model import INSTANCE_APPROVED

    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    doc = _posted_receipt(env, world, client_as)
    out = _propose(env, world["kt1"], code=doc.doc_no, note="Khớp chứng từ")
    p = out["proposal"]
    assert out["status"] == "ready" and p["kind"] == "approval_proposal" and p["entity"] == ENTITY
    assert p["code"] == doc.doc_no and p["url"] == f"/inventory/docs/{doc.id}"
    text = json.dumps(p["summary"], ensure_ascii=False)
    assert doc.doc_no in text and "Phiếu nhập" in text and "Tổng tiền" not in text      # kế toán chưa có quyền xem tiền
    assert _latest(env, doc.id).status != INSTANCE_APPROVED                               # chưa xác nhận thì chưa duyệt
    done = confirm_update(env.db, world["kt1"], p["confirm_token"])
    assert done["approved"] is True and done["code"] == doc.doc_no
    assert done["message"] == f"Đã duyệt phiếu kho {doc.doc_no}."          # kiểm dev lượt 2 D3: không phải *Đã sửa phiếu*
    assert _latest(env, doc.id).status == INSTANCE_APPROVED
    assert int(_doc(env, doc.id).status) == int(StockDocStatus.POSTED)                    # duyệt không đổi phiếu
    assert any("qua AI" in m for m in _audit(env, doc.id))
    with pytest.raises(HTTPException):                                                    # mã ký dùng lại: phiên đã xong
        confirm_update(env.db, world["kt1"], p["confirm_token"])


def test_tu_choi_phai_co_ly_do_va_bao_nguoi_lap(env, world, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.modules.approval.instance_model import INSTANCE_REJECTED

    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    doc = _posted_receipt(env, world, client_as)
    assert "lý do" in _propose(env, world["kt1"], code=doc.doc_no, action="reject")["error"]
    out = _propose(env, world["kt1"], id=doc.id, action="reject", note="Sai đơn giá")
    before = _bells(env, world["maker"])
    confirm_update(env.db, world["kt1"], out["proposal"]["confirm_token"])
    assert _latest(env, doc.id).status == INSTANCE_REJECTED
    assert int(_doc(env, doc.id).status) == int(StockDocStatus.POSTED)
    assert _bells(env, world["maker"]) == before + 1


def test_khong_co_viec_cho_hoac_khong_co_phieu_cung_mot_cau(env, world, client_as):  # noqa: F811
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    doc = _posted_receipt(env, world, client_as)
    stranger = _propose(env, world["kt2"], code=doc.doc_no)
    missing = _propose(env, world["kt2"], code="PN99999")
    assert stranger["denied"] is True and missing["denied"] is True
    assert stranger["reason"].replace(doc.doc_no, "X") == missing["reason"].replace("PN99999", "X")
    draft = _receipt_draft(env, world)                                                   # phiếu Nháp không có phiên
    assert _propose(env, world["kt1"], code=draft.code)["denied"] is True


def test_buoc_suy_ra_gat_nguoi_nop_phien(env, world, client_as):  # noqa: F811
    """K4: người nộp phiên (người bấm xác nhận) bị gạt khỏi bước người duyệt được suy ra (theo vai trò)."""
    from app.modules.approval.flow_model import APPROVER_ROLE, SKIP_NONE, ApprovalNode

    _switch(env)
    flow = _flow(env, [])
    _role(env, "DUYET_KHO_AI", [world["boss"], world["kt1"]])
    env.db.add(ApprovalNode(flow_id=flow.id, seq=1, name="Theo vai trò", approver_kind=APPROVER_ROLE,
                            approver_ref="DUYET_KHO_AI", skip_duplicate=SKIP_NONE, created_by=1, updated_by=1))
    env.db.commit()
    doc = _posted_receipt(env, world, client_as)
    assert _propose(env, world["boss"], code=doc.doc_no)["denied"] is True
    assert _propose(env, world["kt1"], code=doc.doc_no)["status"] == "ready"


def test_buoc_khai_dich_danh_nguoi_nop_van_duyet_duoc(env, world, client_as):  # noqa: F811
    """K4: bước gõ đích danh người nộp phiên thì họ vẫn duyệt được, trên web cũng vậy (`exclude_submitter_ids`)."""
    _switch(env)
    _flow(env, [world["boss"].employee_id])
    doc = _posted_receipt(env, world, client_as)
    out = _propose(env, world["boss"], code=doc.doc_no)
    assert out["status"] == "ready"
    text = json.dumps(out["proposal"]["summary"], ensure_ascii=False)
    assert "Tổng tiền" in text and "50" in text                                         # quản lý kho xem được tiền


def test_phieu_nhan_cua_chuyen_duyet_phien_phieu_gui(env, world, client_as):  # noqa: F811
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    data = _api_send(env, client_as(world["maker"]), "4")
    send_id, line_id = data["id"], data["lines"][0]["id"]
    _confirm(client_as(world["boss"]), send_id)
    got = _receive_api(client_as(world["dst"]), send_id, line_id, 4, to_sub_id=env.tms["TM1"].id)
    receive = _doc(env, got["docs"][0]["id"])
    send = _doc(env, send_id)
    out = _propose(env, world["kt1"], code=receive.doc_no or receive.code)
    p = out["proposal"]
    assert p["code"] == send.doc_no and p["url"] == f"/inventory/docs/{send_id}"
    confirm_update(env.db, world["kt1"], p["confirm_token"])
    assert _latest(env, send_id).status != 1 and _latest(env, receive.id) is None


def test_so_phieu_trung_nhieu_phieu_thi_hoi_lai(env, world, client_as):  # noqa: F811
    """K1: `doc_no` chỉ duy nhất trong một công ty, `code` duy nhất toàn hệ thống; một chuỗi có thể khớp nhiều phiếu."""
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    first = _posted_receipt(env, world, client_as)
    second = _posted_receipt(env, world, client_as)
    first.code, second.doc_no = "TRUNG-1", "TRUNG-1"
    env.db.commit()
    out = _propose(env, world["kt1"], code="trung-1")
    assert out["status"] == "ambiguous" and {c["id"] for c in out["choices"]} == {first.id, second.id}
    assert "proposal" not in out and "confirm_token" not in json.dumps(out)
    assert _propose(env, world["kt1"], id=second.id)["status"] == "ready"


def test_phieu_bi_huy_giua_hai_buoc_khong_duyet(env, world, client_as):  # noqa: F811
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    doc = _posted_receipt(env, world, client_as)
    out = _propose(env, world["kt1"], code=doc.doc_no)
    res = client_as(world["boss"]).post(f"/api/stock/docs/{doc.id}/cancel", json={"reason": "Lập nhầm"})
    assert res.status_code == 200, res.text
    with pytest.raises(HTTPException) as err:
        confirm_update(env.db, world["kt1"], out["proposal"]["confirm_token"])
    assert err.value.status_code in (404, 409)


def test_link_viec_cho_duyet_phieu_kho():
    from app.modules.assistant.tools import approval_tool
    from app.modules.assistant.tools.approval_action_tool import APPROVABLE, REFUSED

    assert approval_tool._DETAIL_URLS["stock_doc"] == "/inventory/docs/{id}"
    assert "stock_doc" in APPROVABLE and "phiếu kho" in REFUSED


# ---------------------------------------------------------------- công cụ 5: xác nhận phiếu Nháp

def _propose_confirm(env, user, **kw):
    return T.run_tool(env.db, user, "propose_stock_confirm", kw)


def _qty_in(env, sub="NM1"):
    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    rows = env.db.query(StockBalance.qty).filter(StockBalance.warehouse_id == env.nms[sub].id).all()
    return sum((Decimal(q or 0) for (q,) in rows), Decimal(0))


def test_xac_nhan_phieu_nhap_qua_ai_ghi_so_va_nhat_ky(env, world):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    doc = _receipt_draft(env, world)
    before = _qty_in(env)
    out = _propose_confirm(env, world["boss"], code=doc.code, note="Hàng đã về đủ")
    p = out["proposal"]
    assert out["status"] == "ready" and p["kind"] == "stock_confirm_proposal" and p["code"] == doc.code
    assert p["url"] == f"/inventory/docs/{doc.id}" and p["lines"] and p["lines"][0]["qty_change"] == "5"
    assert "CHƯA" in out["reminder"] and _qty_in(env) == before                        # chưa xác nhận thì tồn chưa đổi
    done = confirm_update(env.db, world["boss"], p["confirm_token"])
    posted = _doc(env, doc.id)
    assert int(posted.status) == int(StockDocStatus.POSTED) and done["code"] == posted.doc_no and done["posted"] is True
    assert done["message"] == f"Đã xác nhận phiếu kho {posted.doc_no} vào sổ"            # câu báo của thẻ web
    assert _qty_in(env) == before + 5
    assert any("qua AI" in m and "Hàng đã về đủ" in m for m in _audit(env, doc.id))
    again = confirm_update(env.db, world["boss"], p["confirm_token"])                    # rà gộp 24/12 N1: bấm lại thẻ dựng lại
    assert again["already_done"] is True and again["id"] == doc.id and again["code"] == posted.doc_no, again
    assert "trước đó" in again["message"] and _qty_in(env) == before + 5               # không ghi đôi, không báo lỗi rối
    other = _propose_confirm(env, world["boss"], code=doc.code)                         # mã ký khác: phiếu đã hết Nháp
    assert "proposal" not in other or not other.get("proposal")


def test_thieu_quyen_xac_nhan_thi_denied(env, world):  # noqa: F811
    doc = _receipt_draft(env, world)
    assert _propose_confirm(env, world["maker"], code=doc.code)["denied"] is True
    assert _propose_confirm(env, world["kt1"], code=doc.code)["denied"] is True


def test_ngoai_pham_vi_khong_con_nhap_khong_co_cung_mot_cau(env, world, client_as):  # noqa: F811
    doc = _receipt_draft(env, world)
    outside = _propose_confirm(env, world["dst"], code=doc.code)                         # thủ kho kho khác
    missing = _propose_confirm(env, world["dst"], code="PN99999")
    assert outside["denied"] is True and missing["denied"] is True
    assert outside["reason"].replace(doc.code, "X") == missing["reason"].replace("PN99999", "X")
    _confirm(client_as(world["boss"]), doc.id)
    env.db.expire_all()
    assert _propose_confirm(env, world["boss"], id=doc.id)["denied"] is True             # không còn Nháp


def test_luat_21_nguoi_lap_phieu_xuat_huy_tra_cau_nut_mo(env, world):  # noqa: F811
    from app.modules.stock import rules

    doc = make_doc(env, 2, "XUAT_HUY", [{"qty": "1"}], actor=world["boss"].id, warehouse_id=env.nms["NM1"].id)
    out = _propose_confirm(env, world["boss"], code=doc.code)
    assert out["denied"] is True and "confirm_token" not in json.dumps(out)
    assert out["reason"] == rules.maker_checker_confirm_error(env.db, doc, world["boss"].id)


def test_loi_chan_khong_co_ma_ky(env, world):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "999"}], actor=world["maker"].id, warehouse_id=env.nms["NM1"].id)
    out = _propose_confirm(env, world["boss"], code=doc.code)
    assert out["status"] == "blocked" and out["errors"] and "confirm_token" not in json.dumps(out)
    assert int(_doc(env, doc.id).status) == int(StockDocStatus.DRAFT)


def test_sua_phieu_giua_hai_buoc_thi_409_phieu_van_nhap(env, world, client_as):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    doc = _receipt_draft(env, world)
    out = _propose_confirm(env, world["boss"], code=doc.code)
    line = client_as(world["maker"]).get(f"/api/stock/docs/{doc.id}").json()["data"]["lines"][0]
    res = client_as(world["maker"]).patch(f"/api/stock/docs/{doc.id}", json={"lines": [
        {"product_id": line["product_id"], "brand_id": line["brand_id"], "qty": "7", "unit_cost": "10"}]})
    assert res.status_code == 200, res.text
    with pytest.raises(HTTPException) as err:
        confirm_update(env.db, world["boss"], out["proposal"]["confirm_token"])
    assert err.value.status_code == 409
    assert int(_doc(env, doc.id).status) == int(StockDocStatus.DRAFT)


def _set_status(env, doc, status):
    """Đổi trạng thái kinh doanh của mã trên phiếu: ngưng dùng thì phiếu nhập có cảnh báo luật 38."""
    from app.modules.product.model import Product
    from app.modules.stock.model import StockDocLine

    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).first()
    product = env.db.get(Product, line.product_id)
    product.biz_status = int(status)
    env.db.commit()


def test_phieu_co_canh_bao_de_xuat_tra_du_canh_bao_xac_nhan_thi_vao_so(env, world):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.core.product_codes import ProductBizStatus

    doc = _receipt_draft(env, world)
    _set_status(env, doc, ProductBizStatus.STOPPED)
    out = _propose_confirm(env, world["boss"], code=doc.code)
    assert out["status"] == "ready" and any("ngưng dùng" in w for w in out["proposal"]["warnings"])
    done = confirm_update(env.db, world["boss"], out["proposal"]["confirm_token"])
    assert done["posted"] is True and int(_doc(env, doc.id).status) == int(StockDocStatus.POSTED)


def test_canh_bao_moi_giua_hai_buoc_thi_409(env, world):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.core.product_codes import ProductBizStatus

    doc = _receipt_draft(env, world)
    out = _propose_confirm(env, world["boss"], code=doc.code)
    assert not out["proposal"]["warnings"]
    _set_status(env, doc, ProductBizStatus.STOPPED)                                     # cảnh báo mới người dùng chưa đọc
    with pytest.raises(HTTPException) as err:
        confirm_update(env.db, world["boss"], out["proposal"]["confirm_token"])
    assert err.value.status_code == 409 and int(_doc(env, doc.id).status) == int(StockDocStatus.DRAFT)


def test_may_chia_lai_lo_thi_409_phieu_van_nhap_noi_ro_ton_chua_doi(env, world, monkeypatch):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.core.product_codes import ProductBizStatus
    from app.modules.stock import lot_service

    doc = _receipt_draft(env, world)
    _set_status(env, doc, ProductBizStatus.STOPPED)
    out = _propose_confirm(env, world["boss"], code=doc.code)
    before = _qty_in(env)
    #  Giả lúc bấm xác nhận máy vừa chia lại lô (R3): cảnh báo không coi là đã đọc, route trả posted = false.
    monkeypatch.setattr(lot_service, "refresh_auto_lots", lambda db, doc_id: True)
    with pytest.raises(HTTPException) as err:
        confirm_update(env.db, world["boss"], out["proposal"]["confirm_token"])
    assert err.value.status_code == 409 and "tồn chưa đổi" in err.value.detail
    assert int(_doc(env, doc.id).status) == int(StockDocStatus.DRAFT) and _qty_in(env) == before


def test_ma_ky_cua_nguoi_khac_bi_tu_choi(env, world):  # noqa: F811
    doc = _receipt_draft(env, world)
    out = _propose_confirm(env, world["boss"], code=doc.code)
    with pytest.raises(HTTPException) as err:
        confirm_update(env.db, world["src"], out["proposal"]["confirm_token"])
    assert err.value.status_code == 403


def test_cong_mcp_xac_nhan_phieu_nhom_tat_va_kind_phai_khop(env, world, monkeypatch):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.modules.agent_hub import mcp, mcp_keys, mcp_settings

    doc = _receipt_draft(env, world)

    class _Key:
        scope, id = mcp_keys.SCOPE_WRITE, 1

    def call(name, args):
        res = mcp.handle(env.db, world["boss"], _Key(), {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                                          "params": {"name": name, "arguments": args}}, {})
        return json.loads(res["result"]["content"][0]["text"])

    assert mcp_settings.GROUP_OF["propose_stock_confirm"].key == "stock_write"
    assert call("propose_stock_confirm", {"code": doc.code}).get("denied") is True       # nhóm tắt mặc định
    real = mcp_settings.tool_blocked
    monkeypatch.setattr(mcp_settings, "tool_blocked",
                        lambda db_, name, args=None: None if name == "propose_stock_confirm" else real(db_, name, args))
    out = call("propose_stock_confirm", {"code": doc.code})
    assert 'kind="stock_confirm"' in out["reminder"]
    wrong = call("confirm_draft", {"kind": "approval", "draft": out["proposal"]})
    assert wrong.get("denied") or "kind không khớp" in wrong.get("error", "")
    assert int(_doc(env, doc.id).status) == int(StockDocStatus.DRAFT)
    done = call("confirm_draft", {"kind": "stock_confirm", "draft": out["proposal"]})
    assert done["ok"] is True and int(_doc(env, doc.id).status) == int(StockDocStatus.POSTED)


def test_ket_qua_json_duoc(env, world):  # noqa: F811
    doc = _receipt_draft(env, world)
    json.dumps(_propose_confirm(env, world["boss"], code=doc.code), ensure_ascii=False)
    grant(env, world["boss"], "stock_value", "all", ("read",))
    _confirm_doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "999"}], actor=world["maker"].id, warehouse_id=env.nms["NM1"].id)
    json.dumps(_propose_confirm(env, world["boss"], id=_confirm_doc.id), ensure_ascii=False)

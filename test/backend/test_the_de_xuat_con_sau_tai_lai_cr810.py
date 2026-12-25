"""bao-CR-810, plan *Thẻ đề xuất của Trợ lý còn nguyên sau khi tải lại trang* (`doc/erp/kho/plans/261225-the-de-xuat-con-sau-khi-tai-lai`).

Canh phần máy chủ (mục 4.1 - 4.3, bài kiểm 1 - 7 của plan):
- `chat` lưu thẻ (`proposal`, `file`) cùng tin trợ lý vào cột `offers`, trả `message_id`; câu sau xóa thẻ của tin trước;
- đọc hội thoại: chỉ tin cuối mang `offers`; `offers` không lọt vào lịch sử gửi model;
- `DELETE /messages/{id}/offers` bỏ thẻ, giữ nút tải; chỉ chủ hội thoại;
- `POST /proposal-status` chỉ đọc, đủ bốn trạng thái, chạy ở ERP khi tách.
"""
import json
import os
import time
from types import SimpleNamespace

import pytest
from fastapi import FastAPI, Request, Response
from fastapi.testclient import TestClient
from sqlalchemy import event

from app.core.auth import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.modules.assistant import conversation as convo
from app.modules.assistant import tools as T
from app.modules.assistant.model import AssistantMessage
from app.modules.assistant.schema import AskIn
from app.modules.assistant.tools import update_tool
from app.modules.assistant.tools.update_tool import confirm_update, proposal_status
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import grant
from test_chuyen_hai_buoc_cr810 import _doc, env  # noqa: F401
from test_duyet_phieu_kho_cr810 import _receipt_draft, world  # noqa: F401

SECRET = "MA-KY-BI-MAT-CUA-THE"


def _calls(token: str = SECRET) -> list[dict]:
    return [
        {"name": "draft_stock_doc", "args": {"kind": "issue"}, "rows": 1, "draft": {"lines": [1]},
         "proposal": {"kind": "stock_draft_proposal", "confirm_token": token, "summary": [{"label": "Kho", "value": "NM1"}]}},
        {"name": "export_excel_file", "args": {"q": 1}, "rows": 0,
         "file": {"id": 7, "filename": "bao-cao.xlsx", "download_once_path": "/api/assistant/files/dl/abc"}},
        {"name": "product_search", "args": {"q": "chai"}, "rows": 3},
    ]


@pytest.fixture
def ask(monkeypatch):
    """Thay `service.ask`: trả `tool_calls` theo lượt, ghi lại `history` model nhận được."""
    monkeypatch.setattr(settings, "AI_DAILY_MSG_LIMIT", 0)
    seen: list = []
    queue: list[list[dict]] = []

    def fake(message, **kwargs):
        seen.append(kwargs.get("history"))
        return {"text": "Trả lời mẫu.", "provider": "gemini", "model": "gemini-3.5-flash-lite", "kind": "general",
                "tool_calls": queue.pop(0) if queue else [], "usage": {}}

    monkeypatch.setattr(convo.service, "ask", fake)
    return queue, seen


def _row(env, message_id: int) -> AssistantMessage:
    env.db.expire_all()
    return env.db.get(AssistantMessage, message_id)


@pytest.fixture
def app_as(env, monkeypatch):  # noqa: F811
    """App chứa router Trợ lý (nhúng). Trả `call(user, method, path, json=None)`."""
    from app.core import app_settings
    from app.modules.assistant.controller import router

    monkeypatch.setitem(app_settings._cache, "ai_enabled", "true")
    app = FastAPI()
    app.include_router(router)
    who: dict = {}
    granted: set[int] = set()
    app.dependency_overrides[get_current_user] = lambda: who["user"]
    app.dependency_overrides[get_db] = lambda: env.db

    def call(user, method: str, path: str, body=None):
        if user.id not in granted:
            grant(env, user, "assistant", "all", ("read",))
            granted.add(user.id)
        who["user"] = user
        return TestClient(app).request(method, path, json=body)

    return call


# ---------------------------------------------------------------- 4.1 lưu thẻ cùng tin


def test_1_chat_luu_the_chi_proposal_va_file_tra_message_id_cau_sau_xoa_the_cu(env, world, ask):  # noqa: F811
    queue, _seen = ask
    queue.append(_calls())
    first = convo.chat(env.db, world["maker"], AskIn(message="Lập phiếu xuất"))
    row = _row(env, first["message_id"])
    assert row.role == 2 and row.conversation_id == first["conversation_id"]
    saved = json.loads(row.offers)
    assert [c["name"] for c in saved] == ["draft_stock_doc", "export_excel_file"]
    assert saved[0]["proposal"]["confirm_token"] == SECRET and saved[0]["rows"] == 1
    text = row.offers
    assert '"args"' not in text and '"draft"' not in text and "download_once_path" not in text
    assert saved[1]["file"] == {"id": 7, "filename": "bao-cao.xlsx"}

    second = convo.chat(env.db, world["maker"], AskIn(message="Cảm ơn", conversation_id=first["conversation_id"]))
    assert second["message_id"] != first["message_id"]
    assert _row(env, first["message_id"]).offers is None          # thẻ chỉ đi với câu trả lời cuối
    assert _row(env, second["message_id"]).offers is None          # câu không có thẻ: cột rỗng


def test_1b_the_qua_dai_hoac_dung_loi_thi_khong_luu_va_cau_tra_loi_van_luu(env, world, ask, monkeypatch):  # noqa: F811
    queue, _seen = ask
    queue.append(_calls(token="x" * (convo.OFFERS_MAX + 10)))
    out = convo.chat(env.db, world["maker"], AskIn(message="Lập phiếu xuất"))
    assert _row(env, out["message_id"]).offers is None

    def boom(_calls):
        raise RuntimeError("hỏng")

    monkeypatch.setattr(convo, "_offers_json", boom)
    queue.append(_calls())
    out = convo.chat(env.db, world["maker"], AskIn(message="Lại", conversation_id=out["conversation_id"]))
    row = _row(env, out["message_id"])
    assert row.offers is None and row.content == "Trả lời mẫu."


def test_2_doc_hoi_thoai_chi_tin_cuoi_co_offers_nguoi_khac_404(env, world, ask, app_as):  # noqa: F811
    queue, _seen = ask
    out = convo.chat(env.db, world["maker"], AskIn(message="Chào"))
    queue.append(_calls())
    convo.chat(env.db, world["maker"], AskIn(message="Lập phiếu", conversation_id=out["conversation_id"]))
    resp = app_as(world["maker"], "GET", f"/api/assistant/conversations/{out['conversation_id']}")
    assert resp.status_code == 200, resp.text
    messages = resp.json()["data"]["messages"]
    assert len(messages) == 4
    assert [len(m["offers"]) for m in messages] == [0, 0, 0, 2]
    assert messages[-1]["offers"][0]["proposal"]["confirm_token"] == SECRET
    assert app_as(world["boss"], "GET", f"/api/assistant/conversations/{out['conversation_id']}").status_code == 404


def test_3_offers_khong_lot_vao_lich_su_gui_model(env, world, ask):  # noqa: F811
    queue, seen = ask
    queue.append(_calls())
    out = convo.chat(env.db, world["maker"], AskIn(message="Lập phiếu xuất"))
    convo.chat(env.db, world["maker"], AskIn(message="Tiếp", conversation_id=out["conversation_id"]))
    history = json.dumps(seen[-1], ensure_ascii=False, default=str)
    assert "Trả lời mẫu." in history and SECRET not in history and "bao-cao.xlsx" not in history


# ---------------------------------------------------------------- 4.2 bỏ qua thẻ


def test_4_bo_qua_the_giu_nut_tai_chi_chu_hoi_thoai(env, world, ask, app_as):  # noqa: F811
    queue, _seen = ask
    queue.append(_calls())
    out = convo.chat(env.db, world["maker"], AskIn(message="Lập phiếu xuất"))
    path = f"/api/assistant/messages/{out['message_id']}/offers"
    assert app_as(world["boss"], "DELETE", path).status_code == 404
    assert app_as(world["maker"], "DELETE", "/api/assistant/messages/99999999/offers").status_code == 404
    assert json.loads(_row(env, out["message_id"]).offers)[0]["proposal"]["confirm_token"] == SECRET

    resp = app_as(world["maker"], "DELETE", path)
    assert resp.status_code == 200, resp.text
    left = json.loads(_row(env, out["message_id"]).offers)
    assert left == [{"name": "export_excel_file", "rows": 0, "file": {"id": 7, "filename": "bao-cao.xlsx"}}]

    queue.append(_calls()[:1])                                     # tin chỉ có thẻ: bỏ qua xong là null
    only = convo.chat(env.db, world["maker"], AskIn(message="Lại", conversation_id=out["conversation_id"]))
    assert app_as(world["maker"], "DELETE", f"/api/assistant/messages/{only['message_id']}/offers").status_code == 200
    assert _row(env, only["message_id"]).offers is None


# ---------------------------------------------------------------- 4.3 hỏi tình trạng thẻ


def _stock_token(env, world) -> str:  # noqa: F811
    out = T.run_tool(env.db, world["maker"], "draft_stock_doc",
                     {"kind": "issue", "warehouse_code": "NM1", "reason": "Xuất khác",
                      "lines": [{"product_code": env.chai.code, "qty": 3, "brand_code": env.ida.code}]})
    return out["proposal"]["confirm_token"]


def _later(monkeypatch, seconds: int) -> None:
    """Dời giờ CHỈ trong `update_tool` (thay tên `time` của mô-đun), không dời đồng hồ của cả tiến trình: bộ nhớ đệm cài đặt
    sẽ tưởng hết hạn và mở phiên DB riêng."""
    real = time.time
    monkeypatch.setattr(update_tool, "time", SimpleNamespace(time=lambda: real() + seconds))


def test_5_lap_phieu_nhap_du_bon_trang_thai(env, world, monkeypatch):  # noqa: F811
    from app.core.stock_codes import StockDocStatus
    from app.modules.audit.model import AuditLog
    from app.modules.assistant.tools.stock_draft_tool import PROPOSAL_ENTITY

    token = _stock_token(env, world)
    assert proposal_status(env.db, world["maker"], token) == {"state": "open", "message": "", "result": None}

    done = confirm_update(env.db, world["maker"], token)
    status = proposal_status(env.db, world["maker"], token)
    assert status["state"] == "used" and status["result"]["already_done"] is True
    assert status["result"]["id"] == done["id"]
    assert status["message"] == f"Đề xuất này đã lập phiếu {done['code']} trước đó, không lập thêm."

    _later(monkeypatch, 3 * 24 * 3600)                             # ba ngày sau mở lại: vẫn thấy đã lập, không báo quá hạn
    assert proposal_status(env.db, world["maker"], token)["state"] == "used"

    doc = _doc(env, done["id"])
    doc.status = int(StockDocStatus.CANCELLED)
    env.db.commit()
    assert proposal_status(env.db, world["maker"], token)["message"] == (
        f"Đề xuất này đã lập phiếu {done['code']} trước đó; phiếu nay đã hủy.")

    marker = env.db.query(AuditLog).filter(AuditLog.entity == PROPOSAL_ENTITY, AuditLog.entity_id == done["id"]).one()
    marker.entity_id = 99999999                                      # phiếu lập từ đề xuất đã bị xóa
    env.db.commit()
    assert proposal_status(env.db, world["maker"], token) == {
        "state": "changed", "message": "Phiếu lập từ đề xuất này không còn.", "result": None}

    fresh = _stock_token(env, world)
    _later(monkeypatch, 16 * 60)
    status = proposal_status(env.db, world["maker"], fresh)
    assert status["state"] == "expired" and "quá 15 phút" in status["message"]
    assert proposal_status(env.db, world["maker"], "khong-phai-ma-ky")["state"] == "expired"


def test_5b_ma_nguoi_khac_403_va_dau_cua_nguoi_khac_khong_tinh(env, world):  # noqa: F811
    from fastapi import HTTPException

    token = _stock_token(env, world)
    with pytest.raises(HTTPException) as e:
        proposal_status(env.db, world["boss"], token)
    assert e.value.status_code == 403


def test_5c_xac_nhan_vao_so_used_open_changed(env, world):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    doc = _receipt_draft(env, world)
    token = T.run_tool(env.db, world["boss"], "propose_stock_confirm", {"code": doc.code})["proposal"]["confirm_token"]
    assert proposal_status(env.db, world["boss"], token)["state"] == "open"
    done = confirm_update(env.db, world["boss"], token)
    status = proposal_status(env.db, world["boss"], token)
    assert status["state"] == "used" and status["result"]["already_done"] is True and status["result"]["id"] == done["id"]

    other = _receipt_draft(env, world)
    token = T.run_tool(env.db, world["boss"], "propose_stock_confirm", {"code": other.code})["proposal"]["confirm_token"]
    _doc(env, other.id).status = int(StockDocStatus.CANCELLED)
    env.db.commit()
    assert proposal_status(env.db, world["boss"], token)["state"] == "changed"


def test_5d_ma_lap_bo_tai_khoan_di_nhanh_k(env, world):  # noqa: F811
    from app.modules.assistant.tools.account_setup_tool import PROPOSAL_KIND
    from app.modules.user import service as user_service

    target = world["boss"]
    roles = sorted(set(user_service._role_ids(env.db, target.id)))
    payload = {"k": PROPOSAL_KIND, "u": world["maker"].id, "t": target.id, "roles": roles, "scopes": {}, "req": [], "s": "x"}
    token = update_tool._fernet().encrypt(json.dumps(payload).encode()).decode()
    status = proposal_status(env.db, world["maker"], token)
    assert (status["state"], status["message"]) == ("used", "Tài khoản đã đúng như đề xuất.")
    assert status["result"]["already_done"] is True

    payload["roles"] = roles + [99999999]
    token = update_tool._fernet().encrypt(json.dumps(payload).encode()).decode()
    assert proposal_status(env.db, world["maker"], token)["state"] == "changed"


def test_5e_the_sua_xoa_phieu_khong_con_thi_changed(env, world):  # noqa: F811
    for payload in ({"u": world["maker"].id, "e": "purchase_request", "id": 99999999, "s": "x"},
                    {"u": world["maker"].id, "a": "delete", "e": "purchase_request", "id": 99999999},
                    {"u": world["maker"].id, "a": "approval", "e": "leave_request", "id": 99999999, "s": "x"}):
        token = update_tool._fernet().encrypt(json.dumps(payload).encode()).decode()
        assert proposal_status(env.db, world["maker"], token)["state"] == "changed", payload


def test_6_hoi_tinh_trang_khong_ghi_dong_nao(env, world):  # noqa: F811
    token = _stock_token(env, world)
    confirm_update(env.db, world["maker"], token)
    fresh = _stock_token(env, world)
    env.db.commit()
    writes: list[str] = []

    def spy(_conn, _cursor, statement, *_a):
        if statement.lstrip().split(" ", 1)[0].upper() in ("INSERT", "UPDATE", "DELETE", "REPLACE"):
            writes.append(statement)

    bind = env.db.get_bind()
    event.listen(bind, "before_cursor_execute", spy)
    try:
        assert proposal_status(env.db, world["maker"], token)["state"] == "used"
        assert proposal_status(env.db, world["maker"], fresh)["state"] == "open"
    finally:
        event.remove(bind, "before_cursor_execute", spy)
    assert writes == []


@pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 (kèm plugin on_mysql) để chạy")
def test_6b_mysql_phien_mui_gio_cong_7_van_tim_ra_dau(env, world):  # noqa: F811
    """Giờ ký là UTC, `created_at` của dấu là `now()` theo múi phiên MySQL. So trong SQL bằng `FROM_UNIXTIME` thì cùng múi;
    tự so với giờ UTC của Python thì lệch 7 tiếng, không thấy dấu và báo nhầm."""
    from sqlalchemy import text

    if env.db.get_bind().dialect.name != "mysql":
        pytest.skip("chỉ có nghĩa trên MySQL")
    env.db.execute(text("SET time_zone = '+07:00'"))
    try:
        token = _stock_token(env, world)
        confirm_update(env.db, world["maker"], token)
        env.db.execute(text("SET time_zone = '+07:00'"))
        assert proposal_status(env.db, world["maker"], token)["state"] == "used"
    finally:
        env.db.execute(text("SET time_zone = '+00:00'"))


# ---------------------------------------------------------------- 7 chế độ tách


def test_7_che_do_erp_hoi_tinh_trang_chay_o_erp_bo_qua_the_chuyen_tiep(env, world, monkeypatch):  # noqa: F811
    from app.core import app_settings
    from app.modules.agent_gateway import proxy
    from app.modules.assistant.controller import ERP_LOCAL_PATHS, erp_local_router

    assert "/api/assistant/proposal-status" in ERP_LOCAL_PATHS
    assert "/api/assistant/messages/{message_id}/offers" not in ERP_LOCAL_PATHS
    monkeypatch.setattr(settings, "AGENT_MODE", "erp")
    monkeypatch.setitem(app_settings._cache, "ai_enabled", "true")
    forwarded: list[str] = []

    async def fake_forward(request: Request, user_id: int) -> Response:
        forwarded.append(request.url.path)
        return Response(status_code=204)

    monkeypatch.setattr(proxy, "forward", fake_forward)
    app = FastAPI()
    app.include_router(erp_local_router)
    app.include_router(proxy.router)
    app.dependency_overrides[get_current_user] = lambda: world["maker"]
    app.dependency_overrides[get_db] = lambda: env.db
    grant(env, world["maker"], "assistant", "all", ("read",))
    client = TestClient(app)

    resp = client.post("/api/assistant/proposal-status", json={"token": _stock_token(env, world)})
    assert resp.status_code == 200, resp.text
    assert resp.json()["data"]["state"] == "open" and forwarded == []
    assert client.delete("/api/assistant/messages/5/offers").status_code == 204
    assert forwarded == ["/api/assistant/messages/5/offers"]

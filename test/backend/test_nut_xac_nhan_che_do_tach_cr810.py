"""bao-CR-810, lỗi dev 24/12/2026 (Agent 4 kiểm Trợ lý Kho, dòng C1): ở chế độ tách (`AGENT_MODE=erp`), ba nút ghi trên thẻ Trợ lý
web (*Lập phiếu nháp*, *Xác nhận vào sổ*, *Xác nhận duyệt*) trả 500. ERP chuyển tiếp `/api/assistant/confirm-update` sang dịch vụ
AI, ở đó `confirm_update` chạy trên DB `agent_hub` (không có bảng phiếu, nhân sự): *Table 'agent_hub.tab_employee' doesn't exist*.

Canh: dựng app như `main.py` ở chế độ erp (router giữ lại ở ERP đứng TRƯỚC router chuyển tiếp), bấm ba nút qua HTTP. Nút phải chạy ở
ERP, ghi trên DB của ERP, không gọi chuyển tiếp lần nào. Lập bộ tài khoản (`/confirm-account-setup`) cùng lỗi, cùng cách giữ.
"""
import pytest
from fastapi import FastAPI, Request, Response
from fastapi.testclient import TestClient

from app.core.auth import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.modules.assistant import tools as T
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import grant
from test_chuyen_hai_buoc_cr810 import _doc, env  # noqa: F401
from test_duyet_phieu_kho_cr810 import _confirm, _flow, _latest, _receipt_draft, _switch, world  # noqa: F401


@pytest.fixture
def erp_app(env, monkeypatch):  # noqa: F811
    """App ERP ở chế độ tách, thứ tự router như `main.py`. Chuyển tiếp bị thay bằng hàm ghi lại để biết nút có lọt sang dịch vụ AI."""
    from app.core import app_settings
    from app.modules.agent_gateway import proxy
    from app.modules.assistant.controller import erp_local_router

    monkeypatch.setattr(settings, "AGENT_MODE", "erp")
    monkeypatch.setitem(app_settings._cache, "ai_enabled", "true")
    forwarded: list[str] = []

    async def fake_forward(request: Request, user_id: int) -> Response:
        forwarded.append(request.url.path)
        return Response(status_code=599)

    monkeypatch.setattr(proxy, "forward", fake_forward)
    app = FastAPI()
    app.include_router(erp_local_router)
    app.include_router(proxy.router)
    who: dict = {}
    granted: set[int] = set()
    app.dependency_overrides[get_current_user] = lambda: who["user"]
    app.dependency_overrides[get_db] = lambda: env.db

    def press(user, token: str, path: str = "/api/assistant/confirm-update"):
        if user.id not in granted:                                                    # nút của khung chat gác `assistant.read`
            grant(env, user, "assistant", "all", ("read",))
            granted.add(user.id)
        who["user"] = user
        return TestClient(app).post(path, json={"token": token})

    return press, forwarded


def test_lap_phieu_nhap_qua_the_chay_o_erp(env, world, erp_app):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    press, forwarded = erp_app
    out = T.run_tool(env.db, world["maker"], "draft_stock_doc",
                     {"kind": "issue", "warehouse_code": "NM1", "reason": "Xuất khác",
                      "lines": [{"product_code": env.chai.code, "qty": 3, "brand_code": env.ida.code}]})
    resp = press(world["maker"], out["proposal"]["confirm_token"])
    assert resp.status_code == 200, resp.text
    data = resp.json()["data"]
    assert int(_doc(env, data["id"]).status) == int(StockDocStatus.DRAFT)
    assert forwarded == []


def test_xac_nhan_vao_so_qua_the_chay_o_erp(env, world, erp_app):  # noqa: F811
    from app.core.stock_codes import StockDocStatus

    press, forwarded = erp_app
    doc = _receipt_draft(env, world)
    out = T.run_tool(env.db, world["boss"], "propose_stock_confirm", {"code": doc.code})
    resp = press(world["boss"], out["proposal"]["confirm_token"])
    assert resp.status_code == 200, resp.text
    assert int(_doc(env, doc.id).status) == int(StockDocStatus.POSTED)
    assert forwarded == []


def test_xac_nhan_duyet_qua_the_chay_o_erp(env, world, client_as, erp_app):  # noqa: F811
    from app.modules.approval.instance_model import INSTANCE_APPROVED

    press, forwarded = erp_app
    _switch(env)
    _flow(env, [world["kt1"].employee_id])
    doc = _receipt_draft(env, world)
    _confirm(client_as(world["boss"]), doc.id)
    env.db.expire_all()
    doc = _doc(env, doc.id)
    out = T.run_tool(env.db, world["kt1"], "propose_approval", {"entity": "stock_doc", "action": "approve", "code": doc.doc_no})
    resp = press(world["kt1"], out["proposal"]["confirm_token"])
    assert resp.status_code == 200, resp.text
    assert _latest(env, doc.id).status == INSTANCE_APPROVED
    assert forwarded == []


def test_lap_bo_tai_khoan_khong_chuyen_tiep(env, world, erp_app):  # noqa: F811
    press, forwarded = erp_app
    resp = press(world["boss"], "ma-ky-sai", "/api/assistant/confirm-account-setup")
    assert resp.status_code in (400, 403, 404) and forwarded == []                   # ERP tự kiểm mã ký, không lọt sang AI
    resp = press(world["boss"], "x", "/api/assistant/chat")
    assert forwarded == ["/api/assistant/chat"]                                       # đường khác vẫn chuyển tiếp như cũ


_ROUTE_ORDER_PROBE = r"""
import json, re
from starlette.routing import Match
from app.main import app
from app.modules.assistant.controller import erp_local_router

def walk(routes, scope):
    # FastAPI mới gói router con thành `_IncludedRouter` (không có endpoint): đi vào `original_router` tìm đường khớp đầu tiên.
    for route in routes:
        if route.matches(scope)[0] != Match.FULL:
            continue
        inner = getattr(route, "original_router", None)
        return walk(inner.routes, scope) if inner is not None else route.endpoint.__module__
    return ""

def first(path, method):
    return walk(app.router.routes, {"type": "http", "path": path, "method": method, "root_path": ""})

out = {}
for route in erp_local_router.routes:
    path = re.sub(r"\{[^}]+\}", "1", route.path)
    for method in sorted(route.methods - {"HEAD"}):
        out[f"{method} {path}"] = first(path, method)
out["DELETE /api/assistant/messages/1/offers"] = first("/api/assistant/messages/1/offers", "DELETE")
print(json.dumps(out))
"""


def test_n10_main_that_che_do_erp_duong_giu_lai_dung_truoc_chuyen_tiep():
    """Rà gộp 25/12 n10: các bài trên tự dựng app nên đổi thứ tự router trong `main.py` vẫn xanh. Bài này nạp `app.main` THẬT ở chế độ
    erp (tiến trình riêng, vì chế độ đọc lúc nạp) và đòi mọi đường giữ lại ở ERP khớp router của ERP trước router chuyển tiếp; đường
    Bỏ qua thẻ thì đi chuyển tiếp."""
    import json
    import os
    import subprocess
    import sys

    env = {**os.environ, "AGENT_MODE": "erp"}
    run = subprocess.run([sys.executable, "-c", _ROUTE_ORDER_PROBE], capture_output=True, text=True, env=env, timeout=110,
                         cwd=os.path.dirname(os.path.dirname(os.path.abspath(__import__("app").__file__))))
    assert run.returncode == 0, run.stderr[-2000:]
    first = json.loads(run.stdout.strip().splitlines()[-1])
    proxy = "app.modules.agent_gateway.proxy"
    local = {k: v for k, v in first.items() if "/offers" not in k}
    assert local and all(v and v != proxy for v in local.values()), first
    assert "POST /api/assistant/proposal-status" in local and "POST /api/assistant/confirm-update" in local
    assert first["DELETE /api/assistant/messages/1/offers"] == proxy

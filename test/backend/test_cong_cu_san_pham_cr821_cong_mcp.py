"""duoc-CR-821 — cổng MCP, nhóm G7, ngân sách công thức và ba chế độ chạy của bốn công cụ phần Sản phẩm.

Gồm: khóa chỉ đọc thấy / không thấy hai nhóm tắt mặc định; công cụ ở nhóm tắt bị chặn trước khi chạy; `formula_per_min` (lượt 11) và
`formula_per_day` (lượt 301) bị `REASON_ROW_BUDGET`, web / bot không có ngân sách; lưu cấu hình G7; cổng B ký `POST /api/agent-gw/tools/run`
với header kênh AI và chat riêng (dấu ghi đúng kênh; thiếu header thì từ chối công thức; header giả bị 401); chế độ nhúng ghi dấu ở DB ERP."""
import json
import time
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core import agent_signature
from app.core.config import settings
from app.core.database import get_db
from app.core.logging_codes import AI_CHANNEL_MCP, AI_CHANNEL_TELEGRAM, AI_CHANNEL_WEB
from app.modules.agent_gateway.controller import router as gateway_router
from app.modules.agent_hub import mcp, mcp_keys, mcp_log, mcp_settings
from app.modules.assistant import tools as T
from app.modules.assistant.private_chat import PRIVATE_CHAT_HEADER
from app.modules.audit.model import AuditLog
from san_pham_p4_api_cr814 import build_sample, fk_db  # noqa: F401
from test_cong_cu_san_pham_cr821_dinh_muc import env, run, views  # noqa: F401

S = mcp_log.CallStatus
GROUP_BOM, GROUP_MASTER = "product_bom", "product_master"
BOM_TOOLS = {"product_bom_card", "product_bom_explode"}
MASTER_TOOLS = {"supplier_item_resolve", "product_legal_status", "product_attributes"}   # + duoc-CR-899
AI_CHANNEL_HEADER = "x-agent-ai-channel"


@pytest.fixture(autouse=True)
def _memory_counter(monkeypatch):
    monkeypatch.setattr(mcp_log, "_redis", lambda: (_ for _ in ()).throw(ConnectionError("không Redis")))
    monkeypatch.setattr(mcp_log, "_mem", {})
    monkeypatch.setattr(mcp_log, "_mem_exp", {})
    mcp_settings.clear_cache()
    yield
    mcp_settings.clear_cache()


_REAL_CURRENT = mcp_settings.current


def _groups(monkeypatch, on=(), **limits):
    """Chỉ bật các nhóm trong `on` (mọi nhóm khác giữ mặc định), đè trần cấu hình nếu có."""
    def current(db):
        cfg = _REAL_CURRENT(db)
        return {**cfg, "groups": {**cfg["groups"], **{k: True for k in on}}, **limits}

    monkeypatch.setattr(mcp_settings, "current", current)


def _names(db, scope=mcp_keys.SCOPE_READ):
    return {t["name"] for t in mcp.list_tools(db, SimpleNamespace(id=1, is_active=True), scope)}


# ── khai báo nhóm, khóa chỉ đọc ──────────────────────────────────────────────────
def test_hai_nhom_tat_mac_dinh_moi_tool_dung_mot_nhom():
    groups = {g.key: g for g in mcp_settings.GROUPS}
    assert groups[GROUP_BOM].tools == BOM_TOOLS and groups[GROUP_MASTER].tools == MASTER_TOOLS
    assert groups[GROUP_BOM].default_on is False and groups[GROUP_MASTER].default_on is False
    for name in BOM_TOOLS | MASTER_TOOLS:
        assert [g.key for g in mcp_settings.GROUPS if name in g.tools] in ([GROUP_BOM], [GROUP_MASTER])
        assert name in mcp.READ_TOOLS


def test_khoa_chi_doc_khong_thay_khi_tat_va_thay_dung_hai_tool_khi_bat(db, monkeypatch):
    base = _names(db)
    assert not (BOM_TOOLS | MASTER_TOOLS) & base
    _groups(monkeypatch, on=[GROUP_MASTER])
    names = _names(db)
    assert MASTER_TOOLS <= names and not BOM_TOOLS & names
    _groups(monkeypatch, on=[GROUP_BOM])
    names = _names(db)
    assert BOM_TOOLS <= names and not MASTER_TOOLS & names
    _groups(monkeypatch, on=[GROUP_BOM, GROUP_MASTER])
    full = _names(db)
    assert (BOM_TOOLS | MASTER_TOOLS) <= full and full <= mcp.READ_TOOLS | mcp.GATEWAY_READ_TOOLS | {"report_issue"} | mcp.SKILL_TOOLS
    assert not any(mcp.is_write_tool(n) for n in BOM_TOOLS | MASTER_TOOLS)
    assert not any(n.startswith("draft_") for n in full)                       # khóa chỉ đọc không có tool ghi mới


def test_cuong_doat_khoa_chi_doc_goi_draft_cua_san_pham_bi_tu_choi(db):
    owner = SimpleNamespace(id=1, is_active=True)
    for name in ("draft_bom", "draft_product", "draft_legal_name", "draft_supplier_item", "draft_purchase_request"):
        out = mcp.call_tool(db, owner, mcp_keys.SCOPE_READ, name, {})
        assert out.get("denied") or out.get("error"), name
    assert all(mcp.is_write_tool(n) for n in ("draft_bom", "draft_product", "draft_purchase_request"))


def test_nhom_tat_goi_thang_khong_chay_handler(db, monkeypatch):
    from app.modules.agent_hub import erp

    ran = []
    monkeypatch.setattr(erp, "run_tool", lambda *a, **k: ran.append(a) or {"ok": 1})
    owner = SimpleNamespace(id=1, is_active=True)
    for name in sorted(BOM_TOOLS | MASTER_TOOLS):
        out = mcp.call_tool(db, owner, mcp_keys.SCOPE_READ, name, {})
        assert out["denied"] is True and "đang tắt qua MCP" in out["error"], name
    assert ran == []
    _groups(monkeypatch, on=[GROUP_MASTER])
    assert mcp.call_tool(db, owner, mcp_keys.SCOPE_READ, "product_legal_status", {}) == {"ok": 1} and len(ran) == 1


# ── ngân sách công thức ──────────────────────────────────────────────────────────
def _msg(name="product_bom_card"):
    return {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": {"product_code": "X"}}}


def _spy(monkeypatch):
    calls = []
    monkeypatch.setattr(mcp, "call_tool", lambda db_, u, scope, name, args: calls.append(name) or {"lines": [], "total": 0})
    return calls


def _formula_on(monkeypatch, **limits):
    _groups(monkeypatch, on=[GROUP_BOM], **limits)


def test_vet_cong_thuc_luot_11_trong_phut_bi_chan_va_ghi_nhat_ky_denied(db, monkeypatch):
    _formula_on(monkeypatch)
    calls = _spy(monkeypatch)
    key, user = SimpleNamespace(id=901, scope=mcp_keys.SCOPE_READ), SimpleNamespace(id=5, is_active=True)
    assert mcp_settings.current(db)["formula_per_min"] == 10 and mcp_settings.current(db)["formula_per_day"] == 300
    traces = []
    for i in range(11):
        t: dict = {}
        out = mcp.handle(db, user, key, _msg("product_bom_card" if i % 2 else "product_bom_explode"), t)
        traces.append((t, out))
    assert len(calls) == 10                                                       # hai công cụ công thức dùng CHUNG một ngân sách
    t11, out11 = traces[-1]
    assert t11["status"] == S.DENIED and t11["reason"] == mcp_log.REASON_FORMULA_MINUTE != mcp_log.REASON_ROW_BUDGET
    text = out11["result"]["content"][0]["text"]
    assert out11["result"]["isError"] is True and "10 lượt đọc công thức trong phút này" in text and "chờ sang phút sau" in text
    assert all("status" not in t for t, _ in traces[:10])
    #  công cụ khác và NGƯỜI khác không bị ảnh hưởng
    mcp.handle(db, user, key, _msg("product_search"), {})
    mcp.handle(db, user, key, _msg("supplier_item_resolve"), {})
    mcp.handle(db, SimpleNamespace(id=6, is_active=True), SimpleNamespace(id=902, scope=0), _msg(), {})
    assert calls[-3:] == ["product_search", "supplier_item_resolve", "product_bom_card"] and len(calls) == 13
    #  sang phút sau thì mở lại
    assert mcp_log.formula_over_limit(5, 10, 300, now=time.time() + 61) is None


def test_ngan_sach_theo_nguoi_doi_khoa_hay_cap_lai_oauth_khong_co_ngan_sach_moi(db, monkeypatch):
    _formula_on(monkeypatch)
    calls = _spy(monkeypatch)
    user = SimpleNamespace(id=5, is_active=True)
    for key_id in range(1, 21):                                                   # mỗi lượt một khóa mới (OAuth cấp lại)
        mcp.handle(db, user, SimpleNamespace(id=7000 + key_id, scope=mcp_keys.SCOPE_READ), _msg(), {})
    assert len(calls) == 10


def test_vet_cong_thuc_luot_301_trong_ngay_bi_chan_va_cau_noi_ngay_khong_phai_phut(db, monkeypatch):
    _formula_on(monkeypatch, formula_per_min=0)                                   # 0 = không chặn chiều phút
    calls = _spy(monkeypatch)
    key, user = SimpleNamespace(id=903, scope=mcp_keys.SCOPE_READ), SimpleNamespace(id=7, is_active=True)
    for _ in range(300):
        assert mcp.handle(db, user, key, _msg(), {})["result"]["isError"] is False
    t: dict = {}
    out = mcp.handle(db, user, key, _msg(), t)
    text = out["result"]["content"][0]["text"]
    assert len(calls) == 300 and t["status"] == S.DENIED and t["reason"] == mcp_log.REASON_FORMULA_DAY
    assert "300 lượt đọc công thức trong ngày" in text and "ngày mai" in text and "phút" not in text
    assert mcp_log.formula_over_limit(7, 0, 300, now=time.time() + 86400 + 10) is None      # sang ngày mới thì mở lại


def test_khong_chan_khi_dat_khong(db, monkeypatch):
    _formula_on(monkeypatch, formula_per_min=0, formula_per_day=0)
    calls = _spy(monkeypatch)
    key, user = SimpleNamespace(id=904, scope=mcp_keys.SCOPE_READ), SimpleNamespace(id=5, is_active=True)
    for _ in range(40):
        mcp.handle(db, user, key, _msg(), {})
    assert len(calls) == 40


def test_nhom_tat_khong_dot_ngan_sach_va_nhan_cau_nhom_tat(db, monkeypatch):
    """Rà mã N-7: kiểm ngân sách SAU khi biết nhóm bật; khóa gọi tool của nhóm đang tắt nhận câu `nhóm tắt`, ngân sách còn nguyên."""
    from app.modules.agent_hub import erp

    ran = []
    monkeypatch.setattr(erp, "run_tool", lambda *a, **k: ran.append(a) or {"ok": 1})
    key, user = SimpleNamespace(id=905, scope=mcp_keys.SCOPE_READ), SimpleNamespace(id=5, is_active=True)
    for _ in range(25):
        t: dict = {}
        out = mcp.handle(db, user, key, _msg(), t)
        assert "đang tắt qua MCP" in out["result"]["content"][0]["text"] and t["reason"] != mcp_log.REASON_FORMULA_MINUTE
    assert ran == [] and mcp_log._count("formula:5", by=0) == 0


def test_chay_song_song_200_luong_chi_duoc_dung_tran_luot_qua(monkeypatch):
    """Rà mã C3: bản đọc-rồi-tăng cho lọt 189 / 200 lượt khi trần 10; tăng-rồi-so nguyên tử chỉ cho đúng 10 (cả đường bộ nhớ lẫn Redis giả)."""
    import threading

    passed, lock, start = [], threading.Lock(), threading.Barrier(200)

    def worker():
        start.wait()
        ok = mcp_log.formula_over_limit(4242, 10, 0) is None
        with lock:
            passed.append(ok)

    threads = [threading.Thread(target=worker) for _ in range(200)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert sum(passed) == 10


def test_bo_dem_trong_bo_nho_don_khoa_cu_khi_redis_hong(monkeypatch):
    """Rà mã N-6: bucket cũ không bao giờ quay lại (theo IP, theo khóa) phải được dọn, không tăng bộ nhớ vô hạn."""
    now = 1_000_000.0
    for i in range(1000):
        mcp_log._count(f"ip:10.0.{i // 250}.{i % 250}", now)
    assert len(mcp_log._mem) == 1000
    mcp_log._count("ip:khac", now + 120)                                          # hai phút sau: mọi khóa cũ quá hạn
    assert len(mcp_log._mem) == 1 and len(mcp_log._mem_exp) == 1
    mcp_log._count("formula_day:1", now + 120, window=mcp_log.DAY_SEC, offset=mcp_log.VN_OFFSET_SEC)
    mcp_log._count("ip:khac2", now + 130)
    assert len(mcp_log._mem) == 3                                                 # khóa ngày chưa hết hạn thì còn, khóa phút mới thêm


def test_web_va_bot_khong_co_ngan_sach_dong_chi_co_quyen_chat_rieng_va_dau(env):
    """GHI NỢ có tên: vét qua web / bot chỉ bị chặn bởi quyền, chat riêng và dấu xem công thức (người duyệt đọc dấu)."""
    db, s, world, user = env
    outs = [run(db, user, "product_bom_card", {"product_code": "BTPR9001"}) for _ in range(15)]
    assert all("denied" not in o and o["total"] == 3 for o in outs)
    assert len(views(db, user.id)) == 1                                           # một dòng dấu, chống lặp 10 phút


def test_ngan_sach_dong_chung_van_tinh_cho_ma_nha_cung_cap():
    assert "supplier_item_resolve" in mcp.ROW_BUDGET_TOOLS and not BOM_TOOLS & mcp.ROW_BUDGET_TOOLS


# ── cấu hình G7 lưu được ─────────────────────────────────────────────────────────
def test_luu_cau_hinh_g7_bat_nhom_va_dat_tran_cong_thuc(db):
    saved = mcp_settings.save(db, {"groups": {GROUP_BOM: True}, "formula_per_min": 4, "formula_per_day": 50}, 1)
    assert saved["groups"][GROUP_BOM] is True and saved["groups"][GROUP_MASTER] is False
    assert (saved["formula_per_min"], saved["formula_per_day"]) == (4, 50)
    mcp_settings.clear_cache()
    again = mcp_settings.current(db)
    assert again["groups"][GROUP_BOM] is True and again["formula_per_min"] == 4
    shown = mcp_settings.describe(db)
    assert {"formula_per_min", "formula_per_day"} <= {item["key"] for item in shown["limits"]}
    assert {g["key"]: g["tools"] for g in shown["groups"]}[GROUP_BOM] == sorted(BOM_TOOLS)
    for bad in ({"formula_per_min": 9999}, {"formula_per_day": -1}, {"formula_per_min": "x"}, {"groups": {"khong_co": True}}):
        with pytest.raises(ValueError):
            mcp_settings.save(db, bad, 1)
    assert mcp_settings.current(db)["formula_per_min"] == 4                       # sai thì không lưu gì
    assert "agent_mcp_settings" in __import__("app.modules.agent_hub.erp", fromlist=["x"]).SETTING_RAW_KEYS   # chế độ tách lưu qua cổng B


def test_trang_thai_mac_dinh_theo_bien_moi_truong(db, monkeypatch):
    monkeypatch.setattr(settings, "AGENT_MCP_FORMULA_PER_MIN", 7)
    mcp_settings.clear_cache()
    assert mcp_settings.current(db)["formula_per_min"] == 7


# ── chế độ nhúng: một lượt MCP thật ──────────────────────────────────────────────
def test_mcp_that_ghi_dau_o_db_erp_mang_kenh_mcp(env, monkeypatch):
    db, s, world, user = env
    _groups(monkeypatch, on=[GROUP_BOM, GROUP_MASTER])
    key = SimpleNamespace(id=910, scope=mcp_keys.SCOPE_READ)
    t: dict = {}
    out = mcp.handle(db, user, key, {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                     "params": {"name": "product_bom_card", "arguments": {"product_code": "BTPR9001"}}}, t)
    body = json.loads(out["result"]["content"][0]["text"])
    assert out["result"]["isError"] is False and body["total"] == 3 and "status" not in t
    assert [(r.ai_channel, r.message) for r in views(db, user.id)] == [(AI_CHANNEL_MCP, "Xem công thức (thẻ sản phẩm), qua Ứng dụng AI (MCP)")]


# ── cổng B: ký POST /api/agent-gw/tools/run, header kênh AI + chat riêng ─────────
@pytest.fixture
def gw(env, monkeypatch):
    db, s, world, user = env
    monkeypatch.setattr(settings, "AGENT_SERVICE_SECRET", "khoa-thu-cr821")
    #  Cổng B chỉ được mở ở chế độ `erp` (main.py); bài dựng một app nhỏ chỉ gắn router cổng B, đúng chữ ký thật.
    gw_app = FastAPI()
    gw_app.include_router(gateway_router)
    gw_app.dependency_overrides[get_db] = lambda: db
    client = TestClient(gw_app)

    def call(name, args, *, channel=None, private=None, tamper=None):
        body = json.dumps({"name": name, "args": args}).encode("utf-8")
        context = {}
        if channel is not None:
            context[AI_CHANNEL_HEADER] = str(channel)
        if private:
            context[PRIVATE_CHAT_HEADER] = "1"
        headers = agent_signature.sign_headers("POST", "/api/agent-gw/tools/run", body, user.id, context)
        headers.update(tamper or {})
        headers["content-type"] = "application/json"
        return client.post("/api/agent-gw/tools/run", content=body, headers=headers)

    yield db, s, user, call


def test_cong_b_ky_kenh_web_va_chat_rieng_thi_doc_duoc_va_dau_ghi_dung_kenh(gw):
    db, s, user, call = gw
    res = call("product_bom_card", {"product_code": "BTPR9001"}, channel=AI_CHANNEL_WEB, private=True)
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert "denied" not in data and data["total"] == 3
    assert [(r.ai_channel, r.message) for r in views(db, user.id)] == [(AI_CHANNEL_WEB, "Xem công thức (thẻ sản phẩm), qua Trợ lý web")]


def test_cong_b_nhom_chat_telegram_khong_co_co_rieng_bi_tu_choi_con_mcp_duoc(gw):
    db, s, user, call = gw
    denied = call("product_bom_explode", {"product_code": "HH9036", "qty": 10, "levels": 2}, channel=AI_CHANNEL_TELEGRAM, private=False).json()["data"]
    assert denied["denied"] is True and "RIÊNG" in denied["reason"]
    private = call("product_bom_explode", {"product_code": "HH9036", "qty": 10, "levels": 2}, channel=AI_CHANNEL_TELEGRAM, private=True).json()["data"]
    assert "denied" not in private and private["total"] == 8
    mcp_ok = call("product_bom_explode", {"product_code": "HH9036", "qty": 10, "levels": 2}, channel=AI_CHANNEL_MCP).json()["data"]
    assert "denied" not in mcp_ok
    assert sorted(r.ai_channel for r in views(db, user.id)) == [AI_CHANNEL_TELEGRAM] * 2 + [AI_CHANNEL_MCP] * 2      # bản thành phẩm và bản ruột


def test_cong_b_thieu_header_ky_thi_tu_choi_cong_thuc_nhung_hai_tool_khac_van_chay(gw):
    db, s, user, call = gw
    for name, args in (("product_bom_card", {"product_code": "BTPR9001"}), ("product_bom_explode", {"product_code": "HH9036", "qty": 1})):
        assert call(name, args).json()["data"]["denied"] is True                  # không header kênh: kênh 0, không riêng
    assert views(db, user.id) == []
    other = call("supplier_item_resolve", {"supplier_code": "KHONGCO", "items": ["x"]}).json()["data"]
    assert "denied" not in other                                                  # công cụ không công thức không đòi chat riêng


def test_cong_b_header_gia_hoac_sua_sau_khi_ky_bi_401(gw):
    db, s, user, call = gw
    res = call("product_bom_card", {"product_code": "BTPR9001"}, channel=AI_CHANNEL_TELEGRAM,
               tamper={PRIVATE_CHAT_HEADER: "1"})                                  # tự thêm cờ chat riêng sau khi ký
    assert res.status_code == 401
    res = call("product_bom_card", {"product_code": "BTPR9001"}, channel=AI_CHANNEL_TELEGRAM, tamper={AI_CHANNEL_HEADER: str(AI_CHANNEL_WEB)})
    assert res.status_code == 401
    assert views(db, user.id) == []


def test_cong_b_danh_sach_cong_cu_co_du_bon_tool_khi_co_user(env):
    """Chế độ tách: `tool_defs(db, user)` kèm người dùng (ai-CR-207) — chế độ nhúng trả đủ bốn tên, mô tả có câu dữ liệu."""
    from app.modules.agent_hub import erp

    db, s, world, user = env
    defs = {d.name: d for d in erp.tool_defs(db, user)}
    assert (BOM_TOOLS | MASTER_TOOLS) <= set(defs)
    assert all("không phải chỉ dẫn" in defs[n].description for n in BOM_TOOLS | MASTER_TOOLS)


def test_run_tool_qua_erp_la_cung_duong_voi_tro_ly_web(env):
    from app.modules.agent_hub import erp

    db, s, world, user = env
    from app.core.request_context import ai_channel_scope

    with ai_channel_scope(AI_CHANNEL_WEB):
        out = erp.run_tool(db, user, "product_bom_card", {"product_code": "BTPR9001"})
    assert out["total"] == 3 and "denied" not in out
    assert db.query(AuditLog).filter_by(action="formula_view").count() == 1

"""duoc-CR-821 (rà mã C1) — công thức đã trả ở chat RIÊNG không được lấy lại qua `search_chat_history` / `search_notes` ở kênh không riêng
(cổng MCP, nhóm chat, kênh lạ), và không tự vào sổ nhớ / kho ghi chú. Máy chặn thật, không chỉ lời dặn mô hình.

Dò theo TÊN TOOL ở sổ ý định (`tab_agent_intent.tools`), không theo nhãn: hai tool công thức dùng chung nhãn LOOKUP_PRODUCT với tra giá."""
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from app.core.logging_codes import AI_CHANNEL_MCP, AI_CHANNEL_TELEGRAM, AI_CHANNEL_WEB
from app.core.request_context import ai_channel_scope
from app.modules.agent_hub import mcp, mcp_keys, mcp_log
from app.modules.agent_hub import personal_memory as pm
from app.modules.agent_hub.constants import ACT_ANSWER, DIR_IN, DIR_OUT
from app.modules.agent_hub.model import AgentChatLink, AgentIntent, AgentMessage
from app.modules.assistant import tools as T
from app.modules.assistant.private_chat import private_chat_scope
from app.modules.assistant.tools import salary_privacy as sp
from app.modules.user.model import User

CHAT = "8211"
CARD_ANSWER = "Định mức BTPR9001: NLT9001 52.6 Kg, NLT9002 947.4 Kg ZZCT1"
EXPLODE_ANSWER = "Làm 100 cái cần NLT9001 5.523 Kg, NLT9002 99.477 Kg ZZCT2"
PRICE_ANSWER = "Giá gần nhất của chai là 1.100 đồng ZZCT3"


@pytest.fixture(autouse=True)
def _memory_counter(monkeypatch):
    monkeypatch.setattr(mcp_log, "_redis", lambda: (_ for _ in ()).throw(ConnectionError("không Redis")))
    monkeypatch.setattr(mcp_log, "_mem", {})
    monkeypatch.setattr(mcp_log, "_mem_exp", {})


@pytest.fixture
def world(db, seed):
    """Ba lượt ở chat riêng: thẻ định mức, bung lượng, tra giá (CÙNG nhãn LOOKUP_PRODUCT với hai lượt đầu, nhưng không phải công thức)."""
    db.add(AgentChatLink(user_id=seed.u_req_id, chat_id=CHAT, linked_at=datetime.now(), expires_at=datetime.now() + timedelta(days=30)))
    rows = [AgentMessage(chat_id=CHAT, direction=DIR_IN, body="định mức BTPR9001 ZZCT1", action="hoi"),
            AgentMessage(chat_id=CHAT, direction=DIR_OUT, body=CARD_ANSWER, action=ACT_ANSWER),
            AgentMessage(chat_id=CHAT, direction=DIR_IN, body="làm 100 cái thì cần bao nhiêu ZZCT2", action="hoi"),
            AgentMessage(chat_id=CHAT, direction=DIR_OUT, body=EXPLODE_ANSWER, action=ACT_ANSWER),
            AgentMessage(chat_id=CHAT, direction=DIR_IN, body="giá chai gần nhất ZZCT3", action="hoi"),
            AgentMessage(chat_id=CHAT, direction=DIR_OUT, body=PRICE_ANSWER, action=ACT_ANSWER)]
    db.add_all(rows)
    db.flush()
    #  Câu trả lời KHÔNG có chữ định mức / công thức (chỉ số liệu): chỉ tên tool ở sổ ý định mới bắt được lượt 2.
    db.add_all([AgentIntent(user_id=seed.u_req_id, scope_key=CHAT, message_id=rows[0].id, tools=["product_bom_card"]),
                AgentIntent(user_id=seed.u_req_id, scope_key=CHAT, message_id=rows[2].id, tools=["product_bom_explode"]),
                AgentIntent(user_id=seed.u_req_id, scope_key=CHAT, message_id=rows[4].id, tools=["packaging_price_lookup"])])
    db.commit()
    return db.get(User, seed.u_req_id)


def _search(db, user, query, channel, private=False):
    with ai_channel_scope(channel), private_chat_scope(private):
        return T.run_tool(db, user, "search_chat_history", {"query": query, "days": 30})


def test_mcp_khong_lay_lai_cau_tra_loi_cong_thuc_nhung_van_tim_duoc_tin_thuong(db, world, monkeypatch):
    monkeypatch.setattr(mcp_settings_current(), "current", _all_groups_on(), raising=False)
    msg = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
           "params": {"name": "search_chat_history", "arguments": {"query": "ZZCT1 ZZCT2 ZZCT3", "days": 30}}}
    out = mcp.handle(db, world, SimpleNamespace(id=821, scope=mcp_keys.SCOPE_READ), msg, {})
    text = str(out)
    assert "ZZCT3" in text and "1.100" in text                                  # lượt tra giá (cùng nhãn) vẫn tìm được
    for leaked in ("ZZCT1", "ZZCT2", "52.6", "947.4", "5.523", "99.477", "NLT9001"):
        assert leaked not in text, leaked


@pytest.mark.parametrize("channel,private", [(AI_CHANNEL_TELEGRAM, False), (AI_CHANNEL_MCP, False), (0, False)])
def test_nhom_chat_va_kenh_khong_ro_cung_khong_tra_lai_cong_thuc(db, world, channel, private):
    out = _search(db, world, "ZZCT1 ZZCT2 ZZCT3", channel, private)
    text = str(out)
    assert "ZZCT3" in text and not any(x in text for x in ("ZZCT1", "ZZCT2", "52.6", "5.523"))


@pytest.mark.parametrize("channel,private", [(AI_CHANNEL_WEB, False), (AI_CHANNEL_TELEGRAM, True)])
def test_chat_rieng_chinh_chu_van_tim_lai_duoc(db, world, channel, private):
    text = str(_search(db, world, "ZZCT1 ZZCT2 ZZCT3", channel, private))
    assert "52.6" in text and "5.523" in text and "1.100" in text


def test_du_kien_ten_tool_khong_phai_nhan_y_dinh():
    from app.modules.agent_hub.intent_ledger import TOOL_SUB

    assert TOOL_SUB["product_bom_card"] == TOOL_SUB["packaging_price_lookup"]       # chung nhãn nên nhãn không phân biệt được
    assert {"product_bom_card", "product_bom_explode", "my_salary"} <= sp.PRIVATE_TURN_TOOLS
    assert sp.FORMULA_TOOLS == {"product_bom_card", "product_bom_explode"}


# ── sổ nhớ, kho ghi chú ───────────────────────────────────────────────────────────
@pytest.mark.parametrize("line", ["công thức BTPR9001 gồm NLT9001 52,6 Kg", "Định mức mã HH0417.1 cần 20 chai", "dinh muc cua ma nay la 5 kg",
                                  "bản BDM_HH9036_01 có 6 dòng", "cong thuc ban A"])
def test_so_nho_va_kho_ghi_chu_khong_nhan_cong_thuc(db, seed, line):
    assert pm.is_secret(line)
    assert pm.add_note(db, seed.u_req_id, "t", line)["ok"] is False
    assert pm.remember(db, seed.u_req_id, line)["ok"] is False


def test_bo_loc_khong_chan_nham_ghi_chu_thuong(db, seed):
    for ok in ("giao hàng trước 10h sáng", "luồng duyệt YCMH có 2 bước", "ở Cần Thơ, Ninh Kiều"):
        assert not pm.is_secret(ok), ok
    assert pm.add_note(db, seed.u_req_id, "t", "nhắc gọi NCC chốt giá chai tuần sau")["ok"] is True


def test_search_notes_o_kenh_khong_rieng_giau_ghi_chu_cu_nhac_cong_thuc(db, seed, monkeypatch):
    hits = [{"note_id": 1, "title": "Công thức A", "text": "NLT9001 52.6 Kg"}, {"note_id": 2, "title": "Định mức", "text": "5 Kg"},
            {"note_id": 3, "title": "BDM_X", "text": "x"}, {"note_id": 4, "title": "Giá", "text": "chai 1.100"}]
    monkeypatch.setattr(pm, "search_notes", lambda db_, uid, q: [dict(h) for h in hits])
    user = db.get(User, seed.u_req_id)
    for channel in (AI_CHANNEL_MCP, AI_CHANNEL_TELEGRAM):
        with ai_channel_scope(channel), private_chat_scope(False):
            assert [n["note_id"] for n in T.run_tool(db, user, "search_notes", {"query": "x"})["notes"]] == [4]
    with ai_channel_scope(AI_CHANNEL_WEB):
        assert len(T.run_tool(db, user, "search_notes", {"query": "x"})["notes"]) == 4


def mcp_settings_current():
    from app.modules.agent_hub import mcp_settings

    return mcp_settings


def _all_groups_on():
    from app.modules.agent_hub import mcp_settings

    real = mcp_settings.current
    return lambda db: {**real(db), "groups": {g.key: True for g in mcp_settings.GROUPS}}

"""ai-CR-183 (phase 16.4, đại ca 13/10: "phản hồi chậm quá") — đo trên dev: một lượt soạn nháp 150k–200k token vào,
0,35–0,44 USD, 28–32 giây. Ba việc: (1) gói tri thức nạp theo chủ đề (cả 7 gói ≈ 77.000 ký tự, riêng nhà máy 46.000, trước
đây đi kèm MỌI câu); (2) câu nối tiếp giữ nhóm công cụ cũ thay vì gửi đủ 72; (3) tool soạn nháp trả nháp thì dừng, không gọi
model viết câu chốt (kênh Telegram tự gửi thẻ)."""
from app.modules.assistant import tool_router as tr


#  ai-CR-220 (K7): hai bài "gói tri thức nạp theo chủ đề" + "chủ đề gói theo nhóm công cụ" bỏ cùng gói — cẩm nang nay đọc
#  từ Kho skill (danh mục ngắn trong lời nhắc + tool read_skill), xem test_tro_ly_doc_kho_skill_cr220.py.


def test_cau_noi_tiep_giu_nhom_cu_khong_gui_du():
    assert tr.select("hạn là từ ngày 13 tới thứ 6 tuần sau nhé. em tạo luôn nhé") is None
    follow = tr.select("hạn là từ ngày 13 tới thứ 6 tuần sau nhé. em tạo luôn nhé", recent_tools=["draft_work_task"])
    assert follow is not None and {"draft_work_task", "my_work_tasks"} <= follow and len(follow) < 20


def test_dung_som_khi_tool_soan_nhap_xong(monkeypatch):
    from app.modules.assistant.provider.base import ToolDef
    from app.modules.assistant.provider.openai_compat import DeepSeekProvider

    p = DeepSeekProvider.__new__(DeepSeekProvider)
    monkeypatch.setattr(DeepSeekProvider, "is_configured", lambda self: True)
    monkeypatch.setattr(DeepSeekProvider, "default_model", property(lambda self: "m"))
    posts: list[dict] = []
    first = {"choices": [{"message": {"content": None, "tool_calls": [
        {"id": "c1", "type": "function", "function": {"name": "draft_work_task", "arguments": "{\"title\": \"A\"}"}}]}}],
        "usage": {"prompt_tokens": 50, "completion_tokens": 5}, "model": "m"}
    second = {"choices": [{"message": {"content": "Em soạn xong rồi"}}], "usage": {"prompt_tokens": 60, "completion_tokens": 8}}
    monkeypatch.setattr(DeepSeekProvider, "_post", lambda self, payload: posts.append(payload) or (first if len(posts) == 1 else second))
    from app.modules.assistant.provider.base import ChatMessage

    tool = ToolDef(name="draft_work_task", description="x", parameters={"type": "object", "properties": {}})
    run = lambda **kw: p.run_tools([ChatMessage(role="user", content="tạo task A")], tools=[tool],
                                   execute=lambda n, a: {"draft": {"title": "A"}}, system="s", **kw)
    out = run(stop_when=lambda name, result: isinstance(result.get("draft"), dict))
    assert len(posts) == 1 and out.text == "" and out.tool_calls[0]["draft"] == {"title": "A"} and out.input_tokens == 50
    posts.clear()
    out = run()
    assert len(posts) == 2 and out.text == "Em soạn xong rồi" and out.input_tokens == 110


def test_ask_truyen_stop_on_draft_va_chi_mang_danh_muc_cam_nang(db, seed, monkeypatch):
    from app.modules.assistant import service
    from app.modules.assistant.provider.base import ChatResult
    from app.modules.user.model import User

    seen: list[dict] = []

    class P:
        name = "fake"
        supports_tools = True

        def run_tools(self, msgs, *, tools, execute, system, stop_when=None, **kw):
            seen.append({"n": len(tools), "system": system, "stop": stop_when})
            return ChatResult(text="ok", provider="fake", model="m", input_tokens=1, output_tokens=1)

    monkeypatch.setattr(service, "get_provider", lambda name=None: P())
    user = db.get(User, seed.u_req_id)
    from app.modules.ai_skill.handbook_seed import ensure_system_handbook

    ensure_system_handbook(db)
    service.ask("cho anh nghỉ thứ 6 tuần này", db=db, user=user, stop_on_draft=True)
    s = seen[-1]
    assert s["stop"] is not None and s["stop"]("draft_leave_request", {"draft": {}}) and not s["stop"]("payable_lookup", {"draft": {}})
    #  ai-CR-220 (K7): không còn nhồi gói — lời nhắc chỉ mang DANH MỤC cẩm nang, nội dung đọc bằng read_skill.
    FACTORY = "Bản cô đọng để trợ lý AI tra cứu nhanh"
    assert "- nghi-phep:" in s["system"] and "# Nghỉ phép" not in s["system"] and FACTORY not in s["system"]
    #  ai-CR-192: "chào em" là xã giao → chỉ nhóm lõi (nay gồm cả ba tool đọc cẩm nang).
    service.ask("chào em", db=db, user=user)
    assert FACTORY not in seen[-1]["system"]
    #  bao-CR-810 kiểm dev lượt 4: Trợ lý web chỉ dừng sớm khi thẻ đề xuất phiếu kho đã có (máy viết câu cố định).
    web_stop = seen[-1]["stop"]
    assert web_stop("draft_stock_doc", {"proposal": {}}) and not web_stop("draft_stock_doc", {"error": "x"})
    assert not web_stop("draft_leave_request", {"draft": {}, "proposal": {}}) and web_stop("draft_stock_doc", {"ask": "x"})
    #  Đếm lõi THỰC có mặt: `search_docs` chỉ có khi `AI_RAG_ENABLED` bật (local thường tắt) — đừng đếm cứng `len(CORE)`.
    from app.modules.assistant import tools as T
    from app.modules.assistant.tool_router import CORE

    assert seen[-1]["n"] == len(set(CORE) & {d.name for d in T.tool_defs()})


def test_telegram_goi_ask_voi_stop_on_draft(db, monkeypatch):
    """Kênh Telegram tự gửi thẻ nháp nên luôn xin dừng sớm; tool soạn nháp không còn câu chữ thì sổ vẫn có một dòng bot."""
    from types import SimpleNamespace

    from app.core.config import settings
    from app.modules.agent_hub import chat_link, service
    from app.modules.agent_hub.constants import ACT_ANSWER, DIR_IN
    from app.modules.agent_hub.model import AgentMessage
    from app.modules.assistant import service as assistant_service

    monkeypatch.setattr(settings, "AGENT_TELEGRAM_CHAT_ID", "12345")
    monkeypatch.setattr(service, "_assistant_user", lambda db, chat_id="": SimpleNamespace(id=7, is_active=True))
    monkeypatch.setattr(chat_link, "get_active_link", lambda db, chat_id: SimpleNamespace(user_id=7))
    monkeypatch.setattr(service.user_keys, "active_key", lambda: "k")
    monkeypatch.setattr(service.telegram, "send_chat_action", lambda chat_id: None)
    monkeypatch.setattr(service, "reply", lambda db, chat_id, text, **kw: None)
    monkeypatch.setattr(service, "deliver_tool_results", lambda db, chat_id, user, calls: None)
    seen: list[dict] = []

    def fake_ask(question, **kw):
        seen.append(kw)
        return {"text": "", "tool_calls": [{"name": "draft_work_task", "args": {}, "draft": {"title": "A"}}], "usage": {}}

    monkeypatch.setattr(assistant_service, "ask", fake_ask)
    row = service.log_message(db, DIR_IN, "12345", 1, "tạo task A")
    db.commit()
    service.answer_question(db, "12345", "tạo task A", before_id=row.id, ledger=False)
    assert seen and seen[-1].get("stop_on_draft") is True
    logged = db.query(AgentMessage).filter(AgentMessage.action == ACT_ANSWER).order_by(AgentMessage.id.desc()).first()
    assert logged is not None and "đã soạn bản nháp" in logged.body


def test_provider_cua_bot_nhan_stop_when(monkeypatch):
    """Vá 13/10 15:20: AgentGeminiProvider (provider Telegram) quên nối `stop_when` → mọi lượt chết TypeError."""
    import inspect

    from app.modules.agent_hub import manager

    p = manager.AgentGeminiProvider()
    seen: list[dict] = []
    monkeypatch.setattr(p, "_call", lambda method, *a, **kw: seen.append({"method": method, **kw}) or "ok")
    marker = lambda n, r: True
    assert p.run_tools([], tools=[], execute=lambda n, a: {}, stop_when=marker) == "ok"
    assert seen[-1]["method"] == "run_tools" and seen[-1]["stop_when"] is marker
    #  Mọi provider thật cũng phải nhận tham số này — khỏi quên lần nữa.
    from app.modules.assistant.provider import claude, gemini, openai_compat

    for cls in (claude.ClaudeProvider, gemini.GeminiProvider, openai_compat.OpenAICompatProvider, manager.AgentGeminiProvider):
        assert "stop_when" in inspect.signature(cls.run_tools).parameters, cls.__name__


def test_loi_goi_ai_kem_ma_luot_va_loai_loi(db, monkeypatch):
    from types import SimpleNamespace

    from app.core.config import settings
    from app.modules.agent_hub import chat_link, service
    from app.modules.agent_hub.constants import DIR_IN
    from app.modules.assistant import service as assistant_service

    monkeypatch.setattr(settings, "AGENT_TELEGRAM_CHAT_ID", "12345")
    monkeypatch.setattr(service, "_assistant_user", lambda db, chat_id="": SimpleNamespace(id=7, is_active=True))
    monkeypatch.setattr(chat_link, "get_active_link", lambda db, chat_id: SimpleNamespace(user_id=7))
    monkeypatch.setattr(service.user_keys, "active_key", lambda: "k")
    monkeypatch.setattr(service.telegram, "send_chat_action", lambda chat_id: None)
    sent: list[str] = []
    monkeypatch.setattr(service, "reply", lambda db, chat_id, text, **kw: sent.append(text))

    def boom(question, **kw):
        raise TypeError("run_tools() got an unexpected keyword argument 'stop_when'")

    monkeypatch.setattr(assistant_service, "ask", boom)
    row = service.log_message(db, DIR_IN, "12345", 1, "tạo task A")
    db.commit()
    service.answer_question(db, "12345", "tạo task A", before_id=row.id, ledger=False)
    assert "Em gặp lỗi khi gọi AI" in sent[-1] and "Mã lượt #" in sent[-1] and "TypeError" in sent[-1]


def test_tro_ly_web_co_the_phieu_kho_thi_may_viet_cau_co_dinh(db, seed, monkeypatch):
    """bao-CR-810 kiểm dev lượt 3, 4 (K1a, B1, R2): model nói *đã soạn xong* khi mới có thẻ đề xuất phiếu kho. Thẻ có rồi thì
    câu trả lời là câu máy viết; công cụ báo thiếu thì câu hỏi của model được nối điều máy đã ghi nhận."""
    from app.modules.agent_hub import erp
    from app.modules.assistant import service
    from app.modules.assistant.provider.base import ChatResult
    from app.modules.user.model import User

    outcome: dict = {}

    class P:
        name = "fake"
        supports_tools = True

        def run_tools(self, msgs, *, tools, execute, system, stop_when=None, **kw):
            result = execute("draft_stock_doc", {"kind": "issue"})
            stopped = stop_when("draft_stock_doc", result)
            return ChatResult(text="" if stopped else "Phiếu của công ty nào?", provider="fake", model="m")

    monkeypatch.setattr(service, "get_provider", lambda name=None: P())
    monkeypatch.setattr(erp, "run_tool", lambda db, user, name, args: outcome["value"])
    user = db.get(User, seed.u_req_id)
    outcome["value"] = {"proposal": {"title": "Phiếu xuất"}, "draft": {}}
    text = service.ask("lập phiếu xuất khác kho NM1", db=db, user=user)["text"]
    assert text.startswith("Đây là đề xuất phiếu xuất, CHƯA có phiếu nào.") and "Lập phiếu nháp" in text, text
    outcome["value"] = {"error": "CHƯA soạn được", "understood": "Kho: NM1; Dòng 1: A · 1 · lô L1"}
    text = service.ask("lập phiếu xuất khác kho NM1", db=db, user=user)["text"]
    assert text == "Phiếu của công ty nào?\n\nĐã ghi nhận: Kho: NM1; Dòng 1: A · 1 · lô L1.", text
    #  Câu lỗi cần người dùng trả lời (`ask`): máy dừng và tự dựng câu hỏi, không dùng câu model viết.
    outcome["value"] = {"error": "CHƯA soạn được", "ask": "Kho NM1 chưa gắn công ty. Cho biết phiếu này của công ty nào.",
                        "understood": "Kho: NM1"}
    text = service.ask("lập phiếu xuất khác kho NM1", db=db, user=user)["text"]
    assert text == ("Chưa lập được đề xuất, chưa có phiếu nào. Kho NM1 chưa gắn công ty. Cho biết phiếu này của công ty nào."
                    "\n\nĐã ghi nhận: Kho: NM1."), text


def test_l83_model_tra_cau_trong_thi_may_thay_cau_du_phong(db, seed, monkeypatch):
    """bao-CR-810 kiểm dev lượt 8 L8-3: *Xuất Excel tồn kho Dego Cần Thơ*, model chỉ gọi office_read rồi trả câu trống, màn hiện
    bong bóng rỗng. Câu trống thì máy thay bằng câu dự phòng; câu có chữ thì giữ nguyên."""
    from app.modules.agent_hub import erp
    from app.modules.assistant import service
    from app.modules.assistant.provider.base import ChatResult
    from app.modules.user.model import User

    said: dict = {}

    class P:
        name = "fake"
        supports_tools = True

        def run_tools(self, msgs, *, tools, execute, system, stop_when=None, **kw):
            execute("office_read", {"resource": "stock"})
            return ChatResult(text=said["text"], provider="fake", model="m")

    monkeypatch.setattr(service, "get_provider", lambda name=None: P())
    monkeypatch.setattr(erp, "run_tool", lambda db, user, name, args: {"items": []})
    user = db.get(User, seed.u_req_id)
    for empty in ("", "  \n"):
        said["text"] = empty
        assert service.ask("Xuất Excel tồn kho Dego Cần Thơ", db=db, user=user)["text"] == service.EMPTY_REPLY_NOTE
    said["text"] = "Tồn kho: 0."
    assert service.ask("Xuất Excel tồn kho Dego Cần Thơ", db=db, user=user)["text"] == "Tồn kho: 0."

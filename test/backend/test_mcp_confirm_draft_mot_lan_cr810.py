"""bao-CR-810: mỗi bản nháp chỉ tạo MỘT phiếu khi xác nhận qua cổng MCP (`confirm_draft`).

Tiêu chí: plan `doc/erp/kho/plans/261225-confirm-draft-mot-lan/plan.md` bản 0.2 mục 8 (bài 1 đến 11) và hai lưu ý của biên bản rà
(`DraftKept` bắt trước `DraftError`; lỗi kiểm dữ liệu khi dựng phiếu kho là lỗi trước lúc lưu). Bài 2 (hai lần gọi cùng lúc) chạy trên
MySQL thật: đặt `CR810_MYSQL=1` kèm plugin `on_mysql`.
"""
import os
import threading
from datetime import timedelta
from types import SimpleNamespace

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import get_db
from app.modules.agent_hub import draft_create, erp, mcp, mcp_keys, mcp_settings
from app.modules.assistant import once
from app.modules.assistant.once_model import AssistantOnce, OnceState
from app.modules.user.model import User
from hdld_factory import client_as  # noqa: F401 — fixture của `world`
from test_assistant_ghi_lan_nhan_hang_cr740 import SLIP, kho  # noqa: F401
from test_chuyen_hai_buoc_cr810 import env  # noqa: F401
from test_duyet_phieu_kho_cr810 import world  # noqa: F401


@pytest.fixture
def made(monkeypatch):
    """Hàm tạo phiếu giả: đếm số lần tạo, mã tăng dần. `fail` là hàng đợi lỗi ném ở các lần gọi đầu."""
    state = SimpleNamespace(calls=[], fail=[], submits=[], submit_fail=[])

    def create(db_, user, kind, draft, source=0):
        if state.fail:
            raise state.fail.pop(0)
        state.calls.append((int(user.id), kind, dict(draft), source))
        n = len(state.calls)
        return f"PH{n:05d}", 100 + n

    def submit(db_, user, kind, oid, source=0):
        if state.submit_fail:
            raise state.submit_fail.pop(0)
        state.submits.append((kind, oid))

    monkeypatch.setattr(draft_create, "create", create)
    monkeypatch.setattr(draft_create, "submit", submit)
    monkeypatch.setattr(draft_create, "created_details", lambda db_, kind, oid: [])
    monkeypatch.setattr(draft_create, "missing_for_submit", lambda kind, draft: "")
    monkeypatch.setattr(mcp_settings, "tool_blocked", lambda db_, name, args=None: None)
    monkeypatch.setattr(once, "_doc_gone", lambda db_, kind, oid: False)   # hàm giả không lập phiếu thật trong DB
    return state


REAL_DOC_GONE = once._doc_gone


def _user(db, seed, attr="u_req_id"):
    return db.get(User, getattr(seed, attr))


def _confirm(db, user, kind, draft, **kw):
    return mcp.call_tool(db, user, mcp_keys.SCOPE_WRITE, "confirm_draft", {"kind": kind, "draft": draft, **kw})


def _rows(db, user_id):
    db.expire_all()
    return db.query(AssistantOnce).filter(AssistantOnce.user_id == user_id).all()


# ---------------------------------------------------------------- bài 1, 3, 10: một bản nháp một phiếu

@pytest.mark.parametrize("kind", sorted(draft_create.LABELS))
def test_1_goi_hai_lan_cung_ban_nhap_mot_phieu_moi_loai(db, seed, made, kind):
    user = _user(db, seed)
    draft = {"draft_id": "ab12cd34ef56ab78", "rows": [], "lines": [{"qty": 5}]}
    first = _confirm(db, user, kind, draft)
    again = _confirm(db, user, kind, draft)
    assert "error" not in first and "already_done" not in first, first
    assert len(made.calls) == 1 and made.calls[0][3] == 4                       # kênh MCP vào sổ thay đổi
    assert "draft_id" not in made.calls[0][2]                                   # bỏ mã trước khi tạo phiếu
    assert again["already_done"] is True and again["code"] == first["code"]
    verb = "ghi vào" if kind in ("po_receipt", "supplier_quote") else "lập"
    assert again["note"].startswith(f"Bản nháp này đã {verb} {first['code']} trước đó"), again["note"]


def test_3_hai_lan_soan_nhap_giong_nhau_la_hai_phieu(db, seed, made):
    user = _user(db, seed)
    one = _confirm(db, user, "ticket", {"draft_id": "nhap-mot", "subject": "Máy in"})
    two = _confirm(db, user, "ticket", {"draft_id": "nhap-hai", "subject": "Máy in"})
    assert len(made.calls) == 2 and one["code"] != two["code"] and "already_done" not in two


def test_10_hai_nguoi_cung_noi_dung_hai_phieu(db, seed, made):
    draft = {"subject": "Máy in hỏng"}
    _confirm(db, _user(db, seed), "ticket", draft)
    _confirm(db, _user(db, seed, "u_nstm_id"), "ticket", draft)
    assert len(made.calls) == 2


def test_soan_nhap_qua_cong_gan_draft_id_ca_nhanh_de_nghi_thanh_toan(db, seed, monkeypatch):
    monkeypatch.setattr(mcp_settings, "tool_blocked", lambda db_, name, args=None: None)
    monkeypatch.setattr(erp, "run_tool", lambda db_, user, name, args: {"draft": {"payable_ids": [1]}, "summary": []})
    user = _user(db, seed)
    a = mcp.call_tool(db, user, mcp_keys.SCOPE_WRITE, "draft_payment_request", {})
    b = mcp.call_tool(db, user, mcp_keys.SCOPE_WRITE, "draft_leave_request", {})
    ids = {a["draft"]["draft_id"], b["draft"]["draft_id"]}
    assert len(ids) == 2 and all(len(i) == 16 for i in ids)


# ---------------------------------------------------------------- bài 4, 5: cách tính dấu

def test_4_khong_draft_id_trong_15_phut_mot_phieu_qua_15_phut_phieu_moi(db, seed, made):
    user = _user(db, seed)
    draft = {"subject": "Máy in", "qty": 1}
    _confirm(db, user, "ticket", draft)
    assert _confirm(db, user, "ticket", draft)["already_done"] is True and len(made.calls) == 1
    row = _rows(db, user.id)[0]
    row.created_at = row.created_at - timedelta(minutes=16)
    db.commit()
    fresh = _confirm(db, user, "ticket", draft)
    assert "already_done" not in fresh and len(made.calls) == 2


def test_5_co_draft_id_model_viet_lai_json_van_mot_phieu_kem_cau_noi_dung_khac(db, seed, made):
    user = _user(db, seed)
    _confirm(db, user, "purchase", {"draft_id": "x1", "note": "Gấp", "lines": [{"qty": 5}], "extra": None})
    again = _confirm(db, user, "purchase", {"lines": [{"qty": "5"}], "note": " Gấp ", "draft_id": "x1"})
    assert len(made.calls) == 1 and again["already_done"] is True
    assert once.CHANGED_NOTE in again["note"]
    same = _confirm(db, user, "purchase", {"draft_id": "x1", "note": "Gấp", "lines": [{"qty": 5}], "extra": None})
    assert once.CHANGED_NOTE not in same["note"]


def test_5_khong_draft_id_dao_khoa_va_so_thuc_nguyen_cung_dau():
    a = once.once_key("leave", {"a": 1, "b": [{"qty": 5}], "t": "Nghi\u0300"})
    b = once.once_key("leave", {"t": "Nghì", "b": [{"qty": 5.0}], "a": 1})
    assert a[0] == b[0] and a[2] is False
    assert once.once_key("leave", {"draft_id": "k", "a": 1})[0] == once.once_key("leave", {"draft_id": "k", "a": 2})[0]
    assert once.once_key("leave", {"a": 1})[0] != once.once_key("survey", {"a": 1})[0]


# ---------------------------------------------------------------- bài 6, 7: gỡ / giữ dấu khi lỗi

def test_6_loi_chac_chan_chua_luu_thi_go_dau_goi_lai_lap_duoc(db, seed, made):
    user = _user(db, seed)
    made.fail.append(draft_create.DraftError("Tài khoản này không có quyền tạo phiếu hỗ trợ."))
    draft = {"draft_id": "q1", "subject": "x"}
    assert "không có quyền" in _confirm(db, user, "ticket", draft)["error"]
    assert _rows(db, user.id) == []
    ok = _confirm(db, user, "ticket", draft)
    assert ok["ok"] is True and len(made.calls) == 1


def test_7_loi_la_giu_dau_trang_thai_3_goi_lai_khong_lap(db, seed, made):
    user = _user(db, seed)
    made.fail.append(RuntimeError("DB từ chối"))
    draft = {"draft_id": "q2", "subject": "x"}
    assert _confirm(db, user, "ticket", draft)["error"] == once.UNCLEAR_MESSAGE
    assert [r.state for r in _rows(db, user.id)] == [OnceState.UNCLEAR]
    assert _confirm(db, user, "ticket", draft)["error"] == once.UNCLEAR_MESSAGE and made.calls == []


def test_7_dang_ghi_tra_cau_cho_qua_hai_phut_thanh_chua_ro(db, seed, made):
    user = _user(db, seed)
    key, content, _ = once.once_key("ticket", {"draft_id": "q3"})
    db.add(AssistantOnce(user_id=user.id, once_key=key, content_hash=content, kind="ticket", state=int(OnceState.WRITING),
                         created_at=once.now_utc()))
    db.commit()
    assert _confirm(db, user, "ticket", {"draft_id": "q3"})["error"] == once.WRITING_MESSAGE
    row = _rows(db, user.id)[0]
    row.created_at = row.created_at - timedelta(minutes=3)
    db.commit()
    assert _confirm(db, user, "ticket", {"draft_id": "q3"})["error"] == once.UNCLEAR_MESSAGE and made.calls == []


def test_7_phieu_da_lap_bi_xoa_thi_bao_xoa(db, seed, made, monkeypatch):
    user = _user(db, seed)
    _confirm(db, user, "leave", {"draft_id": "q4"})
    monkeypatch.setattr(once, "_doc_gone", REAL_DOC_GONE)
    monkeypatch.setattr(draft_create, "_doc_of", lambda db_, kind, oid: None)
    out = _confirm(db, user, "leave", {"draft_id": "q4"})
    assert out["error"] == "Phiếu PH00001 lập từ bản nháp này đã bị xóa. Cần phiếu mới thì soạn lại bản nháp."


def test_7_ke_hoach_khi_bat_duyet_goi_hai_lan_mot_de_xuat(db, seed, monkeypatch):
    from app.modules.ai_plan import service as ai_plan

    proposals = []
    monkeypatch.setattr(mcp_settings, "tool_blocked", lambda db_, name, args=None: None)
    monkeypatch.setattr(draft_create, "_check_permission", lambda db_, user, kind: None)
    monkeypatch.setattr(ai_plan, "review_enabled", lambda: True)
    monkeypatch.setattr(ai_plan, "submit_for_review", lambda db_, user, draft: proposals.append(1) or SimpleNamespace(id=7))
    user = _user(db, seed)
    first = _confirm(db, user, "work_plan", {"draft_id": "kh1", "title": "Kế hoạch"})
    again = _confirm(db, user, "work_plan", {"draft_id": "kh1", "title": "Kế hoạch"})
    assert "đã lưu thành đề xuất #7 chờ duyệt" in first["error"] and len(proposals) == 1
    assert again["error"].startswith("Bản nháp này đã xử lý trước đó. Kế hoạch CHƯA tạo việc")
    assert [r.state for r in _rows(db, user.id)] == [OnceState.PARTIAL]


def test_7_phieu_kho_loi_kiem_du_lieu_truoc_khi_luu_la_draft_error_go_dau(db, seed, monkeypatch):
    from pydantic import ValidationError

    from app.modules.assistant.tools import stock_draft_tool
    from app.modules.stock.schema import StockDocCreate

    try:
        StockDocCreate()
    except ValidationError as e:
        bad = e

    def broken(*a, **k):
        raise bad

    monkeypatch.setattr(mcp_settings, "tool_blocked", lambda db_, name, args=None: None)
    monkeypatch.setattr(stock_draft_tool, "confirm_stock_draft", broken)
    user = _user(db, seed)
    out = _confirm(db, user, "stock_doc", {"draft_id": "k1", "kind": "issue"})
    assert out["error"].startswith("Bản nháp phiếu kho chưa hợp lệ") and _rows(db, user.id) == []


def test_7_nhan_hang_hai_dmh_loi_o_don_thu_hai_giu_dau_goi_lai_khong_ghi_them(kho, db, mcp_all_groups, monkeypatch):  # noqa: F811
    from app.modules.purchase_order import service as po_service

    drafted = mcp.call_tool(db, kho.staff, mcp_keys.SCOPE_WRITE, "draft_po_receipt",
                            {"supplier": "Bao bì nhựa Phương Nam", "slip_date": "2026-11-06", "slip_no": "XK-0815",
                             "lines": SLIP})
    real, seen = po_service.update_po, []

    def second_fails(db_, pid, payload, uid):
        seen.append(pid)
        if len(seen) == 2:
            raise HTTPException(400, "Đơn đang khóa")
        return real(db_, pid, payload, uid)

    monkeypatch.setattr(po_service, "update_po", second_fails)
    out = _confirm(db, kho.staff, "po_receipt", drafted["draft"])
    assert out["error"].startswith("Đã ghi PO00712. PO00807 chưa ghi: Đơn đang khóa. Phần còn lại thì soạn nháp mới, chỉ gồm PO00807")
    again = _confirm(db, kho.staff, "po_receipt", drafted["draft"])
    assert again["error"].startswith("Bản nháp này đã xử lý trước đó. Đã ghi PO00712.") and len(seen) == 2
    assert [r.state for r in _rows(db, kho.staff.id)] == [OnceState.PARTIAL]


def test_7_nhan_hang_loi_ngay_don_dau_go_dau_goi_lai_ghi_duoc(kho, db, mcp_all_groups, monkeypatch):  # noqa: F811
    from app.modules.purchase_order import service as po_service

    drafted = mcp.call_tool(db, kho.staff, mcp_keys.SCOPE_WRITE, "draft_po_receipt",
                            {"supplier": "Bao bì nhựa Phương Nam", "slip_date": "2026-11-06", "lines": SLIP})
    real = po_service.update_po
    monkeypatch.setattr(po_service, "update_po", lambda *a, **k: (_ for _ in ()).throw(HTTPException(400, "Đơn đang khóa")))
    assert _confirm(db, kho.staff, "po_receipt", drafted["draft"])["error"] == "PO00712 chưa ghi: Đơn đang khóa"
    assert _rows(db, kho.staff.id) == []
    monkeypatch.setattr(po_service, "update_po", real)
    ok = _confirm(db, kho.staff, "po_receipt", drafted["draft"])
    assert ok["ok"] is True and ok["code"] == "PO00712, PO00807"


def test_phieu_kho_that_goi_hai_lan_mot_phieu(env, world, mcp_all_groups):  # noqa: F811
    from app.modules.stock.model import StockDoc

    user = world["maker"]
    drafted = mcp.call_tool(env.db, user, mcp_keys.SCOPE_WRITE, "draft_stock_doc",
                            {"kind": "issue", "warehouse_code": "NM1", "reason": "Xuất khác",
                             "lines": [{"product_code": env.chai.code, "qty": 3, "brand_code": env.ida.code}]})
    before = env.db.query(StockDoc).count()
    first = _confirm(env.db, user, "stock_doc", drafted["draft"])
    again = _confirm(env.db, user, "stock_doc", drafted["draft"])
    env.db.expire_all()
    assert first["ok"] is True and env.db.query(StockDoc).count() == before + 1
    assert again["already_done"] is True and again["id"] == first["id"]
    assert "đã hủy" not in again["note"]

    #  Rà mã plan 2 (Agent 4, 25/12): phiếu đã lập rồi bị hủy thì gọi lại vẫn trả phiếu cũ nhưng nói rõ đã hủy.
    from app.core.stock_codes import StockDocStatus

    env.db.get(StockDoc, first["id"]).status = int(StockDocStatus.CANCELLED)
    env.db.commit()
    cancelled = _confirm(env.db, user, "stock_doc", drafted["draft"])
    assert cancelled["already_done"] is True and f"Phiếu {first['code']} nay đã hủy" in cancelled["note"]


# ---------------------------------------------------------------- bài 8: gửi duyệt

def test_8_gui_duyet_hong_tra_ma_phieu_goi_lai_gui_duyet_dung_phieu_do(db, seed, made):
    user = _user(db, seed)
    made.submit_fail.append(draft_create.DraftError("Chưa có người duyệt"))
    draft = {"draft_id": "np1", "from_date": "2026-12-28"}
    first = _confirm(db, user, "leave", draft, submit=True)
    assert first["ok"] is True and first["code"] == "PH00001" and first["submitted"] is False
    assert first["submit_error"] == "Chưa có người duyệt"
    assert first["note"].startswith("Đã lập phiếu PH00001 ở Nháp nhưng chưa gửi duyệt được: Chưa có người duyệt")
    again = _confirm(db, user, "leave", draft, submit=True)
    assert len(made.calls) == 1 and made.submits == [("leave", 101)]
    assert again["submitted"] is True and again["already_done"] is True
    third = _confirm(db, user, "leave", draft, submit=True)
    assert made.submits == [("leave", 101)] and third["submitted"] is True      # đã gửi duyệt: không gửi lần nữa


def test_8_once_id_cua_nguoi_khac_khong_danh_dau_duoc(db, seed, made):
    user, other = _user(db, seed), _user(db, seed, "u_nstm_id")
    _confirm(db, user, "leave", {"draft_id": "np2"})
    row = _rows(db, user.id)[0]
    once.mark_submitted(db, other, row.id)
    assert _rows(db, user.id)[0].submitted is False
    once.mark_submitted(db, user, row.id)
    assert _rows(db, user.id)[0].submitted is True


def test_tra_lai_phieu_de_nghi_thanh_toan_van_noi_bo_qua_submit(db, seed, made):
    user = _user(db, seed)
    _confirm(db, user, "payment", {"draft_id": "tt1"}, submit=True)
    again = _confirm(db, user, "payment", {"draft_id": "tt1"}, submit=True)
    assert again["already_done"] is True and "đã bỏ qua submit" in again["note"] and made.submits == []


def test_don_dau_qua_90_ngay(db, seed, made):
    user = _user(db, seed)
    _confirm(db, user, "ticket", {"draft_id": "cu"})
    _confirm(db, user, "ticket", {"draft_id": "moi"})
    old = next(r for r in _rows(db, user.id) if r.entity_id == 101)
    old.created_at = old.created_at - timedelta(days=91)
    db.commit()
    assert once.cleanup(db) == 1 and [r.entity_id for r in _rows(db, user.id)] == [102]


# ---------------------------------------------------------------- bài 9: chế độ tách qua cổng B

@pytest.fixture
def gateway(db, monkeypatch):
    from app.modules.agent_gateway.controller import router as gw_router

    gw = FastAPI()
    gw.include_router(gw_router)
    gw.dependency_overrides[get_db] = lambda: db
    client = TestClient(gw)
    monkeypatch.setattr(settings, "AGENT_SERVICE_SECRET", "khoa-ky-thu-nghiem")
    monkeypatch.setattr(settings, "AGENT_GATEWAY_URL", "http://erp.test")
    monkeypatch.setattr(settings, "AGENT_MODE", "service")
    monkeypatch.setattr(erp, "_remote", None)
    calls = []

    def fake_request(method, url, params=None, data=None, headers=None, timeout=0, **kw):
        path = url.replace("http://erp.test", "")
        calls.append((method, path, data))
        return client.request(method, path, params=params, content=data, headers=headers)

    monkeypatch.setattr(erp.requests, "request", fake_request)
    yield calls
    monkeypatch.setattr(erp, "_remote", None)


def test_9_che_do_tach_qua_cong_b_mot_phieu_va_kenh_mcp(db, seed, made, gateway):
    user = SimpleNamespace(id=seed.u_req_id)
    draft = {"draft_id": "tach1", "subject": "x"}
    first = mcp._confirm_draft(db, user, {"kind": "ticket", "draft": draft})
    again = mcp._confirm_draft(db, user, {"kind": "ticket", "draft": draft})
    assert [c[1] for c in gateway if c[1].endswith("/create")] == ["/api/agent-gw/draft/create"] * 2
    assert len(made.calls) == 1 and made.calls[0][3] == 4 and again["already_done"] is True
    assert again["code"] == first["code"]


def test_9_che_do_tach_erp_tra_loi_qua_30_giay_thi_dan_goi_lai_dung_ban_nhap(db, seed, monkeypatch):
    monkeypatch.setattr(settings, "AGENT_SERVICE_SECRET", "khoa-ky-thu-nghiem")
    monkeypatch.setattr(settings, "AGENT_GATEWAY_URL", "http://erp.test")
    monkeypatch.setattr(settings, "AGENT_MODE", "service")
    monkeypatch.setattr(erp, "_remote", None)
    monkeypatch.setattr(mcp_settings, "tool_blocked", lambda db_, name, args=None: None)

    def slow(*a, **k):
        raise erp.requests.ReadTimeout("chậm")

    monkeypatch.setattr(erp.requests, "request", slow)
    try:
        out = mcp._confirm_draft(db, SimpleNamespace(id=seed.u_req_id), {"kind": "ticket", "draft": {"draft_id": "t"}})
    finally:
        monkeypatch.setattr(erp, "_remote", None)
    assert out["error"] == erp.ONCE_TIMEOUT_MESSAGE


# ---------------------------------------------------------------- bài 2: hai lần gọi cùng lúc (MySQL)

@pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 (kèm plugin on_mysql)")
def test_2_hai_lan_goi_cung_luc_mysql_mot_phieu(db, seed, monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    bind = db.get_bind()
    if bind.dialect.name != "mysql":
        pytest.skip("chỉ có nghĩa trên MySQL")
    db.commit()
    started, release, calls = threading.Event(), threading.Event(), []

    def slow_create(db_, user, kind, draft, source=0):
        calls.append(1)
        started.set()
        release.wait(20)
        return "PH00001", 101

    monkeypatch.setattr(draft_create, "create", slow_create)
    monkeypatch.setattr(once, "_doc_gone", lambda db_, kind, oid: False)
    engine = create_engine(bind.url.render_as_string(hide_password=False), pool_size=2)
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    user, draft, box = SimpleNamespace(id=seed.u_req_id), {"draft_id": "dongthoi"}, {}

    def first():
        with Session() as s:
            box["first"] = once.create_once(s, user, "ticket", draft)

    worker = threading.Thread(target=first)
    try:
        worker.start()
        assert started.wait(20)
        with Session() as s:
            with pytest.raises(draft_create.DraftError) as e:
                once.create_once(s, user, "ticket", draft)
            assert str(e.value) == once.WRITING_MESSAGE
        release.set()
        worker.join(20)
        with Session() as s:
            again = once.create_once(s, user, "ticket", draft)
    finally:
        release.set()
        engine.dispose()
    assert len(calls) == 1 and again["already_done"] is True and again["code"] == box["first"]["code"]

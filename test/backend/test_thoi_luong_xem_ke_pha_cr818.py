"""duoc-CR-818 phase-03 mục 2 (K1-K15): kẻ phá và ca thiếu của rà cổng 2 — nhịp giả, id lạ, bản không có quyền, dồn nhịp, thân lớn,
phiên rỗng, phạm vi duyệt, thu quyền giữa phiên, hai tab, tắt công tắc giữa phiên — (S) SQLite."""
import json
from datetime import timedelta
from types import SimpleNamespace

import pytest

from app.core import app_settings
from app.core.bom_codes import FormulaViewEndReason as R
from app.core.rate_limit import GROUP_FORMULA_VIEW_OPEN, classify_heavy_group
from app.modules.formula_view_session import access
from app.modules.formula_view_session.model import FormulaViewSession as S
from cr818_helpers import STATS, URL, add_session, beat, data, end, env, open_, opened, session  # noqa: F401
from san_pham_p4_api_cr814 import bom_client, client_as, fk_db  # noqa: F401
from test_tran_tan_suat_cr729 import _hit, fake_redis  # noqa: F401


def _details(res):
    return res.json()["error"]["details"]


def _count_s(db):
    return db.query(S).count()


# ── K1, K2, K3 ────────────────────────────────────────────────────────────────────
def test_k1_other_users_session_and_unknown_ids(env):
    sid = opened(env)
    other = env.client_as(env.world.actor("a2"))                          # đăng nhập, không cần khóa nào để nhịp
    env.clk.advance(30)
    assert beat(other, sid, 1, 0, 1000).status_code == 404                # không lộ phiên có tồn tại
    assert end(other, sid, 1, 0, 1000).status_code == 404
    assert beat(env.c, 987654, 1, 0, 1000).status_code == 404
    assert env.c.post(f"{URL}/-1/beat", json={"seq": 1, "active_ms": 0, "visible_ms": 0}).status_code == 422
    assert env.c.post(f"{URL}/abc/beat", json={"seq": 1, "active_ms": 0, "visible_ms": 0}).status_code == 422
    assert env.c.post(f"{URL}/99999999999999999999/end", json={"seq": 1, "active_ms": 0, "visible_ms": 0}).status_code == 422
    assert session(env.db, sid).visible_ms == 0 and session(env.db, sid).beat_count == 0


@pytest.mark.parametrize("extra", [{"started_at": "2026-01-01T00:00:00"}, {"now": 5}, {"user_id": 9}, {"foo": 1}])
def test_k2_extra_fields_are_rejected_everywhere(env, extra):
    sid = opened(env)
    base = {"seq": 1, "active_ms": 0, "visible_ms": 0}
    assert env.c.post(f"{URL}/{sid}/beat", json={**base, **extra}).status_code == 422
    assert env.c.post(f"{URL}/{sid}/end", json={**base, **extra}).status_code == 422
    assert env.c.post(URL, json={"bom_id": env.bom, **extra}).status_code == 422


@pytest.mark.parametrize("field,value", [("active_ms", -1), ("visible_ms", 120_001), ("active_ms", 1.5), ("visible_ms", "5"),
                                         ("visible_ms", True), ("seq", 0), ("seq", 100_001), ("seq", "1"), ("active_ms", None)])
def test_k3_bad_numbers_are_422(env, field, value):
    sid = opened(env)
    body = {"seq": 1, "active_ms": 0, "visible_ms": 0, field: value}
    assert env.c.post(f"{URL}/{sid}/beat", json=body).status_code == 422
    assert session(env.db, sid).beat_count == 0


def test_k3_bad_bom_id_is_422(env):
    for value in (0, -1, "1", 1.0, None, 2**63):
        assert env.c.post(URL, json={"bom_id": value}).status_code == 422, value


# ── K4: bất biến tổng dồn ─────────────────────────────────────────────────────────
def _invariants(row):
    span_ms = int((row.last_beat_at - row.started_at).total_seconds() * 1000)
    assert row.visible_ms <= span_ms + 2000, (row.visible_ms, span_ms)
    assert row.active_ms <= row.visible_ms


def test_k4_thousand_beats_without_time_passing_add_nothing(env):
    sid = opened(env)
    for i in range(1, 1001):
        res = beat(env.c, sid, 1, 120000, 120000)
        assert res.status_code == 200 and res.json()["data"]["accepted"] is False
    row = session(env.db, sid)
    assert (row.visible_ms, row.active_ms, row.beat_count) == (0, 0, 0)


def test_k4_fast_sender_never_exceeds_server_time_plus_two_seconds(env):
    sid = opened(env)
    accepted_at, count = [], 0
    for _ in range(20):                                                   # mỗi nhịp sau 3 giây giả, luôn khai 120 giây
        env.clk.advance(3)
        got = data(beat(env.c, sid, count + 1, 120000, 120000))
        if got["accepted"]:
            count += 1
            accepted_at.append(env.clk.off)
        row = session(env.db, sid)
        _invariants(row)
        assert row.beat_count == count
    assert all(b - a >= 5 for a, b in zip(accepted_at, accepted_at[1:]))
    assert count == 10                                                    # 3, 6, 12, 18...: nhịp cách dưới 5 giây bị bỏ
    row = session(env.db, sid)
    assert row.visible_ms <= (env.clk.off - 0) * 1000 + 2000


def test_k4_five_second_sender_is_bounded_by_total_not_by_beats(env):
    sid = opened(env)
    for seq in range(1, 21):
        env.clk.advance(5)
        data(beat(env.c, sid, seq, 120000, 120000))
        _invariants(session(env.db, sid))
    assert session(env.db, sid).visible_ms == 100_000 + 2000              # 20 nhịp x 5 giây + 2 giây, không phải 20 x 7 giây


# ── K5: trần tần suất ─────────────────────────────────────────────────────────────
def test_k5_only_the_open_route_is_a_heavy_group():
    assert classify_heavy_group("POST", URL) == GROUP_FORMULA_VIEW_OPEN
    assert classify_heavy_group("POST", f"{URL}/12/beat") is None
    assert classify_heavy_group("POST", f"{URL}/12/end") is None
    assert classify_heavy_group("GET", URL) is None
    assert classify_heavy_group("GET", STATS) is None


def test_k5_open_gets_429_after_the_heavy_ceiling_but_beat_does_not(fake_redis):
    # Mức nặng của bài là 2 lượt mỗi phút (fixture đặt), mức chung 5.
    assert _hit(3, path=URL, method="POST", user_id=7) == [200, 200, 429]
    assert _hit(5, path=f"{URL}/12/beat", method="POST", user_id=8) == [200] * 5       # chỉ chịu mức chung


# ── K6 ────────────────────────────────────────────────────────────────────────────
def test_k6_open_outside_read_scope_is_404_and_writes_nothing(env, monkeypatch):
    from app.modules.formula_view_session import controller
    monkeypatch.setattr(controller, "get_scoped", lambda *a, **k: None)
    assert open_(env.c, env.bom).status_code == 404
    assert _count_s(env.db) == 0
    assert open_(env.client_as(env.world.actor("a3")), env.bom).status_code == 403


# ── K7 ────────────────────────────────────────────────────────────────────────────
def test_k7_beat_after_end_is_409_closed_and_adds_nothing(env):
    sid = opened(env)
    env.clk.advance(30)
    data(end(env.c, sid, 1, 0, 20000))
    res = beat(env.c, sid, 2, 0, 20000)
    assert res.status_code == 409 and _details(res) == {"code": "closed", "end_reason": R.CLIENT, "beat_count": 1}
    assert session(env.db, sid).visible_ms == 20000


# ── K8 ────────────────────────────────────────────────────────────────────────────
def test_k8_huge_body_is_413_before_parsing(env):
    sid = opened(env)
    big = b'{"seq":1,"active_ms":0,"visible_ms":0,"pad":"' + b"x" * 1_000_000 + b'"}'
    for url in (URL, f"{URL}/{sid}/beat", f"{URL}/{sid}/end"):
        assert env.c.post(url, content=big, headers={"content-type": "application/json"}).status_code == 413
    assert env.c.post(f"{URL}/{sid}/beat", content=b"{not json", headers={"content-type": "application/json"}).status_code == 422


# ── K9: phiên rỗng ───────────────────────────────────────────────────────────────
def test_k9_open_then_end_zero_and_never_again_is_silent(env):
    sid = opened(env)
    data(end(env.c, sid, 1, 0, 0))
    env.clk.advance(3600)
    item = data(env.c.get(STATS, params={"bom_id": env.bom}))["items"][0]
    assert (item["sessions"], item["silent_sessions"], item["unmeasured_views"]) == (1, 1, 0)


def test_k9_a_session_that_never_beat_and_went_stale_is_silent(env):
    opened(env)
    env.clk.advance(3600)
    item = data(env.c.get(STATS, params={"bom_id": env.bom}))["items"][0]
    assert item["silent_sessions"] == 1


def test_k9_a_fresh_open_session_is_not_silent_yet(env):
    opened(env)
    env.clk.advance(60)
    assert data(env.c.get(STATS, params={"bom_id": env.bom}))["items"][0]["silent_sessions"] == 0


# ── K10: phạm vi theo hành động duyệt ─────────────────────────────────────────────
def test_k10_stats_and_history_scope_with_the_approve_action(env, monkeypatch):
    calls = []

    def deny(*a, **k):
        calls.append(a[6] if len(a) > 6 else k.get("action"))
        return None

    monkeypatch.setattr(access, "get_scoped", deny)
    assert env.c.get(STATS, params={"bom_id": env.bom}).status_code == 404
    opened(env)
    items = data(env.c.get("/api/product-history", params={"object": "bom", "id": env.bom}))["items"]
    view = next(i for i in items if i["action"] == "formula_view")
    assert "view_sessions" not in view and "view_active_seconds" not in view
    assert calls == ["approve", "approve"]


# ── K11: thu quyền giữa phiên ─────────────────────────────────────────────────────
def test_k11_revoking_bom_read_keeps_the_open_session_but_blocks_new_ones(env):
    from app.core.auth import perm_cache_clear
    from app.modules.role.model import Permission
    from app.modules.user.model import UserRole
    actor = env.world.actor("a2")
    client = bom_client(env.world, env.client_as, actions=("read",), key="a2")
    sid = data(open_(client, env.bom))["session_id"]
    env.db.query(Permission).filter(Permission.entity == "bom").delete()
    env.db.query(UserRole).filter(UserRole.user_id == actor.user.id).delete()
    env.db.commit()
    perm_cache_clear(actor.user.id)
    env.clk.advance(30)
    assert data(beat(client, sid, 1, 1000, 25000))["accepted"] is True    # chốt: phiên đã mở, dữ liệu đã ở trình duyệt
    assert open_(client, env.bom).status_code == 403


# ── K12: hai tab ──────────────────────────────────────────────────────────────────
def test_k12_two_tabs_make_two_sessions(env):
    a, b = opened(env), opened(env)
    env.clk.advance(30)
    data(beat(env.c, a, 1, 20000, 28000))
    data(beat(env.c, b, 1, 20000, 28000))
    item = data(env.c.get(STATS, params={"bom_id": env.bom}))["items"][0]
    assert item["sessions"] == 2 and item["visible_seconds"] == 56 and item["span_seconds"] == 60


# ── K13: tắt công tắc giữa phiên ──────────────────────────────────────────────────
def test_k13_switch_off_mid_session_stops_measuring_and_can_resume(env):
    sid = opened(env)
    env.clk.advance(30)
    app_settings._cache["formula_view_timing_enabled"] = "false"
    got = data(beat(env.c, sid, 1, 20000, 25000))
    assert got["accepted"] is False and got["closed"] is True
    assert data(end(env.c, sid, 1, 20000, 25000)) == {"beat_count": 0}
    row = session(env.db, sid)
    assert row.visible_ms == 0 and row.end_reason == R.OPEN
    app_settings._cache["formula_view_timing_enabled"] = "true"
    assert data(open_(env.c, env.bom))["session_id"] not in (None, sid)


# ── K14: bài canh đường không ghi nhật ký request ─────────────────────────────────
def test_k14_session_prefix_is_in_skip_list_and_stats_prefix_is_not():
    from app.core import logging_policy as lp
    assert "/api/formula-view-sessions" in lp.SKIP_PATH_PREFIXES
    assert not any("/api/formula-view-stats".startswith(p) for p in lp.SKIP_PATH_PREFIXES)


# ── K15: không lộ thừa ────────────────────────────────────────────────────────────
def test_k15_stats_rows_have_only_the_documented_keys(env):
    add_session(env.db, env.clk, user_id=env.uid, bom_id=env.bom, started_ago=100, span=50, visible_ms=40000)
    got = data(env.c.get(STATS, params={"bom_id": env.bom}))
    assert set(got) == {"items", "period_days"}
    assert set(got["items"][0]) == {"user_id", "user_name", "sessions", "span_seconds", "visible_seconds", "active_seconds",
                                    "longest_active_seconds", "last_viewed_at", "silent_sessions", "unmeasured_views"}
    assert "@" not in json.dumps(got) and "login_session_id" not in json.dumps(got)


def test_open_response_has_only_three_keys(env):
    assert set(data(open_(env.c, env.bom))) == {"session_id", "beat_seconds", "idle_seconds"}


# ── Script MySQL chỉ được đụng database tạm ───────────────────────────────────────
@pytest.mark.parametrize("name,ok", [("sp_cr818_a", True), ("rv_x", True), ("procurement", False), ("sp_thu", False),
                                     ("prod_snap", False), ("sp_p5_a", False), ("", False), ("mysql", False)])
def test_mysql_script_only_accepts_scratch_database_names(name, ok):
    from scripts.kiem_cr818_mysql import write_target_error
    assert (write_target_error(name) is None) is ok


# ── Rà mã N-1, N-2, N-5, G-4 ──────────────────────────────────────────────────────
def _silent_of(env, bom=None):
    items = data(env.c.get(STATS, params={"bom_id": bom or env.bom}))["items"]
    return items[0]["silent_sessions"] if items else 0


def test_n1_empty_sessions_opened_during_a_long_session_stay_silent(env):
    """Một phiên dài còn sống (tab A) rồi mở / đóng nhiều phiên rỗng bên trong: phiên khác bắt đầu TRONG lúc phiên rỗng còn sống
    KHÔNG phải *đi tiếp*; chỉ phiên mở SAU khi phiên rỗng kết thúc mới tính."""
    long_one = opened(env)
    for _ in range(5):
        env.clk.advance(60)                                           # cách nhau xa hơn 10 giây: không ai đi tiếp
        empty = opened(env)
        data(end(env.c, empty, 1, 0, 0))
    env.clk.advance(3600)
    assert _silent_of(env) == 6                                       # 5 rỗng + phiên dài chưa nhịp nào (đã hết hạn)
    assert session(env.db, long_one).end_reason == R.OPEN


def test_n1_two_empty_sessions_opened_in_the_same_second_are_not_both_hidden(env):
    a, b = opened(env), opened(env)                                   # cùng giây (StrictMode, hai tab)
    data(end(env.c, a, 1, 0, 0))
    data(end(env.c, b, 1, 0, 0))
    env.clk.advance(3600)
    assert _silent_of(env) == 1                                       # chỉ phiên sau cùng; phiên trước đã "đi tiếp" sang phiên sau


def test_n1_next_session_started_while_empty_one_was_still_alive_is_not_moving_on(env):
    first = opened(env)
    env.clk.advance(30)
    opened(env)                                                       # tab khác mở khi `first` còn sống
    env.clk.advance(30)
    data(end(env.c, first, 1, 0, 0))                                  # `first` kết thúc 60 giây sau lúc phiên kia mở
    env.clk.advance(3600)
    assert _silent_of(env) == 2                                       # `first` rỗng thật; phiên kia chưa nhịp nào và hết hạn


def test_n1_only_sessions_started_after_the_end_count_as_moving_on(env):
    a = opened(env)
    env.clk.advance(5)
    data(end(env.c, a, 1, 0, 0))
    env.clk.advance(9)
    b = opened(env)                                                   # 9 giây sau khi `a` kết thúc: đi tiếp
    env.clk.advance(20)
    data(end(env.c, b, 1, 20000, 20000))
    env.clk.advance(3600)
    assert _silent_of(env) == 0
    c_ = opened(env)
    data(end(env.c, c_, 1, 0, 0))
    env.clk.advance(11)
    opened(env)                                                       # 11 giây: quá hạn đi tiếp
    env.clk.advance(3600)
    assert _silent_of(env) == 2                                       # c_ và phiên cuối chưa nhịp


def test_n2_silent_query_is_one_window_scan_not_a_correlated_exists(env):
    from sqlalchemy import select

    from app.modules.formula_view_session import clock, stats_service
    now = clock.db_now(env.db)
    nxt = stats_service._next_start_subquery(env.bom, now - timedelta(days=90))
    sql = str(stats_service.sessions_query(env.db, env.bom, now - timedelta(days=90), now).compile(env.db.get_bind(), compile_kwargs={"literal_binds": True}))
    assert "lead(" in sql.lower() and " over " in sql.lower() and "EXISTS" not in sql.upper()    # một lượt quét tuyến tính, không truy vấn con tương quan
    assert nxt is not None


def test_n5_close_timeout_loses_to_a_beat_that_just_landed(env, monkeypatch):
    """Nhịp B đọc ảnh chụp cũ thấy quá hạn, nhưng nhịp A vừa cập nhật phiên: B không được đóng nhầm phiên đang sống."""
    from app.modules.formula_view_session import beat_service
    sid = opened(env)
    env.clk.advance(30)
    data(beat(env.c, sid, 1, 0, 25000))
    stale_view = beat_service._load(env.db, sid, env.uid)              # ảnh chụp cũ: beat_count = 1
    env.clk.advance(30)
    data(beat(env.c, sid, 2, 0, 25000))                               # nhịp khác cập nhật phiên
    env.clk.advance(700)
    stale_view = SimpleNamespace(**{**stale_view._mapping, "last_beat_at": env.clk() - timedelta(seconds=700)})
    with pytest.raises(beat_service.SessionRejected) as exc:
        beat_service._close_timeout(env.db, env.uid, stale_view)
    assert exc.value.code == "conflict" and exc.value.details["beat_count"] == 2
    assert session(env.db, sid).end_reason == R.OPEN


def test_g4_a_rate_limited_open_leaves_the_view_as_unmeasured(env, fake_redis, monkeypatch):
    """Mở bị 429 thì không có phiên, mà lượt xem (dòng `formula_view` do GET ghi) hiện ở *không đo được*, không biến mất."""
    from app.core.config import settings
    from cr818_helpers import formula_view_rows
    from test_thoi_luong_xem_cong_thuc_cr818 import _second_formula_bom
    other = _second_formula_bom(env)
    monkeypatch.setattr(settings, "RATE_LIMIT_ANON_PER_MINUTE", 100)
    monkeypatch.setattr(settings, "RATE_LIMIT_PER_MINUTE", 100)
    monkeypatch.setattr(settings, "RATE_LIMIT_HEAVY_PER_MINUTE", 1)
    data(env.c.get(f"/api/boms/{other}"))                              # ghi dòng `formula_view` của bản thứ hai
    assert len(formula_view_rows(env.db, env.uid, other)) == 1
    assert open_(env.c, env.bom).status_code == 200                    # lượt mở đầu
    res = open_(env.c, other)
    assert res.status_code == 429 and res.json()["error"]["code"] == "rate_limited"
    assert env.db.query(S).filter_by(bom_id=other).count() == 0
    item = data(env.c.get(STATS, params={"bom_id": other}))["items"][0]
    assert (item["sessions"], item["unmeasured_views"]) == (0, 1)

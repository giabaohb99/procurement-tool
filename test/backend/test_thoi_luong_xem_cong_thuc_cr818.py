"""duoc-CR-818 phase-03 mục 1 (S1-S23): đo thời lượng xem công thức — mở, nhịp, đóng, số liệu theo bản, lịch sử, việc đêm — (S) SQLite.
Giờ dựng bằng `FakeClock` (đồng hồ cơ sở dữ liệu giả). Ca MySQL ở `backend/scripts/kiem_cr818_mysql.py`."""
from datetime import timedelta

from sqlalchemy import event

from app.modules.bom.model import BomLine
from app.core import app_settings
from app.core.bom_codes import FormulaViewEndReason as R
from app.modules.audit.model import AuditLog
from app.modules.formula_view_session import tasks
from app.modules.formula_view_session.model import FormulaViewSession as S
from cr818_helpers import (STATS, URL, add_session, beat, data, end, env, formula_view_rows, open_, opened, session)  # noqa: F401
from san_pham_p4_api_cr814 import bom_client, client_as, fk_db  # noqa: F401


def _err(res):
    return res.json()["error"]


# ── Mở ────────────────────────────────────────────────────────────────────────────
def test_s1_open_returns_ids_and_links_the_formula_view_row(env):
    body = data(open_(env.c, env.bom))
    assert isinstance(body["session_id"], int) and body["beat_seconds"] == 30 and body["idle_seconds"] == 120
    row = session(env.db, body["session_id"])
    views = formula_view_rows(env.db, env.uid, env.bom)
    assert row.end_reason == R.OPEN and row.user_id == env.uid and row.bom_id == env.bom and row.beat_count == 0
    assert len(views) == 1 and row.view_audit_id == views[0].id and "phiên xem" in views[0].message
    assert row.started_at == row.last_beat_at == env.clk()


def test_s2_two_opens_share_one_view_row(env):
    a, b = opened(env), opened(env)
    assert a != b
    views = formula_view_rows(env.db, env.uid, env.bom)
    assert len(views) == 1
    assert session(env.db, a).view_audit_id == session(env.db, b).view_audit_id == views[0].id


def test_s3_packaging_only_bom_has_no_session_and_no_view_row(env):
    db = env.db                                                      # bỏ dòng ruột: bán thành phẩm tính là công thức từ duoc-CR-947
    db.query(BomLine).filter(BomLine.bom_id == env.s.hh.id, BomLine.line_role == 8).delete()
    db.commit()
    body = data(open_(env.c, env.s.hh.id))
    assert body["session_id"] is None and env.db.query(S).count() == 0
    assert formula_view_rows(env.db, env.uid, env.s.hh.id) == []


def test_s4_switch_off_returns_null(env):
    app_settings._cache["formula_view_timing_enabled"] = "false"
    assert data(open_(env.c, env.bom))["session_id"] is None
    assert env.db.query(S).count() == 0 and formula_view_rows(env.db, env.uid, env.bom) == []


def test_s5_permissions_and_missing_bom(env):
    stranger = env.client_as(env.world.actor("a2"))                      # không có khóa nào
    assert open_(stranger, env.bom).status_code == 403
    assert open_(env.c, 987654).status_code == 404
    assert env.db.query(S).count() == 0


# ── Nhịp ──────────────────────────────────────────────────────────────────────────
def test_s6_beat_adds_exact_amounts(env):
    sid = opened(env)
    env.clk.advance(30)
    got = data(beat(env.c, sid, 1, 20000, 25000))
    assert got == {"accepted": True, "beat_count": 1, "closed": False}
    row = session(env.db, sid)
    assert (row.active_ms, row.visible_ms, row.beat_count, row.last_beat_at) == (20000, 25000, 1, env.clk())


def test_s7_total_clamp_not_per_beat(env):
    sid = opened(env)
    env.clk.advance(5)
    data(beat(env.c, sid, 1, 120000, 120000))
    assert session(env.db, sid).visible_ms == 7000                        # 5 giây + 2 giây bù
    env.clk.advance(5)
    data(beat(env.c, sid, 2, 120000, 120000))
    row = session(env.db, sid)
    assert row.visible_ms == 12000 and row.active_ms == 12000            # tổng dồn: 10 giây + 2 giây, không phải 7 + 7


def test_s8_active_is_clamped_by_visible(env):
    sid = opened(env)
    env.clk.advance(30)
    data(beat(env.c, sid, 1, 30000, 10000))
    row = session(env.db, sid)
    assert row.visible_ms == 10000 and row.active_ms == 10000


def test_s9_replayed_seq_is_accepted_false_and_not_added(env):
    sid = opened(env)
    env.clk.advance(30)
    data(beat(env.c, sid, 1, 20000, 25000))
    env.clk.advance(30)
    got = data(beat(env.c, sid, 1, 20000, 25000))
    assert got["accepted"] is False and got["beat_count"] == 1
    assert session(env.db, sid).visible_ms == 25000


def test_s10_seq_gap_is_409_with_code_and_beat_count(env):
    sid = opened(env)
    env.clk.advance(30)
    data(beat(env.c, sid, 1, 0, 1000))
    env.clk.advance(30)
    res = beat(env.c, sid, 3, 0, 1000)
    assert res.status_code == 409
    assert _err(res)["details"] == {"code": "seq_gap", "beat_count": 1}


def test_s11_silent_eleven_minutes_closes_as_timeout(env):
    sid = opened(env)
    started = env.clk()
    env.clk.advance(660)
    res = beat(env.c, sid, 1, 0, 1000)
    assert res.status_code == 409 and _err(res)["details"]["code"] == "closed"
    row = session(env.db, sid)
    assert row.end_reason == R.TIMEOUT and row.ended_at == started == row.last_beat_at and row.visible_ms == 0


def test_s12_four_hour_cap_adds_then_closes(env):
    sid = opened(env)
    row = session(env.db, sid)
    row.started_at = env.clk() - timedelta(hours=4, minutes=1)
    row.last_beat_at = env.clk() - timedelta(seconds=40)
    row.visible_ms = row.active_ms = 14_000_000
    env.db.commit()
    got = data(beat(env.c, sid, 1, 20000, 20000))
    assert got["closed"] is True and got["accepted"] is True
    row = session(env.db, sid)
    assert row.end_reason == R.CAP and row.ended_at == env.clk() and row.visible_ms == 14_020_000


def test_s13_end_adds_remainder_and_is_idempotent(env):
    sid = opened(env)
    env.clk.advance(30)
    data(beat(env.c, sid, 1, 20000, 25000))
    env.clk.advance(1)                                                   # đóng sát nhịp cuối: không chịu luật 5 giây
    assert data(end(env.c, sid, 2, 4000, 5000)) == {"beat_count": 2}
    row = session(env.db, sid)
    assert (row.end_reason, row.visible_ms, row.active_ms, row.beat_count) == (R.CLIENT, 30000, 24000, 2)
    assert row.ended_at == row.last_beat_at == env.clk()
    env.clk.advance(60)
    assert data(end(env.c, sid, 3, 9000, 9000)) == {"beat_count": 2}     # lần hai: không đổi gì
    row = session(env.db, sid)
    assert row.visible_ms == 30000 and row.ended_at == env.clk() - timedelta(seconds=60)


def test_end_with_replayed_seq_only_closes(env):
    sid = opened(env)
    env.clk.advance(30)
    data(beat(env.c, sid, 1, 0, 25000))
    env.clk.advance(2)
    assert data(end(env.c, sid, 1, 0, 9000)) == {"beat_count": 1}
    row = session(env.db, sid)
    assert row.end_reason == R.CLIENT and row.visible_ms == 25000


def test_beat_too_soon_is_accepted_false_without_consuming_seq(env):
    sid = opened(env)
    env.clk.advance(30)
    data(beat(env.c, sid, 1, 0, 25000))
    env.clk.advance(3)
    got = data(beat(env.c, sid, 2, 0, 3000))
    assert got["accepted"] is False and got["beat_count"] == 1
    env.clk.advance(3)
    assert data(beat(env.c, sid, 2, 0, 6000))["accepted"] is True


# ── Số liệu theo bản ──────────────────────────────────────────────────────────────
def _users(env, n):
    return [env.world.actor(k).user.id for k in ("a2", "a3", "b1")][:n]


def test_s14_stats_per_person(env):
    a2, a3, b1 = _users(env, 3)
    clk, db, bom, me = env.clk, env.db, env.bom, env.uid
    clk.advance(10_000)
    v_a3 = AuditLog(entity="bom", entity_id=bom, action="formula_view", message="x", created_by=a3)
    db.add(v_a3)
    db.commit()
    add_session(db, clk, user_id=me, bom_id=bom, started_ago=3000, span=600, visible_ms=500_000, active_ms=300_000, beats=20)
    add_session(db, clk, user_id=me, bom_id=bom, started_ago=1000, span=100, visible_ms=90_000, active_ms=50_000, beats=3)
    add_session(db, clk, user_id=a2, bom_id=bom, started_ago=6000, span=1200, visible_ms=1_000_000, active_ms=800_000, beats=40)
    add_session(db, clk, user_id=a2, bom_id=bom, started_ago=9000, span=0, beats=0, end_reason=R.TIMEOUT)   # phiên rỗng (hết nhịp, 0 nhịp)
    add_session(db, clk, user_id=b1, bom_id=bom + 99, started_ago=100, span=50, visible_ms=40_000)           # bản khác: không tính
    got = data(env.c.get(STATS, params={"bom_id": bom}))
    assert got["period_days"] == 90
    by = {i["user_id"]: i for i in got["items"]}
    assert set(by) == {me, a2, a3} and [i["user_id"] for i in got["items"]] == [a2, me, a3]    # xếp theo khoảng phiên giảm
    assert (by[me]["sessions"], by[me]["span_seconds"], by[me]["visible_seconds"], by[me]["active_seconds"],
            by[me]["longest_active_seconds"], by[me]["silent_sessions"]) == (2, 700, 590, 350, 300, 0)
    assert (by[a2]["sessions"], by[a2]["span_seconds"], by[a2]["silent_sessions"], by[a2]["unmeasured_views"]) == (2, 1200, 1, 0)
    assert (by[a3]["sessions"], by[a3]["unmeasured_views"], by[a3]["silent_sessions"]) == (0, 1, 0)
    assert by[me]["user_name"]


def test_s15_stats_permissions(env):
    reader = bom_client(env.world, env.client_as, actions=("read",), key="a2")
    assert reader.get(STATS, params={"bom_id": env.bom}).status_code == 403
    approver = bom_client(env.world, env.client_as, actions=("read", "approve"), key="a3")
    assert approver.get(STATS, params={"bom_id": env.bom}).status_code == 200
    assert env.c.get(STATS, params={"bom_id": env.bom}).status_code == 200
    assert env.c.get(STATS, params={"bom_id": 987654}).status_code == 404


def test_s16_history_adds_three_keys_only_for_approvers(env):
    sid = opened(env)
    env.clk.advance(30)
    data(beat(env.c, sid, 1, 20000, 25000))
    url = "/api/product-history"
    params = {"object": "bom", "id": env.bom, "views": "all"}
    items = data(env.c.get(url, params=params))["items"]
    view = next(i for i in items if i["action"] == "formula_view")
    assert (view["view_active_seconds"], view["view_visible_seconds"], view["view_sessions"]) == (20, 25, 1)
    reader = bom_client(env.world, env.client_as, actions=("read",), key="a2")
    items = data(reader.get(url, params=params))["items"]
    view = next(i for i in items if i["action"] == "formula_view")
    assert not any(k in view for k in ("view_active_seconds", "view_visible_seconds", "view_sessions"))


class _Selects:
    def __init__(self, db):
        self.bind, self.n = db.get_bind(), 0

    def _hook(self, conn, cur, stmt, *a, **k):
        if stmt.lstrip().upper().startswith("SELECT"):
            self.n += 1

    def __enter__(self):
        event.listen(self.bind, "before_cursor_execute", self._hook)
        return self

    def __exit__(self, *exc):
        event.remove(self.bind, "before_cursor_execute", self._hook)


def _count(db, call):
    with _Selects(db) as sel:
        call()
    return sel.n


def test_s17_query_count_is_fixed_for_stats_and_history(env):
    url = "/api/product-history"
    params = {"object": "bom", "id": env.bom, "limit": 200}
    env.clk.advance(10_000)

    def stats():
        assert env.c.get(STATS, params={"bom_id": env.bom}).status_code == 200

    def history():
        assert env.c.get(url, params=params).status_code == 200

    stats(), history()                                                  # làm nóng bộ đệm quyền
    for uid in range(100, 103):
        row = AuditLog(entity="bom", entity_id=env.bom, action="formula_view", message="x", created_by=uid)
        env.db.add(row)
        env.db.flush()
        add_session(env.db, env.clk, user_id=uid, bom_id=env.bom, started_ago=500, span=10, visible_ms=5000, audit_id=row.id)
    few = (_count(env.db, stats), _count(env.db, history))
    for uid in range(200, 247):
        row = AuditLog(entity="bom", entity_id=env.bom, action="formula_view", message="x", created_by=uid)
        env.db.add(row)
        env.db.flush()
        add_session(env.db, env.clk, user_id=uid, bom_id=env.bom, started_ago=400, span=10, visible_ms=5000, audit_id=row.id)
    many = (_count(env.db, stats), _count(env.db, history))
    assert few == many, (few, many)


# ── Việc đêm ──────────────────────────────────────────────────────────────────────
def test_s18_night_job_closes_stale_and_purges_expired(env):
    db, clk, me, bom = env.db, env.clk, env.uid, env.bom
    stale = add_session(db, clk, user_id=me, bom_id=bom, started_ago=3000, span=100, end_reason=0)
    fresh = add_session(db, clk, user_id=me, bom_id=bom, started_ago=100, span=20, end_reason=0)
    done = add_session(db, clk, user_id=me, bom_id=bom, started_ago=3000, span=100, end_reason=1)
    old = add_session(db, clk, user_id=me, bom_id=bom, started_ago=501 * 86400, span=10, end_reason=1)
    stale_id, fresh_id, done_id, old_id = stale.id, fresh.id, done.id, old.id
    assert tasks.close_and_purge(db, dry_run=True) == {"status": "dry_run", "stale": 1, "expired": 1}
    assert session(db, stale_id).end_reason == R.OPEN and db.get(S, old_id) is not None
    assert tasks.close_and_purge(db) == {"status": "success", "closed": 1, "deleted": 1}
    row = session(db, stale_id)
    assert row.end_reason == R.TIMEOUT and row.ended_at == row.last_beat_at
    assert session(db, fresh_id).end_reason == R.OPEN and session(db, done_id).end_reason == R.CLIENT
    assert db.get(S, old_id) is None


# ── Đường, cờ, mốc kỳ ─────────────────────────────────────────────────────────────
def test_s19_three_write_routes_are_not_request_logged_but_stats_is():
    from app.core.logging_policy import should_log_request
    for path in (URL, f"{URL}/1/beat", f"{URL}/1/end"):
        assert should_log_request("POST", path) is False
    assert should_log_request("GET", STATS) is True


def test_s20_auth_me_carries_the_switch(env):
    assert data(env.c.get("/api/auth/me"))["formula_view_timing"] is True
    app_settings._cache["formula_view_timing_enabled"] = "false"
    assert data(env.c.get("/api/auth/me"))["formula_view_timing"] is False


def test_s21_days_bounds(env):
    assert env.c.get(STATS, params={"bom_id": env.bom, "days": 451}).status_code == 422
    assert env.c.get(STATS, params={"bom_id": env.bom, "days": 0}).status_code == 422
    assert env.c.get(STATS, params={"bom_id": env.bom, "days": 450}).status_code == 200


def _second_formula_bom(env):
    from san_pham_p1_factory_cr809 import add_product
    from san_pham_p4_factory_cr814 import RAW, line, make_bom
    owner = add_product(env.db, "HH9082", stock_unit_id=env.s.u.chai.id, unit="Chai", item_role=4)
    return make_bom(env.db, owner, [line(env.s.p.nlt1, "1", env.s.u.kg, RAW)], base_unit=env.s.u.chai).id


def test_s22_browsing_past_a_bom_is_not_silent(env):
    other = _second_formula_bom(env)
    a = opened(env)
    env.clk.advance(1)
    data(end(env.c, a, 1, 800, 800))
    env.clk.advance(2)
    opened(env, other)
    env.clk.advance(3600)
    assert data(env.c.get(STATS, params={"bom_id": env.bom}))["items"][0]["silent_sessions"] == 0


def test_s23_orphan_session_closed_at_once_is_not_silent(env):
    other = _second_formula_bom(env)
    a = opened(env)
    data(end(env.c, a, 1, 0, 0))
    env.clk.advance(8)
    opened(env, other)
    env.clk.advance(3600)
    assert data(env.c.get(STATS, params={"bom_id": env.bom}))["items"][0]["silent_sessions"] == 0

"""Dụng cụ dùng chung cho bài kiểm duoc-CR-818 (đo thời lượng xem công thức). Dữ liệu GIẢ (mã số 9 của `san_pham_p4_factory_cr814`)."""
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy import func, select

from app.modules.audit.model import AuditLog
from app.modules.formula_view_session import clock
from app.modules.formula_view_session.model import FormulaViewSession as S
from san_pham_p4_api_cr814 import bom_client, build_sample, client_as, data, fk_db  # noqa: F401

URL = "/api/formula-view-sessions"
STATS = "/api/formula-view-stats"


class FakeClock:
    """Đồng hồ cơ sở dữ liệu giả: mốc gốc = `NOW()` thật lúc dựng (để dòng nhật ký thật vẫn nằm trong cửa sổ 10 phút) cộng độ lệch."""

    def __init__(self, db):
        self.base = db.scalar(select(func.now())).replace(microsecond=0)
        self.off = 0

    def __call__(self, db=None) -> datetime:
        return self.base + timedelta(seconds=self.off)

    def advance(self, seconds: float) -> None:
        self.off += seconds


@pytest.fixture
def env(fk_db, world, client_as, monkeypatch):  # noqa: F811
    s = build_sample(fk_db)
    clk = FakeClock(fk_db)
    monkeypatch.setattr(clock, "db_now", clk)
    c = bom_client(world, client_as)
    return SimpleNamespace(db=fk_db, c=c, s=s, uid=world.actor("a1").user.id, clk=clk, world=world, client_as=client_as, bom=s.btpr.id)


def open_(c, bom_id):
    return c.post(URL, json={"bom_id": bom_id})


def beat(c, sid, seq, active, visible):
    return c.post(f"{URL}/{sid}/beat", json={"seq": seq, "active_ms": active, "visible_ms": visible})


def end(c, sid, seq, active, visible):
    return c.post(f"{URL}/{sid}/end", json={"seq": seq, "active_ms": active, "visible_ms": visible})


def session(db, sid) -> S:
    db.expire_all()
    return db.get(S, sid)


def opened(env, bom_id=None) -> int:
    body = data(open_(env.c, bom_id or env.bom))
    assert body["session_id"]
    return body["session_id"]


def add_session(db, clk, *, user_id, bom_id, started_ago, span=0, visible_ms=0, active_ms=0, beats=0, end_reason=1, audit_id=None):
    """Dựng thẳng một dòng phiên: bắt đầu `started_ago` giây trước mốc giả, nhịp cuối sau `span` giây."""
    started = clk() - timedelta(seconds=started_ago)
    last = started + timedelta(seconds=span)
    row = S(user_id=user_id, bom_id=bom_id, view_audit_id=audit_id, started_at=started, last_beat_at=last,
            ended_at=last if end_reason else None, active_ms=active_ms, visible_ms=visible_ms, beat_count=beats, end_reason=end_reason)
    db.add(row)
    db.commit()
    return row


def formula_view_rows(db, uid, bom_id):
    return db.query(AuditLog).filter_by(action="formula_view", created_by=uid, entity_id=bom_id).order_by(AuditLog.id).all()

"""Nhịp và đóng phiên xem công thức (duoc-CR-818, phase-01 mục 5 *Nhịp*, *Đóng*).

Luật giữ số đo không bị thổi lên (rà cổng 2, C1):
  * đồng hồ CHỈ ở cơ sở dữ liệu; trình duyệt chỉ khai khoảng ms đo bằng đồng hồ đơn điệu của nó;
  * kẹp theo TỔNG DỒN từ lúc mở: `allowed = (now - started_at) + CLOCK_SLACK_MS - visible_ms đã có`, cộng `min(khai, max(0, allowed))`,
    nên `visible_ms <= (last_beat_at - started_at) + CLOCK_SLACK_MS` sau MỌI nhịp, dù gửi dồn hay chen;
  * một câu `UPDATE ... WHERE beat_count = seq - 1 AND end_reason = 0 [AND last_beat_at <= now - 5 giây]`: `beat_count` vừa là số
    phiên bản (chống gửi lại, chống hai nhịp chen nhau, chống tin giá trị đọc cũ trong giao dịch REPEATABLE READ), vừa chứng tỏ
    `visible_ms` / `last_beat_at` đã đọc còn nguyên lúc ghi (mọi lần đổi chúng đều tăng `beat_count` hoặc đóng phiên).
Mỗi nhịp là một giao dịch mới; chỗ đọc lại sau khi thua cuộc phải `rollback` trước để lấy ảnh chụp mới.
"""
from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.bom_codes import FormulaViewEndReason as Reason

from . import clock
from .model import FormulaViewSession as S
from .rules import (CLOCK_SLACK_MS, MAX_SESSION_SECONDS, MIN_BEAT_GAP_SECONDS, STALE_SECONDS, timing_enabled)

OPEN = int(Reason.OPEN)
MIN_BEAT_GAP = timedelta(seconds=MIN_BEAT_GAP_SECONDS)


class SessionRejected(Exception):
    """Lỗi có mã riêng cho giao diện không phải đoán: 404 (phiên không có / của người khác), 409 `closed` | `seq_gap` | `conflict`."""

    def __init__(self, status: int, code: str, message: str, **details):
        super().__init__(message)
        self.status, self.code, self.message, self.details = status, code, message, details


@dataclass(frozen=True)
class BeatResult:
    accepted: bool
    beat_count: int
    closed: bool


def _load(db: Session, sid: int, user_id: int):
    """Trạng thái phiên CỦA NGƯỜI NÀY (cột, không phải thực thể, để không dính bộ nhớ đệm của phiên ORM). Không khớp: 404, không lộ phiên có tồn tại."""
    row = db.execute(select(S.id, S.started_at, S.last_beat_at, S.active_ms, S.visible_ms, S.beat_count, S.end_reason)
                     .where(S.id == sid, S.user_id == user_id)).first()
    if row is None:
        raise SessionRejected(404, "not_found", "Không tìm thấy phiên xem")
    return row


def _reload_beat_count(db: Session, sid: int, user_id: int) -> int | None:
    db.rollback()                       # bỏ ảnh chụp cũ của REPEATABLE READ rồi mới đọc lại
    row = db.execute(select(S.beat_count).where(S.id == sid, S.user_id == user_id)).first()
    return int(row[0]) if row else None


def _close_timeout(db: Session, user_id: int, s) -> None:
    """Đóng phiên im quá hạn thành `TIMEOUT`, `ended_at = last_beat_at`. Kèm `beat_count` đã đọc: nếu lúc đó một nhịp khác vừa cập nhật
    phiên (đọc ảnh chụp cũ thấy quá hạn) thì KHÔNG đóng nhầm phiên đang sống, trả 409 `conflict` (rà mã N-5)."""
    res = db.execute(update(S).where(S.id == s.id, S.end_reason == OPEN, S.beat_count == s.beat_count)
                     .values(end_reason=int(Reason.TIMEOUT), ended_at=s.last_beat_at).execution_options(synchronize_session=False))
    if res.rowcount != 1:
        raise SessionRejected(409, "conflict", "Nhịp chen nhau, thử lại", beat_count=_reload_beat_count(db, s.id, user_id))
    db.commit()


def clamp_delta(state, now, active_ms: int, visible_ms: int) -> tuple[int, int]:
    """(active, visible) được cộng: không vượt phần dư của tổng dồn; `active <= visible`."""
    elapsed_ms = int((now - state.started_at).total_seconds() * 1000)
    allowed = elapsed_ms + CLOCK_SLACK_MS - int(state.visible_ms)
    v = min(visible_ms, max(0, allowed))
    return min(active_ms, v), v


def _is_stale(state, now) -> bool:
    return (now - state.last_beat_at).total_seconds() > STALE_SECONDS


def record_beat(db: Session, user_id: int, sid: int, seq: int, active_ms: int, visible_ms: int) -> BeatResult:
    """Một nhịp. `accepted = False` (200) khi gửi lại, dồn quá nhanh, hay công tắc đã tắt; lỗi có mã thì ném `SessionRejected`."""
    s = _load(db, sid, user_id)
    if not timing_enabled():
        return BeatResult(False, s.beat_count, True)                      # K13: tắt giữa phiên, giao diện dừng đo
    now = clock.db_now(db)
    if s.end_reason != OPEN:
        raise SessionRejected(409, "closed", "Phiên xem đã đóng", end_reason=int(s.end_reason), beat_count=int(s.beat_count))
    if _is_stale(s, now):
        _close_timeout(db, user_id, s)
        raise SessionRejected(409, "closed", "Phiên xem đã hết hạn", end_reason=int(Reason.TIMEOUT), beat_count=int(s.beat_count))
    if seq <= s.beat_count:
        return BeatResult(False, int(s.beat_count), False)                # gửi lại: không cộng
    if seq > s.beat_count + 1:
        raise SessionRejected(409, "seq_gap", "Nhịp lệch số thứ tự", beat_count=int(s.beat_count))
    if (now - s.last_beat_at).total_seconds() < MIN_BEAT_GAP_SECONDS:
        return BeatResult(False, int(s.beat_count), False)                # dồn nhịp: giao diện giữ phần đo, gửi ở nhịp sau
    a, v = clamp_delta(s, now, active_ms, visible_ms)
    capped = (now - s.started_at).total_seconds() > MAX_SESSION_SECONDS
    values = {"active_ms": S.active_ms + a, "visible_ms": S.visible_ms + v, "beat_count": seq, "last_beat_at": now}
    if capped:
        values.update(end_reason=int(Reason.CAP), ended_at=now)
    res = db.execute(update(S).where(S.id == sid, S.user_id == user_id, S.end_reason == OPEN, S.beat_count == seq - 1,
                                     S.last_beat_at <= now - MIN_BEAT_GAP).values(**values).execution_options(synchronize_session=False))
    if res.rowcount != 1:
        raise SessionRejected(409, "conflict", "Nhịp chen nhau, thử lại", beat_count=_reload_beat_count(db, sid, user_id))
    db.commit()
    return BeatResult(True, seq, capped)


def end_session(db: Session, user_id: int, sid: int, seq: int, active_ms: int, visible_ms: int) -> int:
    """Đóng phiên (người xem đóng), cộng phần dư. KHÔNG chịu luật 5 giây (đóng thường đến sát nhịp cuối; tổng dồn đã kẹp nên không lãi).
    Phiên đã đóng: 200, không đổi gì. Trả `beat_count`."""
    s = _load(db, sid, user_id)
    if s.end_reason != OPEN or not timing_enabled():
        return int(s.beat_count)
    now = clock.db_now(db)
    if _is_stale(s, now):
        _close_timeout(db, user_id, s)
        return int(s.beat_count)
    if seq > s.beat_count + 1:
        raise SessionRejected(409, "seq_gap", "Nhịp lệch số thứ tự", beat_count=int(s.beat_count))
    if seq <= s.beat_count:
        a = v = 0                                                         # seq cũ (gửi lại): chỉ đóng, không cộng
        new_count = int(s.beat_count)
    else:
        a, v = clamp_delta(s, now, active_ms, visible_ms)
        new_count = seq
    res = db.execute(update(S).where(S.id == sid, S.user_id == user_id, S.end_reason == OPEN, S.beat_count == s.beat_count)
                     .values(active_ms=S.active_ms + a, visible_ms=S.visible_ms + v, beat_count=new_count, last_beat_at=now,
                             ended_at=now, end_reason=int(Reason.CLIENT)).execution_options(synchronize_session=False))
    if res.rowcount != 1:
        db.rollback()
        fresh = db.execute(select(S.end_reason, S.beat_count).where(S.id == sid, S.user_id == user_id)).first()
        if fresh is not None and fresh.end_reason != OPEN:
            return int(fresh.beat_count)                                  # đã có nhịp / lần đóng khác thắng và đóng rồi
        raise SessionRejected(409, "conflict", "Nhịp chen nhau, thử lại", beat_count=int(fresh.beat_count) if fresh else None)
    db.commit()
    return new_count

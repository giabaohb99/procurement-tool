"""Số liệu thời lượng xem theo bản, theo người (duoc-CR-818, phase-01 mục 4, 5). Số câu SQL CỐ ĐỊNH (3), không tăng theo số người:
(1) gom phiên theo người, kèm *phiên rỗng* bằng `NOT EXISTS`; (2) đếm dòng `formula_view` không có phiên nào trỏ tới; (3) tên người.

Số đo là CẬN TRÊN do trình duyệt khai (máy chủ chỉ kẹp), không phải bằng chứng: `span_seconds` là số duy nhất máy chủ tự thấy.
"""
from datetime import timedelta

from sqlalchemy import Integer, and_, case, cast, exists, func, literal_column, select
from sqlalchemy.orm import Session

from app.modules.audit.model import AuditLog
from app.modules.login_session.history import resolve_user_names

from . import clock
from .model import FormulaViewSession as S
from .rules import EMPTY_SESSION_MS, MOVE_ON_SECONDS, MOVE_ON_SLACK_SECONDS, STALE_SECONDS


def seconds_between(db: Session, start, end):
    """Số giây nguyên từ `start` tới `end` (biểu thức SQL). MySQL: `TIMESTAMPDIFF`; SQLite (bài kiểm): julianday."""
    if db.get_bind().dialect.name == "mysql":
        return func.timestampdiff(literal_column("SECOND"), start, end)
    return cast(func.round((func.julianday(end) - func.julianday(start)) * 86400.0), Integer)


def shift_seconds(db: Session, col, seconds: int):
    """Biểu thức `col + seconds` (âm = lùi) tính phía SQL, để so SÁNH CỘT VỚI BIỂU THỨC TÍNH TRƯỚC (sargable: không bọc hàm quanh cột của
    bảng đang quét, chỉ mục dùng được cả hai đầu). MySQL: `DATE_ADD(col, INTERVAL n SECOND)`; SQLite (bài kiểm): `strftime`, nối `.000000`
    để so chuỗi đúng với cột `DateTime` của SQLAlchemy."""
    if db.get_bind().dialect.name == "mysql":
        return func.date_add(col, literal_column(f"INTERVAL {int(seconds)} SECOND"))
    return func.strftime("%Y-%m-%d %H:%M:%S", col, f"{int(seconds):+d} seconds").op("||")(".000000")


def _next_start_subquery(bom_id: int, since):
    """Với mỗi phiên của những người có phiên ở bản này trong kỳ: lúc bắt đầu của phiên KẾ TIẾP của chính người đó (theo id, mọi bản). Một
    lượt quét tuyến tính theo người (cửa sổ `LEAD`), thay cho truy vấn con tương quan: MySQL không tìm theo khoảng được khi cận là biểu thức
    của dòng ngoài (`ref` trên `user_id` rồi lọc), nên mỗi phiên rỗng quét mọi phiên của người đó, n bình phương (rà mã N-2, đo ở M-N2)."""
    users = select(S.user_id).where(S.bom_id == bom_id, S.started_at >= since).distinct()
    return (select(S.id.label("id"), func.lead(S.started_at).over(partition_by=S.user_id, order_by=S.id).label("next_start"))
            .where(S.user_id.in_(users), S.started_at >= since).subquery("nxt"))


def _silent_flag(db: Session, now, next_start):
    """1 nếu phiên là *phiên rỗng*: đã đóng (hay đang mở mà im quá hạn), hiện trên màn dưới ngưỡng, và người đó KHÔNG *đi tiếp* — phiên KẾ
    TIẾP của người đó (id lớn hơn) bắt đầu trong `[kết thúc - 2 giây, kết thúc + MOVE_ON_SECONDS]` (lướt qua bản, hay phiên mồ côi đã được
    giao diện đóng ngay). Phiên khác bắt đầu TRONG lúc phiên rỗng còn sống (tab khác) không phải đi tiếp: không thì dựng một phiên dài rồi
    mở / đóng nhiều phiên rỗng là che hết (rà mã N-1). Không có phiên kế tiếp (`NULL`) thì không đi tiếp."""
    tail = func.coalesce(S.ended_at, S.last_beat_at)
    moved_on = case((and_(next_start >= shift_seconds(db, tail, -MOVE_ON_SLACK_SECONDS),
                          next_start <= shift_seconds(db, tail, MOVE_ON_SECONDS)), 1), else_=0)
    closed = (S.end_reason != 0) | (S.last_beat_at < now - timedelta(seconds=STALE_SECONDS))
    return case((closed & (S.visible_ms < EMPTY_SESSION_MS) & (moved_on == 0), 1), else_=0)


def sessions_query(db: Session, bom_id: int, since, now):
    """Câu 1: gom phiên của bản theo người trong kỳ (tách ra để script kiểm MySQL soi `EXPLAIN`)."""
    nxt = _next_start_subquery(bom_id, since)
    return (select(S.user_id, func.count(S.id), func.sum(seconds_between(db, S.started_at, S.last_beat_at)), func.sum(S.visible_ms),
                   func.sum(S.active_ms), func.max(S.active_ms), func.max(S.started_at),
                   func.sum(_silent_flag(db, now, nxt.c.next_start)))
            .select_from(S).join(nxt, nxt.c.id == S.id)
            .where(S.bom_id == bom_id, S.started_at >= since).group_by(S.user_id))


def _secs(ms) -> int:
    return int(round(int(ms or 0) / 1000))


def unmeasured_query(bom_id: int, since):
    """Câu 2: dòng `formula_view` của bản trong kỳ mà không có phiên nào trỏ tới, gom theo người."""
    return (select(AuditLog.created_by, func.count(AuditLog.id), func.max(AuditLog.created_at))
            .where(AuditLog.entity == "bom", AuditLog.entity_id == bom_id, AuditLog.action == "formula_view",
                   AuditLog.created_at >= since, ~exists().where(S.view_audit_id == AuditLog.id))
            .group_by(AuditLog.created_by))


def build_stats(db: Session, bom_id: int, days: int) -> dict:
    now = clock.db_now(db)
    since = now - timedelta(days=days)
    rows = db.execute(sessions_query(db, bom_id, since, now)).all()
    unmeasured = db.execute(unmeasured_query(bom_id, since)).all()
    by_user: dict[int, dict] = {}
    for uid, n, span, vis, act, longest, last, silent in rows:
        by_user[int(uid)] = {"user_id": int(uid), "sessions": int(n), "span_seconds": int(span or 0), "visible_seconds": _secs(vis),
                             "active_seconds": _secs(act), "longest_active_seconds": _secs(longest), "last_viewed_at": last,
                             "silent_sessions": int(silent or 0), "unmeasured_views": 0}
    for uid, n, last in unmeasured:
        item = by_user.setdefault(int(uid), {"user_id": int(uid), "sessions": 0, "span_seconds": 0, "visible_seconds": 0,
                                             "active_seconds": 0, "longest_active_seconds": 0, "last_viewed_at": last,
                                             "silent_sessions": 0, "unmeasured_views": 0})
        item["unmeasured_views"] = int(n)
        if last is not None and (item["last_viewed_at"] is None or last > item["last_viewed_at"]):
            item["last_viewed_at"] = last
    names = resolve_user_names(db, set(by_user))
    items = sorted(by_user.values(), key=lambda i: (-i["span_seconds"], i["user_id"]))
    for item in items:
        item["user_name"] = names.get(item["user_id"], f"User #{item['user_id']}")
    return {"items": items, "period_days": days}

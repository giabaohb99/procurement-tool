"""Dấu vết *Xem công thức* (`formula_view`) cho các đường ĐỌC định mức (duoc-CR-816, quyết 6).

Chỉ dòng vai nguyên liệu (9) và phụ gia (10) là "công thức"; bản chỉ có bao bì, ruột không ghi. Một dòng nhật ký mỗi (người, bản)
trong 10 phút (mốc theo ĐỒNG HỒ CƠ SỞ DỮ LIỆU, vì `created_at` của nhật ký là `server_default now()` và Python / MySQL có thể lệch
múi giờ), tối đa `MAX_ROWS` bản mỗi lượt (dòng cuối ghi *và N bản khác*), ghi bằng MỘT câu chèn qua `core.audit.record_many`.

Lỗi ghi KHÔNG làm hỏng việc đọc: `rollback`, ghi log, không ném; phiên vẫn dùng tiếp được (`flush_changes` của bộ theo dõi).
Hàm nội bộ (`explode_bom`, `pick_boms`, `where_used`, `get_product_card`) không ghi: người gọi đường đọc gọi hàm này.
"""
import logging
from datetime import timedelta
from typing import Iterable

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.audit import record_many
from app.core.bom_codes import BomLineRole

log = logging.getLogger("app.bom")
ENTITY = "bom"
FORMULA_ROLES = frozenset({int(BomLineRole.RAW_MATERIAL), int(BomLineRole.ADDITIVE)})
DEDUP_MINUTES = 10
MAX_ROWS = 100


def formula_bom_ids_from_lines(lines: Iterable[tuple[int, int]]) -> list[int]:
    """Id bản có ít nhất một dòng vai 9, 10, từ các cặp `(bom_id, line_role)` ĐÃ DỰNG để trả (không truy vấn thêm)."""
    return sorted({int(b) for b, role in lines if int(role) in FORMULA_ROLES})


def log_lines_views(db: Session, user_id: int, lines: Iterable[tuple[int, int]], via: str) -> int:
    """Như `log_formula_views` nhưng nhận cặp `(bom_id, line_role)`: dựng danh sách id nằm TRONG khối bắt lỗi (đổi hình dạng dữ liệu trả về
    không được làm hỏng đường đọc)."""
    try:
        ids = formula_bom_ids_from_lines(lines)
    except Exception:  # noqa: BLE001 — dấu vết hỏng không được làm hỏng việc đọc
        log.exception("Không dựng được danh sách bản có công thức để ghi dấu xem (người %s)", user_id)
        return 0
    return log_formula_views(db, user_id, ids, via)


def log_detail_views(db: Session, user_id: int, detail: dict, via: str) -> int:
    """Ghi `formula_view` cho gói chi tiết bản (`serialize_bom_detail`) vừa dựng, nếu nó có dòng vai 9, 10."""
    try:
        pairs = [(ln["bom_id"], ln["line_role"]) for ln in detail.get("lines") or []]
    except Exception:  # noqa: BLE001
        log.exception("Gói chi tiết bản định mức không có dạng mong đợi (người %s)", user_id)
        return 0
    return log_lines_views(db, user_id, pairs, via)


def log_formula_views(db: Session, user_id: int, bom_ids: Iterable[int], via: str) -> int:
    """Ghi `formula_view` cho các bản chưa được người này xem trong 10 phút. Trả số dòng đã ghi (0 khi lỗi hoặc không có gì)."""
    ids = sorted({int(i) for i in bom_ids})
    if not ids or not user_id:
        return 0
    from app.modules.audit.model import AuditLog

    try:
        now = db.scalar(select(func.now()))
        since = now - timedelta(minutes=DEDUP_MINUTES)
        seen = set(db.scalars(
            select(AuditLog.entity_id).where(
                AuditLog.entity == ENTITY, AuditLog.action == "formula_view", AuditLog.created_by == user_id,
                AuditLog.created_at >= since, AuditLog.entity_id.in_(ids))))
        fresh = [i for i in ids if i not in seen]
        if not fresh:
            return 0
        extra = max(0, len(fresh) - MAX_ROWS)
        chosen = fresh[:MAX_ROWS]
        last = chosen[-1]

        def message_of(bom_id: int) -> str:
            text = f"Xem công thức ({via})"
            return f"{text} và {extra} bản khác" if extra and bom_id == last else text

        count = record_many(db, user_id, ENTITY, chosen, "formula_view", message_of)
        db.commit()
        return count
    except Exception:  # noqa: BLE001 — nhật ký hỏng không được làm hỏng việc đọc
        db.rollback()
        log.exception("Không ghi được nhật ký xem công thức của người %s", user_id)
        return 0

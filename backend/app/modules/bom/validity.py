"""Thời hạn của bản định mức và việc TỰ ĐỔI bản mặc định khi hết hạn (duoc-CR-918, người chủ yêu cầu 28/12/2026).

Luật, xét trong từng bộ (mã, nơi làm, mục đích, công ty):
  * quá ngày `valid_to` là hết hạn; ngày `valid_to` vẫn còn dùng được. Ngày trống = không giới hạn;
  * bản MẶC ĐỊNH hết hạn: cờ sang bản kế tiếp (đang hiệu lực, đã tới ngày, còn hạn), bản cũ sang *hết hiệu lực*;
  * chưa có bản kế tiếp thì GIỮ bản cũ làm mặc định để giá vốn và lệnh không mất định mức; giao diện báo *Quá hạn*;
  * bản hết hạn mà không phải mặc định thì sang *hết hiệu lực*.
Bản mặc định còn hạn không bao giờ bị đổi. Chạy mỗi đêm (`tasks.py`) và ngay khi lên hiệu lực hay sửa *Hiệu lực đến*.
"""
import logging
from datetime import date

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.crud import commit_or_conflict, flush_or_conflict
from app.core.row_locking import lock_rows
from app.core.vn_time import vn_today

from .cycle_check import check_bom_graph
from .model import Bom
from .write_guard import bom_write_guard, safe_record

log = logging.getLogger("app.bom.validity")
SYSTEM_USER = 0
CONFLICT = "Bản định mức vừa bị đổi bởi người khác, tải lại rồi thử lại"


def is_expired(bom: Bom, today: date) -> bool:
    return bom.valid_to is not None and bom.valid_to < today


def is_started(bom: Bom, today: date) -> bool:
    return bom.valid_from is None or bom.valid_from <= today


def choose_successor(rows: list[Bom], expired: Bom, today: date) -> Bom | None:
    """Bản kế tiếp: ưu tiên bản lập ra để thay chính nó, rồi bản có ngày bắt đầu mới nhất, rồi số bản lớn nhất."""
    live = [r for r in rows if r.id != expired.id and is_started(r, today) and not is_expired(r, today)]
    return max(live, default=None,
               key=lambda r: (r.replaces_bom_id == expired.id, r.valid_from or date.min, r.version_no, r.id))


def roll_over_product(db: Session, product_id: int, user_id: int, today: date | None = None) -> list[tuple[int, str]]:
    """Áp luật cho mọi bộ của một mã. Gọi TRONG `bom_write_guard`, KHÔNG commit; trả `(id bản, câu nhật ký)` để ghi sau commit."""
    today = today or vn_today()
    groups: dict[tuple, list[Bom]] = {}
    for row in lock_rows(db, Bom, Bom.product_id == product_id, Bom.status == bc.BomStatus.ACTIVE):
        groups.setdefault((row.processor_id, row.purpose, row.company_id), []).append(row)
    notes: list[tuple[int, str]] = []
    promoted = False
    for rows in groups.values():
        current = next((r for r in rows if r.is_default and is_expired(r, today)), None)
        successor = choose_successor(rows, current, today) if current else None
        for row in rows:
            if not is_expired(row, today) or (row is current and successor is None):
                continue
            reason = f"hết hạn ngày {row.valid_to:%d/%m/%Y}"
            row.status, row.is_default, row.updated_by = bc.BomStatus.RETIRED, False, user_id
            row.note = (f"Hết hiệu lực: {reason}" + (f". {row.note}" if row.note else ""))[:500]
            notes.append((row.id, f"Tự hết hiệu lực {row.code}: {reason}"))
        if successor is not None:
            #  Đẩy cờ cũ xuống trước rồi mới đặt cờ mới, không thì vấp `uq_tab_bom_default`.
            flush_or_conflict(db, CONFLICT)
            successor.is_default, successor.updated_by = True, user_id
            flush_or_conflict(db, CONFLICT)
            promoted = True
            notes.append((successor.id, f"Tự đặt mặc định {successor.code}, thay {current.code} đã hết hạn"))
    #  Phiên không tự flush: đẩy hết trước khi đọc khóa lại (`populate_existing` ghi đè cột chưa đẩy).
    flush_or_conflict(db, CONFLICT)
    if promoted:
        check_bom_graph(db, product_id)
    return notes


def record_notes(db: Session, user_id: int, notes: list[tuple[int, str]]) -> None:
    for bom_id, text in notes:
        safe_record(db, user_id, bom_id, "bom_status", text)


def roll_over_expired(db: Session, today: date | None = None) -> dict:
    """Việc đêm: mọi mã có bản hiệu lực đã quá hạn. Mỗi mã một giao dịch, một mã lỗi không chặn mã khác."""
    today = today or vn_today()
    ids = list(db.execute(select(Bom.product_id).where(Bom.status == int(bc.BomStatus.ACTIVE), Bom.valid_to < today)
                          .distinct().order_by(Bom.product_id)).scalars())
    result = {"products": len(ids), "changed": 0, "failed": 0}
    for product_id in ids:
        try:
            with bom_write_guard(db):
                notes = roll_over_product(db, product_id, SYSTEM_USER, today)
                commit_or_conflict(db, CONFLICT)
        except HTTPException as err:
            log.warning("Không tự đổi được bản mặc định của mã %s: %s", product_id, err.detail)
            result["failed"] += 1
            continue
        record_notes(db, SYSTEM_USER, notes)
        result["changed"] += len(notes)
    return result

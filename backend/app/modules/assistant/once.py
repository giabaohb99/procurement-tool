"""Mỗi bản nháp chỉ tạo MỘT phiếu khi xác nhận qua cổng MCP (bao-CR-810, plan `doc/erp/kho/plans/261225-confirm-draft-mot-lan`).

Chạy ở ERP (chế độ nhúng gọi thẳng, chế độ tách đi cổng B `/draft/create` với `once: true`). Nguyên tắc: **ghi dấu và lưu trước, tạo
phiếu sau**, như bot Telegram (`agent_hub/service.py`, *Chốt dấu TRƯỚC khi ghi phiếu*). Lỗi khi tạo:
- `DraftError` (chắc chắn chưa lưu gì): gỡ dấu, sửa xong gọi lại đúng bản nháp là lập được;
- `DraftKept` (đã lưu một phần): giữ dấu ở trạng thái 4 kèm mã đã ghi và câu đã trả;
- lỗi khác: giữ dấu ở trạng thái 3, trả `UNCLEAR_MESSAGE` (không biết phiếu đã lưu chưa, thà hỏi lại còn hơn lập trùng).
"""
from __future__ import annotations

import hashlib
import json
import logging
import unicodedata
from datetime import timedelta

from sqlalchemy.exc import IntegrityError, OperationalError

from app.modules.agent_hub import draft_create
from app.modules.agent_hub.timeutil import now_utc

from .once_model import AssistantOnce, OnceState

log = logging.getLogger("app.assistant.once")

NO_ID_MINUTES = 15          # bản nháp không có `draft_id`: dấu theo nội dung chỉ sống 15 phút
STALE_WRITING = timedelta(minutes=2)
KEEP_DAYS = 90
MAX_DRAFT_ID = 64
UNCLEAR_MESSAGE = ("Chưa rõ phiếu đã ghi xong chưa. Người dùng mở danh sách phiếu trên web xem trước; chưa có thì soạn lại bản "
                   "nháp.")
WRITING_MESSAGE = ("Bản nháp này đang được ghi. Chờ khoảng 30 giây rồi gọi lại đúng bản nháp này để lấy kết quả, đừng soạn nháp "
                   "mới.")
#  Loại mà `draft_create._doc_of` đọc lại được bản ghi (để biết phiếu đã bị xóa chưa).
READABLE_KINDS = frozenset({"leave", "ticket", "survey", "purchase", "work_task", "work_plan", "vehicle_booking", "seal_request",
                            "leave_comp", "payment"})
CHANGED_NOTE = "Nội dung gửi lần này khác bản đã lập. Muốn phiếu khác thì soạn nháp mới."


def _norm(value):
    """Chuẩn hóa để hai lần gửi cùng nội dung ra cùng dấu: chữ về Unicode NFC, số thực nguyên (`5.0`) về `5`. Thứ tự khóa lo bằng
    `sort_keys` lúc băm."""
    if isinstance(value, dict):
        return {str(k): _norm(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_norm(v) for v in value]
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value)
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def once_key(kind: str, draft: dict) -> tuple[str, str, bool]:
    """(dấu, băm nội dung, có `draft_id` không). Có `draft_id` thì dấu CHỈ là loại + mã (model hay viết lại JSON ở lần gọi hai:
    `5` thành `"5"`, bỏ trường null); không có thì băm loại + nội dung đã chuẩn hóa."""
    clean = {k: v for k, v in draft.items() if k != "draft_id"}
    content = _sha(json.dumps(_norm(clean), ensure_ascii=False, sort_keys=True, default=str))
    draft_id = draft.get("draft_id")
    if isinstance(draft_id, str) and draft_id.strip():
        return _sha(f"{kind}|id|{draft_id.strip()[:MAX_DRAFT_ID]}"), content, True
    return _sha(f"{kind}|body|{content}"), content, False


def _expire(db, user_id: int, key: str) -> None:
    """Dấu theo nội dung quá 15 phút thì gỡ, để hai phiếu giống nhau cách nhau nửa giờ vẫn lập được. Commit riêng, tách khỏi lệnh
    chèn để khỏi khóa chéo nhau (biên bản rà điểm 5)."""
    cut = now_utc() - timedelta(minutes=NO_ID_MINUTES)
    db.query(AssistantOnce).filter(AssistantOnce.user_id == user_id, AssistantOnce.once_key == key,
                                   AssistantOnce.created_at < cut).delete(synchronize_session=False)
    db.commit()


def _deadlock(error: OperationalError) -> bool:
    code = getattr(getattr(error, "orig", None), "args", [None])[0]
    return code == 1213


def _claim(db, user_id: int, key: str, content_hash: str, kind: str) -> int | None:
    """Chèn dấu *đang ghi* rồi commit ngay. Trùng khóa (đã có người gọi trước) thì trả None. Khóa chéo MySQL 1213 thì thử lại một lần."""
    for attempt in (1, 2):
        row = AssistantOnce(user_id=user_id, once_key=key, content_hash=content_hash, kind=kind[:20],
                            state=int(OnceState.WRITING), created_at=now_utc(), created_by=user_id, updated_by=user_id)
        db.add(row)
        try:
            db.commit()
            return int(row.id)
        except IntegrityError:
            db.rollback()
            return None
        except OperationalError as e:
            db.rollback()
            if attempt == 2 or not _deadlock(e):
                raise
    return None


def _row(db, row_id: int) -> AssistantOnce | None:
    return db.get(AssistantOnce, int(row_id))


def _keep(db, row_id: int, state: OnceState, code: str = "", oid: int = 0, message: str = "") -> None:
    row = _row(db, row_id)
    if row is None:
        return
    row.state, row.entity_id = int(state), int(oid or 0)
    row.doc_code, row.message = (code or None), (message or None)
    db.commit()


def _release(db, row_id: int) -> None:
    db.query(AssistantOnce).filter(AssistantOnce.id == int(row_id)).delete(synchronize_session=False)
    db.commit()


def _doc_gone(db, kind: str, oid: int) -> bool:
    """Phiếu lập từ bản nháp đã bị xóa (cứng hoặc mềm). Loại không đọc lại được (ghi vào ĐMH, mã sản phẩm...) coi như còn."""
    if not oid:
        return False
    if kind == "stock_doc":
        from app.modules.stock.model import StockDoc

        doc = db.get(StockDoc, int(oid))
    elif kind in READABLE_KINDS:
        doc = draft_create._doc_of(db, kind, oid)
    else:
        return False
    return doc is None or bool(getattr(doc, "is_deleted", 0))


def _doc_cancelled(db, kind: str, oid: int) -> bool:
    """Phiếu kho lập từ bản nháp đã bị hủy (rà mã plan 2, Agent 4 25/12): gọi lại vẫn trả phiếu cũ nhưng phải nói đã hủy."""
    if kind != "stock_doc" or not oid:
        return False
    from app.core.stock_codes import StockDocStatus
    from app.modules.stock.model import StockDoc

    doc = db.get(StockDoc, int(oid))
    return doc is not None and int(doc.status or 0) == int(StockDocStatus.CANCELLED)


def _existing(db, user_id: int, key: str, content_hash: str, kind: str) -> dict:
    row = db.query(AssistantOnce).filter(AssistantOnce.user_id == user_id, AssistantOnce.once_key == key).first()
    if row is None:                     # dòng vừa bị gỡ (lần trước lỗi chắc chắn) giữa hai câu: coi như đang ghi, gọi lại sẽ lập
        raise draft_create.DraftError(WRITING_MESSAGE)
    state = int(row.state or 0)
    if state == OnceState.DONE:
        code = row.doc_code or f"#{row.entity_id}"
        if _doc_gone(db, kind, int(row.entity_id or 0)):
            raise draft_create.DraftError(f"Phiếu {code} lập từ bản nháp này đã bị xóa. Cần phiếu mới thì soạn lại bản nháp.")
        return {"code": row.doc_code or "", "id": int(row.entity_id or 0), "once_id": int(row.id), "already_done": True,
                "submitted": bool(row.submitted), "content_changed": row.content_hash != content_hash,
                "cancelled": _doc_cancelled(db, kind, int(row.entity_id or 0))}
    if state == OnceState.PARTIAL:
        raise draft_create.DraftError(f"Bản nháp này đã xử lý trước đó. {row.message or ''}".strip())
    if state == OnceState.WRITING and row.created_at and now_utc() - row.created_at < STALE_WRITING:
        raise draft_create.DraftError(WRITING_MESSAGE)
    raise draft_create.DraftError(UNCLEAR_MESSAGE)


def create_once(db, user, kind: str, draft: dict, source: int = 0) -> dict:
    """Tạo phiếu từ bản nháp, mỗi bản nháp một lần. Trả `code`, `id`, `once_id`, `already_done`, `submitted` (và `content_changed`
    khi trả lại phiếu cũ). Ném `DraftError` với câu đọc được."""
    key, content_hash, has_id = once_key(kind, draft)
    clean = {k: v for k, v in draft.items() if k != "draft_id"}
    user_id = int(user.id)
    if not has_id:
        _expire(db, user_id, key)
    row_id = _claim(db, user_id, key, content_hash, kind)
    if row_id is None:
        return _existing(db, user_id, key, content_hash, kind)
    db.info.pop(draft_create.NOTES_KEY, None)       # không mang câu của lần ghi trước trong cùng phiên
    try:
        code, oid = draft_create.create(db, user, kind, clean, source=source)
    except draft_create.DraftKept as e:         # lớp con: phải đứng TRƯỚC DraftError
        db.rollback()
        _keep(db, row_id, OnceState.PARTIAL, e.codes, e.oid, str(e))
        raise
    except draft_create.DraftError:
        db.rollback()
        _release(db, row_id)
        raise
    except Exception:  # noqa: BLE001 — không biết phiếu đã lưu chưa: giữ dấu, không để gọi lại lập trùng
        db.rollback()
        log.exception("confirm_draft %s: lỗi chưa rõ, giữ dấu #%s", kind, row_id)
        _keep(db, row_id, OnceState.UNCLEAR)
        raise draft_create.DraftError(UNCLEAR_MESSAGE) from None
    notes = db.info.pop(draft_create.NOTES_KEY, None)
    _keep(db, row_id, OnceState.DONE, code, oid)
    return {"code": code, "id": oid, "once_id": row_id, "already_done": False, "submitted": False,
            **({"notes": list(notes)} if notes else {})}


def mark_submitted(db, user, once_id: int) -> None:
    """Đánh dấu bản nháp đã gửi duyệt, theo id dòng dấu, chỉ khi dòng đó của chính người gọi."""
    row = _row(db, once_id) if once_id else None
    if row is None or int(row.user_id) != int(user.id):
        return
    row.submitted = True
    db.commit()


def cleanup(db, days: int = KEEP_DAYS) -> int:
    count = db.query(AssistantOnce).filter(AssistantOnce.created_at < now_utc() - timedelta(days=days)) \
        .delete(synchronize_session=False)
    db.commit()
    return int(count or 0)

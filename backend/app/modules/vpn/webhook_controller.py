"""Cửa NHẬN đồng bộ từ webvpn (dego-ketoan): `POST /api/sync/webvpn/events` (duoc-CR-805).

Webvpn là bên CHÍNH: có gì đổi bên đó thì bắn sang đây, ERP áp vào bản gương. Cửa MÁY GỌI MÁY — không vé, không phiên,
không phân quyền vai trò; gác bằng chữ ký HMAC chung khóa (`sync_webvpn_secret`), cùng khuôn cửa nhận app đặt xe cũ:

* Cầu dao, header chữ ký và cỡ thân (≤ 2MB, bắt buộc `Content-Length`) được soát TRƯỚC khi đọc thân: đường này miễn
  trần lượt gọi, không soát trước là ai cũng bắt máy chủ đọc và băm cả chục MB rác.
* Ký trên NGUYÊN VĂN body, không qua Pydantic. Sai chữ ký / nguồn tắt → 401, KHÔNG ghi gì xuống DB.
* Mỗi sự kiện ghi dòng sổ *chờ* trước rồi mới áp. Trùng `event_id`: lần trước thành công / bỏ qua thì trả lại kết quả cũ
  (kèm `local_id` thật); lần trước LỖI hoặc kẹt *chờ* quá 5 phút thì CHẠY LẠI bằng một dòng sổ mới (luật sổ: một dòng một
  sự kiện, không ghi đè lịch sử) — hợp đồng bảo bên gửi gửi lại y nguyên khi lỗi hệ thống.
* Sổ không giữ ô bí mật: khóa dạng `*password*`, `*hash*`, `*token*`, `*secret*`, `*key*` trong `data` bị bỏ trước khi ghi.
Hợp đồng đủ cho bên gửi: doc/erp/ke-toan/tai-lieu-ky-thuat/api.md §6.
"""
import logging
import re
from datetime import timedelta

from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.response import error, success
from app.core.sync_signature import HEADER_SIGNATURE, HEADER_SOURCE, HEADER_TIMESTAMP, verify_signature
from app.modules.sync_log.constants import SyncAction, SyncStatus
from app.modules.sync_log.model import SyncLog
from app.modules.sync_log.registry import get_source
from app.modules.sync_log.service import (clone_for_retry, find_by_event, finish_failed, finish_ok, finish_skipped,
                                          open_entry, suppress_outbound)

from . import inbound_mappers as mp
from .inbound_service import ACTION_DELETE, apply_event, is_known_entity, link_key
from .sync_source import SOURCE_WEBVPN

LOGGER = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sync/webvpn", tags=["Kế toán - VPN"])

PATH_EVENTS = "/api/sync/webvpn/events"
MAX_EVENTS_PER_CALL = 200
MAX_EVENT_ID_LENGTH = 64
MAX_BODY_BYTES = 2 * 1024 * 1024
STALE_PENDING = timedelta(minutes=5)
_SECRET_KEY = re.compile(r"password|passwd|hash|token|secret|key|private", re.IGNORECASE)


@router.post("/events")
async def receive_webvpn_events(request: Request, db: Session = Depends(get_db)):
    """Nhận một lô sự kiện thay đổi từ webvpn và áp vào bản gương VPN của ERP.

    Không dùng vé người dùng: gác bằng chữ ký HMAC (`X-Sync-Source` = `webvpn`, `X-Sync-Timestamp`, `X-Sync-Signature`
    ký trên `"<timestamp>./api/sync/webvpn/events.<body>"`), lệch giờ quá 5 phút bị từ chối; thân ≤ 2MB.
    Thân: `{"events": [{event_id, occurred_at, entity, action: upsert|delete, remote_id, data}]}`, tối đa 200 sự kiện.
    Trả `{"results": [{event_id, status, local_id, sync_log_id, message}]}` theo đúng thứ tự gửi; `status`: 3 thành công
    · 4 lỗi (gửi lại) · 5 bỏ qua. Lỗi riêng: 401 `sync_unauthorized`, 400 `sync_bad_body`, 413 `sync_body_too_large`.
    """
    source = get_source(SOURCE_WEBVPN)
    if (source is None or not source.is_enabled() or request.headers.get(HEADER_SOURCE, "") != SOURCE_WEBVPN
            or not request.headers.get(HEADER_SIGNATURE)):
        LOGGER.warning("Từ chối lô sự kiện webvpn: cầu dao tắt / thiếu header")
        return error("Hệ nguồn không hợp lệ hoặc đang tắt", code="sync_unauthorized", status_code=401)
    try:
        size = int(request.headers.get("content-length", ""))
    except ValueError:
        return error("Thiếu Content-Length", code="sync_bad_body", status_code=411)
    if size > MAX_BODY_BYTES:
        return error("Thân yêu cầu quá 2MB, chia lô nhỏ hơn", code="sync_body_too_large", status_code=413)

    body = (await request.body())[:MAX_BODY_BYTES + 1].decode("utf-8", errors="replace")
    ok, reason = verify_signature(SOURCE_WEBVPN, PATH_EVENTS, body,
                                  request.headers.get(HEADER_TIMESTAMP, ""), request.headers.get(HEADER_SIGNATURE, ""))
    if not ok:
        LOGGER.warning("Từ chối lô sự kiện webvpn: %s", reason)
        return error(reason, code="sync_unauthorized", status_code=401)

    try:
        payload = await request.json()
    except ValueError:
        return error("Thân yêu cầu không phải JSON", code="sync_bad_body")
    events = payload.get("events") if isinstance(payload, dict) else None
    if not isinstance(events, list) or not events:
        return error("Thân yêu cầu phải có mảng events không rỗng", code="sync_bad_body")
    if len(events) > MAX_EVENTS_PER_CALL:
        return error(f"Tối đa {MAX_EVENTS_PER_CALL} sự kiện một lần gửi", code="sync_bad_body")

    results = [process_event(db, event) for event in events]
    return success({"results": results}, message=f"Đã xử lý {len(results)} sự kiện")


def _result(event_id: str, status, message: str, local_id: int = 0, log_id: int = 0) -> dict:
    return {"event_id": event_id, "status": int(status), "local_id": local_id or 0, "sync_log_id": log_id,
            "message": message}


def _redact(event: dict) -> dict:
    """Bản sự kiện để GHI SỔ: bỏ ô trông như bí mật trong `data` (ERP không cần, màn Sổ đồng bộ không được hiện)."""
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    return {**event, "data": {k: v for k, v in data.items() if not _SECRET_KEY.search(str(k))}}


def _reuse_or_retry(db: Session, event_id: str) -> tuple[dict | None, SyncLog | None]:
    """Sự kiện đã có trong sổ: trả `(kết quả cũ, None)` để dừng, hoặc `(None, dòng sổ mới)` để chạy lại."""
    old = find_by_event(db, event_id)
    if old is None:
        return None, None
    if old.status in (int(SyncStatus.SUCCESS), int(SyncStatus.SKIPPED)):
        return _result(event_id, SyncStatus.SKIPPED, "Đã nhận trước đó, không có gì phải làm",
                       old.local_id, old.id), None
    in_flight = old.status in (int(SyncStatus.PENDING), int(SyncStatus.RUNNING))
    #  So bằng đồng hồ của CHÍNH DB (cùng nguồn với `created_at`), không bằng giờ container — hai bên có thể lệch múi.
    db_now = db.scalar(select(func.now()))
    if in_flight and old.created_at and db_now and db_now - old.created_at < STALE_PENDING:
        return _result(event_id, SyncStatus.SKIPPED, "Đang xử lý ở lượt gửi khác", old.local_id, old.id), None
    return None, clone_for_retry(db, old)


def process_event(db: Session, event) -> dict:
    """Xử lý một sự kiện, KHÔNG BAO GIỜ ném lỗi ra ngoài (một sự kiện hỏng không được làm hỏng cả lô)."""
    if not isinstance(event, dict):
        return _result("", SyncStatus.FAILED, "Sự kiện phải là một đối tượng JSON")
    event_id = str(event.get("event_id") or "").strip()
    entity = str(event.get("entity") or "").strip()
    action = str(event.get("action") or "").strip().lower()
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    if not event_id or len(event_id) > MAX_EVENT_ID_LENGTH:
        return _result(event_id[:MAX_EVENT_ID_LENGTH], SyncStatus.FAILED,
                       f"Thiếu event_id hoặc dài quá {MAX_EVENT_ID_LENGTH} ký tự")
    if not is_known_entity(entity):
        return _result(event_id, SyncStatus.FAILED, f"Chưa hỗ trợ loại dữ liệu {entity!r}")
    try:
        occurred_at = mp.moment(event, "occurred_at")
    except ValueError as exc:
        return _result(event_id, SyncStatus.FAILED, str(exc))
    if occurred_at is None:
        return _result(event_id, SyncStatus.FAILED, "Thiếu occurred_at (cần để chốt thứ tự sự kiện)")
    remote_id = event.get("remote_id")
    remote_id = remote_id if isinstance(remote_id, int) and not isinstance(remote_id, bool) else None

    done, entry = _reuse_or_retry(db, event_id)
    if done is not None:
        return done
    if entry is None:
        entry = open_entry(db, source=SOURCE_WEBVPN, entity=entity, event_id=event_id, payload=_redact(event),
                           legacy_id=str(remote_id) if remote_id else link_key(entity, data),
                           action=int(SyncAction.DELETE if action == ACTION_DELETE else SyncAction.UPDATE))
        if entry is None:   # lượt song song vừa ghi cùng mã trước một nhịp
            return _result(event_id, SyncStatus.SKIPPED, "Đang xử lý ở lượt gửi khác")
    try:
        with suppress_outbound():
            outcome = apply_event(db, entity, action, remote_id, data, occurred_at)
        finish = finish_ok if outcome.changed else finish_skipped
        kwargs = {"content_hash": outcome.content_hash} if outcome.changed else {}
        entry = finish(db, entry, outcome.message, local_id=outcome.local_id, warnings=outcome.warnings, **kwargs)
        status = SyncStatus.SUCCESS if outcome.changed else SyncStatus.SKIPPED
        return _result(event_id, status, entry.message, outcome.local_id, entry.id)
    except ValueError as exc:
        db.rollback()
        entry = finish_failed(db, entry, str(exc))
        return _result(event_id, SyncStatus.FAILED, str(exc), 0, entry.id)
    except Exception:  # noqa: BLE001 — lỗi lạ của một sự kiện không được làm sập cả lô
        db.rollback()
        LOGGER.exception("Lỗi áp sự kiện webvpn %s", event_id)
        entry = finish_failed(db, entry, "Lỗi hệ thống khi áp sự kiện, xem log ứng dụng")
        return _result(event_id, SyncStatus.FAILED, entry.message, 0, entry.id)

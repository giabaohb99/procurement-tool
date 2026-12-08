"""Chiều ERP → webvpn (đồng bộ HAI CHIỀU, duoc-CR-805): gửi các ô quyền kết nối đang chờ sang webvpn.

Đường gửi (ký HMAC, `POST /erp-sync/commands`) nằm ở `command_client.py`. Ở đây là luật của riêng ô quyền:

* `command_id = erp-access-<id dòng>-r<local_rev>`: CỐ ĐỊNH theo phiên bản, gửi lại sau lỗi mạng không chạy hai lần.
* Chốt kết quả bằng so-rồi-đổi trên `local_rev`: người dùng gạt tiếp lúc lệnh đang bay thì câu UPDATE không trúng, bản mới
  vẫn chờ đẩy (phase 02 §2).
* `applied` → đã khớp (điền `remote_id` nếu dòng do ERP tạo) · `rejected` → `PUSH_REJECTED` và TRẢ Ô VỀ giá trị cũ (webvpn
  không đổi gì, ERP không được hiện một quyền không có thật) · lỗi mạng / `error` → `PUSH_FAILED` (vòng sau thử lại).
* Ô do ERP tạo (`remote_id` NULL) mà đang TẮT: bên webvpn vốn không có quyền đó → coi như đã khớp, không gửi.
* `allow_out_of_scope` (cấp cho người ngoài phạm vi máy chủ) chỉ đi kèm lượt gửi NGAY sau khi gạt; vòng nền gửi lại không
  mang cờ đó nên có thể bị từ chối "ngoài phạm vi" — người gạt lại lần nữa.
Mỗi lệnh một dòng sổ `tab_sync_log` (chiều gửi đi) để màn Sổ đồng bộ tra được.
"""
import logging
from datetime import datetime

from sqlalchemy import func, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.vpn_codes import VpnSyncState
from app.modules.sync_log.constants import SyncAction, SyncDirection
from app.modules.sync_log.service import finish_failed, finish_ok, open_entry

from .command_client import is_two_way, post_commands, ready_source  # noqa: F401  is_two_way: nơi khác nhập từ đây
from .model import VpnAccess, VpnRemoteUser, VpnServer
from .sync_source import SOURCE_WEBVPN

LOGGER = logging.getLogger(__name__)

BATCH_SIZE = 100
PENDING_STATES = (int(VpnSyncState.PENDING_PUSH), int(VpnSyncState.PUSH_FAILED))


def _finish_row(db: Session, row_id: int, rev: int, **values) -> bool:
    """So-rồi-đổi: chỉ ghi khi `local_rev` chưa đổi kể từ lúc gửi."""
    result = db.execute(update(VpnAccess).where(VpnAccess.id == row_id, VpnAccess.local_rev == rev).values(**values))
    return bool(result.rowcount)


def push_pending(db: Session, *, only_row_id: int | None = None, only_row_ids: list[int] | None = None,
                 allow_out_of_scope: bool = False) -> dict:
    """Gửi một lô ô quyền đang chờ (hoặc đúng một ô `only_row_id`, hoặc đúng các ô `only_row_ids` — tối đa `BATCH_SIZE`).

    Trả `{sent, applied, rejected, failed, skipped, rows}`; `rows[id dòng] = {status, code, message}` cho đường API báo
    ngay kết quả cho người vừa gạt.
    """
    stats = {"sent": 0, "applied": 0, "rejected": 0, "failed": 0, "skipped": 0, "rows": {}}
    source = ready_source()
    if source is None:
        return stats
    now = datetime.utcnow()
    query = db.query(VpnAccess).filter(VpnAccess.sync_state.in_(PENDING_STATES), VpnAccess.is_deleted.is_(False))
    if only_row_id:
        query = query.filter(VpnAccess.id == only_row_id)
    if only_row_ids is not None:
        query = query.filter(VpnAccess.id.in_(only_row_ids or [0]))
    rows = query.order_by(VpnAccess.local_changed_at, VpnAccess.id).limit(BATCH_SIZE).all()
    plan, commands = [], []
    for row in rows:
        if row.remote_id is None and not row.is_allowed:
            _finish_row(db, row.id, row.local_rev, sync_state=int(VpnSyncState.SYNCED), synced_at=now)
            stats["skipped"] += 1
            stats["rows"][row.id] = {"status": "skipped", "code": "", "message": ""}
            continue
        user, server = db.get(VpnRemoteUser, row.remote_user_id), db.get(VpnServer, row.server_id)
        if not (user and user.remote_id and server and server.remote_id):
            _finish_row(db, row.id, row.local_rev, sync_state=int(VpnSyncState.PUSH_REJECTED),
                        is_allowed=not row.is_allowed)
            stats["rejected"] += 1
            stats["rows"][row.id] = {"status": "rejected", "code": "not_synced",
                                     "message": "Người dùng hoặc máy chủ chưa có bên webvpn"}
            continue
        command_id = f"erp-access-{row.id}-r{row.local_rev}"
        data = {"user_id": user.remote_id, "server_id": server.remote_id, "allowed": row.is_allowed}
        if allow_out_of_scope and row.is_allowed:
            data["allow_out_of_scope"] = True
        commands.append({"command_id": command_id, "type": "access_grant.set", "data": data})
        #  CHỤP id / phiên bản / remote_id / giá trị gửi NGAY BÂY GIỜ: sau mỗi commit, đọc lại `row.*` là ra giá trị MỚI
        #  NHẤT trong DB — so-rồi-đổi với nó thì lần gạt chen giữa bị đánh dấu đã khớp oan.
        plan.append((row.id, row.local_rev, row.remote_id, row.is_allowed, command_id))
    db.commit()
    if not commands:
        return stats

    by_id = {c["command_id"]: c for c in commands}
    entries = {command_id: open_entry(
        db, source=SOURCE_WEBVPN, entity="access_grant", direction=int(SyncDirection.OUTBOUND),
        action=int(SyncAction.UPDATE), legacy_id=str(remote_id or ""), local_id=row_id, payload=by_id[command_id])
        for row_id, _rev, remote_id, _sent, command_id in plan}
    stats["sent"] = len(commands)
    results, batch_error = post_commands(source, commands)

    for row_id, rev, remote_id, sent_allowed, command_id in plan:
        result = results.get(command_id) or {}
        entry = entries.get(command_id)
        status = result.get("status")
        if status == "applied":
            values = {"sync_state": int(VpnSyncState.SYNCED), "synced_at": now}
            if remote_id is None and result.get("grant_id"):
                values["remote_id"] = func.coalesce(VpnAccess.remote_id, int(result["grant_id"]))
            try:
                _finish_row(db, row_id, rev, **values)
                db.commit()
            except IntegrityError:   # sự kiện webvpn vừa về đã gộp id đó vào dòng này — chỉ chốt trạng thái
                db.rollback()
                _finish_row(db, row_id, rev, sync_state=int(VpnSyncState.SYNCED), synced_at=now)
            stats["applied"] += 1
            stats["rows"][row_id] = {"status": "applied", "code": "", "message": ""}
            if entry:
                finish_ok(db, entry, result.get("message") or "Webvpn đã áp", local_id=row_id)
        elif status == "rejected":
            _finish_row(db, row_id, rev, sync_state=int(VpnSyncState.PUSH_REJECTED), is_allowed=not sent_allowed)
            stats["rejected"] += 1
            stats["rows"][row_id] = {"status": "rejected", "code": result.get("code") or "",
                                     "message": result.get("message") or ""}
            if entry:
                finish_failed(db, entry, f"Webvpn từ chối: {result.get('message') or ''}")
        else:
            _finish_row(db, row_id, rev, sync_state=int(VpnSyncState.PUSH_FAILED))
            stats["failed"] += 1
            message = result.get("message") or batch_error or "Webvpn không trả kết quả"
            stats["rows"][row_id] = {"status": "failed", "code": "", "message": message}
            if entry:
                finish_failed(db, entry, message)
    db.commit()
    return stats


def push_in_background() -> None:
    """Vòng định kỳ (Celery beat) — phiên DB riêng, không bao giờ ném lỗi."""
    from app.core.database import SessionLocal
    db = SessionLocal()
    try:
        push_pending(db)
    except Exception:  # noqa: BLE001
        LOGGER.exception("vpn push: lượt gửi sang webvpn hỏng, vòng định kỳ sẽ thử lại")
        db.rollback()
    finally:
        db.close()

"""Chiều ERP → webvpn (đồng bộ HAI CHIỀU, duoc-CR-805): gửi các ô quyền kết nối đang chờ sang webvpn.

Gửi `POST {sync_webvpn_api_base}/erp-sync/commands`, ký HMAC bằng `sync_webvpn_secret` (nguồn `X-Sync-Source: erp`).
Webvpn áp đúng luật của nó (phạm vi, máy chủ ngừng, NetBird) — webvpn vẫn là bên quyết định.

* `command_id = erp-access-<id dòng>-r<local_rev>`: CỐ ĐỊNH theo phiên bản, gửi lại sau lỗi mạng không chạy hai lần.
* Chốt kết quả bằng so-rồi-đổi trên `local_rev`: người dùng gạt tiếp lúc lệnh đang bay thì câu UPDATE không trúng, bản mới
  vẫn chờ đẩy (phase 02 §2).
* `applied` → đã khớp (điền `remote_id` nếu dòng do ERP tạo) · `rejected` → `PUSH_REJECTED` (thôi thử, chờ người sửa) ·
  lỗi mạng / `error` → `PUSH_FAILED` (vòng sau thử lại).
* Ô do ERP tạo (`remote_id` NULL) mà đang TẮT: bên webvpn vốn không có quyền đó → coi như đã khớp, không gửi.
Mỗi lệnh một dòng sổ `tab_sync_log` (chiều gửi đi) để màn Sổ đồng bộ tra được.
"""
import json
import logging
from datetime import datetime

import httpx
from sqlalchemy import func, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import app_settings
from app.core.sync_signature import HEADER_SIGNATURE, HEADER_SOURCE, HEADER_TIMESTAMP, build_signature
from app.core.vpn_codes import VpnSyncState
from app.modules.sync_log.constants import SyncAction, SyncDirection
from app.modules.sync_log.registry import get_source
from app.modules.sync_log.service import finish_failed, finish_ok, open_entry

from .model import VpnAccess, VpnRemoteUser, VpnServer
from .sync_source import SOURCE_WEBVPN

LOGGER = logging.getLogger(__name__)

COMMANDS_PATH = "/erp-sync/commands"
BATCH_SIZE = 100
PENDING_STATES = (int(VpnSyncState.PENDING_PUSH), int(VpnSyncState.PUSH_FAILED))


def is_two_way() -> bool:
    """Bật chiều ERP → webvpn chưa (ô "Hai chiều" ở Cấu hình hệ thống). Tắt = chỉ nhận từ webvpn, công tắc ERP khóa."""
    return bool(app_settings.get("sync_webvpn_two_way"))


def _finish_row(db: Session, row_id: int, rev: int, **values) -> bool:
    """So-rồi-đổi: chỉ ghi khi `local_rev` chưa đổi kể từ lúc gửi."""
    result = db.execute(update(VpnAccess).where(VpnAccess.id == row_id, VpnAccess.local_rev == rev).values(**values))
    return bool(result.rowcount)


def push_pending(db: Session) -> dict:
    """Gửi một lô ô quyền đang chờ. Trả số đếm `{sent, applied, rejected, failed, skipped}`."""
    stats = {"sent": 0, "applied": 0, "rejected": 0, "failed": 0, "skipped": 0}
    source = get_source(SOURCE_WEBVPN)
    if source is None or not source.is_ready() or not source.base_url() or not is_two_way():
        return stats
    now = datetime.utcnow()
    rows = (db.query(VpnAccess).filter(VpnAccess.sync_state.in_(PENDING_STATES), VpnAccess.is_deleted.is_(False))
            .order_by(VpnAccess.local_changed_at, VpnAccess.id).limit(BATCH_SIZE).all())
    plan, commands = [], []
    for row in rows:
        if row.remote_id is None and not row.is_allowed:
            _finish_row(db, row.id, row.local_rev, sync_state=int(VpnSyncState.SYNCED), synced_at=now)
            stats["skipped"] += 1
            continue
        user, server = db.get(VpnRemoteUser, row.remote_user_id), db.get(VpnServer, row.server_id)
        if not (user and user.remote_id and server and server.remote_id):
            _finish_row(db, row.id, row.local_rev, sync_state=int(VpnSyncState.PUSH_REJECTED))
            stats["rejected"] += 1
            continue
        command_id = f"erp-access-{row.id}-r{row.local_rev}"
        commands.append({"command_id": command_id, "type": "access_grant.set",
                         "data": {"user_id": user.remote_id, "server_id": server.remote_id, "allowed": row.is_allowed}})
        #  CHỤP id / phiên bản / remote_id NGAY BÂY GIỜ: sau mỗi commit, đọc lại `row.local_rev` là ra giá trị MỚI
        #  NHẤT trong DB — so-rồi-đổi với nó thì lần gạt chen giữa bị đánh dấu đã khớp oan.
        plan.append((row.id, row.local_rev, row.remote_id, command_id))
    db.commit()
    if not commands:
        return stats

    entries = {}
    for row_id, _rev, remote_id, command_id in plan:
        entries[command_id] = open_entry(
            db, source=SOURCE_WEBVPN, entity="access_grant", direction=int(SyncDirection.OUTBOUND),
            action=int(SyncAction.UPDATE), legacy_id=str(remote_id or ""), local_id=row_id,
            payload=next(c for c in commands if c["command_id"] == command_id))
    body = json.dumps({"commands": commands}, ensure_ascii=False)
    timestamp = str(int(datetime.now().timestamp()))
    headers = {HEADER_SOURCE: "erp", HEADER_TIMESTAMP: timestamp, "Content-Type": "application/json",
               HEADER_SIGNATURE: build_signature(source.secret(), timestamp, COMMANDS_PATH, body)}
    stats["sent"] = len(commands)
    try:
        resp = httpx.post(source.base_url() + COMMANDS_PATH, content=body.encode("utf-8"), headers=headers, timeout=20)
        results = {r.get("command_id"): r for r in resp.json().get("results", [])} if resp.status_code == 200 else {}
        batch_error = "" if resp.status_code == 200 else f"Webvpn trả {resp.status_code}: {resp.text[:500]}"
    except (httpx.HTTPError, ValueError) as exc:
        results, batch_error = {}, f"Không gọi được webvpn: {exc}"

    for row_id, rev, remote_id, command_id in plan:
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
            if entry:
                finish_ok(db, entry, result.get("message") or "Webvpn đã áp", local_id=row_id)
        elif status == "rejected":
            _finish_row(db, row_id, rev, sync_state=int(VpnSyncState.PUSH_REJECTED))
            stats["rejected"] += 1
            if entry:
                finish_failed(db, entry, f"Webvpn từ chối: {result.get('message') or ''}")
        else:
            _finish_row(db, row_id, rev, sync_state=int(VpnSyncState.PUSH_FAILED))
            stats["failed"] += 1
            if entry:
                finish_failed(db, entry, result.get("message") or batch_error or "Webvpn không trả kết quả")
    db.commit()
    return stats


def push_in_background() -> None:
    """Gọi ngay sau khi người dùng gạt công tắc (FastAPI BackgroundTasks) — phiên DB riêng, không bao giờ ném lỗi."""
    from app.core.database import SessionLocal
    db = SessionLocal()
    try:
        push_pending(db)
    except Exception:  # noqa: BLE001
        LOGGER.exception("vpn push: lượt gửi sang webvpn hỏng, vòng định kỳ sẽ thử lại")
        db.rollback()
    finally:
        db.close()

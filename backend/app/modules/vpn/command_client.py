"""Đường gửi lệnh ERP → webvpn (đồng bộ HAI CHIỀU, duoc-CR-805): ký HMAC rồi `POST {api_base}/erp-sync/commands`.

Dùng chung cho hai kiểu gửi:

* gửi NỀN theo lô các ô quyền kết nối còn chờ (`outbound_push.push_pending`);
* gửi NGAY một lệnh quản trị và chờ kết quả (`send_command` — ngắt phiên, máy chủ, tên miền, chặn IP): người bấm thấy
  liền webvpn đã áp hay từ chối vì sao. Webvpn áp xong tự bắn sự kiện về cửa nhận nên bản gương ERP đổi theo sau vài giây.

Webvpn vẫn là bên quyết định: lệnh chạy qua đúng service của webvpn (luật phạm vi, NetBird…), có thể bị từ chối.
"""
import json
import uuid
from datetime import datetime

import httpx
from sqlalchemy.orm import Session

from app.core import app_settings
from app.core.sync_signature import HEADER_SIGNATURE, HEADER_SOURCE, HEADER_TIMESTAMP, build_signature
from app.modules.sync_log.constants import SyncAction, SyncDirection
from app.modules.sync_log.registry import get_source
from app.modules.sync_log.service import finish_failed, finish_ok, open_entry

from .sync_source import SOURCE_WEBVPN

COMMANDS_PATH = "/erp-sync/commands"
TIMEOUT_SECONDS = 20


class VpnOneWay(Exception):
    """Đang đồng bộ MỘT chiều (hoặc chưa cấu hình webvpn) — ERP không được sửa."""


class VpnUnavailable(Exception):
    """Không gọi được webvpn (mạng, hết giờ, webvpn trả mã HTTP lạ) — lệnh CHƯA chạy, bấm lại sau."""


class VpnRejected(Exception):
    """Webvpn nhận lệnh nhưng từ chối (sai dữ liệu, ngoài phạm vi, không tìm thấy…)."""

    def __init__(self, message: str, code: str = ""):
        super().__init__(message)
        self.message, self.code = message, code


def is_two_way() -> bool:
    """Bật chiều ERP → webvpn chưa (ô "Hai chiều" ở Cấu hình hệ thống). Tắt = chỉ nhận từ webvpn."""
    return bool(app_settings.get("sync_webvpn_two_way"))


def ready_source():
    """Nguồn webvpn nếu đủ điều kiện gửi lệnh (bật cầu dao, có khóa, có địa chỉ, chế độ hai chiều), không thì `None`."""
    source = get_source(SOURCE_WEBVPN)
    if source is None or not source.is_ready() or not source.base_url() or not is_two_way():
        return None
    return source


def post_commands(source, commands: list[dict]) -> tuple[dict, str]:
    """Gửi một lô lệnh. Trả `(kết quả theo command_id, lỗi cả lô)`; lỗi cả lô khác rỗng = không lệnh nào chắc đã chạy."""
    body = json.dumps({"commands": commands}, ensure_ascii=False)
    timestamp = str(int(datetime.now().timestamp()))
    headers = {HEADER_SOURCE: "erp", HEADER_TIMESTAMP: timestamp, "Content-Type": "application/json",
               HEADER_SIGNATURE: build_signature(source.secret(), timestamp, COMMANDS_PATH, body)}
    try:
        resp = httpx.post(source.base_url() + COMMANDS_PATH, content=body.encode("utf-8"), headers=headers,
                          timeout=TIMEOUT_SECONDS)
    except httpx.HTTPError as exc:
        return {}, f"Không gọi được webvpn: {exc}"
    if resp.status_code != 200:
        return {}, f"Webvpn trả {resp.status_code}: {resp.text[:500]}"
    try:
        return {r.get("command_id"): r for r in resp.json().get("results", [])}, ""
    except ValueError:
        return {}, "Webvpn trả dữ liệu không đọc được"


def send_command(db: Session, *, command_type: str, data: dict, entity: str, local_id: int = 0,
                 remote_id: int | None = None, action: int = int(SyncAction.UPDATE)) -> dict:
    """Gửi NGAY một lệnh và chờ kết quả; ghi một dòng sổ đồng bộ chiều gửi đi.

    Trả kết quả webvpn (`status = applied`, kèm id webvpn vừa tạo nếu có). Ném `VpnOneWay` / `VpnUnavailable` /
    `VpnRejected` để đường API đổi thành câu báo cho người bấm.
    """
    source = ready_source()
    if source is None:
        raise VpnOneWay()
    command = {"command_id": f"erp-{command_type}-{uuid.uuid4().hex[:16]}", "type": command_type, "data": data}
    entry = open_entry(db, source=SOURCE_WEBVPN, entity=entity, direction=int(SyncDirection.OUTBOUND), action=action,
                       legacy_id=str(remote_id or ""), local_id=local_id, payload=command)
    results, batch_error = post_commands(source, [command])
    result = results.get(command["command_id"]) or {}
    status = result.get("status")
    if status == "applied":
        finish_ok(db, entry, result.get("message") or "Webvpn đã áp", local_id=local_id)
        db.commit()
        return result
    if status == "rejected":
        finish_failed(db, entry, f"Webvpn từ chối: {result.get('message') or ''}")
        db.commit()
        raise VpnRejected(result.get("message") or "Webvpn từ chối lệnh", result.get("code") or "")
    finish_failed(db, entry, result.get("message") or batch_error or "Webvpn không trả kết quả")
    db.commit()
    raise VpnUnavailable(result.get("message") or batch_error or "Webvpn không trả kết quả")

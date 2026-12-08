"""Cấp / thu quyền kết nối HÀNG LOẠT từ ma trận Quyền kết nối (duoc-CR-805, anh Được 07/12/2026: "có ô select để làm
chức năng bulk action, cấp phép đồng loạt thay vì click từng cái").

Mỗi cặp (người, máy chủ) đi ĐÚNG đường của một lần gạt công tắc (`write_service.set_access`: phạm vi GHI, nhật ký, dấu
chờ gửi), rồi gửi sang webvpn theo lô `BATCH_SIZE` lệnh (`outbound_push.push_pending`). Webvpn vẫn là bên quyết định:
cặp nào bị từ chối thì ô trả về giá trị cũ như gạt lẻ, và câu lý do được gom về cho người bấm.
"""
from sqlalchemy.orm import Session

from .model import VpnAccess, VpnRemoteUser, VpnServer
from .outbound_push import BATCH_SIZE, push_pending
from .write_service import VpnWriteNotFound, set_access

MAX_PAIRS = 500


def bulk_set_access(db: Session, user, profile: dict, *, remote_user_ids: list[int], server_ids: list[int],
                    allowed: bool, allow_out_of_scope: bool = False) -> dict:
    """Bật / tắt quyền cho mọi cặp người × máy chủ. Trả số đếm theo kết quả + MỌI ô lỗi (có id + tên người, máy chủ — giao diện cần
    id để gửi lại riêng các ô bị từ chối "ngoài phạm vi").

    `unchanged` = ô vốn đã đúng giá trị và đã khớp webvpn (không gửi gì); `not_found` = người ngoài phạm vi GHI hoặc máy
    chủ không còn — bỏ qua, không làm hỏng cả lượt.
    """
    row_ids: list[int] = []
    not_found = 0
    for remote_user_id in remote_user_ids:
        for server_id in server_ids:
            try:
                row = set_access(db, user, profile, remote_user_id=remote_user_id, server_id=server_id,
                                 allowed=allowed)
            except VpnWriteNotFound:
                not_found += 1
                continue
            row_ids.append(row.id)

    results: dict[int, dict] = {}
    for start in range(0, len(row_ids), BATCH_SIZE):
        stats = push_pending(db, only_row_ids=row_ids[start:start + BATCH_SIZE], allow_out_of_scope=allow_out_of_scope)
        results.update(stats["rows"])
    db.expire_all()

    summary = {"total": len(remote_user_ids) * len(server_ids), "applied": 0, "rejected": 0, "failed": 0,
               "unchanged": 0, "not_found": not_found, "errors": []}
    for row_id in row_ids:
        outcome = results.get(row_id)
        #  `skipped` = thu một quyền webvpn vốn không có → cũng là "không đổi gì".
        if outcome is None or outcome["status"] == "skipped":
            summary["unchanged"] += 1
            continue
        summary[outcome["status"]] += 1
        if outcome["status"] != "applied":
            summary["errors"].append(_describe_error(db, row_id, outcome))
    return summary


def _describe_error(db: Session, row_id: int, outcome: dict) -> dict:
    row = db.get(VpnAccess, row_id)
    person = db.get(VpnRemoteUser, row.remote_user_id) if row else None
    server = db.get(VpnServer, row.server_id) if row else None
    return {"remote_user_id": row.remote_user_id if row else 0, "server_id": row.server_id if row else 0,
            "person": person.full_name if person else "", "employee_code": person.employee_code if person else "",
            "server": server.name if server else "", "status": outcome["status"], "code": outcome.get("code") or "",
            "message": outcome.get("message") or ""}

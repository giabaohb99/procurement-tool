"""Đường API đo thời lượng xem công thức định mức (duoc-CR-818): `/api/formula-view-sessions` (mở, nhịp, đóng) và
`/api/formula-view-stats` (số liệu theo bản, chỉ người duyệt). Cả bốn đường ở MỘT tệp để bài canh phạm vi (BB-4) thấy `get_scoped`.

Ba đường ghi KHÔNG vào `tab_request_log` (`core/logging_policy.SKIP_PATH_PREFIXES`); đường số liệu vẫn ghi (dấu vết ai xem số liệu).
Thân yêu cầu đọc với trần cứng `MAX_BODY_BYTES` TRƯỚC khi parse (không tin `Content-Length`; thân chunked cũng bị chặn).
Lỗi có mã riêng đặt ở `error.details.code`: `closed` (kèm `end_reason`), `seq_gap` và `conflict` (kèm `beat_count`).
"""
import logging
from typing import Callable, TypeVar

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request
from pydantic import BaseModel, ValidationError
from sqlalchemy.orm import Session

from app.core.auth import get_current_user, get_perm_profile, require, user_has_permission
from app.core.database import get_db
from app.core.request_context import get_context
from app.core.response import error, success
from app.core.scoping import get_scoped
from app.modules.bom.content_access import load_user_view
from app.modules.bom.model import Bom

from . import beat_service, service, stats_service
from .access import can_view_stats
from .rules import DEFAULT_STATS_DAYS, MAX_BODY_BYTES, MAX_ID, MAX_STATS_DAYS
from .schema import BeatBody, OpenSessionBody

log = logging.getLogger("app.formula_view_session")
T = TypeVar("T", bound=BaseModel)

sessions_router = APIRouter(prefix="/api/formula-view-sessions", tags=["formula-view-session"])
stats_router = APIRouter(prefix="/api/formula-view-stats", tags=["formula-view-session"])


def bounded_body(model: type[T]) -> Callable:
    """Dependency đọc thân tối đa `MAX_BODY_BYTES` rồi mới parse (quá thì 413, sai dạng thì 422)."""

    async def dep(request: Request) -> T:
        too_big = HTTPException(413, f"Thân yêu cầu quá lớn (tối đa {MAX_BODY_BYTES} byte)")
        try:
            declared = int(request.headers.get("content-length") or 0)
        except ValueError:
            declared = 0
        if declared > MAX_BODY_BYTES:
            raise too_big
        chunks, total = [], 0
        async for chunk in request.stream():
            total += len(chunk)
            if total > MAX_BODY_BYTES:
                raise too_big
            chunks.append(chunk)
        try:
            return model.model_validate_json(b"".join(chunks))
        except ValidationError as exc:
            first = exc.errors(include_url=False, include_context=False, include_input=False)[0]
            raise HTTPException(422, f"Dữ liệu không hợp lệ ({'.'.join(str(p) for p in first['loc'])}: {first['msg']})") from exc

    return dep


def _rejected(exc: beat_service.SessionRejected):
    return error(exc.message, code=exc.code, status_code=exc.status, details={"code": exc.code, **exc.details})


SidPath = Path(..., ge=1, le=MAX_ID, description="Id phiên xem")


@sessions_router.post("")
def open_formula_view_session(body: OpenSessionBody = Depends(bounded_body(OpenSessionBody)), db: Session = Depends(get_db),
                              user=Depends(require("bom", "read"))):
    """Mở một phiên đo thời lượng xem công thức của một bản định mức.

    Quyền `bom.read`, bản nằm trong phạm vi đọc (ngoài phạm vi, hay không được xem nguyên liệu của bản: 404). Trả `{session_id, beat_seconds, idle_seconds}`; `session_id` là
    `null` khi công tắc đo tắt hoặc bản không có dòng nguyên liệu, phụ gia. Mở cũng ghi dấu *Xem công thức* (chống lặp 10 phút).
    Trần 20 lượt mỗi phút mỗi tài khoản (429).
    """
    if get_scoped(db, Bom, "bom", body.bom_id, user, get_perm_profile(db, user), "read") is None:
        raise HTTPException(404, "Không tìm thấy bản định mức")
    view = load_user_view(db, user, body.bom_id)
    if not view.visible or "bom_material" not in view.reads:         # thứ được đo là dòng nguyên liệu, phụ gia
        raise HTTPException(404, "Không tìm thấy bản định mức")
    ctx = get_context()
    return success(service.open_session(db, user.id, body.bom_id, ctx.session_id if ctx else None))


@sessions_router.post("/{sid}/beat")
def beat_formula_view_session(body: BeatBody = Depends(bounded_body(BeatBody)), sid: int = SidPath,
                              db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Một nhịp của phiên xem: số thứ tự nhịp và hai khoảng đo (chủ động, hiện trên màn) tính bằng mili giây.

    Chỉ chủ phiên gọi được (phiên của người khác hay không có: 404). `accepted = false` khi gửi lại, gửi dồn dưới 5 giây hay công tắc
    đã tắt. 409 kèm `error.details.code`: `closed`, `seq_gap`, `conflict`. Máy chủ tự kẹp số khai theo đồng hồ của mình.
    """
    try:
        res = beat_service.record_beat(db, user.id, sid, body.seq, body.active_ms, body.visible_ms)
    except beat_service.SessionRejected as exc:
        return _rejected(exc)
    return success({"accepted": res.accepted, "beat_count": res.beat_count, "closed": res.closed})


@sessions_router.post("/{sid}/end")
def end_formula_view_session(body: BeatBody = Depends(bounded_body(BeatBody)), sid: int = SidPath,
                             db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Đóng phiên xem và cộng phần đo còn dư (không chịu luật khoảng cách 5 giây). Phiên đã đóng: 200, không đổi gì.

    Chỉ chủ phiên gọi được (404 nếu không). Không có trần tần suất riêng: mất lần đóng là mất số đo.
    """
    try:
        count = beat_service.end_session(db, user.id, sid, body.seq, body.active_ms, body.visible_ms)
    except beat_service.SessionRejected as exc:
        return _rejected(exc)
    return success({"beat_count": count})


@stats_router.get("")
def get_formula_view_stats(bom_id: int = Query(..., ge=1, le=MAX_ID, description="Id bản định mức"),
                           days: int = Query(DEFAULT_STATS_DAYS, ge=1, le=MAX_STATS_DAYS, description="Kỳ xem, số ngày (tối đa 450)"),
                           db: Session = Depends(get_db), user=Depends(require("bom", "read"))):
    """Thời lượng xem công thức của một bản theo từng người: số phiên, khoảng phiên, hiện trên màn, chủ động, phiên rỗng, lượt xem không đo được.

    Quyền `bom.read` và `bom.approve`; bản phải nằm trong phạm vi của hành động duyệt (thiếu khóa: 403, ngoài phạm vi: 404). Xếp theo
    khoảng phiên giảm dần. Số hiện trên màn và chủ động do trình duyệt khai (số tham khảo, không phải bằng chứng); khoảng phiên do máy chủ thấy.
    """
    if not user_has_permission(db, user, "bom", "approve"):
        raise HTTPException(403, "Không có quyền: approve bom")
    if not can_view_stats(db, user, bom_id):
        raise HTTPException(404, "Không tìm thấy bản định mức")
    return success(stats_service.build_stats(db, bom_id, days))

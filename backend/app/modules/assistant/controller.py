"""Endpoint Trợ lý AI.

Phase 1: gọi model qua lớp provider (Claude/Gemini), chưa có tool loại A / vector loại B —
những phần đó ở P2/P3.

Phân quyền: cờ AI_ENABLED + quyền `assistant.read` (chỉ ban lãnh đạo: admin, pur_manager,
company_head — xem seed.py). Bot LUÔN chạy dưới danh tính người hỏi (JWT của họ), không có tài
khoản dịch vụ đặc quyền — để mọi tool loại A về sau vẫn đi qua apply_scope của chính user.
"""
import logging

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile
from sqlalchemy.orm import Session

from app.core.auth import require
from app.core import app_settings
from app.core.config import settings
from app.core.database import get_db
from app.core.logging_codes import AI_CHANNEL_WEB
from app.core.request_context import ai_channel_scope
from app.core.response import success

from . import conversation as convo
from . import usage as usage_layer
from .provider import ProviderError, configured_providers
from .schema import AskIn, ConfirmUpdateIn
from .usage import QuotaExceeded

_log = logging.getLogger("app.assistant")
router = APIRouter(prefix="/api/assistant", tags=["assistant"])


def _guard():
    if not app_settings.get("ai_enabled"):
        raise HTTPException(status_code=403, detail="Trợ lý AI chưa được bật (AI_ENABLED)")


@router.get("/providers")
def list_providers(user=Depends(require("assistant", "read"))):
    """Danh sách nhà cung cấp + model mặc định + đã cấu hình key chưa."""
    _guard()
    return success({
        "providers": configured_providers(),
        "default_provider": app_settings.get("ai_default_provider"),
    })


@router.post("/chat")
def chat(body: AskIn, user=Depends(require("assistant", "read")),
         db: Session = Depends(get_db)):
    """Gửi một câu hỏi, nhận trả lời + LƯU vào hội thoại (mở mới nếu chưa có id).

    Phase 1: gọi model kèm gói tri thức (AI-1), chưa có tool loại A / vector loại B.
    """
    _guard()
    try:
        with ai_channel_scope(AI_CHANNEL_WEB):           # ai-CR-230: việc Trợ lý web làm hộ mang kênh web
            result = convo.chat(db, user, body)
    except QuotaExceeded as e:
        # 429 Too Many Requests: hết hạn mức hỏi trong ngày (guard chi phí).
        raise HTTPException(status_code=429, detail=str(e)) from e
    except PermissionError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except ValueError as e:
        # Vi phạm luật đính kèm (quá số tệp/tin...) — lỗi của REQUEST, trả 400.
        raise HTTPException(status_code=400, detail=str(e)) from e
    except ProviderError as e:
        #  Kiểm dev lượt 3 E1: 502 trước đây không để lại dòng nhật ký nào để tra lý do.
        _log.warning("Trợ lý web: nhà cung cấp model lỗi, trả 502 cho user %s: %s", user.id, str(e)[:300])
        raise HTTPException(status_code=502, detail=str(e)) from e
    return success(result)


@router.post("/confirm-update")
def confirm_document_update(body: ConfirmUpdateIn,
                            user=Depends(require("assistant", "read")),
                            db: Session = Depends(get_db)):
    """Bước 2 của tầng GHI có xác nhận (CR-218): NGƯỜI DÙNG bấm 'Xác nhận sửa' trên thẻ
    đề xuất do tool `propose_document_update` sinh ra.

    Backend kiểm lại TOÀN BỘ tại thời điểm bấm (token hợp lệ + đúng chủ + quyền write +
    phạm vi + trạng thái phiếu + whitelist trường) rồi ghi qua đúng service của form —
    xem `tools/update_tool.confirm_update`. Gác `assistant.read` vì đây là nút của giao
    diện chat; quyền GHI thật (`<entity>.write`) kiểm bên trong.
    """
    _guard()
    from .change_model import ChangeSource
    from .tools.update_tool import confirm_update

    with ai_channel_scope(AI_CHANNEL_WEB):           # ai-CR-230: nhật ký thao tác đánh dấu "qua Trợ lý web"
        result = confirm_update(db, user, body.token, source=int(ChangeSource.WEB))   # ai-CR-182: ghi sổ kênh web
    if result.get("deleted"):   # AI-0006: thẻ đề xuất XÓA dùng chung nút + endpoint này
        return success(result, message=f"Đã xóa {result['entity_label']} {result['code']}")
    if result.get("message"):   # bao-CR-810: thẻ Lập phiếu nháp / Xác nhận vào sổ tự mang câu báo (không phải "Đã sửa")
        return success(result, message=result["message"])
    fields = ", ".join(result["updated_fields"])
    return success(result, message=f"Đã sửa phiếu {result['code']}: {fields}")


@router.post("/confirm-account-setup")
def confirm_account_setup_proposal(body: ConfirmUpdateIn,
                                   user=Depends(require("assistant", "read")),
                                   db: Session = Depends(get_db)):
    """Bước 2 của tool `propose_account_setup` (bao-CR-435): NGƯỜI DÙNG bấm 'Xác nhận' trên
    thẻ đề xuất lập bộ tài khoản thu mua.

    Backend kiểm lại tại thời điểm bấm (token + đúng chủ + `user.write`/`role.read`/
    `employee.read` + phạm vi tài khoản + L1/L2 chống tự nâng quyền) rồi ghi qua đúng hai
    service của màn Phân quyền — xem `tools/account_setup_tool.confirm_account_setup`.
    Cùng lý do với `/confirm-update`: gác `assistant.read`, quyền GHI thật kiểm bên trong.
    """
    _guard()
    from .change_model import ChangeSource
    from .tools.account_setup_tool import confirm_account_setup

    with ai_channel_scope(AI_CHANNEL_WEB):           # ai-CR-230
        result = confirm_account_setup(db, user, body.token, source=int(ChangeSource.WEB))
    if result.get("already_done"):               # BM-037: bấm lại thẻ đã ghi, tài khoản vẫn đúng như đề xuất
        return success(result, message=f"Tài khoản {result['target_label']} đã đúng như đề xuất, không ghi thêm.")
    what = ", ".join(result["updated"]) if result["updated"] else "không có gì đổi"
    return success(result, message=f"Bộ tài khoản {result['target_label']}: {what}")


@router.post("/uploads")
def upload_chat_attachment(file: UploadFile = File(...),
                           user=Depends(require("assistant", "read")),
                           db: Session = Depends(get_db)):
    """Tải MỘT tệp đính kèm chat (CR-204): ảnh JPG/PNG/WebP <= 5MB, PDF <= 10MB hoặc Excel .xlsx <= 5MB.

    FE tải TRƯỚC khi gửi tin (khuôn tải-trước-gắn-sau) rồi truyền `attachment_ids` vào
    `/chat`. Loại tệp nhận diện theo magic bytes, không tin content-type client; tệp
    thuộc về người tải (created_by) — chỉ chính chủ gắn được vào tin của mình.
    """
    _guard()
    from .attachments import MAX_UPLOAD_BYTES, store_upload

    # Đọc dư 1 byte quá trần lớn nhất để biết "quá to" mà không nuốt nguyên file khổng lồ.
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    try:
        meta = store_upload(db, user, file.filename or "tep-dinh-kem", data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    return success(meta)


@router.get("/product-template")
def download_product_template(user=Depends(require("product", "create")), db: Session = Depends(get_db)):
    """Tải tệp Excel mẫu để nhờ Trợ lý tạo nhiều mã sản phẩm (duoc-CR-905).

    Quyền: `product.create`. Tệp dựng lại mỗi lần tải nên các ô chọn luôn theo danh mục, thuộc tính đang dùng.
    """
    from .excel_attachment import EXCEL_TYPE
    from .product_template import FILENAME, build_product_template

    return Response(content=build_product_template(db), media_type=EXCEL_TYPE,
                    headers={"Content-Disposition": f'attachment; filename="{FILENAME}"'})


@router.get("/uploads/{file_id}")
def view_chat_attachment(file_id: int, user=Depends(require("assistant", "read")),
                         db: Session = Depends(get_db)):
    """Mở XEM LẠI một tệp đã đính kèm chat (bấm chip trong lịch sử hội thoại).

    Cùng luật sở hữu với lúc gắn tệp (resolve_owned): chỉ chính chủ + key thuộc thư mục
    `assistant-upload/`. Trả `inline` để trình duyệt hiện thẳng ảnh/PDF trong tab.
    """
    _guard()
    from urllib.parse import quote

    from . import attachments as attach

    try:
        f = attach.resolve_owned(db, user, [file_id])[0]
    except PermissionError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    data = attach.download_bytes(f.file_key)
    return Response(content=data, media_type=f.content_type or "application/octet-stream",
                    headers={"Content-Disposition":
                             f"inline; filename*=UTF-8''{quote(f.filename)}"})


@router.get("/usage/mine")
def my_usage(user=Depends(require("assistant", "read")),
             db: Session = Depends(get_db)):
    """Hạn mức hỏi HÔM NAY của chính người dùng — để giao diện hiện 'còn N câu'."""
    _guard()
    return success(usage_layer.my_quota(db, user))


@router.get("/usage")
def usage_summary(days: int = 30, user=Depends(require("assistant", "export")),
                  db: Session = Depends(get_db)):
    """Tổng hợp token/số câu theo ngày & theo người — soi chi phí.

    ⚠️ KHÔNG phải cổng admin thuần, dù ý định ban đầu là vậy. Admin có
    `assistant.export` qua `ensure_admin_role`, NHƯNG **Quản lý thu mua cũng có**:
    `assistant` không nằm trong `_SYS_ENTITIES` của `seed.py`, mà
    `_PUR_MANAGER_PERMS` quét cả `ENTITIES` trừ tập đó rồi cấp đủ 8 action. Nghĩa
    là vai trò ấy mở được bảng chi phí của MỌI người. Muốn đóng thì thêm
    "assistant" vào `_SYS_ENTITIES` rồi cấp lại tường minh cho đúng vai trò —
    xem `doc/erp/tro-ly-ai/tai-lieu-ky-thuat/01-kien-truc-tro-ly-ai.md` §6.2.
    """
    _guard()
    return success(usage_layer.summary(db, days=days))


@router.get("/conversations")
def list_conversations(user=Depends(require("assistant", "read")),
                       db: Session = Depends(get_db)):
    """Danh sách hội thoại của chính người dùng (mới trước)."""
    _guard()
    items = [convo.serialize_conversation(c) for c in convo.list_conversations(db, user)]
    return success({"items": items})


@router.get("/conversations/{conv_id}")
def get_conversation(conv_id: int, user=Depends(require("assistant", "read")),
                     db: Session = Depends(get_db)):
    """Chi tiết hội thoại + toàn bộ tin (chỉ chủ hội thoại xem được)."""
    _guard()
    conv = convo.get_owned(db, user, conv_id)
    if conv is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy hội thoại")
    data = convo.serialize_conversation(conv)
    messages = convo.get_messages(db, conv_id)
    #  bao-CR-810: chỉ tin cuối mang `offers` (thẻ đề xuất / nút tải) — giao diện chỉ dùng tin cuối.
    data["messages"] = [convo.serialize_message(m, with_offers=i == len(messages) - 1) for i, m in enumerate(messages)]
    return success(data)


@router.delete("/messages/{message_id}/offers")
def drop_message_offers(message_id: int, user=Depends(require("assistant", "read")),
                        db: Session = Depends(get_db)):
    """bao-CR-810: người dùng bấm Bỏ qua trên thẻ — bỏ thẻ đề xuất của tin, giữ nút Tải báo cáo. Chỉ tin trong hội thoại của mình.
    Đi qua proxy sang dịch vụ AI như các đường hội thoại khác (tin nhắn nằm ở DB `agent_hub` khi tách)."""
    _guard()
    if not convo.drop_proposal(db, user, message_id):
        raise HTTPException(status_code=404, detail="Không tìm thấy tin nhắn")
    return success(None, message="Đã bỏ qua đề xuất")


@router.post("/proposal-status")
def get_proposal_status(body: ConfirmUpdateIn, user=Depends(require("assistant", "read")),
                        db: Session = Depends(get_db)):
    """bao-CR-810: tình trạng của thẻ đề xuất lấy lại sau khi tải trang — `open` / `used` / `changed` / `expired`. CHỈ ĐỌC, chỉ
    để hiện cho đúng; bấm nút vẫn đi đường xác nhận và kiểm lại từ đầu. POST để mã ký không nằm trên đường dẫn. Chạy ở ERP."""
    _guard()
    from .tools.update_tool import proposal_status

    return success(proposal_status(db, user, body.token))


@router.delete("/conversations/{conv_id}")
def delete_conversation(conv_id: int, user=Depends(require("assistant", "read")),
                        db: Session = Depends(get_db)):
    """Xóa hội thoại của chính mình."""
    _guard()
    if not convo.delete_conversation(db, user, conv_id):
        raise HTTPException(status_code=404, detail="Không tìm thấy hội thoại")
    return success(None, message="Đã xóa hội thoại")


@router.get("/files/{file_id}/download")
def download_report_file(file_id: int, user=Depends(require("assistant", "read")),
                         db: Session = Depends(get_db)):
    """Tải file báo cáo do tool `export_report_file` sinh ra — CHỈ chủ file tải được.

    Không đi qua module attachment vì file này không có FileLink (không gắn chứng từ nào);
    quyền ở đây là quyền SỞ HỮU: `created_by` phải là chính người đang hỏi. Kiểm thêm key
    thuộc thư mục `assistant-report/` để endpoint không thành lối tải chung cho mọi file
    người đó từng đính kèm nơi khác.
    """
    _guard()
    from urllib.parse import quote

    from app.core.storage import download_bytes
    from app.modules.attachment.model import StoredFile

    f = db.get(StoredFile, file_id)
    if not f or f.created_by != user.id or "/assistant-report/" not in (f.file_key or ""):
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp")
    data = download_bytes(f.file_key)
    return Response(content=data, media_type=f.content_type or "application/octet-stream",
                    headers={"Content-Disposition":
                             f"attachment; filename*=UTF-8''{quote(f.filename)}"})


@router.get("/files/dl/{token}")
def download_report_file_once(token: str, db: Session = Depends(get_db)):
    """ai-CR-207: tải tệp báo cáo bằng đường ký HMAC dùng MỘT lần, 15 phút, KHÔNG cần đăng nhập — cho ứng dụng AI ngoài
    (Claude Desktop qua cổng MCP) không có JWT web. Vẫn chỉ tệp `assistant-report/` của đúng chủ đã ký; lượt tải ghi audit
    và chính dòng audit đó là dấu "đã dùng" (nonce)."""
    _guard()
    from urllib.parse import quote

    from app.core.audit import record
    from app.core.storage import download_bytes
    from app.modules.attachment.model import StoredFile
    from app.modules.audit.model import AuditLog

    from .download_tokens import AUDIT_ACTION, AUDIT_ENTITY, read_token

    parsed = read_token(token)
    if parsed is None:
        raise HTTPException(status_code=410, detail="Đường tải đã hết hạn hoặc không hợp lệ")
    fid, uid, nonce = parsed
    used = db.query(AuditLog.id).filter(AuditLog.entity == AUDIT_ENTITY, AuditLog.entity_id == fid,
                                        AuditLog.action == AUDIT_ACTION,
                                        AuditLog.message.like(f"%nonce={nonce}%")).first()
    if used is not None:
        raise HTTPException(status_code=410, detail="Đường tải này đã dùng rồi — xuất lại tệp để có đường mới")
    f = db.get(StoredFile, fid)
    if not f or f.created_by != uid or "/assistant-report/" not in (f.file_key or ""):
        raise HTTPException(status_code=404, detail="Không tìm thấy tệp")
    data = download_bytes(f.file_key)
    record(db, uid, AUDIT_ENTITY, fid, AUDIT_ACTION, f"Tải tệp {f.filename} qua đường một lần (MCP) nonce={nonce}")
    db.commit()
    return Response(content=data, media_type=f.content_type or "application/octet-stream",
                    headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(f.filename)}"})


@router.get("/rag/index-status")
def rag_index_status(user=Depends(require("help_article", "write")),
                     db: Session = Depends(get_db)):
    """Đối chiếu số bài HDSD + FAQ dưới DB với số nguồn đang có trong kho vector.

    Có màn hình mới biết mà bấm: trước đó không chỗ nào nói kho đang thiếu bài, nên 32 bài do
    script seed dựng ra nằm ngoài kho suốt nhiều tháng mà không ai thấy (bao-CR-450).

    RAG tắt thì trả `enabled: false` chứ KHÔNG ném 400 — đây là đường ĐỌC của một thẻ luôn hiện
    trên màn Cấu hình; ném lỗi thì người mở tab *Trợ lý AI* ăn toast đỏ dù chẳng làm gì sai.
    """
    _guard()
    if not settings.AI_RAG_ENABLED:
        return success({"enabled": False})
    from .rag import indexer
    try:
        stats = indexer.index_status(db)
    except Exception as e:  # noqa: BLE001 - Qdrant sập là lỗi hạ tầng, nói thẳng cho người xem
        raise HTTPException(status_code=502, detail=f"Không đọc được kho vector: {e}") from e
    return success({"enabled": True, **stats})


@router.post("/rag/reindex")
def rag_reindex(mode: str = "all", user=Depends(require("help_article", "write"))):
    """Nạp chỉ mục vector loại B (HDSD + FAQ) — đường A, chạy NỀN.

    Hai chế độ:
      - `mode=missing` — **nạp bù**: chỉ những bài/câu chưa có đoạn nào trong kho. Đây là
        đường dùng hằng ngày, nhất là sau khi chạy script seed bài HDSD (seed ghi thẳng ORM
        nên không bắn hook nạp chỉ mục — xem bao-CR-450/451).
      - `mode=all` — dựng lại TOÀN BỘ. Chỉ dùng khi đổi model nhúng hoặc nghi kho lệch nội
        dung: nó nhúng lại cả trăm nguồn, tốn quota và dễ dính 429.
    Mặc định để `all` cho khỏi đổi nghĩa lời gọi cũ (bản giao diện đang chạy gọi không kèm
    tham số); màn Cấu hình nay luôn gửi mode rõ ràng.

    Gác bằng quyền GHI TÀI LIỆU (`help_article.write`) chứ không phải `assistant` — người quản
    nội dung HDSD mới là người cần bấm nạp lại.

    Chỉ XẾP HÀNG cho celery-worker rồi trả ngay (không chờ nhúng xong) — nạp cả mẻ gọi Gemini
    nhiều lần, đồng bộ sẽ treo request / timeout. Kết quả xem ở log worker.
    """
    _guard()
    if mode not in ("all", "missing"):
        raise HTTPException(status_code=400, detail="mode chỉ nhận 'all' hoặc 'missing'")
    if not settings.AI_RAG_ENABLED:
        raise HTTPException(status_code=400, detail="Tìm kiếm vector chưa được bật (AI_RAG_ENABLED)")
    from .rag.tasks import rebuild_all_task, reindex_missing_task
    task = reindex_missing_task if mode == "missing" else rebuild_all_task
    try:
        async_result = task.delay()
    except Exception as e:  # noqa: BLE001 - lỗi broker báo về cho người bấm, không để 500 trơ
        raise HTTPException(status_code=502, detail=f"Xếp hàng nạp lại chỉ mục thất bại: {e}") from e
    message = ("Đã xếp hàng nạp bù các tài liệu còn thiếu" if mode == "missing"
               else "Đã xếp hàng nạp lại chỉ mục tài liệu")
    return success({"task_id": async_result.id, "mode": mode}, message=message)


#  ai-CR-119: ERP đã tách (`AGENT_MODE=erp`) chỉ giữ lại các đường đụng KHO TỆP và Trung tâm HDSD của chính nó; phần còn
#  lại chuyển tiếp sang dịch vụ AI (`agent_gateway/proxy.py`). Lọc theo đường dẫn để không chép mã.
#  bao-CR-810 (lỗi dev 24/12/2026): hai nút xác nhận trên thẻ cũng ở lại ERP. Chuyển sang dịch vụ AI thì `confirm_update`
#  chạy trên DB `agent_hub` (không có bảng phiếu, nhân sự, sổ thay đổi) và trả 500. Mã ký Fernet suy từ JWT_SECRET chung.
ERP_LOCAL_PATHS = {"/api/assistant/uploads", "/api/assistant/uploads/{file_id}", "/api/assistant/files/{file_id}/download",
                   "/api/assistant/files/dl/{token}",
                   "/api/assistant/rag/index-status", "/api/assistant/rag/reindex",
                   "/api/assistant/confirm-update", "/api/assistant/confirm-account-setup",
                   "/api/assistant/proposal-status"}
erp_local_router = APIRouter(tags=["assistant"])
erp_local_router.routes.extend(r for r in router.routes if getattr(r, "path", "") in ERP_LOCAL_PATHS)

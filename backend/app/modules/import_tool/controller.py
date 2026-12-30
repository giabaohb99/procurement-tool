from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, Response, UploadFile
from sqlalchemy.orm import Session

from app.core.audit import resolve_actor
from app.core.auth import get_current_user, get_perm_profile, user_has_permission
from app.core.base_controller import pagination
from app.core.config import settings
from app.core.database import get_db
from app.core.item_role_limit import ensure_no_item_role_limit
from app.core.response import success
from app.core.storage import download_bytes
from app.modules.attachment.model import StoredFile

from . import service
from .catalog_import import ImportValidationError
from .model import ImportMode, ImportModule, ImportStatus
from .tasks import precheck_headers, run_import, workbook_from_bytes

router = APIRouter(prefix="/api/imports", tags=["import"])


def _content_disposition(filename: str) -> str:
    """Content-Disposition attachment an toàn cho tên file có dấu tiếng Việt (RFC 5987).
    Header HTTP chỉ nhận Latin-1 → tên có ký tự tiếng Việt phải encode, nếu không sẽ 500."""
    ascii_name = (filename or "").encode("ascii", "ignore").decode() or "download.xlsx"
    return f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(filename or 'download.xlsx')}"


def _guard(db, user, action: str):
    if not user_has_permission(db, user, "import", action):
        raise HTTPException(403, "Không có quyền thao tác Import")


def _guard_view(db, user):
    if not user_has_permission(db, user, "import", "read"):
        raise HTTPException(403, "Không có quyền xem Import")


#  duoc-CR-628: nhập Nhân sự = quyền `import` VÀ quyền trên `employee` (Đ-13c chưa làm nên `ACTIONS` chưa
#  có `import` theo từng đối tượng). Mỗi bước -> danh sách (entity, action) cần HOẶC (đạt một trong các
#  cặp) + câu 403. Chỗ cắm sẵn cho Đ-13c, không dựng khung.
_MODULE_GUARDS = {
    ImportModule.EMPLOYEE: {
        "create": ([("employee", "create"), ("employee", "write")],
                   "Nhập Nhân sự cần quyền tạo hoặc sửa Nhân sự"),
        "revert": ([("employee", "write")], "Hoàn tác lô Nhân sự cần quyền sửa Nhân sự"),
        "file": ([("employee_sensitive", "read")], "Tệp chứa thông tin nhạy cảm"),
    },
    #  duoc-CR-784: nhập định mức bao bì (DATA_CHAI.xlsx) = quyền `import` VÀ quyền trên khóa của MÀN nhận dữ liệu
    #  (bao-CR-792, 27/11/2026: mỗi màn của cụm Giá NVL sản xuất một khóa, thay khóa chung `packaging_cost`).
    ImportModule.PACKAGING_BOM: {
        "create": ([("packaging_bom", "create")], "Nhập định mức bao bì cần quyền tạo ở Định mức bao bì"),
        "revert": ([("packaging_bom", "delete")], "Hoàn tác lô định mức bao bì cần quyền xóa ở Định mức bao bì"),
    },
    ImportModule.PACKAGING_QUOTE: {
        "create": ([("packaging_price_list", "create")], "Nhập báo giá VTBB cần quyền tạo ở Bảng giá VTBB"),
        "revert": ([("packaging_price_list", "delete")], "Hoàn tác lô báo giá VTBB cần quyền xóa ở Bảng giá VTBB"),
    },
    #  Sổ Misa đổi giá của cả cụm (thay dòng trong khoảng ngày + dời mốc) nên đòi quyền SỬA, không chỉ quyền tạo.
    ImportModule.PACKAGING_MISA: {
        "create": ([("packaging_history", "write")], "Nạp sổ Misa cần quyền sửa ở Lịch sử mua hàng"),
        "revert": ([("packaging_history", "write")], "Hoàn tác lô sổ Misa cần quyền sửa ở Lịch sử mua hàng"),
    },
    #  M6: Phòng ban nhập Excel (CSV cũ đã ngừng và trỏ về đây) cần quyền sửa Phòng ban.
    ImportModule.DEPARTMENT: {
        "create": ([("department", "write")], "Nhập Phòng ban cần quyền sửa Phòng ban"),
        "revert": ([("department", "write")], "Hoàn tác lô Phòng ban cần quyền sửa Phòng ban"),
    },
    #  bao-CR-818 (quyết 15): hợp đồng gia công nhận cả người chỉ đánh dấu dòng đã có (`supplier_license.write`); từng dòng gác
    #  lại trong bộ đọc. Bước `view` (xem lô, nhật ký, có trong danh sách lô): nhật ký nêu mã hợp đồng, số giấy của phòng.
    ImportModule.PROCESSOR_CONTRACT: {
        "create": ([("contract", "create"), ("supplier_license", "write")],
                   "Nhập hợp đồng gia công cần quyền tạo hợp đồng hoặc quyền sửa giấy phép nơi gia công"),
        "revert": ([("contract", "create"), ("supplier_license", "write")],
                   "Hoàn tác lô hợp đồng gia công cần quyền tạo hợp đồng hoặc quyền sửa giấy phép nơi gia công"),
        "file": ([("contract", "read")], "Tải tệp gốc cần quyền xem hợp đồng"),
        "view": ([("contract", "read")], "Xem lô nhập hợp đồng gia công cần quyền xem hợp đồng"),
    },
    ImportModule.SUPPLIER_LICENSE: {
        "create": ([("supplier_license", "create")], "Nhập giấy phép nơi gia công cần quyền thêm giấy phép"),
        "revert": ([("supplier_license", "delete")], "Hoàn tác lô giấy phép nơi gia công cần quyền xóa giấy phép"),
        "file": ([("supplier_license", "read")], "Tải tệp gốc cần quyền xem giấy phép nơi gia công"),
        "view": ([("supplier_license", "read")], "Xem lô nhập giấy phép cần quyền xem giấy phép nơi gia công"),
    },
}


def hidden_modules(db, user) -> list[int]:
    """Đối tượng có bước `view` mà người xem không qua: loại khỏi danh sách lô NGAY trong câu SQL (trước khi đếm tổng)."""
    return [int(m) for m, rules in _MODULE_GUARDS.items() if "view" in rules
            and not any(user_has_permission(db, user, ent, act) for ent, act in rules["view"][0])]


def _guard_module(db, user, module: int, step: str):
    if module == ImportModule.PRODUCT and step in ("create", "revert"):
        ensure_no_item_role_limit(get_perm_profile(db, user))      # duoc-CR-934
    rule = _MODULE_GUARDS.get(module, {}).get(step)
    if rule is None:
        return
    pairs, message = rule
    if not any(user_has_permission(db, user, ent, act) for ent, act in pairs):
        raise HTTPException(403, message)


def _batch_out(db, b) -> dict:
    return {"id": b.id, "module": b.module, "mode": b.mode, "filename": b.filename,
            "file_id": b.file_id, "file_size": b.file_size, "status": b.status,
            "sheet_info": b.sheet_info, "total_rows": b.total_rows,
            "created_count": b.created_count, "updated_count": b.updated_count,
            "deleted_count": b.deleted_count, "skipped_count": b.skipped_count,
            "warning_count": b.warning_count, "error_count": b.error_count, "review_count": b.review_count,
            "error_summary": b.error_summary, "created_at": b.created_at, "created_by": b.created_by,
            "created_by_name": resolve_actor(db, b.created_by),
            "started_at": b.started_at, "finished_at": b.finished_at}


def _log_out(lg) -> dict:
    return {"id": lg.id, "sheet": lg.sheet, "row_no": lg.row_no, "level": lg.level,
            "category": lg.category, "message": lg.message, "ref_key": lg.ref_key, "target_code": lg.target_code}


@router.post("")
def upload_import(module: int = Form(...), mode: int = Form(0), file: UploadFile = File(...),
                  db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Upload .xlsx/.csv -> lưu file -> tạo batch -> đẩy Celery task (trả batch_id ngay)."""
    _guard(db, user, "create")
    _guard_module(db, user, module, "create")      # trước khi lưu tệp
    if module == ImportModule.PRODUCT_MASTER:
        raise HTTPException(400, "Lô nạp sản phẩm chỉ chạy bằng dòng lệnh của script nạp, không tải tệp ở đây")
    name = (file.filename or "").lower()
    if not name.endswith(".xlsx") and not name.endswith(".csv"):
        raise HTTPException(400, "Chỉ nhận file .xlsx hoặc .csv")

    # Kiểm tra file có ĐÚNG bảng không NGAY tại đây (đồng bộ): sai thì báo lỗi luôn
    # cho hộp thoại upload, KHÔNG lưu file, KHÔNG tạo batch.
    raw = file.file.read()
    file.file.seek(0)
    try:
        precheck_headers(module, workbook_from_bytes(file.filename or "", raw))
    except ImportValidationError as e:
        raise HTTPException(400, str(e)) from e
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(400, "Không đọc được file — kiểm tra lại định dạng .xlsx/.csv") from None

    sf = service.save_upload(db, file, user.id)
    batch = service.create_batch(db, module, mode, sf, user.id)
    run_import.delay(batch.id)
    return success(_batch_out(db, batch), "Đã nhận file — đang import nền, sẽ báo khi xong", 201)


@router.get("")
def list_imports(request: Request, module: int | None = Query(None), status: int | None = Query(None),
                 mode: int | None = Query(None), subsystem: str | None = Query(None),
                 date_from: str | None = Query(None), date_to: str | None = Query(None),
                 created_by_name: str | None = Query(None), filename: str | None = Query(None),
                 pg: dict = Depends(pagination), db: Session = Depends(get_db), user=Depends(get_current_user)):
    _guard_view(db, user)
    hidden = hidden_modules(db, user)
    total, items = service.list_batches(db, request, module, status, mode, date_from, date_to,
                                        created_by_name, filename, subsystem, pg, hidden_modules=hidden)
    creators = service.distinct_creators(db, hidden_modules=hidden)
    return success({"total": total, "items": [_batch_out(db, b) for b in items], "creators": creators})


@router.get("/template")
def download_template(module: int = Query(...), db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Tải file .xlsx mẫu (đúng bộ cột) cho một đối tượng danh mục. Đặt TRƯỚC /{bid}
    để 'template' không bị bắt làm bid (int) → 422."""
    _guard_view(db, user)
    from app.modules.packaging_cost.import_templates import TEMPLATES as PACKAGING_TEMPLATES

    from app.modules.processor_check import import_service as processor_imports

    from . import catalog_import, doc_import
    if processor_imports.is_processor_module(module):      # bao-CR-818
        _guard_module(db, user, module, "view")
        name, data = processor_imports.build_template(module)
        return Response(content=data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        headers={"Content-Disposition": _content_disposition(name)})
    if module in PACKAGING_TEMPLATES:       # duoc-CR-784: định mức bao bì, báo giá VTBB, Sổ Misa (có sheet Hướng dẫn)
        name, build = PACKAGING_TEMPLATES[module]
        return Response(content=build(), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        headers={"Content-Disposition": _content_disposition(f"{name}.xlsx")})
    if catalog_import.is_catalog_module(module):
        data = catalog_import.build_template(module)
        sheet = catalog_import.ADAPTERS[module]["sheet"]
    elif doc_import.is_doc_module(module):
        data = doc_import.build_template(module)
        sheet = doc_import.DOC_ADAPTERS[module]["sheet"]
    else:
        raise HTTPException(400, "Đối tượng này chưa có file mẫu")
    fname = f"mau_import_{sheet.replace(' ', '_').lower()}.xlsx"
    return Response(content=data,
                    media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": _content_disposition(fname)})


@router.get("/{bid}")
def get_import(bid: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _guard_view(db, user)
    b = service.get_batch(db, bid)
    if not b:
        raise HTTPException(404, "Không tìm thấy lần import")
    _guard_module(db, user, b.module, "view")
    return success(_batch_out(db, b))


@router.get("/{bid}/logs")
def get_import_logs(bid: int, level: int | None = Query(None),
                    pg: dict = Depends(pagination), db: Session = Depends(get_db), user=Depends(get_current_user)):
    _guard_view(db, user)
    b = service.get_batch(db, bid)
    if b:
        _guard_module(db, user, b.module, "view")
    total, items = service.get_logs(db, bid, level, pg)
    return success({"total": total, "items": [_log_out(x) for x in items],
                    "pruned_note": service.pruned_note(service.get_batch(db, bid))})


@router.delete("/dev/surveys")
def dev_delete_surveys(ids: str = Query(""), all_imported: bool = Query(False),
                       db: Session = Depends(get_db), user=Depends(get_current_user)):
    """DEV-ONLY: xóa phiếu khảo sát theo ids (vd '97,98,99') hoặc toàn bộ phiếu do import tạo
    (all_imported=true). Chỉ chạy khi DEV_MODE=true — bỏ qua guard trạng thái để dọn data test."""
    if not settings.DEV_MODE:
        raise HTTPException(403, "API dev-only — DEV_MODE đang tắt")
    from app.modules.survey import service as survey_service
    from app.modules.survey.model import Survey
    if all_imported:
        sids = [s.id for s in db.query(Survey).filter(Survey.import_key != "").all()]
    else:
        sids = [int(x) for x in ids.split(",") if x.strip().isdigit()]
    n = 0
    for sid in sids:
        s = db.get(Survey, sid)
        if s is not None and not s.is_deleted:   # ai-CR-176: phiếu đã xóa mềm bỏ qua
            survey_service.delete_survey(db, sid, user.id); n += 1
    return success({"deleted": n, "ids": sids}, f"Đã xóa {n} phiếu (dev)")


@router.post("/{bid}/revert")
def revert_import(bid: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Hoàn tác 1 batch đã ghi: phiếu mới -> xoá, phiếu cũ -> khôi phục snapshot."""
    b = service.get_batch(db, bid)
    if not b:
        raise HTTPException(404, "Không tìm thấy lần import")
    _guard(db, user, "delete")
    _guard_module(db, user, b.module, "revert")
    res = service.revert_batch(db, b, user.id)
    if not res.get("ok"):
        raise HTTPException(400, res.get("message", "Không thể hoàn tác"))
    return success(_batch_out(db, b), res["message"])


@router.post("/{bid}/commit")
def commit_import(bid: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Ghi thật từ một bản CHẠY THỬ: tạo batch APPLY dùng lại đúng file, chạy nền."""
    b = service.get_batch(db, bid)
    if not b:
        raise HTTPException(404, "Không tìm thấy lần import")
    _guard(db, user, "create")
    _guard_module(db, user, b.module, "create")
    #  Rà cụm 3, N7: ghi thật bản chạy thử theo số lô thì phải xem được lô đó (cùng bước `view` như mở lô).
    _guard_module(db, user, b.module, "view")
    if b.mode != ImportMode.DRY_RUN:
        raise HTTPException(400, "Chỉ ghi thật được từ bản chạy thử")
    if b.status != ImportStatus.DONE:
        raise HTTPException(400, "Bản chạy thử chưa hoàn tất, không thể ghi thật")
    try:
        new = service.commit_dry_run(db, b, user.id)
    except service.DryRunAlreadyCommitted as e:
        raise HTTPException(409, str(e)) from e
    run_import.delay(new.id)
    return success(_batch_out(db, new), "Đang ghi thật dữ liệu — sẽ báo khi xong", 201)


@router.get("/{bid}/file")
def download_import_file(bid: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _guard_view(db, user)
    b = service.get_batch(db, bid)
    if not b or not b.file_id:
        raise HTTPException(404, "Không có file")
    _guard_module(db, user, b.module, "file")      # tệp gốc Nhân sự chứa CCCD/STK
    sf = db.get(StoredFile, b.file_id)
    if not sf:
        raise HTTPException(404, "Không tìm thấy file đã lưu")
    try:
        data = download_bytes(sf.file_key)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(404, "Không đọc được file từ kho lưu trữ") from None
    return Response(content=data,
                    media_type=sf.content_type or "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": _content_disposition(sf.filename)})

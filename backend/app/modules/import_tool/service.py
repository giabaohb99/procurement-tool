"""Hạ tầng import: lưu file, tạo/đọc batch, ghi log, đếm kết quả."""
import json
import logging
import uuid

from sqlalchemy import inspect as sa_inspect
from sqlalchemy.orm import Session

from app.core.base_controller import apply_filters
from app.core.storage import dated_key, upload_fileobj
from app.modules.attachment.model import StoredFile

from .model import (ImportBatch, ImportChange, ImportLog, ImportMode,
                    ImportModule, ImportStatus, LogLevel)

# Bộ lọc điều kiện ("Bộ lọc") chỉ được đụng các cột này qua cú pháp `<field>__<op>`.
_FILTER_OPS = [
    "status", "mode", "module", "filename", "created_at", "total_rows",
    "created_count", "updated_count", "skipped_count",
    "warning_count", "review_count", "error_count",
]

# Ô chọn "Phân hệ" -> tập ĐỐI TƯỢNG (module) thuộc phân hệ đó (khớp data-modules ở FE).
_SUBSYSTEM_MODULES = {
    "hr": [ImportModule.COMPANY, ImportModule.DEPARTMENT, ImportModule.EMPLOYEE],
    "procurement": [ImportModule.SURVEY_REQUEST, ImportModule.PURCHASE_REQUEST,
                    ImportModule.SURVEY, ImportModule.PURCHASE_ORDER,
                    ImportModule.CUSTOMS_DECLARATION, ImportModule.PACKAGING_BOM, ImportModule.PACKAGING_QUOTE,
                    ImportModule.PACKAGING_MISA],
    "production": [ImportModule.SUPPLIER, ImportModule.PRODUCT, ImportModule.UNIT,
                   ImportModule.ITEM_GROUP, ImportModule.PROCESSOR_CONTRACT, ImportModule.SUPPLIER_LICENSE,
                   ImportModule.PRODUCT_MASTER],
    "inventory": [ImportModule.WAREHOUSE],
    "vehicle-booking": [ImportModule.VEHICLE, ImportModule.DRIVER, ImportModule.VEHICLE_BOOKING],
    "seal": [ImportModule.SEAL_TYPE, ImportModule.SEAL_REQUEST],
}

# tăng đếm theo level của log
_LEVEL_COUNTER = {
    LogLevel.WARNING: "warning_count",
    LogLevel.REVIEW: "review_count",
    LogLevel.ERROR: "error_count",
}

logger = logging.getLogger(__name__)


def save_upload(db: Session, upload_file, user_id: int) -> StoredFile:
    """Lưu file .xlsx lên storage (dùng chung StoredFile) — worker đọc lại qua file_key."""
    f = upload_file
    f.file.seek(0, 2); size = f.file.tell(); f.file.seek(0)
    key = dated_key("import", f.filename or "import.xlsx", uuid.uuid4().hex[:12])
    url = upload_fileobj(f.file, key, f.content_type or "")
    sf = StoredFile(filename=f.filename or "import.xlsx", file_key=key, url=url,
                    content_type=f.content_type or "", size=size,
                    created_by=user_id, updated_by=user_id)
    db.add(sf); db.commit(); db.refresh(sf)
    return sf


def create_batch(db: Session, module: int, mode: int, sf: StoredFile, user_id: int) -> ImportBatch:
    b = ImportBatch(module=module, mode=mode, filename=sf.filename, file_id=sf.id,
                    file_size=sf.size or 0, sheet_info="", error_summary="",
                    status=ImportStatus.QUEUED, created_by=user_id, updated_by=user_id)
    db.add(b); db.commit(); db.refresh(b)
    return b


def live_apply_query(db: Session, batch: ImportBatch):
    """Lô APPLY cùng tệp, tạo SAU bản chạy thử, còn sống (đang chạy / đã xong); lô lỗi hoặc đã hoàn tác thì không tính.
    Đọc-có-khóa chia sẻ (FOR SHARE) để thấy bản ghi mới nhất bất chấp ảnh chụp REPEATABLE READ."""
    return (db.query(ImportBatch.id)
            .filter(ImportBatch.file_id == batch.file_id, ImportBatch.module == batch.module,
                    ImportBatch.mode == ImportMode.APPLY, ImportBatch.id > batch.id,
                    ImportBatch.status.in_([ImportStatus.QUEUED, ImportStatus.RUNNING, ImportStatus.DONE]))
            .with_for_update(read=True))


class DryRunAlreadyCommitted(Exception):
    """Bản chạy thử đã có lô ghi thật còn hiệu lực."""


def commit_dry_run(db: Session, batch: ImportBatch, user_id: int) -> ImportBatch:
    """Ghi thật từ một bản CHẠY THỬ: tạo batch mới chế độ APPLY, DÙNG LẠI đúng file
    đã tải lên (không phải upload lại). Trả batch mới để chỗ gọi đẩy Celery."""
    sf = db.get(StoredFile, batch.file_id)
    if not sf:
        raise ValueError("Không tìm thấy file của bản chạy thử để ghi thật")
    #  M7: ghi thật chỉ MỘT lần cho mỗi bản chạy thử. Khóa dòng bản chạy thử để hai cú bấm gần nhau xếp hàng
    #  (MySQL). ⚠️ Câu dò lô APPLY sau đó PHẢI là đọc-có-khóa (`live_apply_query`): MySQL chạy REPEATABLE READ nên
    #  SELECT thường vẫn thấy ẢNH CHỤP mở từ trước lúc chờ khóa → phiên xếp sau không thấy lô của phiên trước và
    #  ghi thật lần hai. SQLite không tái hiện được (xem test biên dịch sang MySQL).
    db.query(ImportBatch).filter(ImportBatch.id == batch.id).with_for_update().first()
    dup = live_apply_query(db, batch).first()
    if dup:
        raise DryRunAlreadyCommitted(f"Bản chạy thử này đã được ghi thật ở lô #{dup[0]} — không ghi lần nữa.")
    return create_batch(db, batch.module, ImportMode.APPLY, sf, user_id)


def add_log(db: Session, batch: ImportBatch, sheet: str, row_no: int, level: int,
            category: str, message: str, ref_key: str = "", target_code: str = "", raw: str = "") -> None:
    """Ghi 1 dòng log + tăng đếm theo level (INFO không tính vào cảnh báo/lỗi)."""
    db.add(ImportLog(batch_id=batch.id, sheet=sheet, row_no=row_no, level=int(level),
                     category=category, message=message[:60000], ref_key=ref_key[:120],
                     target_code=target_code[:50], raw=raw[:60000], created_by=batch.created_by))
    col = _LEVEL_COUNTER.get(level)
    if col:
        setattr(batch, col, (getattr(batch, col) or 0) + 1)


def list_batches(db: Session, request, module: int | None, status: int | None, mode: int | None,
                 date_from: str | None, date_to: str | None,
                 created_by_name: str | None, filename: str | None, subsystem: str | None, pg: dict,
                 hidden_modules: list[int] | None = None):
    q = db.query(ImportBatch)
    if hidden_modules:      # bao-CR-818: đối tượng người xem thiếu quyền `view`, loại trước khi đếm tổng
        q = q.filter(ImportBatch.module.notin_(hidden_modules))
    if module:
        q = q.filter(ImportBatch.module == module)
    if subsystem in _SUBSYSTEM_MODULES:
        q = q.filter(ImportBatch.module.in_([int(m) for m in _SUBSYSTEM_MODULES[subsystem]]))
    if status is not None:
        q = q.filter(ImportBatch.status == status)
    if mode is not None:
        q = q.filter(ImportBatch.mode == mode)
    if date_from:
        q = q.filter(ImportBatch.created_at >= date_from + " 00:00:00")
    if date_to:
        q = q.filter(ImportBatch.created_at <= date_to + " 23:59:59")
    if filename:
        q = q.filter(ImportBatch.filename.like(f"%{filename}%"))
    if created_by_name:
        # Resolve name → user IDs
        uids = _resolve_creator_ids(db, created_by_name)
        if uids:
            q = q.filter(ImportBatch.created_by.in_(uids))
        else:
            q = q.filter(ImportBatch.id < 0)  # no match
    # "Bộ lọc" điều kiện (chỉ nhánh `<field>__<op>`; param trần để các ô chọn ở trên lo).
    if request is not None:
        q = apply_filters(q, ImportBatch, request, [], _FILTER_OPS)
    total = q.count()
    items = q.order_by(ImportBatch.id.desc()).offset(pg["offset"]).limit(pg["limit"]).all()
    return total, items


def _resolve_creator_ids(db: Session, name: str) -> list[int]:
    """Find user IDs whose resolved name matches the given name."""
    from app.core.audit import resolve_actor
    uid_rows = db.query(ImportBatch.created_by).distinct().all()
    return [uid for (uid,) in uid_rows if resolve_actor(db, uid) == name]


def distinct_creators(db: Session, hidden_modules: list[int] | None = None) -> list[str]:
    """Return sorted list of distinct creator names across all batches (trừ lô của đối tượng người xem không được xem)."""
    from app.core.audit import resolve_actor
    q = db.query(ImportBatch.created_by)
    if hidden_modules:
        q = q.filter(ImportBatch.module.notin_(hidden_modules))
    uid_rows = q.distinct().all()
    names = sorted({resolve_actor(db, uid) for (uid,) in uid_rows})
    return names


def get_batch(db: Session, bid: int) -> ImportBatch | None:
    return db.get(ImportBatch, bid)


def pruned_note(batch: ImportBatch | None, now=None) -> str:
    """bao-CR-731: lô cũ hơn hạn giữ thì dòng mức Thông tin đã bị việc dọn đêm xóa — nói ra để người xem không tưởng
    lô đó không có gì. Cảnh báo / Cần rà / Lỗi vẫn còn đủ."""
    from datetime import datetime, timedelta

    from app.core.config import settings
    days = settings.IMPORT_INFO_LOG_KEEP_DAYS
    created = getattr(batch, "created_at", None)
    if not created or created >= (now or datetime.now()) - timedelta(days=days):
        return ""
    return f"Dòng mức Thông tin của lô quá {days} ngày đã được dọn; cảnh báo, cần rà và lỗi vẫn giữ đủ."


def get_logs(db: Session, batch_id: int, level: int | None, pg: dict):
    #  CHỈ dòng nhật ký thường (`row_status = 0`). Từ bao-CR-496, nạp hải quan ghi thêm MỖI dòng
    #  dữ liệu một dòng kết cục vào cùng bảng này (tệp GTT02 cỡ 18.000 dòng) — không lọc thì
    #  hộp "Nhật ký lô" và màn Quản lý Import ngập hàng trăm trang "Thêm mới", câu "Không có
    #  ghi chú nào" không bao giờ hiện nữa. Dòng kết cục có đường riêng: `customs/row_log`.
    q = db.query(ImportLog).filter(ImportLog.batch_id == batch_id, ImportLog.row_status == 0)
    if level is not None:
        q = q.filter(ImportLog.level == level)
    total = q.count()
    items = (q.order_by(ImportLog.level.desc(), ImportLog.id.asc())
             .offset(pg["offset"]).limit(pg["limit"]).all())
    return total, items


def _apply_cols(obj, data: dict) -> None:
    keys = {c.key for c in sa_inspect(obj.__class__).columns}
    for k, v in data.items():
        if k in keys:
            setattr(obj, k, v)


def revert_batch(db: Session, batch: ImportBatch, user_id: int) -> dict:
    """Hoàn tác 1 batch đã Apply: bản ghi mới -> xoá; bản ghi cũ -> khôi phục snapshot."""
    if batch.mode != ImportMode.APPLY:
        return {"ok": False, "message": "Batch chạy thử — không ghi gì để hoàn tác"}
    if batch.status != ImportStatus.DONE:
        return {"ok": False, "message": "Chỉ hoàn tác batch đã hoàn thành (DONE)"}
    # bao-CR-470: lô hải quan không ghi bản chụp `ImportChange` — hoàn tác = xóa dòng
    # hàng theo `batch_id`. Rẽ TRƯỚC nhánh "không có snapshot", kẻo lô hải quan ăn câu
    # lỗi đó; và TRƯỚC nhánh cuối `else`, vốn lùi về hàm hoàn tác của Khảo sát.
    if batch.module == ImportModule.CUSTOMS_DECLARATION:
        from app.modules.customs import importer as customs_importer
        res = customs_importer.revert(db, batch)
        if res.get("ok"):
            batch.status = ImportStatus.REVERTED
            batch.updated_by = user_id
            db.commit()
        return res
    if batch.module in (ImportModule.PACKAGING_BOM, ImportModule.PACKAGING_QUOTE, ImportModule.PACKAGING_MISA):
        #  duoc-CR-784: nhập định mức bao bì / báo giá VTBB / Sổ Misa không ghi bản chụp — rẽ riêng để KHÔNG rơi xuống nhánh `else` cuối
        #  (hoàn tác của Khảo sát). Muốn quay lại thì sửa / nhập lại tệp.
        return {"ok": False, "message": "Phân hệ này chưa hỗ trợ hoàn tác — sửa lại định mức hoặc nhập lại tệp đúng."}
    if batch.module == ImportModule.PRODUCT_MASTER:
        #  duoc-CR-822: lô nạp sản phẩm P7a không ghi bản chụp; rẽ riêng để KHÔNG rơi xuống hoàn tác của Khảo sát. Xóa lô bằng dòng lệnh.
        return {"ok": False, "message": "Lô nạp sản phẩm không hoàn tác được ở màn này — dùng dòng lệnh xóa lô của script nạp."}
    changes = (db.query(ImportChange).filter(ImportChange.batch_id == batch.id)
               .order_by(ImportChange.id.desc()).all())    # duoc-CR-628: hoàn tác theo thứ tự NGƯỢC lúc ghi
    if not changes:
        return {"ok": False, "message": "Không có bản ghi snapshot để hoàn tác"}
    from app.modules.processor_check import import_service as processor_imports
    if processor_imports.is_processor_module(batch.module):
        #  bao-CR-818: kiểm cả lượt trước (sửa sau lô, gắn tệp, đổi trạng thái ký, ngoài phạm vi NGƯỜI BẤM), rồi mới đụng dòng nào.
        problems = processor_imports.revert_blockers(db, batch.module, changes, user_id)
        if problems:
            shown = "; ".join(problems[:10]) + (f"; … và {len(problems) - 10} mục nữa" if len(problems) > 10 else "")
            return {"ok": False, "problems": problems, "message": "Không hoàn tác được — " + shown}
        deleted, restored = processor_imports.revert(db, batch.module, changes, user_id)
        batch.status = ImportStatus.REVERTED
        batch.updated_by = user_id
        db.commit()
        return {"ok": True, "deleted": deleted, "restored": restored,
                "message": f"Đã hoàn tác: xoá {deleted} bản ghi mới, khôi phục {restored} bản ghi cũ"}

    from . import catalog_import, doc_import
    #  ai-CR-169: kiểm TỪNG chứng từ TRƯỚC khi xóa gì — còn đúng trạng thái lúc nhập và chưa phát
    #  sinh gì (phương án, đơn, công nợ đã trả, lịch sử duyệt…). Có một phiếu đã đổi là từ chối cả
    #  lượt với danh sách mã + lý do, không đụng phiếu nào.
    if doc_import.is_doc_module(batch.module):
        problems = doc_import.revert_blockers(db, batch.module, changes)
        if batch.module == ImportModule.PURCHASE_ORDER:
            problems += _po_payment_blockers(db, changes)
            problems += _po_stock_blockers(db, changes)
        if problems:
            shown = "; ".join(problems[:10]) + (f"; … và {len(problems) - 10} phiếu nữa" if len(problems) > 10 else "")
            return {"ok": False, "problems": problems,
                    "message": "Không hoàn tác được vì có chứng từ đã được xử lý sau khi nhập — " + shown}
    #  duoc-CR-628: adapter danh mục có thể khai `revert_blockers` (vd Nhân sự: bản mới đã gắn tài khoản /
    #  còn tham chiếu) — từ chối cả lượt, cùng khuôn ai-CR-169.
    if catalog_import.is_catalog_module(batch.module) and \
            catalog_import.ADAPTERS[batch.module].get("revert_blockers"):
        problems = catalog_import.ADAPTERS[batch.module]["revert_blockers"](db, changes, user_id, batch)
        if problems:
            shown = "; ".join(problems[:10]) + (f"; … và {len(problems) - 10} mục nữa" if len(problems) > 10 else "")
            return {"ok": False, "problems": problems,
                    "message": "Không hoàn tác được — " + shown}
    #  Khảo sát / ĐMH revert qua hàm chuyên dụng (dọn đủ 2 loại dòng KS / cascade GR-công
    #  nợ của ĐMH) — kể cả batch tạo bằng mẫu chuẩn mới (was_new=1 -> xoá đúng).
    if batch.module == ImportModule.PURCHASE_ORDER:
        deleted, restored = _revert_po(db, changes, user_id)
        what = "đơn"
    elif batch.module == ImportModule.SURVEY:
        deleted, restored = _revert_survey(db, changes, user_id)
        what = "phiếu"
    elif catalog_import.is_catalog_module(batch.module):
        deleted, restored = catalog_import.revert(db, batch.module, changes, user_id)
        what = "bản ghi"
    elif doc_import.is_doc_module(batch.module):   # YCBG / YCMH
        deleted, restored = doc_import.revert(db, batch.module, changes, user_id)
        what = "phiếu"
    else:
        deleted, restored = _revert_survey(db, changes, user_id)
        what = "phiếu"

    batch.status = ImportStatus.REVERTED
    batch.updated_by = user_id
    db.commit()
    if batch.module == ImportModule.PURCHASE_ORDER:
        #  bao-CR-810: phần chênh số nhận do hoàn tác -> sổ kho, sau commit cuối lô (không gọi trong `_revert_po`).
        from app.modules.stock.po_receipt_sync import sync_po
        for ch in changes:
            sync_po(db, ch.survey_id, user_id)
    #  duoc-CR-628 (M5): việc SAU commit của adapter (nhật ký từng bản ghi, xóa cache quyền).
    #  Lỗi ở đây KHÔNG được làm đường hoàn tác trả 500 — dữ liệu đã commit đúng (M-D).
    if catalog_import.is_catalog_module(batch.module) and catalog_import.ADAPTERS[batch.module].get("after_revert"):
        try:
            catalog_import.ADAPTERS[batch.module]["after_revert"](db, batch, user_id)
        except Exception:  # noqa: BLE001
            logger.exception("Hậu kỳ hoàn tác lô #%s lỗi (dữ liệu đã hoàn tác)", batch.id)
            db.rollback()
    return {"ok": True, "deleted": deleted, "restored": restored,
            "message": f"Đã hoàn tác: xoá {deleted} {what} mới, khôi phục {restored} {what} cũ"}


def _revert_survey(db: Session, changes, user_id: int):
    """Hoàn tác lô Khảo sát. ai-CR-176: phiếu MỚI do lô tạo → xóa MỀM (giữ dòng để còn khôi phục);
    phiếu cũ bị sửa → trả lại bản chụp như trước. Phiếu đã xóa mềm rồi thì bỏ qua."""
    from app.core.base_model import mark_deleted
    from app.modules.survey.model import (Survey, SurveyProductLine,
                                           SurveySupplierLine)
    deleted = restored = 0
    for ch in changes:
        s = db.get(Survey, ch.survey_id)
        if s is not None and s.is_deleted:
            continue
        if ch.was_new:
            if s:
                mark_deleted(s, user_id); deleted += 1
            continue
        if not s or not ch.snapshot:
            continue
        snap = json.loads(ch.snapshot)
        _apply_cols(s, snap.get("survey", {}))
        db.query(SurveySupplierLine).filter(SurveySupplierLine.survey_id == s.id).delete()
        db.query(SurveyProductLine).filter(SurveyProductLine.survey_id == s.id).delete()
        for row in snap.get("sup", []):
            ln = SurveySupplierLine(); _apply_cols(ln, row); db.add(ln)
        for row in snap.get("prod", []):
            ln = SurveyProductLine(); _apply_cols(ln, row); db.add(ln)
        restored += 1
    return deleted, restored


def _po_payment_blockers(db, changes) -> list[str]:
    """ai-CR-169: đơn (mới hay cũ bị sửa) mà công nợ đã có tiền trả / đã có YCTT trỏ tới thì không hoàn tác.

    Trước đây `_delete_po_payments` xóa cứng MỌI yêu cầu thanh toán trỏ vào công nợ của đơn
    rồi mới hoàn tác — YCTT đã duyệt / đã chi cũng mất. Nay chặn, người dùng hủy YCTT trước.
    """
    from app.modules.payable.model import Payable
    from app.modules.payable.service import payment_block_reason
    from app.modules.purchase_order.model import PurchaseOrder
    problems: list[str] = []
    for ch in changes:
        if ch.was_new:
            continue      # đơn mới đã kiểm ở `doc_import.revert_blockers`
        po = db.get(PurchaseOrder, ch.survey_id)
        if not po or po.is_deleted:   # ai-CR-176: đơn đã xóa mềm không còn gì để chặn
            continue
        reasons = [reason for p in db.query(Payable).filter(Payable.po_id == po.id).all()
                   if (reason := payment_block_reason(db, p))]
        if reasons:
            problems.append(f"{po.code}: công nợ {', '.join(reasons)}")
    return problems


def _po_stock_blockers(db, changes) -> list[str]:
    """bao-CR-810: đơn (mới hay cũ) có lần giao còn phiếu nhập kho theo ĐMH đã xác nhận thì không hoàn tác — hoàn tác xóa rồi
    dựng lại lần giao, phiếu kho sẽ trỏ vào lần giao đã mất số. Thủ kho hủy phiếu trước (tài liệu Kho 03 mục 7.2)."""
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.delivery_service import find_delivery_blocker
    from app.modules.purchase_order.model import PurchaseOrder
    problems: list[str] = []
    for ch in changes:
        po = db.get(PurchaseOrder, ch.survey_id)
        if not po or po.is_deleted:
            continue
        deliveries = [d for it in po_service.items_of(db, po.id) for d in po_service.deliveries_of(db, it.id)]
        reason = find_delivery_blocker(db, deliveries)
        if reason:
            problems.append(f"{po.code}: {reason}")
    return problems


def _revert_po(db: Session, changes, user_id: int):
    """Hoàn tác lô ĐMH trong MỘT giao dịch (không commit giữa chừng). bao-CR-810: khóa đơn, chụp số nhận trước khi đổi, bắt phần
    chênh (đơn mới do lô tạo coi như mọi lần giao mất) — ghi sổ kho chạy ở `revert_batch` sau commit."""
    from app.core.stock_codes import ReceiptDeltaCause
    from app.modules.product_price.ledger_sync_service import sync_po_price_ledger
    from app.modules.stock import receipt_delta
    from app.modules.purchase_history.service import sync_po_history_safe
    from app.modules.purchase_order import service as po_service
    from app.modules.purchase_order.model import (PODelivery, POItem,
                                                   PurchaseOrder)
    deleted = restored = 0
    for ch in changes:
        po = (db.query(PurchaseOrder).filter(PurchaseOrder.id == ch.survey_id)   # survey_id dùng chung = po_id
              .with_for_update().populate_existing().first())
        if not po or po.is_deleted:   # ai-CR-176: đơn đã xóa mềm coi như hoàn tác xong phần nó
            continue
        receipt_before = receipt_delta.snapshot(db, po)
        if ch.was_new:
            receipt_delta.capture(db, po, receipt_before, user_id, ReceiptDeltaCause.REVERT, removed=True)
            po_service.delete_po(db, po.id, user_id)   # ai-CR-176: xóa MỀM, giữ dòng + lần giao
            deleted += 1
            continue
        # đơn cũ: xoá dòng+lần giao hiện tại (dọn side-effect) rồi dựng lại từ snapshot + recompute
        if not ch.snapshot:
            continue
        for it in po_service.items_of(db, po.id):
            for d in po_service.deliveries_of(db, it.id):
                po_service._cleanup_delivery(db, d.id)
                db.delete(d)
            db.delete(it)
        db.flush()
        snap = json.loads(ch.snapshot)
        _apply_cols(po, snap.get("po", {}))
        for irow in snap.get("items", []):
            delivs = irow.pop("_deliveries", [])
            it = POItem(); _apply_cols(it, irow); it.po_id = po.id
            db.add(it); db.flush()
            for drow in delivs:
                dv = PODelivery(); _apply_cols(dv, drow); dv.po_item_id = it.id; dv.po_id = po.id
                db.add(dv)
        db.flush()
        po_service.recompute_effects(db, po, user_id)
        receipt_delta.capture(db, po, receipt_before, user_id, ReceiptDeltaCause.REVERT)
        sync_po_price_ledger(db, po, commit=False)   # duoc-CR-784: dòng dựng lại từ bản chụp → sổ giá khớp theo
        sync_po_history_safe(db, po, commit=False)   # bao-CR-790: lịch sử chưa chốt cũng khớp theo dòng dựng lại
        restored += 1
    return deleted, restored

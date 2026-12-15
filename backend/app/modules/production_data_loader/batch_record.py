"""Bản ghi lô nạp (`tab_import_batch`, module 25) của P7a (duoc-CR-822): CHỈ chứa số đếm, không mã, không tên (màn lô chỉ gác `import.read`)."""
from sqlalchemy import func

from app.core.audit import record
from app.modules.import_tool.model import ImportBatch, ImportMode, ImportModule, ImportStatus

PRODUCT_MASTER = int(ImportModule.PRODUCT_MASTER)
STALE_NOTE = "Tiến trình trước bị dừng giữa chừng, đánh dấu lỗi ở đầu lượt nạp sau"


def fail_stale_batches(db, user_id: int) -> int:
    """Lô mã 25 còn RUNNING (tiến trình trước bị giết) -> FAILED. Trả số lô đã đánh."""
    stale = db.query(ImportBatch).filter(ImportBatch.module == PRODUCT_MASTER, ImportBatch.status == int(ImportStatus.RUNNING)).all()
    for batch in stale:
        batch.status, batch.error_summary, batch.finished_at, batch.updated_by = int(ImportStatus.FAILED), STALE_NOTE, func.now(), user_id
    db.commit()
    return len(stale)


# Giờ bắt đầu / kết thúc lấy từ `NOW()` của MySQL (cùng đồng hồ với `created_at`), để `--xoa-lo` so khung giờ không lệch múi giờ.
def open_batch(db, user_id: int, total_rows: int) -> int:
    batch = ImportBatch(module=PRODUCT_MASTER, mode=int(ImportMode.APPLY), filename="Nạp sản phẩm P7a", status=int(ImportStatus.RUNNING),
                        total_rows=total_rows, started_at=func.now(), created_by=user_id, updated_by=user_id)
    db.add(batch)
    db.commit()
    return int(batch.id)


def close_batch(db, batch_id: int, user_id: int, *, ok: bool, created: int, updated: int, skipped: int, failed: int, summary: str) -> None:
    """Đóng lô: số đếm vào cột đếm, `error_summary` chỉ chữ số đếm. Thêm đúng MỘT dòng nhật ký tổng hợp (hành động `import`)."""
    batch = db.get(ImportBatch, batch_id)
    batch.status = int(ImportStatus.DONE if ok else ImportStatus.FAILED)
    batch.created_count, batch.updated_count, batch.skipped_count, batch.error_count = created, updated, skipped, failed
    batch.error_summary, batch.finished_at, batch.updated_by = summary[:2000], func.now(), user_id
    db.commit()
    record(db, user_id, "product", 0, "import", summary[:500], doc_code=f"LO-{batch_id}")

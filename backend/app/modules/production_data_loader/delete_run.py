"""Dòng lệnh `--xoa-lo` (duoc-CR-822, rà mã N5): cảnh báo cố định, đòi xác nhận tường minh, cùng phép kiểm đích và khóa lượt như lượt ghi."""
from app.core.named_lock import LockBusy, named_lock

from .delete_batch import delete_batch
from .source_rows import SourceError
from .target_guard import decide_write_target, read_connection_facts

WARNING = ("CẢNH BÁO --xoa-lo: chỉ xóa bản ghi do lô này TẠO và người chưa sửa. KHÔNG hoàn tác: phần điền ô trống của mã cũ, giá trị tính chất của mã cũ, "
           "tên pháp lý đã gắn vào mã cũ, cờ nơi gia công. Muốn lùi hẳn thì khôi phục từ bản sao lưu.")


def run_delete(session_factory, batch_id: int, *, allow_local: bool, confirm_db: str, confirm_machine: str, confirm_delete: int,
               echo=print) -> dict:
    """Xóa lô `batch_id`. `confirm_delete` phải bằng `batch_id` (gõ lại có chủ ý). Trả số đếm theo (bước:kết cục)."""
    echo(WARNING)
    if confirm_delete != batch_id:
        raise SourceError(f"TỪ CHỐI: cần --xac-nhan-xoa-lo {batch_id} (gõ lại đúng số lô sau khi đã đọc cảnh báo)")
    with session_factory() as db:
        facts = read_connection_facts(db)
        decide_write_target(facts, allow_local=allow_local, confirm_db=confirm_db, confirm_machine=confirm_machine)
    try:
        with named_lock(f"{facts.database}:p7_import", 0):
            result = delete_batch(session_factory, batch_id)
    except LockBusy as exc:
        raise SourceError("đang có một lượt nạp hoặc xóa khác chạy (khóa p7_import)") from exc
    left = {k: n for k, n in result.items() if k.endswith(":failed")}
    if left:
        echo("LƯU Ý: còn bản ghi không xóa được (đang được dùng, ví dụ tên pháp lý còn mã cũ trỏ tới): " + ", ".join(f"{k} {n}" for k, n in sorted(left.items())))
    return dict(result)

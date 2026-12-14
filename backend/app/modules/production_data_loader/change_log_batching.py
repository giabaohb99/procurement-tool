"""Gộp và đẩy nhật ký thay đổi theo lô trong lượt nạp (duoc-CR-822, phase 02 mục 6, rà A3).

Một ngữ cảnh cho cả lượt làm `ctx.changes` dài ra từng việc; `_add_aggregate` của `core/change_tracker` duyệt ngược cả danh sách nên
bậc hai, và tiến trình bị giết là mất hết. Nên sau mỗi `FLUSH_EVERY` việc: các dòng GỘP đã commit cùng (bảng, thao tác) thành một
(cộng `agg_count`) rồi `flush_changes(ctx)` (hàm công khai, tự dọn danh sách). Dòng gộp không lưu giá trị nên không lộ công thức.
"""
from app.core.change_tracker import PendingChange, flush_changes

FLUSH_EVERY = 200
# hình dạng PendingChange mà hàm gộp dựa vào; bài canh kiểm để `change_tracker` đổi trường là đỏ
REQUIRED_FIELDS = ("table_name", "op", "agg_count", "committed")


def merge_committed_aggregates(changes: list[PendingChange]) -> list[PendingChange]:
    """Dòng gộp đã commit cùng (bảng, thao tác) -> một dòng; dòng chi tiết và dòng chưa commit giữ nguyên thứ tự."""
    merged: dict[tuple[str, int], PendingChange] = {}
    out: list[PendingChange] = []
    for entry in changes:
        if entry.agg_count and entry.committed:
            head = merged.get((entry.table_name, entry.op))
            if head is not None:
                head.agg_count += entry.agg_count
                continue
            merged[(entry.table_name, entry.op)] = entry
        out.append(entry)
    return out


class ChangeLogBatcher:
    """Đếm việc đã xong; đủ `every` thì gộp rồi flush. Trả số dòng `tab_change_log` đã ghi (cộng dồn ở `written`)."""

    def __init__(self, ctx, every: int = FLUSH_EVERY):
        self.ctx, self.every, self.done, self.written, self.peak_pending = ctx, every, 0, 0, 0

    def tick(self) -> None:
        self.done += 1
        if self.ctx is not None:
            self.peak_pending = max(self.peak_pending, len(self.ctx.changes))
        if self.done % self.every == 0:
            self.flush()

    def flush(self) -> None:
        if self.ctx is None:
            return
        self.ctx.changes = merge_committed_aggregates(self.ctx.changes)
        self.written += flush_changes(self.ctx)

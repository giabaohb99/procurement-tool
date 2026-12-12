"""Giữ tên cũ cho P3: hai hàm đọc khóa đã dời về `app.core.row_locking` (duoc-CR-814 quyết 5)."""
from app.core.row_locking import lock_row, lock_rows  # noqa: F401

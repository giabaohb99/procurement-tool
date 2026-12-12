"""Giữ tên cũ cho nhánh app nhân viên: khóa có tên đã dời về `app.core.named_lock` (duoc-CR-814 quyết 5)."""
from app.core.named_lock import LockBusy, named_lock  # noqa: F401

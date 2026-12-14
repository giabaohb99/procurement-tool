"""Vòng chạy của bộ ghi (duoc-CR-822, phase 02 mục 5): MỖI ĐỐI TƯỢNG một phiên mới, bắt lỗi theo loại, thử lại khi bận, rollback.

Một dòng bẩn không được làm chết cả lô: lỗi nghiệp vụ / ràng buộc / schema chỉ ghi một dòng lệch rồi đi tiếp. Chỉ lỗi KHÁC (không
nhận ra) mới bay ra vòng ngoài để lô FAILED. Không in `str(exc)` của lỗi kết nối, chỉ tên lớp và mã lỗi.
"""
import time
from collections import Counter
from typing import Callable

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy.exc import DataError, IntegrityError, OperationalError

from app.modules.bom.write_guard import BUSY_MESSAGE

from .change_log_batching import ChangeLogBatcher
from .plan_model import LEVEL_WARN, Plan

BUSY_DELAYS = (0.5, 1, 2, 4, 8)          # giây giãn giữa các lần thử lại khi 409 "bận"
BUSY_CAP_SECONDS = 30                    # trần mỗi việc
LOCK_RETRIES = 3                         # 1205 / 1213
LOCK_ERRORS = (1205, 1213)
DATA_ERRORS = (1264, 1265, 1292, 1366, 1406, 1411)   # ngoài dải, cắt cụt, sai kiểu, quá dài: lỗi của DỮ LIỆU một đối tượng, không phải của lô


def _db_code(exc) -> int:
    args = getattr(getattr(exc, "orig", None), "args", None)
    return int(args[0]) if args and isinstance(args[0], int) else 0


def classify(exc: BaseException) -> tuple[str, str, str] | None:
    """(loại xử lý, mã lệch, câu ngắn không chứa chuỗi kết nối) hoặc None nếu không phải lỗi bộ chạy nhận ra."""
    if isinstance(exc, HTTPException):
        detail = str(exc.detail)
        if exc.status_code == 409 and detail == BUSY_MESSAGE:
            return "busy", "L17", "đang có người khác lưu định mức"
        return "reject", "L18", f"{exc.status_code}: {detail}"[:300]
    if isinstance(exc, ValidationError):
        return "reject", "L13", f"dữ liệu không qua schema ({exc.error_count()} lỗi)"
    if isinstance(exc, DataError):
        return "reject", "L13", "dữ liệu không vừa cột (DataError, mã " + str(_db_code(exc)) + ")"
    if isinstance(exc, IntegrityError):
        return "reject", "L18", "xung đột ràng buộc (IntegrityError)"
    if isinstance(exc, OperationalError):
        code = _db_code(exc)
        if code in DATA_ERRORS:
            return "reject", "L13", f"dữ liệu không vừa cột (mã {code})"
        if code in LOCK_ERRORS:
            return "lock", "L17", f"hết chờ khóa hoặc khóa chết (mã {code})"
        return None
    return None


class Runner:
    """Chạy từng việc; giữ số đếm theo (bước, kết cục) và ghi lệch vào `plan.discs`."""

    def __init__(self, session_factory: Callable, plan: Plan, batcher: ChangeLogBatcher | None = None, nap_ms: int = 0,
                 sleep: Callable[[float], None] = time.sleep):
        self.session_factory, self.plan, self.batcher, self.nap_ms, self.sleep = session_factory, plan, batcher, nap_ms, sleep
        self.counts: Counter = Counter()          # (bước, "added" | "updated" | "skipped" | "failed") -> số
        self.entities: Counter = Counter()        # (bảng, "ADD" | "UPDATE") -> số dòng đã ghi, để đối chiếu với kế hoạch
        self.unit_total = 0

    def run(self, step: str, role: str, row_no: int, key: str, fn: Callable) -> str | None:
        """`fn(db)` trả "added" | "updated" | "skipped" (hoặc chữ khác để đếm). Lỗi nhận ra: None và một dòng lệch."""
        waited, busy_n, lock_n = 0.0, 0, 0
        while True:
            db = self.session_factory()
            try:
                outcome = fn(db)
                self.counts[(step, outcome)] += 1
                self._after()
                return outcome
            except (HTTPException, ValidationError, DataError, IntegrityError, OperationalError) as exc:
                self._safe_rollback(db)
                found = classify(exc)
                if found is None:
                    raise
                kind, loai, detail = found
                if kind == "busy" and waited < BUSY_CAP_SECONDS:
                    delay = BUSY_DELAYS[min(busy_n, len(BUSY_DELAYS) - 1)]
                    busy_n += 1
                    waited += delay
                    self.sleep(delay)
                    continue
                if kind == "lock" and lock_n < LOCK_RETRIES:
                    lock_n += 1
                    self.sleep(0.2 * lock_n)
                    continue
                self.counts[(step, "failed")] += 1
                self.plan.disc(loai, LEVEL_WARN, role, row_no, key, step, detail, action="REJECT")
                self._after()
                return None
            finally:
                self._safe_rollback(db)
                db.close()

    def _after(self) -> None:
        self.unit_total += 1
        if self.batcher is not None:
            self.batcher.tick()
        if self.nap_ms:
            self.sleep(self.nap_ms / 1000)

    @staticmethod
    def _safe_rollback(db) -> None:
        try:
            db.rollback()
        except Exception:  # noqa: BLE001  kết nối đã hỏng thì bỏ, lỗi gốc mới là thứ cần nổi lên
            pass

    def total(self, step: str, outcome: str) -> int:
        return self.counts[(step, outcome)]

"""Xuất Excel danh sách LỚN mà RAM không tăng theo số dòng (duoc-CR-908).

Ba bước, danh sách nào cũng dùng lại được:

1. `collect_ids`: chạy câu truy vấn đã qua phạm vi, bộ lọc và thứ tự, nhưng chỉ lấy cột `id`. Danh sách id này chốt luôn
   thứ tự và tập dòng, nên dòng thêm vào giữa chừng không làm lặp hay trượt.
2. `iter_rows_by_chunk`: nạp từng khối `CHUNK_ROWS` id, trả ra đúng thứ tự đã chốt rồi bỏ khối đó.
3. `stream_xlsx`: ghi thẳng xuống tệp tạm trên đĩa rồi trả về trình duyệt.

`hold_export_slot` chặn quá nhiều lượt xuất lớn chạy cùng lúc trên cả hệ (đếm ở Redis vì có nhiều tiến trình API).
"""
import logging
import tempfile
import time
import uuid
from array import array
from collections.abc import Callable, Iterable, Iterator, Sequence
from contextlib import contextmanager

from fastapi import HTTPException
from fastapi.responses import StreamingResponse

from app.core.config import settings
from app.core.export_xlsx import XLSX_MEDIA_TYPE, Col, build_xlsx_name, check_row_limit, write_xlsx

logger = logging.getLogger("app.export_stream")

CHUNK_ROWS = 2_000
MAX_PARALLEL_EXPORTS = 2
SLOT_SECONDS = 180            # tiến trình chết giữa chừng thì chỗ tự nhả sau chừng này giây
_SLOT_KEY = "export-stream:slots"
_REDIS_TIMEOUT = 0.3
_SEND_BYTES = 256 * 1024
BUSY_MESSAGE = "Đang có người khác xuất dữ liệu lớn, chờ ít giây rồi bấm lại."

_redis = None


def _redis_client():
    global _redis
    if _redis is None:
        import redis
        _redis = redis.Redis.from_url(settings.REDIS_URL, socket_timeout=_REDIS_TIMEOUT, socket_connect_timeout=_REDIS_TIMEOUT)
    return _redis


@contextmanager
def hold_export_slot() -> Iterator[None]:
    """Giữ một chỗ xuất trong lúc chạy; hết chỗ thì 429. Redis hỏng thì cho chạy luôn, như trần tần suất."""
    member = uuid.uuid4().hex
    rank = None
    try:
        now = time.time()
        pipe = _redis_client().pipeline()
        pipe.zremrangebyscore(_SLOT_KEY, 0, now - SLOT_SECONDS)
        pipe.zadd(_SLOT_KEY, {member: now})
        pipe.zrank(_SLOT_KEY, member)
        pipe.expire(_SLOT_KEY, SLOT_SECONDS)
        rank = pipe.execute()[2]
    except Exception as exc:  # noqa: BLE001 — không đếm được thì không được chặn người dùng
        logger.warning("Redis không phản hồi, bỏ đếm chỗ xuất: %s", exc)
    try:
        if rank is not None and rank >= MAX_PARALLEL_EXPORTS:
            raise HTTPException(429, BUSY_MESSAGE)
        yield
    finally:
        try:
            _redis_client().zrem(_SLOT_KEY, member)
        except Exception:  # noqa: BLE001 — chỗ tự nhả sau `SLOT_SECONDS`
            logger.warning("Không nhả được chỗ xuất, chờ tự hết hạn")


def collect_ids(query, id_column, limit: int) -> array:
    """Danh sách id theo đúng thứ tự của `query`; quá `limit` thì 400 kèm tổng số dòng thật."""
    ids = array("q", (row[0] for row in query.with_entities(id_column).limit(limit + 1)))
    if len(ids) > limit:
        check_row_limit(query.count(), limit)
    return ids


def iter_rows_by_chunk(ids: Sequence[int], load_rows: Callable[[list[int]], Iterable[dict]]) -> Iterator[dict]:
    """`load_rows` nhận một khối id, trả các dòng có khóa `id`, thứ tự nào cũng được (`IN` không giữ thứ tự).
    Dòng bị xóa sau khi chốt danh sách thì bỏ qua."""
    for start in range(0, len(ids), CHUNK_ROWS):
        part = list(ids[start:start + CHUNK_ROWS])
        by_id = {row["id"]: row for row in load_rows(part)}
        yield from (by_id[i] for i in part if i in by_id)


def stream_xlsx(filename: str, columns: list[Col], rows: Iterable[dict], sheet_title: str = "") -> tuple[StreamingResponse, int, int]:
    """Ghi tệp xong mới trả, nên lỗi giữa chừng vẫn ra thông báo lỗi chứ không ra tệp cụt. Trả (phản hồi, số dòng, cỡ tệp)."""
    #  `TemporaryFile` không có tên trên đĩa: người dùng ngắt giữa chừng hay tiến trình chết thì hệ điều hành tự thu lại chỗ.
    file = tempfile.TemporaryFile()
    try:
        count = write_xlsx(file, columns, rows, sheet_title)
        size = file.seek(0, 2)
        file.seek(0)
    except BaseException:
        file.close()
        raise

    def read_file() -> Iterator[bytes]:
        with file:
            while data := file.read(_SEND_BYTES):
                yield data

    response = StreamingResponse(read_file(), media_type=XLSX_MEDIA_TYPE, headers={
        "Content-Disposition": f'attachment; filename="{build_xlsx_name(filename)}"', "Content-Length": str(size)})
    return response, count, size

"""Bộ đệm ĐỌC cho danh mục dùng chung của phần Sản phẩm (duoc-CR-823 bước 5): đơn vị, phân loại, thương hiệu hàng hóa,
thuộc tính + lựa chọn, nhà cung cấp (ô chọn).

Khóa CÓ PHIÊN BẢN (theo mẫu `customs/read_cache.py`): mỗi nhóm danh mục có một số phiên bản trong Redis; khóa đệm gắn số
đó. Bất kỳ ghi nào vào bảng của nhóm (ORM: thêm / sửa / xóa; bulk update / delete) tăng phiên bản SAU khi giao dịch commit,
nên đọc kế tiếp sang khóa mới, đệm cũ tự mồ côi và hết hạn sau `TTL`. Bắt ở cấp `Session` nên mọi đường ghi (CRUD factory,
controller tay, nhập CSV, seed) đều qua, không phải nhớ gọi từng chỗ. SQL thô (`session.execute(update(...))`) không qua
sự kiện: `TTL` ngắn là lưới đỡ.

Chọn công cụ: Redis (đã có trong compose, dùng chung giữa 2 tiến trình uvicorn của prod). KHÔNG có Redis thì KHÔNG đệm máy chủ
(không dùng đệm trong tiến trình: mỗi worker một bản sẽ lệch nhau sau khi ghi); khi đó chỉ còn `staleTime` của trình duyệt.
Redis chết / chậm (timeout 0,2 giây) thì tính thẳng, không bao giờ làm hỏng lời gọi.

AN TOÀN VỀ QUYỀN: lời gọi vẫn đi qua `require(entity, "read")` TRƯỚC khi vào đây, nên người thiếu quyền vẫn nhận 403 dù đệm
đã ấm. Chỉ đệm entity khai `PUBLIC` ở `SCOPE_FIELDS` (không lọc phạm vi theo người): entity có phạm vi thì tính thẳng,
tránh lộ dữ liệu giữa hai người khác phạm vi. KHÔNG dùng cho thẻ sản phẩm, chi tiết bản định mức, bung lượng, where-used,
lịch sử, thống kê xem công thức, nơi được phép (đều theo quyền xem công thức và có ghi dấu xem).
"""
import hashlib
import json
import logging
import time

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from sqlalchemy import event
from sqlalchemy.orm import Session

from app.core.scoping import PUBLIC, SCOPE_FIELDS

log = logging.getLogger("app.catalog_read_cache")

TTL = 60            # giây; lưới đỡ cho ghi không qua sự kiện Session và cho chạy đua đọc / ghi
_TIMEOUT = 0.2
_PREFIX = "catalog_cache:"
_DIRTY_KEY = "catalog_cache_dirty"
_COOLDOWN = 10      # giây: Redis vừa hỏng thì ngừng thử chừng đó, khỏi mất 0,2 giây timeout ở MỖI lời gọi khi không có Redis
_down_until = 0.0

# Bảng -> nhóm danh mục. Một nhóm có thể gồm nhiều bảng (thuộc tính + lựa chọn + bộ ô của phân loại).
#  `tab_unit` cũng làm đệm thuộc tính cũ (mỗi thuộc tính mang `unit_name`).
TABLE_GROUPS = {
    "tab_unit": ("unit", "attribute"),
    "tab_item_group": ("item_group",),
    "tab_product_brand": ("product_brand",),
    "tab_attribute": ("attribute",),
    "tab_attribute_section": ("attribute",),
    "tab_attribute_option": ("attribute",),
    "tab_item_group_attribute": ("attribute",),
    "tab_supplier": ("supplier",),
}


def _redis_ready() -> bool:
    return time.monotonic() >= _down_until


def _mark_down() -> None:
    global _down_until
    _down_until = time.monotonic() + _COOLDOWN


_shared_client = None


def _client():
    """MỘT client dùng chung (có sẵn bể kết nối, an toàn luồng): khỏi dựng kết nối mới mỗi lượt đọc / ghi."""
    global _shared_client
    if _shared_client is None:
        import redis
        from app.core.config import settings
        _shared_client = redis.Redis.from_url(settings.REDIS_URL, socket_timeout=_TIMEOUT,
                                              socket_connect_timeout=_TIMEOUT, decode_responses=True)
    return _shared_client


def _enabled(db: Session) -> bool:
    """Chỉ MySQL: SQLite của bộ test dùng lại id giữa các bài, đệm chung sẽ trả dữ liệu của bài trước."""
    return db.get_bind().dialect.name == "mysql"


def _version_key(group: str) -> str:
    return f"{_PREFIX}ver:{group}"


def bump_version(group: str) -> None:
    """Tăng phiên bản của nhóm (đệm cũ thành mồ côi). Redis hỏng thì bỏ qua: `TTL` tự dọn."""
    if not _redis_ready():
        return
    try:
        _client().incr(_version_key(group))
    except Exception:  # noqa: BLE001 — Redis hỏng kiểu gì cũng chỉ là "không tăng được"
        _mark_down()
        log.warning("Redis không tăng được phiên bản đệm danh mục %s — để tự hết hạn", group)


def is_cacheable_entity(entity: str) -> bool:
    """Entity khai PUBLIC (cố ý không lọc phạm vi) mới được đệm chung; entity có phạm vi theo người thì không."""
    return SCOPE_FIELDS.get(entity) is PUBLIC


def cached(db: Session, group: str, params: dict, compute):
    """`compute()` qua đệm. `params` là mọi thứ quyết định kết quả; `compute` trả cấu trúc JSON được."""
    if not _enabled(db) or not _redis_ready():
        return compute()
    client = None
    key = ""
    try:
        client = _client()
        version = int(client.get(_version_key(group)) or 0)   # đọc phiên bản TRƯỚC khi tính: ghi chen giữa chỉ làm đệm mồ côi
        raw = json.dumps(params, sort_keys=True, ensure_ascii=False, default=str)
        key = f"{_PREFIX}{group}:{version}:{hashlib.sha1(raw.encode()).hexdigest()}"
        hit = client.get(key)
        if hit is not None:
            return json.loads(hit)
    except Exception:  # noqa: BLE001
        _mark_down()
        log.warning("Redis không đọc được đệm danh mục %s — tính thẳng", group)
        client = None
    value = jsonable_encoder(compute())
    if client is not None:
        try:
            client.set(key, json.dumps(value, ensure_ascii=False), ex=TTL)
        except Exception:  # noqa: BLE001
            log.warning("Redis không ghi được đệm danh mục %s — bỏ qua", group)
    return value


_BASE_PARAMS = frozenset({"page", "page_size", "sort_by", "sort_dir", "conjunction"})


def _affects_result(key: str, filterable: tuple[str, ...]) -> bool:
    """Tham số có thể đổi kết quả: phân trang / sắp xếp, cột lọc, dạng số nhiều (`<cột>s`), dạng toán tử (`<cột>__<op>`)."""
    return (key in _BASE_PARAMS or key in filterable or key[:-1] in filterable
            or key.split("__", 1)[0] in filterable)


def cached_list(db: Session, group: str, entity: str, request: Request, compute, filterable: tuple[str, ...] = ()):
    """Đệm một đường LIST của danh mục: khóa theo đường + tham số CÓ TÁC DỤNG (danh sách trắng `filterable` + phân trang,
    sắp xếp). Tham số lạ bị bỏ khỏi khóa nên không sinh khóa Redis mới vô hạn. Entity có phạm vi theo người thì tính thẳng."""
    if not is_cacheable_entity(entity):
        return jsonable_encoder(compute())
    pairs = sorted((k, v) for k, v in request.query_params.multi_items() if _affects_result(k, tuple(filterable)))
    return cached(db, group, {"path": request.url.path, "query": pairs}, compute)


# ---- Bắt mọi ghi vào bảng danh mục để tăng phiên bản sau commit --------------------------------------------------
def _mark(session: Session, table: str | None) -> None:
    groups = TABLE_GROUPS.get(table or "")
    if groups:
        session.info.setdefault(_DIRTY_KEY, set()).update(groups)


def _after_flush(session: Session, flush_context) -> None:
    for obj in (*session.new, *session.dirty, *session.deleted):
        _mark(session, getattr(obj, "__tablename__", None))


def _after_bulk(update_context) -> None:
    mapper = getattr(update_context, "mapper", None)
    table = getattr(getattr(mapper, "local_table", None), "name", None)
    _mark(update_context.session, table)


def _after_commit(session: Session) -> None:
    if session.in_nested_transaction():
        return      # nhả SAVEPOINT chưa phải commit thật: dấu giữ lại đến commit gốc (tăng sớm là đọc phải dữ liệu chưa ghi)
    for group in session.info.pop(_DIRTY_KEY, set()):
        bump_version(group)


def _forget(session: Session, *args) -> None:
    if session.in_nested_transaction():
        return      # hủy SAVEPOINT không được xóa dấu của phần đã ghi ở giao dịch ngoài (tăng thừa vô hại, mất dấu thì đệm cũ)
    session.info.pop(_DIRTY_KEY, None)


def install_catalog_cache_listeners() -> None:
    """Gắn một lần (gọi lại không gắn đôi)."""
    if event.contains(Session, "after_flush", _after_flush):
        return
    event.listen(Session, "after_flush", _after_flush)
    event.listen(Session, "after_bulk_update", _after_bulk)
    event.listen(Session, "after_bulk_delete", _after_bulk)
    event.listen(Session, "after_commit", _after_commit)
    event.listen(Session, "after_rollback", _forget)


install_catalog_cache_listeners()

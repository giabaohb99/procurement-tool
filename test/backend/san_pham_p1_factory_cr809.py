"""Dụng cụ dùng chung cho bài kiểm P1 phần Sản phẩm (duoc-CR-809): bật khóa ngoài SQLite, nạp tệp migration, dựng đơn vị / phân loại / mã."""
import importlib.util
from pathlib import Path

import pytest

from app.modules.catalog.model import ItemGroup, Unit
from app.modules.product.model import Product, ProductBrand

_ROOT = Path(__file__).resolve().parents[2]
# Máy chủ: <repo>/backend/migrations; trong container api: /app/migrations (backend được mount vào /app).
MIGRATIONS = next(p for p in (_ROOT / "backend" / "migrations" / "versions", _ROOT / "migrations" / "versions") if p.exists())


def load_sanpham809():
    """Nạp tệp migration `sanpham809` như một module (tệp không import `app`) để gọi thẳng hàm thuần."""
    path = next(MIGRATIONS.glob("sanpham809_*.py"))
    spec = importlib.util.spec_from_file_location("sanpham809_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def fk_db(db):
    """`db` đã bật `PRAGMA foreign_keys=ON` (SQLite mặc định TẮT nên bài xóa-có-mã-trỏ sẽ xanh giả nếu thiếu).

    Engine dùng StaticPool (một kết nối dùng chung) nên bật trên kết nối thô là áp cho cả phiên.
    """
    db.commit()
    raw = db.get_bind().raw_connection()
    raw.execute("PRAGMA foreign_keys=ON")
    return db


def add_unit(db, name: str, code: str | None = None, **over) -> Unit:
    row = Unit(code=code or name, name=name, is_active=True, **over)
    db.add(row)
    db.commit()
    return row


def add_group(db, name: str, code: str = "", **over) -> ItemGroup:
    row = ItemGroup(code=code or f"PLO-{name}", name=name, **over)
    db.add(row)
    db.commit()
    return row


def add_brand(db, code: str = "IDA", name: str = "IDA") -> ProductBrand:
    row = ProductBrand(code=code, name=name)
    db.add(row)
    db.commit()
    return row


def add_product(db, code: str, name: str = "Sản phẩm", **over) -> Product:
    row = Product(code=code, name=name, **over)
    db.add(row)
    db.commit()
    return row


@pytest.fixture
def no_sync():
    """Tắt tạm bộ đồng bộ `before_flush` để dựng trạng thái TRƯỚC migration (mã chưa có id, loại 0, lệch trạng thái...)
    hoặc để chạm thẳng khóa ngoài của DB. Bộ đồng bộ được gắn lại sau bài."""
    from sqlalchemy import event
    from sqlalchemy.orm import Session

    from app.core import change_tracker
    from app.modules.product import sync_rules
    event.remove(Session, "before_flush", sync_rules._before_flush)
    try:
        yield
    finally:
        # Gắn lại ĐÚNG THỨ TỰ (bộ đồng bộ trước bộ theo dõi thay đổi), kẻo bài sau trong cùng tiến trình đọc thứ tự sai.
        event.remove(Session, "before_flush", change_tracker._before_flush)
        event.listen(Session, "before_flush", sync_rules._before_flush)
        event.listen(Session, "before_flush", change_tracker._before_flush)


def savepoint_that(db):
    """pysqlite (chế độ cũ) KHÔNG phát `BEGIN` trước `SAVEPOINT` nên savepoint ngoài cùng tự thành giao dịch và `RELEASE` của nó
    COMMIT luôn, làm lượt xem trước của nhập Excel (mỗi dòng bọc `begin_nested`) rò dữ liệu trên SQLite. Ép `BEGIN` như MySQL.
    Gọi ngay đầu bài, trước câu SQL đầu tiên của phiên."""
    from sqlalchemy import event
    db.connection().connection.dbapi_connection.isolation_level = None
    event.listen(db.get_bind(), "begin", lambda conn: conn.exec_driver_sql("BEGIN"))

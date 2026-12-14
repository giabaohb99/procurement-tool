"""bao-CR-810: cột của model các bảng sổ kho (`tab_stock_*`) phải khớp cột mà migration tạo ra.

Bài kiểm khác dựng bảng SQLite từ model nên không bắt được cột chỉ có ở model (bản rà vòng 4, C1: `transfer_kind` thêm nhầm vào
`StockReason`, MySQL báo 1054 ở mọi lần nạp loại nhập xuất). Bài này dựng các bảng khác từ model, rồi chạy `upgrade()` của mọi
migration có nhắc `tab_stock_` theo thứ tự tên tệp trên SQLite, rồi so từng bảng `tab_stock_*` với model. Câu khóa ngoại SQLite
không ALTER được nên bỏ qua (không đổi tập cột).
"""
import importlib.util
from pathlib import Path

import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations

import app
from app.core.base_model import Base

_VERSIONS = Path(app.__file__).resolve().parent.parent / "migrations" / "versions"


class _Op:
    """`alembic.op` chạy trên SQLite; bỏ qua lệnh khóa ngoại."""

    def __init__(self, ops: Operations):
        self._ops = ops

    def __getattr__(self, name):
        if name in ("create_foreign_key", "drop_constraint"):
            return lambda *args, **kwargs: None
        return getattr(self._ops, name)


def _stock_migrations() -> list[Path]:
    return sorted(p for p in _VERSIONS.glob("*.py") if "tab_stock_" in p.read_text(encoding="utf-8"))


def test_cot_model_bang_so_kho_khop_migration():
    import app.core.all_models  # noqa: F401 — nạp đủ mapper

    stock_tables = {name: table for name, table in Base.metadata.tables.items() if name.startswith("tab_stock_")}
    assert stock_tables and _stock_migrations()
    engine = sa.create_engine("sqlite://")
    with engine.begin() as conn:
        Base.metadata.create_all(conn, tables=[t for n, t in Base.metadata.tables.items() if n not in stock_tables])
        op = _Op(Operations(MigrationContext.configure(conn)))
        for path in _stock_migrations():
            spec = importlib.util.spec_from_file_location(f"_mig_{path.stem}", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            module.op = op
            module.upgrade()
        inspector = sa.inspect(conn)
        diff = {}
        for name, table in stock_tables.items():
            created = {c["name"] for c in inspector.get_columns(name)} if inspector.has_table(name) else set()
            model = {c.name for c in table.columns}
            if created != model:
                diff[name] = {"chi_o_model": sorted(model - created), "chi_o_migration": sorted(created - model)}
    assert diff == {}

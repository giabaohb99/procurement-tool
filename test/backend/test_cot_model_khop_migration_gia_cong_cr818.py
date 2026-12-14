"""bao-CR-818: bảng `tab_supplier_license` và ba cột mới của `tab_contract` mà migration `procgc818` tạo phải khớp model.

Bài kiểm khác dựng bảng SQLite từ model nên không bắt được cột chỉ có ở model (bài học bao-CR-810, MySQL báo 1054). Bài này dựng
các bảng khác từ model, riêng `tab_contract` bỏ ba cột mới (đúng trạng thái trước migration), rồi chạy `upgrade()` của
`procgc818` trên SQLite và so tập cột. Câu khóa ngoại SQLite không ALTER được nên bỏ qua (không đổi tập cột). Rà cụm 1, N7.
"""
import importlib.util
from pathlib import Path

import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations

import app
from app.core.base_model import Base

_MIGRATION = Path(app.__file__).resolve().parent.parent / "migrations" / "versions" / "procgc818_hop_dong_giay_phep_noi_gia_cong.py"
_NEW_CONTRACT_COLUMNS = {"is_processing", "is_renewing", "renewal_note"}


class _Op:
    """`alembic.op` chạy trên SQLite; bỏ qua lệnh khóa ngoại."""

    def __init__(self, ops: Operations):
        self._ops = ops

    def __getattr__(self, name):
        if name in ("create_foreign_key", "drop_constraint"):
            return lambda *args, **kwargs: None
        return getattr(self._ops, name)


def _run_upgrade(conn):
    spec = importlib.util.spec_from_file_location("_mig_procgc818", _MIGRATION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.op = _Op(Operations(MigrationContext.configure(conn)))
    module.upgrade()


def test_columns_of_procgc818_match_models():
    import app.core.all_models  # noqa: F401 — nạp đủ mapper

    tables = Base.metadata.tables
    contract, license_ = tables["tab_contract"], tables["tab_supplier_license"]
    assert _NEW_CONTRACT_COLUMNS <= {c.name for c in contract.columns}
    old_contract = sa.Table("tab_contract", sa.MetaData(),
                            *[c._copy() for c in contract.columns if c.name not in _NEW_CONTRACT_COLUMNS])
    engine = sa.create_engine("sqlite://")
    with engine.begin() as conn:
        Base.metadata.create_all(conn, tables=[t for n, t in tables.items() if n not in ("tab_contract", "tab_supplier_license")])
        old_contract.create(conn)
        _run_upgrade(conn)
        _run_upgrade(conn)                       # chạy lại không lỗi (migration bỏ qua cột / bảng đã có)
        inspector = sa.inspect(conn)
        diff = {}
        for table in (contract, license_):
            created = {c["name"] for c in inspector.get_columns(table.name)}
            model = {c.name for c in table.columns}
            if created != model:
                diff[table.name] = {"chi_o_model": sorted(model - created), "chi_o_migration": sorted(created - model)}
    assert diff == {}

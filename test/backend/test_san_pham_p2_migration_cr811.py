"""duoc-CR-811 P2 đợt A: migration `sanpham811` chạy lại được, lên / lùi, khớp model — (S) SQLite.

Chạy hàm `upgrade` / `downgrade` THẬT của tệp migration qua `Operations` của alembic trên SQLite trong bộ nhớ (chỉ dựng sẵn
`tab_unit`, `tab_item_group` mà bốn bảng mới trỏ tới). Phần MySQL (chỉ mục tự đẻ, khóa ngoài, lên / lùi / lên trên bản sao `prod_snap`)
ở `backend/scripts/kiem_san_pham_p2_mysql.py`.
"""
import importlib.util

import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy.pool import StaticPool

from app.core.base_model import Base
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeSection, AttributeValue, ItemGroupAttribute
from san_pham_p1_factory_cr809 import MIGRATIONS

TABLES = ("tab_attribute", "tab_attribute_option", "tab_attribute_value", "tab_item_group_attribute")
MODELS = (Attribute, AttributeOption, AttributeValue, ItemGroupAttribute)


def _load(name="sanpham811"):
    path = next(MIGRATIONS.glob(f"{name}_*.py"))
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def conn():
    engine = sa.create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine, tables=[Unit.__table__, ItemGroup.__table__])
    with engine.connect() as connection:
        yield connection
    engine.dispose()


def _run(conn, fn):
    ctx = MigrationContext.configure(conn)
    with Operations.context(ctx):
        fn()
    conn.commit()


def _tables(conn):
    return set(sa.inspect(conn).get_table_names())


def test_revision_chain_points_at_p1():
    mod = _load()
    assert (mod.revision, mod.down_revision) == ("sanpham811", "sanpham809")


def test_upgrade_creates_four_tables_matching_the_models(conn):
    mod, later = _load(), _load("grpreq888")                                      # duoc-CR-888 thêm cột `is_required`
    _run(conn, mod.upgrade)
    _run(conn, later.upgrade)
    _run(conn, later.upgrade)                                                     # chạy lại: không lỗi
    section = _load("attrsec895")                                                 # duoc-CR-895 thêm cột `section_id` và bảng nhóm
    _run(conn, section.upgrade)
    _run(conn, section.upgrade)
    assert conn.execute(sa.text("SELECT COUNT(*) FROM tab_attribute_section")).scalar() == 4
    assert set(TABLES) <= _tables(conn)
    insp = sa.inspect(conn)
    for model in (*MODELS, AttributeSection):
        table = model.__table__
        cols = {c["name"]: c for c in insp.get_columns(table.name)}
        assert set(cols) == {c.name for c in table.columns}, table.name
        for col in table.columns:
            assert cols[col.name]["nullable"] == col.nullable or col.primary_key, (table.name, col.name)
        have = {i["name"] for i in insp.get_indexes(table.name)} | {u["name"] for u in insp.get_unique_constraints(table.name)}
        want = {i.name for i in table.indexes} | {c.name for c in table.constraints if isinstance(c, sa.UniqueConstraint)}
        assert have == want, (table.name, have ^ want)
        fks = {(tuple(f["constrained_columns"]), f["referred_table"], f["options"].get("ondelete"))
               for f in insp.get_foreign_keys(table.name)}
        want_fks = {((fk.parent.name,), fk.column.table.name, fk.ondelete) for fk in table.foreign_keys}
        assert fks == want_fks, table.name


def test_upgrade_twice_is_a_noop_and_repairs_missing_index(conn):
    mod = _load()
    _run(conn, mod.upgrade)
    _run(conn, mod.upgrade)                                                       # chạy lại: không lỗi
    conn.execute(sa.text("DROP INDEX ix_tab_attribute_value_num"))
    conn.commit()
    _run(conn, mod.upgrade)                                                       # bù chỉ mục còn thiếu
    assert "ix_tab_attribute_value_num" in {i["name"] for i in sa.inspect(conn).get_indexes("tab_attribute_value")}


def test_stop_midway_then_rerun_completes(conn, monkeypatch):
    mod = _load()
    monkeypatch.setenv("SANPHAM811_DUNG_SAU_BUOC", "2")
    with pytest.raises(RuntimeError, match="cố ý dừng sau bước 2"):
        _run(conn, mod.upgrade)
    conn.rollback()
    assert {"tab_attribute", "tab_attribute_option"} <= _tables(conn)
    assert "tab_attribute_value" not in _tables(conn)
    monkeypatch.delenv("SANPHAM811_DUNG_SAU_BUOC")
    _run(conn, mod.upgrade)
    assert set(TABLES) <= _tables(conn)


def test_downgrade_drops_children_first_and_is_rerunnable(conn):
    mod = _load()
    _run(conn, mod.upgrade)
    _run(conn, mod.downgrade)
    assert not (set(TABLES) & _tables(conn))
    assert {"tab_unit", "tab_item_group"} <= _tables(conn)                        # bảng của P1 còn nguyên
    _run(conn, mod.downgrade)                                                     # lùi lần hai: bỏ qua bảng chưa có
    _run(conn, mod.upgrade)                                                       # lên lại sau lùi
    assert set(TABLES) <= _tables(conn)


def test_migration_does_not_import_app_and_has_no_data_step():
    text = next(MIGRATIONS.glob("sanpham811_*.py")).read_text(encoding="utf-8")
    assert "from app" not in text and "import app" not in text
    assert "INSERT" not in text.upper().replace("INSERTED", "")                 # dữ liệu ban đầu do seed nạp, không do migration

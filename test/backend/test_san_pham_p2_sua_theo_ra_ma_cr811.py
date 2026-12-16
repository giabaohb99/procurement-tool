"""duoc-CR-811 P2: các ca tái hiện lỗi của lượt rà mã (N1, N2, G2, G3, G5) — (S) SQLite có khóa ngoài.
N3 nằm ở `test_san_pham_p2_seed_cr811.py`. Phần hai luồng thật là ca (M) ở `scripts/kiem_san_pham_p2_*_mysql.py`."""
import importlib
import sys
from pathlib import Path

import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy.orm import Query

from app.modules.product import service as product_service
from app.modules.product.model import Product
from app.modules.product_attribute import option_service, service as attr_service
from app.modules.product_attribute.attribute_filter_service import AttributeFilter, apply_attribute_filters
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue
from app.modules.product_attribute.schema import AttributeOptionCreate, AttributeValueInput
from app.modules.product_attribute.standard_seed import ensure_standard_attributes
from app.modules.product_attribute.value_service import save_product_values
from app.modules.setting.model import Setting
from app.modules.product_attribute.seed_data import SEED_VERSION_KEY
from san_pham_p1_factory_cr809 import add_product, fk_db  # noqa: F401
from test_san_pham_p2_tu_dien_cr811 import _attr, _units

BACKEND = next(p for p in (Path(__file__).resolve().parents[2] / "backend", Path("/app")) if (p / "app").exists())


def test_n1_save_values_for_deleted_product_is_404_and_inserts_nothing(fk_db):
    attr = _attr(fk_db, "Ghi chú", 1, code="ghi_chu")
    fk_db.commit()
    ghost = Product(id=987654, code="GHOST", name="đã xóa")                 # không có trong bảng
    with pytest.raises(HTTPException) as err:
        save_product_values(fk_db, ghost, [AttributeValueInput(attribute_id=attr.id, value="x")], 1)
    assert err.value.status_code == 404
    assert fk_db.query(AttributeValue).count() == 0


def test_n1_delete_product_links_reads_values_with_for_update(fk_db, monkeypatch):
    attr = _attr(fk_db, "Ghi chú", 1, code="ghi_chu")
    p = add_product(fk_db, "N1")
    fk_db.add(AttributeValue(source_type=1, source_id=p.id, attribute_id=attr.id, value_text="a"))
    fk_db.commit()
    seen: list[str] = []
    real = Query.with_for_update

    def spy(self, *a, **k):
        seen.append(str(self.column_descriptions[0]["entity"]))
        return real(self, *a, **k)

    monkeypatch.setattr(Query, "with_for_update", spy)
    product_service.delete_product_links(fk_db, p)
    assert any("AttributeValue" in s for s in seen)
    fk_db.commit()
    assert fk_db.query(AttributeValue).count() == 0


def test_n2_downgrade_clears_seed_marker_so_upgrade_reloads_dictionary():
    src = (BACKEND / "migrations/versions/sanpham811_san_pham_p2_tinh_chat.py").read_text(encoding="utf-8")
    down = src[src.index("def downgrade"):]
    assert SEED_VERSION_KEY in down and "DELETE FROM tab_setting" in down and '_has_table(sa.inspect(bind), "tab_setting")' in down


def test_n2_downgrade_runs_on_sqlite_without_error(fk_db):
    """Chạy thật thân `downgrade` trên SQLite: bỏ bốn bảng, xóa dấu; chạy khi không có bảng `tab_setting` cũng không ném."""
    from alembic.migration import MigrationContext
    from alembic.operations import Operations
    from sqlalchemy import inspect
    _units(fk_db)
    ensure_standard_attributes(fk_db)
    assert fk_db.query(Setting).filter_by(skey=SEED_VERSION_KEY).count() == 1
    fk_db.commit()
    mod = importlib.import_module("sanpham811_san_pham_p2_tinh_chat") if "sanpham811_san_pham_p2_tinh_chat" in sys.modules else None
    if mod is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("sanpham811_mod", BACKEND / "migrations/versions/sanpham811_san_pham_p2_tinh_chat.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    conn = fk_db.connection()
    with Operations.context(MigrationContext.configure(conn)):
        mod.downgrade()
    assert fk_db.query(Setting).filter_by(skey=SEED_VERSION_KEY).count() == 0
    assert "tab_attribute" not in inspect(conn).get_table_names()


@pytest.mark.parametrize("bad", ["1e40", "1000000001", "NaN", "Infinity"])
def test_g2_filter_bounds_reject_huge_and_non_finite(fk_db, bad):
    u = _units(fk_db)
    vol = _attr(fk_db, "Dung tích", 2, code="dung_tich", unit_id=u["ML"].id)
    fk_db.commit()
    for key in ("min", "max"):
        with pytest.raises(ValidationError):
            AttributeFilter(attribute_id=vol.id, kind="num_between", **{key: bad})
    with pytest.raises(ValueError):                       # đường dict của `apply_attribute_filters` cũng gặp cùng lỗi kiểm tra
        apply_attribute_filters(fk_db, fk_db.query(Product), [{"attribute_id": vol.id, "kind": "num_between", "min": bad}])


def test_g2_filter_at_the_cap_is_accepted(fk_db):
    u = _units(fk_db)
    vol = _attr(fk_db, "Dung tích", 2, code="dung_tich", unit_id=u["ML"].id)
    fk_db.commit()
    apply_attribute_filters(fk_db, fk_db.query(Product), [{"attribute_id": vol.id, "kind": "num_between", "max": "1000000000"}])


def test_g3_delete_attribute_fk_conflict_is_400_not_500(fk_db, monkeypatch):
    """Giá trị chèn ngay trước commit (người khác thắng cuộc đua) làm khóa ngoài RESTRICT bật: phải ra 400."""
    attr = _attr(fk_db, "Ghi chú", 1, code="ghi_chu")
    p = add_product(fk_db, "G3")
    fk_db.commit()
    real_count = attr_service.count_values

    def racy(db, aid):
        res = real_count(db, aid)                          # lúc kiểm: chưa có giá trị
        db.connection().exec_driver_sql(
            "INSERT INTO tab_attribute_value (source_type, source_id, attribute_id, value_text, created_by, updated_by) "
            f"VALUES (1, {p.id}, {aid}, 'x', 0, 0)")       # rồi người khác chèn trước khi ta commit
        return res

    monkeypatch.setattr(attr_service, "count_values", racy)
    with pytest.raises(HTTPException) as err:
        attr_service.delete_attribute(fk_db, attr.id, 1)
    assert err.value.status_code == 400 and "chỉ ngưng dùng" in err.value.detail
    assert fk_db.query(Attribute).filter_by(id=attr.id).count() == 1


def test_g3_add_option_cap_checked_after_locking_attribute_row(fk_db, monkeypatch):
    attr = _attr(fk_db, "Cổ chai", 4, code="co_chai")
    fk_db.commit()
    order: list[str] = []
    real_lock, real_count = option_service.lock_attribute_row, option_service.func.count
    monkeypatch.setattr(option_service, "lock_attribute_row", lambda db, aid: (order.append("lock"), real_lock(db, aid))[1])
    monkeypatch.setattr(option_service, "MAX_ATTRIBUTE_OPTIONS", 2)
    monkeypatch.setattr(option_service.func, "count", lambda *a, **k: (order.append("count"), real_count(*a, **k))[1])
    option_service.add_option(fk_db, attr.id, AttributeOptionCreate(label="A"), 1)
    option_service.add_option(fk_db, attr.id, AttributeOptionCreate(label="B"), 1)
    with pytest.raises(HTTPException) as err:
        option_service.add_option(fk_db, attr.id, AttributeOptionCreate(label="C"), 1)
    assert err.value.status_code == 400 and order[:2] == ["lock", "count"]


def test_g3_delete_option_locks_attribute_and_refuses_used_option(fk_db):
    attr = _attr(fk_db, "Cổ chai", 4, code="co_chai")
    fk_db.commit()
    opt = AttributeOption(attribute_id=attr.id, code="a", label="A", label_key="a")
    free = AttributeOption(attribute_id=attr.id, code="b", label="B", label_key="b")
    p = add_product(fk_db, "G3O")
    fk_db.add_all([opt, free])
    fk_db.flush()
    fk_db.add(AttributeValue(source_type=1, source_id=p.id, attribute_id=attr.id, value_option_id=opt.id))
    fk_db.commit()
    with pytest.raises(HTTPException) as err:
        option_service.delete_option(fk_db, attr.id, opt.id, 1)
    assert err.value.status_code == 400
    option_service.delete_option(fk_db, attr.id, free.id, 1)
    assert fk_db.query(AttributeOption).filter_by(attribute_id=attr.id).count() == 1


@pytest.mark.parametrize("name", ["kiem_san_pham_p2_mysql", "kiem_san_pham_p2_gia_tri_mysql"])
@pytest.mark.parametrize("db_name,ok", [("procurement", False), ("prod_snap", False), ("erp_prod", False), ("sp_x", True), ("rv_x", True)])
def test_g5_scripts_only_run_on_temp_database_prefixes(name, db_name, ok):
    mod = importlib.import_module(f"scripts.{name}")
    assert mod.is_temp_database(db_name) is ok

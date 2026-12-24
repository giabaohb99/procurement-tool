"""duoc-CR-893: script nạp 15 mẫu thuộc tính — chạy thử không ghi, nạp đủ, chạy lại không đè (S, SQLite có khóa ngoài)."""
from app.modules.catalog.standard_units import ensure_standard_units
from app.modules.product_attribute.model import AttributeOption, AttributeTemplate
from app.modules.product_attribute.standard_seed import ensure_standard_attributes
from san_pham_p1_factory_cr809 import add_group, fk_db  # noqa: F401
from scripts.seed_attribute_templates_cr893 import TEMPLATES, load_templates


def _prepare(db, world):
    for group in dict.fromkeys(t[1] for t in TEMPLATES):
        add_group(db, group)
    ensure_standard_units(db)
    ensure_standard_attributes(db)
    db.commit()
    return world.actor("a1").user


def test_dry_run_writes_nothing(fk_db, world):  # noqa: F811
    user = _prepare(fk_db, world)
    before = fk_db.query(AttributeOption).count()
    assert load_templates(fk_db, user, apply=False) == len(TEMPLATES)
    assert (fk_db.query(AttributeTemplate).count(), fk_db.query(AttributeOption).count()) == (0, before)


def test_apply_fills_every_value_and_rerun_keeps_user_edits(fk_db, world):  # noqa: F811
    user = _prepare(fk_db, world)
    assert load_templates(fk_db, user, apply=True) == len(TEMPLATES)
    saved = {t.name: t for t in fk_db.query(AttributeTemplate)}
    assert {name: len(values) for name, _, _, values in TEMPLATES} == {name: len(t.items) for name, t in saved.items()}
    assert all(t.item_role == 1 and t.item_group_id for t in saved.values())
    assert fk_db.query(AttributeOption).filter(AttributeOption.label == "38").count() == 1

    saved["Nắp PET cổ 43"].items = [{"attribute_id": 1}]
    fk_db.commit()
    assert load_templates(fk_db, user, apply=True) == 0
    assert fk_db.query(AttributeTemplate).filter(AttributeTemplate.name == "Nắp PET cổ 43").one().items == [{"attribute_id": 1}]


def test_missing_group_is_reported_not_loaded(fk_db, world, capsys):  # noqa: F811
    ensure_standard_attributes(fk_db)
    assert load_templates(fk_db, world.actor("a1").user, apply=True) == 0
    assert "thiếu phân loại Chai Pet" in capsys.readouterr().out

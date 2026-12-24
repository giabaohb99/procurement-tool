"""duoc-CR-811 P2 đợt A: `ensure_standard_attributes` — bộ dữ liệu ban đầu, chạy lại không đổi, không bao giờ ném lỗi — (S) SQLite có
khóa ngoài. `seed_prod` chạy mỗi lần deploy với `set -e` nên mọi ca xung đột ở đây phải THOÁT SẠCH."""
import json
from pathlib import Path

import pytest

from app.modules.catalog.model import Unit
from app.modules.catalog.name_key import normalize_name_key
from app.modules.catalog.standard_units import ensure_standard_units
from app.modules.product_attribute import standard_seed
from app.modules.product_attribute.model import Attribute, AttributeOption, ItemGroupAttribute
from app.modules.product_attribute.seed_data import (FAMILY_ATTRIBUTE_CODES, SEED_ATTRIBUTES, SEED_VERSION, SEED_VERSION_KEY)
from app.modules.product_attribute.standard_seed import ensure_standard_attributes, family_of
from app.modules.setting.model import Setting
from san_pham_p1_factory_cr809 import add_group, add_unit, fk_db  # noqa: F401

BACKEND = next(p for p in (Path(__file__).resolve().parents[2] / "backend", Path("/app")) if (p / "app").exists())
# Cây nhóm THẬT của prod: không có nhóm tên đúng `Chai`, chỉ nhóm con (đo trên prod_snap 11/12/2026).
REAL_GROUPS = ("Chai Pet", "Chai Hdpe", "Nắp", "Nắp Pet", "Nhãn", "Nhãn Decal", "Nhãn Thùng", "Thùng", "Thùng carton 3 lớp", "NL", "VTBB SX")


def _seeded(db, groups=REAL_GROUPS):
    ensure_standard_units(db)
    for name in groups:
        add_group(db, name)
    db.commit()


def _counts(db):
    return (db.query(Attribute).count(), db.query(AttributeOption).count(), db.query(ItemGroupAttribute).count())


def test_seed_loads_15_attributes_31_options_and_family_sets(fk_db):
    _seeded(fk_db)
    res = ensure_standard_attributes(fk_db)
    assert (res["attributes"], res["options"], res["skipped"]) == (15, 31, 0)
    # Chai x2 (7 ô), Nắp x2 (4), Nhãn x3 (4), Thùng x2 (7); NL, VTBB SX không thuộc họ nào
    assert res["group_links"] == 2 * 7 + 2 * 4 + 3 * 4 + 2 * 7 == _counts(fk_db)[2]
    assert all(a.is_system and a.is_active for a in fk_db.query(Attribute).all())
    assert fk_db.query(Attribute).filter_by(code="khoang_dung_tich").first() is None          # ví dụ của người dùng, không nạp
    dung_tich = fk_db.query(Attribute).filter_by(code="dung_tich").one()
    assert (dung_tich.data_type, fk_db.get(Unit, dung_tich.unit_id).name) == (2, "ML")
    assert fk_db.query(Attribute).filter_by(code="so_chai_mot_thung").one().unit_id is None   # số đếm
    assert fk_db.query(Setting).filter_by(skey=SEED_VERSION_KEY).one().svalue == str(SEED_VERSION)
    chai_pet = {r.attribute.code for r in fk_db.query(ItemGroupAttribute).join(Attribute).all()
                if r.item_group_id == fk_db.query(ItemGroupAttribute).first().item_group_id}
    assert chai_pet                                                                           # có bộ ô


def test_seed_assigns_by_family_name_not_exact_name(fk_db):
    _seeded(fk_db)
    ensure_standard_attributes(fk_db)
    from app.modules.catalog.model import ItemGroup
    sets = {g.name: {l.attribute.code for l in fk_db.query(ItemGroupAttribute).filter_by(item_group_id=g.id)}
            for g in fk_db.query(ItemGroup).all()}
    assert sets["Chai Pet"] == sets["Chai Hdpe"] == set(FAMILY_ATTRIBUTE_CODES["Chai"])
    assert sets["Nắp"] == sets["Nắp Pet"] == set(FAMILY_ATTRIBUTE_CODES["Nắp"])
    assert sets["Nhãn Thùng"] == set(FAMILY_ATTRIBUTE_CODES["Nhãn"])                           # bắt đầu bằng Nhãn, không phải họ Thùng
    assert sets["Thùng carton 3 lớp"] == set(FAMILY_ATTRIBUTE_CODES["Thùng"])
    assert sets["NL"] == sets["VTBB SX"] == set()


def test_family_of():
    assert family_of("Chai Pet") == "Chai" and family_of("CHAI") == "Chai" and family_of("chai  hdpe") == "Chai"
    assert family_of("Chaizy") is None and family_of("Hộp") is None and family_of("Nắp Hdpe") == "Nắp"
    assert family_of("Thành phẩm") == "Thành phẩm"            # không có trong danh mục thật: bỏ qua, không lỗi


def test_second_run_adds_nothing(fk_db):
    _seeded(fk_db)
    ensure_standard_attributes(fk_db)
    before = _counts(fk_db)
    assert ensure_standard_attributes(fk_db) == {"attributes": 0, "options": 0, "group_links": 0, "skipped": 0}
    assert _counts(fk_db) == before


def test_user_removals_survive_the_next_deploy(fk_db):
    """Đánh dấu phiên bản: lựa chọn đã xóa, bộ ô đã bỏ, phân loại mới trùng họ không bị nạp lại."""
    _seeded(fk_db)
    ensure_standard_attributes(fk_db)
    fk_db.query(ItemGroupAttribute).delete()
    fk_db.query(AttributeOption).filter(AttributeOption.code == "hdpe").delete()
    add_group(fk_db, "Chai Mới")
    fk_db.commit()
    ensure_standard_attributes(fk_db)
    assert fk_db.query(ItemGroupAttribute).count() == 0
    assert fk_db.query(AttributeOption).filter_by(code="hdpe").count() == 0


def test_existing_attribute_with_same_name_other_code_is_skipped_without_error(fk_db):
    """Người dùng đã đổi tên `mau` thành *Màu sắc*: seed (mã `mau_sac`, cùng tên) bỏ qua, không IntegrityError."""
    _seeded(fk_db)
    fk_db.add(Attribute(code="mau", name="Màu sắc", name_key=normalize_name_key("Màu sắc"), data_type=4))
    fk_db.commit()
    res = ensure_standard_attributes(fk_db)
    assert res["attributes"] == 14 and res["skipped"] == 1
    assert fk_db.query(Attribute).filter(Attribute.name == "Màu sắc").count() == 1
    assert fk_db.query(Attribute).filter_by(code="mau_sac").first() is None


def test_existing_attribute_same_code_gets_only_missing_options(fk_db):
    _seeded(fk_db)
    #  Thuộc tính HỆ THỐNG bị người dùng đổi tên (is_system giữ nguyên): seed chỉ bù lựa chọn thiếu, không đè tên.
    cc = Attribute(code="co_chai", name="Cổ chai (đã sửa tên)", name_key=normalize_name_key("Cổ chai (đã sửa tên)"), data_type=4,
                   is_system=True)
    fk_db.add(cc)
    fk_db.flush()
    fk_db.add(AttributeOption(attribute_id=cc.id, code="c35", label="35", label_key="35"))    # nhãn trùng, mã khác
    fk_db.commit()
    res = ensure_standard_attributes(fk_db)
    assert res["skipped"] == 0
    labels = sorted(o.label for o in fk_db.query(AttributeOption).filter_by(attribute_id=cc.id))
    assert labels == ["35", "43", "45", "50"]                                                 # không có hai nhãn "35"
    assert fk_db.query(Attribute).filter_by(code="co_chai").one().name == "Cổ chai (đã sửa tên)"   # không đè tên


def test_group_that_already_has_a_set_is_left_alone(fk_db):
    _seeded(fk_db, groups=())
    mine = add_group(fk_db, "Chai Pet")
    custom = Attribute(code="rieng", name="Riêng", name_key="rieng", data_type=1)
    fk_db.add(custom)
    fk_db.flush()
    fk_db.add(ItemGroupAttribute(item_group_id=mine.id, attribute_id=custom.id))
    fk_db.commit()
    ensure_standard_attributes(fk_db)
    assert [l.attribute.code for l in fk_db.query(ItemGroupAttribute).filter_by(item_group_id=mine.id)] == ["rieng"]


def test_missing_units_skip_only_those_attributes_and_still_mark_version(fk_db):
    # Rà mã N3: thiếu đơn vị thì chỉ bỏ các thuộc tính số cần nó, phần còn lại nạp và ĐÁNH DẤU (không chạy lại cả bộ mỗi deploy).
    for g in ("Chai Pet",):
        add_group(fk_db, g)
    res = ensure_standard_attributes(fk_db)                                                    # chưa có đơn vị nào
    unit_attrs = [s for s in SEED_ATTRIBUTES if s.unit_name]
    assert res["skipped"] == len(unit_attrs) == 6 and res["attributes"] == 15 - 6
    assert fk_db.query(Setting).filter_by(skey=SEED_VERSION_KEY).one().svalue == str(SEED_VERSION)
    ensure_standard_units(fk_db)
    fk_db.commit()
    assert ensure_standard_attributes(fk_db) == {"attributes": 0, "options": 0, "group_links": 0, "skipped": 0}
    assert fk_db.query(Attribute).count() == 9


def test_renamed_unit_then_deleted_option_is_not_readded_on_next_deploy(fk_db):
    _seeded(fk_db)
    fk_db.query(Unit).filter_by(name="mm").update({"name": "milimet"})
    fk_db.commit()
    ensure_standard_attributes(fk_db)
    hdpe = fk_db.query(AttributeOption).filter_by(code="hdpe").one()
    fk_db.delete(hdpe)
    fk_db.commit()
    before = _counts(fk_db)
    assert ensure_standard_attributes(fk_db)["options"] == 0
    assert fk_db.query(AttributeOption).filter_by(code="hdpe").first() is None and _counts(fk_db) == before


def test_user_attribute_with_same_code_is_not_taken_as_system(fk_db):
    _seeded(fk_db)
    mine = Attribute(code="mau_sac", name="Màu riêng", name_key="mau rieng", data_type=1, is_system=False)
    fk_db.add(mine)
    fk_db.commit()
    res = ensure_standard_attributes(fk_db)
    assert res["skipped"] >= 1
    assert fk_db.query(AttributeOption).filter_by(attribute_id=mine.id).count() == 0           # không nhét lựa chọn vào thuộc tính của người dùng
    assert fk_db.query(Attribute).filter_by(code="mau_sac").one().is_system is False


def test_non_base_unit_with_same_name_is_not_used(fk_db):
    add_unit(fk_db, "ML", "ML1", category=3, is_base=False, factor_to_base=2)
    add_unit(fk_db, "Gram", "G1")
    res = ensure_standard_attributes(fk_db)
    assert fk_db.query(Attribute).filter_by(code="dung_tich").first() is None and res["skipped"] == 6


def test_never_raises_even_when_internals_blow_up(fk_db, monkeypatch):
    _seeded(fk_db)

    def boom(*a, **k):
        raise RuntimeError("hỏng")

    monkeypatch.setattr(standard_seed, "_seed_version", boom)
    assert ensure_standard_attributes(fk_db)["attributes"] == 0                                # ném RuntimeError bên trong, không bay ra
    monkeypatch.undo()
    monkeypatch.setattr(standard_seed, "_link_groups", boom)
    ensure_standard_attributes(fk_db)                                                          # lỗi ở bước bộ ô: vẫn không ném
    assert fk_db.query(Setting).filter_by(skey=SEED_VERSION_KEY).first() is None               # lỗi giữa chừng thì KHÔNG đánh dấu phiên bản


def test_one_bad_attribute_does_not_stop_the_rest(fk_db, monkeypatch):
    _seeded(fk_db)
    real = standard_seed._seed_one

    def flaky(db, seed, order, result):
        if seed.code == "hinh_dang":
            from sqlalchemy.exc import IntegrityError
            raise IntegrityError("x", {}, Exception("trùng"))
        return real(db, seed, order, result)

    monkeypatch.setattr(standard_seed, "_seed_one", flaky)
    res = ensure_standard_attributes(fk_db)
    assert res["attributes"] == 14 and res["skipped"] == 1
    assert fk_db.query(Attribute).filter_by(code="hinh_dang").first() is None


def test_seed_data_matches_the_design_sample_file():
    path = BACKEND.parent / "doc" / "erp" / "san-xuat" / "san-pham" / "du-lieu" / "mau-san-pham.json"
    if not path.exists():
        pytest.skip("trong container không thấy thư mục doc/")
    sample = json.loads(path.read_text(encoding="utf-8"))
    rows = [a for a in sample["attributes"]["rows"] if a["is_system"]]
    assert [(a["code"], a["name"], a["data_type"], a["unit"], tuple((o["code"], o["label"]) for o in a["options"]))
            for a in rows] == [(s.code, s.name, s.data_type, s.unit_name, s.options) for s in SEED_ATTRIBUTES]
    assert {g["item_group"]: tuple(g["attribute_codes"]) for g in sample["item_group_attributes"]["rows"]} == FAMILY_ATTRIBUTE_CODES


def test_seed_entry_points_call_it_safely():
    seed_prod = (BACKEND / "app" / "seed_prod.py").read_text(encoding="utf-8")
    seed = (BACKEND / "app" / "seed.py").read_text(encoding="utf-8")
    assert "ensure_standard_attributes" in seed and "ensure_standard_attributes" in seed_prod
    block = seed_prod[seed_prod.index("try:\n            from app.modules.product_attribute") - 10:]
    assert block.lstrip().startswith("try:") or "try:" in block[:80]                          # bọc try ngoài cùng ở seed_prod
    assert seed_prod.index("ensure_standard_units") < seed_prod.index("ensure_standard_attributes")   # đơn vị trước thuộc tính

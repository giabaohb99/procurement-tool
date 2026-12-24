"""duoc-CR-895: nhóm hiển thị của thuộc tính — thêm, sửa, sắp thứ tự, xóa, quyền; giá trị đã nhập không đổi (S, SQLite có khóa ngoài)."""
import importlib.util
from pathlib import Path

import pytest

from app.modules.product_attribute.model import Attribute, AttributeSection, AttributeValue
from app.modules.product_attribute.seed_data import SECTION_ATTRIBUTE_CODES
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import fk_db  # noqa: F401
from test_san_pham_quan_ly_thuoc_tinh_cr886 import _attr

URL = "/api/attribute-sections"


@pytest.fixture
def boss(world, client_as):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "write", "approve"))
    return client_as(world.actor("a1"))


def _section_of(db, attr_id):
    db.expire_all()
    return db.get(Attribute, attr_id).section_id


def _create(c, name, ids=()):
    return c.post(URL, json={"name": name, "attribute_ids": list(ids)}).json()["data"]["id"]


def test_attribute_belongs_to_one_section_only(fk_db, boss):  # noqa: F811
    size, _ = _attr(fk_db, "Dung tích", data_type=2)
    color, _ = _attr(fk_db, "Màu")
    first = _create(boss, "Kích thước", [size.id, color.id])
    second = _create(boss, "Đặc điểm", [color.id])
    assert (_section_of(fk_db, size.id), _section_of(fk_db, color.id)) == (first, second)
    rows = {a["id"]: a["section"] for a in boss.get("/api/attributes").json()["data"]["items"]}
    assert rows[color.id] == {"id": second, "name": "Đặc điểm", "sort_order": 2}


def test_update_renames_and_drops_removed_attributes(fk_db, boss):  # noqa: F811
    size, _ = _attr(fk_db, "Dung tích", data_type=2)
    sid = _create(boss, "Cỡ", [size.id])
    assert boss.put(f"{URL}/{sid}", json={"name": "Kích cỡ"}).status_code == 200
    assert _section_of(fk_db, size.id) == sid                       # không gửi danh sách thì giữ
    boss.put(f"{URL}/{sid}", json={"name": "Kích cỡ", "attribute_ids": []})
    assert _section_of(fk_db, size.id) is None
    assert boss.get(URL).json()["data"][0]["name"] == "Kích cỡ"


def test_delete_keeps_attributes_and_values(fk_db, boss):  # noqa: F811
    attr, (pet,) = _attr(fk_db, labels=("PET",))
    fk_db.add(AttributeValue(source_type=1, source_id=7, attribute_id=attr.id, value_option_id=pet.id))
    fk_db.commit()
    sid = _create(boss, "Đặc điểm", [attr.id])
    assert boss.delete(f"{URL}/{sid}").status_code == 200
    assert _section_of(fk_db, attr.id) is None
    assert fk_db.query(AttributeValue).count() == 1
    assert boss.delete(f"{URL}/{sid}").status_code == 404


def test_reorder_needs_every_section(boss):
    a, b = _create(boss, "Một"), _create(boss, "Hai")
    assert boss.put(f"{URL}/order", json={"section_ids": [b, a]}).status_code == 200
    assert [s["id"] for s in boss.get(URL).json()["data"]] == [b, a]
    for bad in ([a], [a, a], [a, b, 999]):
        assert boss.put(f"{URL}/order", json={"section_ids": bad}).status_code == 400
    assert boss.put(f"{URL}/order", json={"section_ids": []}).status_code == 422


@pytest.mark.parametrize("name", ["dac  diem", "ĐẶC ĐIỂM", "khác", "Khac"])
def test_rejects_same_or_reserved_name(boss, name):
    _create(boss, "Đặc điểm")
    assert boss.post(URL, json={"name": name}).status_code == 400


def test_unknown_attribute_leaves_no_empty_section(fk_db, boss):  # noqa: F811
    assert boss.post(URL, json={"name": "Lạ", "attribute_ids": [9999]}).status_code == 400
    assert fk_db.query(AttributeSection).count() == 0


def test_attribute_page_can_move_section(fk_db, boss):  # noqa: F811
    attr, _ = _attr(fk_db, "Màu")
    sid = _create(boss, "Đặc điểm")
    assert boss.patch(f"/api/attributes/{attr.id}", json={"section_id": sid}).json()["data"]["section"]["id"] == sid
    boss.patch(f"/api/attributes/{attr.id}", json={"name": "Màu chai"})
    assert _section_of(fk_db, attr.id) == sid                       # đổi tên không làm rơi nhóm
    assert boss.patch(f"/api/attributes/{attr.id}", json={"section_id": 999}).status_code == 400
    assert boss.patch(f"/api/attributes/{attr.id}", json={"section_id": None}).json()["data"]["section"] is None
    made = boss.post("/api/attributes", json={"name": "Nắp", "data_type": 1, "section_id": sid}).json()["data"]
    assert made["section"]["id"] == sid


def test_list_shows_last_change_including_options(fk_db, boss):  # noqa: F811
    from datetime import datetime
    attr, (pet,) = _attr(fk_db, labels=("PET",))
    attr.updated_at, pet.updated_at = datetime(2026, 1, 1), datetime(2026, 5, 1)
    fk_db.commit()
    assert boss.get("/api/attributes").json()["data"]["items"][0]["updated_at"].startswith("2026-05-01")


def test_writer_without_approve_only_reads(world, client_as):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "write"))
    c = client_as(world.actor("a1"))
    assert c.get(URL).status_code == 200
    assert c.post(URL, json={"name": "A"}).status_code == 403
    assert c.put(f"{URL}/order", json={"section_ids": [1]}).status_code == 403
    assert c.put(f"{URL}/1", json={"name": "A"}).status_code == 403
    assert c.delete(f"{URL}/1").status_code == 403


def test_migration_copy_matches_seed():
    root = next(p for p in (Path("/app"), Path(__file__).resolve().parents[2] / "backend") if (p / "migrations").is_dir())
    spec = importlib.util.spec_from_file_location("attrsec895", root / "migrations/versions/attrsec895_nhom_thuoc_tinh.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    from app.modules.catalog.name_key import normalize_name_key
    assert {name: codes for name, _, codes in module.SECTIONS} == SECTION_ATTRIBUTE_CODES
    assert all(key == normalize_name_key(name) for name, key, _ in module.SECTIONS)

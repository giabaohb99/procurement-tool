"""duoc-CR-928: các định mức của cùng một mã phải có nhãn cùng tên, lệch thì chỉ ra bản nào, dòng nào."""
import pytest

from app.modules.bom import lifecycle_service as ls
from san_pham_p1_factory_cr809 import add_product
from san_pham_p4_api_cr814 import bom_client, client_as, data, fk_db, no_sync  # noqa: F401
from san_pham_p4_factory_cr814 import CONTAINER, LABEL, USER, add_processor, add_units, line, make_bom


@pytest.fixture()
def env(fk_db, world, client_as):  # noqa: F811
    from types import SimpleNamespace
    u = add_units(fk_db)

    def goods(code, name, role=1):
        return add_product(fk_db, code, name=name, stock_unit_id=u.cai.id, unit="Cái", item_role=role)
    e = SimpleNamespace(db=fk_db, u=u, hh=goods("HH1", "Thành phẩm", 4), jar=goods("CH1", "Chai"), a=goods("NH1", "Nhãn Alpha 1L"),
                        same=goods("NH2", "  nhãn  ALPHA 1L "), b=goods("NH3", "Nhãn Beta 1L"), client=bom_client(world, client_as))

    def bom(*labels, product=None, **kw):
        rows = [line(e.jar, 1, u.cai, CONTAINER)]
        rows += [line(x, 1, u.cai, LABEL) if not isinstance(x, str) else line(None, 1, u.cai, LABEL, component_text=x) for x in labels]
        return make_bom(fk_db, product or e.hh, rows, base_unit=u.cai, **kw)
    e.bom = bom
    e.check = lambda p=None: data(e.client.get(f"/api/products/{(p or e.hh).id}/bom-label-check"))
    return e


def test_same_name_passes_even_with_another_code_case_or_spaces(env):
    env.bom(env.a)
    env.bom(env.same, processor=add_processor(env.db, "A"))
    assert env.check()["items"] == []


def test_different_name_points_at_the_bom_and_the_line(env):
    first = env.bom(env.a)
    env.bom(env.a, activate=False)
    wrong = env.bom(env.b, processor=add_processor(env.db, "A"))
    got = env.check()
    assert got["expected_names"] == ["Nhãn Alpha 1L"] and got["expected_bom_code"] == first.code
    assert first.code in got["matching_bom_codes"] and not {i["code"] for i in got["items"]} & set(got["matching_bom_codes"])
    [item] = got["items"]
    assert (item["id"], item["code"], item["problem"]) == (wrong.id, wrong.code, "different")
    assert [(x["line_no"], x["code"], x["name"], x["component_id"]) for x in item["labels"]] == [(2, "NH3", "Nhãn Beta 1L", env.b.id)]


def test_tie_follows_the_default_bom(env):
    draft = env.bom(env.b, activate=False)
    default = env.bom(env.a)
    got = env.check()
    assert got["expected_bom_code"] == default.code and [i["id"] for i in got["items"]] == [draft.id]


def test_typed_label_without_code_is_compared_by_its_text(env):
    env.bom(env.a)
    assert env.check()["items"] == []
    env.bom("Nhãn Alpha 1L", activate=False)
    assert env.check()["items"] == []
    env.bom("Nhãn chưa có mã", activate=False)
    assert [i["labels"][0]["name"] for i in env.check()["items"]] == ["Nhãn chưa có mã"]


def test_front_and_back_labels_are_compared_as_a_set(env):
    env.bom(env.a, env.b)
    env.bom(env.b, env.a, activate=False)
    assert env.check()["items"] == []
    env.bom(env.a, activate=False)
    assert [i["problem"] for i in env.check()["items"]] == ["different"]


def test_missing_label_is_reported_for_finished_goods_only(env):
    bom = env.bom()
    assert [(i["id"], i["problem"], i["labels"]) for i in env.check()["items"]] == [(bom.id, "missing", [])]
    env.bom(product=env.b)
    assert env.check(env.b)["items"] == []


def test_retired_bom_is_ignored(env):
    env.bom(env.a)
    old = env.bom(env.b, processor=add_processor(env.db, "A"))
    ls.retire_bom(env.db, old.id, "đổi nhãn", USER)
    assert env.check()["items"] == []


def test_needs_bom_read_and_formula_for_material(env, world, client_as):  # noqa: F811
    core = add_product(env.db, "BTP1", name="Ruột", stock_unit_id=env.u.cai.id, unit="Cái", item_role=3)
    url = "/api/products/{}/bom-label-check"
    assert client_as(world.actor("a2")).get(url.format(env.hh.id)).status_code == 403
    world.grant("b1", "bom", "all", actions=("read",))      # xem được vật tư bao bì, không có `bom_formula`
    packer = client_as(world.actor("b1"))
    assert packer.get(url.format(env.hh.id)).status_code == 200 and packer.get(url.format(core.id)).status_code == 403


def test_cleanup_report_lists_the_product(env):
    env.bom(env.a)
    wrong = env.bom(env.b, activate=False)
    body = data(env.client.get("/api/product-reports/cleanup", params={"issue": "label_mismatch"}))
    [row] = body["items"]
    [issue] = [i for i in row["issues"] if i["key"] == "label_mismatch"]
    assert row["code"] == "HH1" and issue["detail"] == f"{wrong.code} khác tên ở dòng 2"

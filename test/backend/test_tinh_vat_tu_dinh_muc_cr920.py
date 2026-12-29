"""Phần Tính vật tư của định mức: hao hụt %, làm thêm theo khoản, Excel, quyền (duoc-CR-920, 924)."""
import io
from decimal import Decimal as D

from quyen_tab_san_pham_cr927 import grant_with_tabs
import pytest
from openpyxl import load_workbook

from app.core.bom_codes import BomLineRole
from app.core.bom_codes import BomWasteBasis as Basis
from app.modules.bom import lifecycle_service as ls
from san_pham_p4_api_cr814 import USER, bom_client, build_sample, client_as, data, detail_msg, fk_db, line, make_bom, no_sync, reopen  # noqa: F401
from san_pham_p4_factory_cr814 import CAP, CONTAINER, INTERMEDIATE

SETS = "/api/waste-sets"
FEE = BomLineRole.PACKING_FEE


def _client(world, client_as, key="a1", actions=("read", "write", "approve", "create")):  # noqa: F811
    grant_with_tabs(world, key, bom=actions)
    return client_as(world.actor(key))


def _sample(db):
    """Bản mẫu với định mức thành phẩm còn là nháp để thêm được khoản hao hụt."""
    s = build_sample(db)
    reopen(db, s.hh)
    return s


def _add(client, bom_id, name="Bể vỡ", qty=0, basis=Basis.PER_RUN, **more):
    return data(client.post(f"/api/boms/{bom_id}/waste-items", json={"name": name, "qty": qty, "basis": basis, **more}))


def _calculate(client, bom_id, qty=100):
    return data(client.post(f"/api/boms/{bom_id}/materials", json={"qty": qty}))


def _numbers(out):
    """Theo định mức, hao, phải cấp của từng dòng."""
    return [tuple(D(str(ln[k])) for k in ("net_qty", "waste_qty", "qty")) for ln in out["lines"]]


def _made(out):
    return D(str(out["extra_qty"])), D(str(out["make_qty"]))


def _set_pack(world, bom, carton=0, box=0):
    bom.carton_qty, bom.box_qty = carton, box
    world.db.commit()


def _bottle_bom(world, s, *extra_lines):
    """Vỏ chai hao 2%, thùng 20 chai; cái phải nguyên."""
    s.u.cai.must_be_whole = True
    carton = {"line_role": int(BomLineRole.CARTON), "component_text": "Thùng giấy", "qty": D(1), "unit_id": s.u.cai.id, "qty_basis": 2}
    bom = make_bom(world.db, s.p.hh, [line(s.p.cht, "1", s.u.cai, CONTAINER, loss_pct=D(2)), carton, *extra_lines], base_unit=s.u.chai, activate=False)
    _set_pack(world, bom, carton=20)
    return bom


def _read_sheet(client, bom, **params):
    res = client.get(f"/api/boms/{bom.id}/export", params=params)
    assert res.status_code == 200
    head, *rows = load_workbook(io.BytesIO(res.content)).active.iter_rows(values_only=True)
    return [(dict(zip(head, r, strict=True))["Tầng"], D(str(dict(zip(head, r, strict=True))["Lượng"]))) for r in rows]


def test_materials_are_for_the_quantity_plus_the_extra(world, client_as, no_sync):  # noqa: F811
    """500 chai, thùng 20 chai, 20 mỗi lần và 1 mỗi thùng: làm thêm 45, tính cho 545. Vỏ hao 2% là 555,9 lên 556; thùng 27,25 lên 28."""
    s = _sample(world.db)
    client = _client(world, client_as)
    bom = _bottle_bom(world, s)
    assert _made(_calculate(client, bom.id, 500)) == (0, 500)
    _add(client, bom.id, "Bể khi chiết", 20)
    _add(client, bom.id, "Bể khi xếp thùng", 1, Basis.PER_CARTON)
    out = _calculate(client, bom.id, 500)
    assert _made(out) == (45, 545) and out["unit_name"] == "Chai"
    assert _numbers(out) == [(545, 11, 556), (28, 0, 28)]
    assert D(str(out["lines"][0]["loss_pct"])) == 2


def test_percent_of_the_ordered_quantity(world, client_as, no_sync):  # noqa: F811
    """500 chai hao 2%: làm 510; nhãn hao thêm 3% của dòng là 525,3 lên 526. Phần trăm tính trên 500, không tính trên khoản làm bù khác."""
    s = _sample(world.db)
    client = _client(world, client_as)
    label = {"line_role": int(BomLineRole.LABEL), "component_text": "Nhãn", "qty": D(1), "unit_id": s.u.cai.id, "loss_pct": D(3)}
    bom = _bottle_bom(world, s, label)
    _add(client, bom.id, "Hư khi chiết", 2, Basis.PERCENT)
    out = _calculate(client, bom.id, 500)
    assert _made(out) == (10, 510) and _numbers(out)[-1] == (510, 16, 526)
    _add(client, bom.id, "Thử máy", 20)
    assert _made(_calculate(client, bom.id, 500)) == (30, 530)


def test_fixed_item_does_not_grow_with_the_quantity(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    _add(client, s.hh.id, "Thử máy", 20)
    assert _made(_calculate(client, s.hh.id, 5000)) == (20, 5020)


def test_total_is_rounded_once_after_adding(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    bom = _bottle_bom(world, s)
    s.u.chai.must_be_whole = True
    world.db.commit()
    for name in ("Chiết", "Đóng nắp"):
        _add(client, bom.id, name, "0.5", Basis.PERCENT)                                                 # mỗi khoản 0,5 chai của 100 chai
    assert _made(_calculate(client, bom.id, 100)) == (1, 101)


def test_explode_never_includes_extra(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    bom = _bottle_bom(world, s)
    _add(client, bom.id, qty=20)
    explode = data(client.post(f"/api/boms/{bom.id}/explode", json={"qty": 500}))
    assert [D(str(x["qty"])) for x in explode["lines"]] == [510, 25]


def test_fee_lines_are_not_materials(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    bom = _bottle_bom(world, s, {"line_role": int(FEE), "component_text": "Công đóng gói", "qty": D(1), "unit_id": s.u.cai.id})
    assert [ln["line_roles"] for ln in _calculate(client, bom.id, 500)["lines"]] == [[CONTAINER], [BomLineRole.CARTON]]


@pytest.mark.parametrize(("basis", "qty", "expected"), [
    (Basis.PER_RUN, 1, 2), (Basis.PER_RUN, 500, 2), (Basis.PER_UNIT, 500, 1000), (Basis.PER_UNIT, "0.5", 1),
    (Basis.PER_CARTON, 1, 2), (Basis.PER_CARTON, 24, 2), (Basis.PER_CARTON, 25, 4), (Basis.PER_CARTON, "480.5", 42),
    (Basis.PERCENT, 500, 10), (Basis.PERCENT, 510, 11), (Basis.PER_BOX, 6, 2), (Basis.PER_BOX, 7, 4), (Basis.PER_BOX, 500, 168),
])
def test_each_basis(world, client_as, no_sync, basis, qty, expected):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    bom = _bottle_bom(world, s)
    _set_pack(world, bom, carton=24, box=6)
    _add(client, bom.id, qty=2, basis=basis)
    assert _made(_calculate(client, bom.id, qty)) == (expected, D(str(qty)) + expected)


def test_missing_pack_size_skips_only_that_item(world, client_as, no_sync):  # noqa: F811
    """Số thùng, số hộp tính theo số lượng gốc: 500 chai hộp 6 là 84 hộp, không tính cho phần làm thêm."""
    s = _sample(world.db)
    client = _client(world, client_as)
    bom = _bottle_bom(world, s)
    _set_pack(world, bom, box=6)
    for name, qty, basis in (("Mỗi lần", 3, Basis.PER_RUN), ("Mỗi thùng", 5, Basis.PER_CARTON), ("Mỗi hộp", 1, Basis.PER_BOX)):
        _add(client, bom.id, name, qty, basis)
    assert _made(_calculate(client, bom.id, 500)) == (87, 587)


@pytest.mark.parametrize(("is_whole", "expected"), [(True, 1), (False, D("0.3"))])
def test_extra_is_rounded_once_by_the_finished_unit(world, client_as, no_sync, is_whole, expected):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    bom = _bottle_bom(world, s)
    s.u.chai.must_be_whole = is_whole
    world.db.commit()
    _add(client, bom.id, "Một", "0.2")
    _add(client, bom.id, "Hai", "0.1")
    assert _made(_calculate(client, bom.id, 10)) == (expected, 10 + expected)


def test_extra_reaches_the_ingredients_of_the_core(world, client_as, no_sync):  # noqa: F811
    """Làm thêm và hao hụt % của cha nhân dồn xuống tầng dưới; khoản khai ở định mức của ruột thì không cộng sang."""
    db = world.db
    s = _sample(db)
    client = _client(world, client_as)
    core = make_bom(db, s.p.btpr, [line(s.p.cht, "1", s.u.cai, CONTAINER, loss_pct=D(10))], base_unit=s.u.kg)
    bom = make_bom(db, s.p.hh, [line(s.p.btpr, "1", s.u.kg, INTERMEDIATE, component_bom_id=core.id, loss_pct=D(20))], base_unit=s.u.chai, activate=False)
    reopen(db, core)
    _add(client, core.id, "Khoản của ruột", 99)
    ls.activate_bom(db, core.id, USER)
    _add(client, bom.id, "Bể vỡ", 50)
    assert _numbers(_calculate(client, bom.id, 100)) == [(150, 30, 180), (180, 18, 198)]


def test_excel_has_the_same_quantities_as_the_screen(world, client_as, no_sync):  # noqa: F811
    db = world.db
    s = _sample(db)
    client = _client(world, client_as, actions=("read", "write", "export"))
    core = make_bom(db, s.p.btpr, [line(s.p.cht, "1", s.u.cai, CONTAINER)], base_unit=s.u.kg)
    bom = make_bom(db, s.p.hh, [line(s.p.btpr, "0.5", s.u.kg, INTERMEDIATE, component_bom_id=core.id, loss_pct=D(20)), line(s.p.nap, "1", s.u.cai, CAP)],
                   base_unit=s.u.chai, activate=False)
    _add(client, bom.id, qty=50)
    screen = [(ln["level"], D(str(ln["qty"]))) for ln in _calculate(client, bom.id, 100)["lines"]]
    assert _read_sheet(client, bom, levels="all", qty=100, with_waste=True) == screen and len(screen) == 3
    assert _read_sheet(client, bom, levels="1", qty=100, with_waste=True) == [x for x in screen if x[0] == 1]
    #  Không xuất từ phần Tính vật tư thì như cũ: một tầng là công thức, mọi tầng là đúng số cần làm.
    assert _read_sheet(client, bom) == [(1, D("0.5")), (1, 1)]
    assert _read_sheet(client, bom, levels="all", qty=100)[0] == (1, 60)


def test_huge_extra_is_a_clear_error(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as, actions=("read", "write", "export"))
    bom = _bottle_bom(world, s)
    _add(client, bom.id, qty=10**9, basis=Basis.PER_UNIT)
    results = [client.post(f"/api/boms/{bom.id}/materials", json={"qty": qty}) for qty in (1, 10**8)]
    results.append(client.get(f"/api/boms/{bom.id}/export", params={"qty": 10**8, "with_waste": True}))
    assert [r.status_code for r in results] == [400] * 3
    assert all("1.000.000.000" in detail_msg(r) or "vượt giới hạn" in detail_msg(r) for r in results)


def test_result_has_no_money(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    _add(client, s.hh.id, qty=1)
    out = _calculate(client, s.hh.id)
    keys = {*out, *(k for ln in out["lines"] for k in ln)}
    assert out["lines"] and not any(word in key for key in keys for word in ("price", "amount", "cost", "total"))


def test_retired_bom_is_locked(world, client_as, no_sync):  # noqa: F811
    db = world.db
    s = _sample(db)
    client = _client(world, client_as)
    item = _add(client, s.hh.id, qty=50)
    ls.activate_bom(db, s.hh.id, USER)
    ls.activate_bom(db, ls.revise_bom(db, s.hh.id, USER).bom.id, USER)
    ls.retire_bom(db, s.hh.id, "đã có bản thay", USER)
    url = f"/api/boms/{s.hh.id}/waste-items"
    writes = (client.post(url, json={"name": "Điện"}), client.put(f"{url}/{item['id']}", json={"qty": 1}), client.delete(f"{url}/{item['id']}"),
              client.post(f"{url}/copy", json={"source_bom_id": s.btpr.id}), client.post(f"{url}/remove", json={"item_ids": [item["id"]]}),
              client.post(f"{url}/from-set", json={"set_id": data(client.post(SETS, json={"name": "Đóng chai"}))["id"]}))
    assert {r.status_code for r in writes} == {400}
    assert data(client.get(url)) == [item]


def test_read_and_write_follow_bom_permission(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    need_url, items_url = f"/api/boms/{s.hh.id}/materials", f"/api/boms/{s.hh.id}/waste-items"
    grant_with_tabs(world, "a2", product=("read", "write"))
    outsider = client_as(world.actor("a2"))
    assert {outsider.post(need_url, json={"qty": 1}).status_code, outsider.get(items_url).status_code, outsider.get(SETS).status_code} == {403}
    reader = _client(world, client_as, actions=("read",))
    assert {reader.post(need_url, json={"qty": 1}).status_code, reader.get(items_url).status_code, reader.get(SETS).status_code} == {200}
    writes = (reader.post(items_url, json={"name": "Điện"}), reader.put(f"{items_url}/1", json={"qty": 1}), reader.delete(f"{items_url}/1"),
              reader.post(f"{items_url}/copy", json={"source_bom_id": 1}), reader.post(f"{items_url}/from-set", json={"set_id": 1}),
              reader.post(f"{items_url}/remove", json={"item_ids": [1]}), reader.post(f"{SETS}/1/duplicate"), reader.post(f"{SETS}/1/items", json={"name": "Điện"}),
              reader.put(f"{SETS}/1/items/1", json={"qty": 1}), reader.delete(f"{SETS}/1/items/1"), reader.post(SETS, json={"name": "Điện"}),
              reader.put(f"{SETS}/1", json={"name": "Điện"}), reader.delete(f"{SETS}/1"))
    assert {r.status_code for r in writes} == {403}
    assert reader.post("/api/boms/999999/materials", json={"qty": 1}).status_code == 404


@pytest.mark.parametrize("table", ["tab_waste_set", "tab_bom_waste_item", "tab_waste_set_item"])
def test_change_log_of_waste_tables_needs_bom_read(table):
    from app.core import change_log_read_policy as pol
    row = {"table_name": table, "op": 2, "field": "qty", "before_value": "1", "after_value": "2"}
    assert pol.mask_change_row(row, frozenset()) is None
    assert pol.mask_change_row(row, frozenset({("bom", "read")}))["after_value"] == "2"

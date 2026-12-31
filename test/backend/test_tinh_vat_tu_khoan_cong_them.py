"""Tính vật tư kèm khoản cộng thêm của riêng lần tính: khuyến mãi, hao hụt, mẫu Lab, hao hụt riêng một loại vật tư."""
from decimal import Decimal as D

import pytest

from app.core.bom_codes import BomLineRole
from app.core.bom_codes import BomWasteBasis as Basis
from app.modules.bom.waste_model import BomWasteItem
from san_pham_p4_api_cr814 import client_as, data, fk_db, no_sync  # noqa: F401
from test_tinh_vat_tu_dinh_muc_cr920 import _add, _bottle_bom, _client, _made, _numbers, _sample

LABEL = int(BomLineRole.LABEL)


def _calculate(client, bom_id, qty, extras):
    return data(client.post(f"/api/boms/{bom_id}/materials", json={"qty": qty, "extras": extras}))


def _label_bom(world, s):  # noqa: F811
    return _bottle_bom(world, s, {"line_role": LABEL, "component_text": "Nhãn", "qty": D(1), "unit_id": s.u.cai.id, "loss_pct": D(3)})


def test_promotion_waste_and_label_waste_add_up(world, client_as, no_sync):  # noqa: F811
    """500 chai, khuyến mãi 5% là 25, hao 2% là 10, mẫu Lab 5: tính cho 540. Nhãn định mức hao 3% thêm 2%: 540 lên 557 rồi cộng 11."""
    s = _sample(world.db)
    client = _client(world, client_as)
    bom = _label_bom(world, s)
    out = _calculate(client, bom.id, 500, [
        {"name": "Khuyến mãi", "qty": 5, "basis": Basis.PERCENT}, {"name": "Hao hụt", "qty": 2, "basis": Basis.PERCENT},
        {"name": "Mẫu Lab", "qty": 5, "basis": Basis.PER_RUN}, {"name": "Hao hụt nhãn", "qty": 2, "basis": Basis.PERCENT, "line_role": LABEL}])
    assert _made(out) == (40, 540)
    assert _numbers(out)[0] == (540, 11, 551) and _numbers(out)[-1] == (540, 28, 568)
    assert D(str(out["lines"][-1]["loss_pct"])) == 5 and D(str(out["lines"][0]["loss_pct"])) == 2
    assert [(p["name"], D(str(p["qty"]))) for p in out["extras"]] == [("Khuyến mãi", 25), ("Hao hụt", 10), ("Mẫu Lab", 5), ("Hao hụt nhãn", 11)]


def test_extras_join_the_items_of_the_bom_and_are_not_saved(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    bom = _label_bom(world, s)
    _add(client, bom.id, "Thử máy", 20)
    out = _calculate(client, bom.id, 500, [{"name": "Khuyến mãi", "qty": 5, "basis": Basis.PERCENT}])
    assert _made(out) == (45, 545) and [p["from_bom"] for p in out["extras"]] == [True, False]
    assert world.db.query(BomWasteItem).filter_by(bom_id=bom.id).count() == 1
    assert _made(_calculate(client, bom.id, 500, [])) == (20, 520)


def test_role_missing_from_the_bom_adds_nothing(world, client_as, no_sync):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    bom = _bottle_bom(world, s)
    out = _calculate(client, bom.id, 500, [{"name": "Hao hụt nhãn", "qty": 2, "basis": Basis.PERCENT, "line_role": LABEL}])
    assert _numbers(out) == [(500, 10, 510), (25, 0, 25)] and D(str(out["extras"][0]["qty"])) == 0


@pytest.mark.parametrize("item", [
    {"name": "Quá trăm", "qty": 101, "basis": Basis.PERCENT}, {"name": "Âm", "qty": -1, "basis": Basis.PER_RUN}, {"name": " ", "qty": 1, "basis": Basis.PER_RUN},
    {"name": "Nhãn mỗi thùng", "qty": 1, "basis": Basis.PER_CARTON, "line_role": LABEL}, {"name": "Phí", "qty": 1, "basis": Basis.PERCENT, "line_role": int(BomLineRole.PACKING_FEE)}])
def test_bad_items_are_rejected(world, client_as, no_sync, item):  # noqa: F811
    s = _sample(world.db)
    client = _client(world, client_as)
    assert client.post(f"/api/boms/{s.hh.id}/materials", json={"qty": 10, "extras": [item]}).status_code == 422

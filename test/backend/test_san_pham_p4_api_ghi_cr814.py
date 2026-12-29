"""duoc-CR-814 đợt B — đường API GHI định mức: lập, sửa, lưu dòng, vòng đời, bung lượng, nhật ký (S, SQLite)."""
import pytest
from sqlalchemy import select

from app.modules.audit.model import AuditLog
from app.modules.bom.model import Bom
from san_pham_p4_api_cr814 import (BOM_ALL, CONTAINER, INTERMEDIATE, RAW, add_processor, add_units, bom_client, build_sample, client_as,
                                   data, detail_msg, fk_db, line, make_products)  # noqa: F401


@pytest.fixture
def api(fk_db, world, client_as):  # noqa: F811
    return fk_db, bom_client(world, client_as)


def _line(component, qty, unit, role=7, **kw) -> dict:
    return {"component_id": getattr(component, "id", component), "qty": qty, "unit_id": getattr(unit, "id", unit), "line_role": role, **kw}


def test_create_patch_save_lines_activate_flow(api):
    db, c = api
    u = add_units(db)
    p = make_products(db, u)
    created = data(c.post("/api/boms", json={"product_id": p.btpr.id, "base_qty": "1000", "base_unit_id": u.kg.id}))
    assert created["status"] == 1 and created["status_label"] == "Nháp" and created["code"] == "BDM_BTPR9001_01"
    bid = created["id"]
    saved = data(c.put(f"/api/boms/{bid}/lines", json={"items": [_line(p.nlt1, "526", u.kg, RAW), _line(p.nlt2, "474", u.kg, RAW)]}))
    assert saved["changes"] == {"added": 2, "updated": 0, "removed": 0} and len(saved["lines"]) == 2
    assert data(c.patch(f"/api/boms/{bid}", json={"density": "1.05", "note": "Bản thử"}))["density"] == 1.05
    act = data(c.post(f"/api/boms/{bid}/activate"))
    assert act["status"] == 3 and act["is_default"] is True
    # gửi lại y nguyên: không ghi gì (bản hiệu lực thì 400, nên kiểm trên bản nháp mới ở ca khác)
    assert c.put(f"/api/boms/{bid}/lines", json={"items": []}).status_code == 400


def test_lines_put_same_set_changes_nothing(api):
    db, c = api
    s = build_sample(db)
    rev = data(c.post(f"/api/boms/{s.hh.id}/revise"))
    same = [{k: v for k, v in ln.items() if k in ("id", "line_no", "line_role", "component_id", "qty", "qty_basis", "unit_id",
                                                    "supplied_by")} for ln in rev["lines"]]
    res = data(c.put(f"/api/boms/{rev['id']}/lines", json={"items": same}))
    assert res["changes"] == {"added": 0, "updated": 0, "removed": 0}


def test_schema_rejects_bad_input_with_422(api):
    db, c = api
    s = build_sample(db)
    pid = s.p.hh.id
    for body in ({"product_id": pid, "code": "x" * 65}, {"product_id": pid, "note": "x" * 501}, {"product_id": pid, "base_qty": 0},
                 {"product_id": pid, "base_qty": "NaN"}, {"product_id": pid, "purpose": 3}, {"product_id": pid, "carton_qty": -1},
                 {"product_id": pid, "carton_qty": 1_000_001}, {"product_id": pid, "density": "Infinity"}, {}):
        assert c.post("/api/boms", json=body).status_code == 422, body
    bid = data(c.post("/api/boms", json={"product_id": pid}))["id"]
    bad_lines = [{"component_text": "x" * 256}, {"note": "x" * 256}, {"qty": 0}, {"qty": -1}, {"qty": "NaN"}, {"loss_pct": 150},
                 {"base": 1, "line_no": 0}, {"line_no": 32768}, {"line_role": 14}, {"supplied_by": 4}, {"qty_basis": 4}]
    for bad in bad_lines:
        res = c.put(f"/api/boms/{bid}/lines", json={"items": [{"component_text": "Băng keo (giả)", "qty": "1", **bad}]})
        assert res.status_code == 422, bad
    assert c.put(f"/api/boms/{bid}/lines", json={"items": [{"component_text": "a", "qty": "1"}] * 201}).status_code == 422


def test_business_rules_map_to_400(api):
    db, c = api
    s = build_sample(db)
    p = s.p
    assert c.put("/api/boms/99999/lines", json={"items": []}).status_code == 404
    assert c.post("/api/boms", json={"product_id": 99999}).status_code == 404
    bid = data(c.post("/api/boms", json={"product_id": p.cht.id, "base_unit_id": s.u.cai.id}))["id"]
    bad = c.put(f"/api/boms/{bid}/lines", json={"items": [{"qty": "1"}]})                  # luật 6: không mã, không mô tả
    assert bad.status_code == 400 and "Dòng 1" in detail_msg(bad)
    loop = c.put(f"/api/boms/{bid}/lines", json={"items": [_line(p.hh, "1", s.u.chai)]})   # HH9036 chứa CHT9001 chứa HH9036
    assert loop.status_code == 400 and "vòng" in detail_msg(loop).lower()
    assert c.patch(f"/api/boms/{s.hh.id}", json={"purpose": 2}).status_code == 400          # bản hiệu lực khóa mục đích
    assert c.patch(f"/api/boms/{s.hh.id}", json={"note": "Ghi chú mới"}).status_code == 200
    assert c.delete(f"/api/boms/{s.hh.id}").status_code == 400                               # chỉ xóa nháp
    assert c.delete(f"/api/boms/{bid}").status_code == 200


def test_lifecycle_endpoints_and_retire_needs_note(api):
    db, c = api
    s = build_sample(db)
    rev = c.post(f"/api/boms/{s.hh.id}/revise")
    assert rev.status_code == 201
    new_id = rev.json()["data"]["id"]
    again = c.post(f"/api/boms/{s.hh.id}/revise")
    assert again.status_code == 200 and again.json()["data"]["id"] == new_id           # trả cùng bản nháp
    assert c.post(f"/api/boms/{new_id}/revise").status_code == 400                       # bản nháp không lập bản thay
    act = data(c.post(f"/api/boms/{new_id}/activate"))
    assert act["is_default"] is False and db.get(Bom, s.hh.id).status == 3              # bản cũ vẫn hiệu lực (duoc-CR-923)
    assert data(c.post(f"/api/boms/{new_id}/set-default"))["is_default"] is True
    assert c.post(f"/api/boms/{new_id}/retire", json={}).status_code == 422
    assert c.post(f"/api/boms/{new_id}/retire", json={"note": "   "}).status_code == 422
    done = data(c.post(f"/api/boms/{new_id}/retire", json={"note": "Đổi công thức"}))
    assert done["status"] == 4 and done["note"].startswith("Hết hiệu lực: Đổi công thức")
    assert [w["code"] for w in done["warnings"]].count("default_lost") == 1
    assert c.post(f"/api/boms/{new_id}/set-default").status_code == 400


def test_set_default_moves_flag(api):
    db, c = api
    s = build_sample(db)
    other = data(c.post("/api/boms", json={"product_id": s.p.hh.id, "processor_id": s.proc_a.id, "carton_qty": 24, "base_unit_id": s.u.chai.id}))
    data(c.put(f"/api/boms/{other['id']}/lines", json={"items": [_line(s.p.cht, "1", s.u.cai, CONTAINER)]}))
    data(c.post(f"/api/boms/{other['id']}/activate"))                                    # bộ đã có mặc định: bản này không nhận cờ
    assert db.get(Bom, other["id"]).is_default is False
    moved = data(c.post(f"/api/boms/{other['id']}/set-default"))
    assert moved["is_default"] is True and db.get(Bom, s.hh.id).is_default is False


def test_explode_endpoint_two_gold_cases_and_limits(api):
    db, c = api
    s = build_sample(db)
    got = data(c.post(f"/api/boms/{s.hh.id}/explode", json={"qty": 2000}))
    by = {ln["component_code"]: ln for ln in got["lines"]}
    assert by["BTPR9001"]["qty"] == 2100 and by["NLT9001"]["qty"] == 110.46 and by["NLT9002"]["qty"] == 1989.54
    assert data(c.post(f"/api/boms/{s.hh.id}/explode", json={"qty": 802, "levels": 1}))["lines"][0]["level"] == 1
    for body in ({"qty": 0}, {"qty": -1}, {"qty": 10 ** 9 + 1}, {"qty": 1, "levels": 0}, {"qty": 1, "levels": 11}, {"qty": "NaN"}):
        assert c.post(f"/api/boms/{s.hh.id}/explode", json=body).status_code == 422, body
    assert c.post("/api/boms/99999/explode", json={"qty": 1}).status_code == 404


def test_explode_too_deep_chain_is_400_not_500(api):
    db, c = api
    from san_pham_p1_factory_cr809 import add_product
    from app.modules.bom.model import Bom, BomLine
    u = add_units(db)
    codes = [add_product(db, f"CHN90{i:02d}", stock_unit_id=u.kg.id, unit="Kg") for i in range(12)]
    boms = []
    for i, prod in enumerate(codes[:-1]):                         # 11 bản: mã i chứa mã i+1 (dựng ORM thẳng: service cấm quá 10 tầng)
        b = Bom(code=f"BDM_CHN_{i}", product_id=prod.id, product_code=prod.code, version_no=1, status=3, is_default=True,
                base_unit_id=u.kg.id, base_qty=1)
        db.add(b)
        db.flush()
        db.add(BomLine(bom_id=b.id, line_no=1, line_role=9, component_id=codes[i + 1].id, component_code=codes[i + 1].code, qty=1,
                       unit_id=u.kg.id))
        boms.append(b)
    db.commit()
    res = c.post(f"/api/boms/{boms[0].id}/explode", json={"qty": 1})
    assert res.status_code == 400 and "10" in detail_msg(res)


def test_audit_rows_after_commit_without_formula(api):
    db, c = api
    s = build_sample(db)
    rev = data(c.post(f"/api/boms/{s.hh.id}/revise"))
    items = [{"id": ln["id"], "line_no": ln["line_no"], "line_role": ln["line_role"], "component_id": ln["component_id"],
              "qty": "7.77", "qty_basis": ln["qty_basis"], "unit_id": ln["unit_id"], "supplied_by": ln["supplied_by"]} for ln in rev["lines"]]
    data(c.put(f"/api/boms/{rev['id']}/lines", json={"items": items}))
    logs = db.execute(select(AuditLog).where(AuditLog.entity == "bom", AuditLog.entity_id == rev["id"],
                                                 AuditLog.action == "bom_change")).scalars().all()
    assert len(logs) == 1 and "7.77" not in (logs[0].message or "") and "sửa 6" in logs[0].message
    data(c.post(f"/api/boms/{rev['id']}/activate"))
    kinds = [r.action for r in db.execute(select(AuditLog).where(AuditLog.entity == "bom", AuditLog.entity_id == rev["id"])).scalars()]
    assert kinds.count("bom_status") == 2 and kinds.count("bom_change") == 1       # lập bản thay + lên hiệu lực; một lần lưu dòng


def test_audit_failure_after_commit_does_not_turn_into_500(api, monkeypatch, caplog):
    """Rà N6c: `record(...)` ném lỗi SAU commit thì yêu cầu vẫn thành công (dữ liệu đã ghi) và có một dòng log."""
    db, c = api
    s = build_sample(db)
    from app.modules.bom import write_guard

    def boom(*args, **kwargs):
        raise RuntimeError("nhật ký hỏng")

    monkeypatch.setattr(write_guard, "record", boom)
    with caplog.at_level("ERROR", logger="app.bom"):
        res = c.post(f"/api/boms/{s.hh.id}/revise")
    assert res.status_code == 201 and db.get(Bom, res.json()["data"]["id"]) is not None
    assert any("nhật ký" in r.getMessage().lower() for r in caplog.records)

"""bao-CR-818 — hợp đồng và giấy phép nơi gia công (phase-03: K, C). Dữ liệu GIẢ; SQLite bật khóa ngoài.

Mã ca trong tên bài hoặc docstring trỏ về bảng ở `doc/erp/san-xuat/plans/261214-hop-dong-giay-phep-noi-gia-cong-bao-cr-818/phase-03-kiem-thu.md`.
"""
from datetime import date, timedelta

import pytest
from sqlalchemy import event, select

from app.core.legal_codes import LegalDocType
from app.modules.contract.model import Contract
from app.modules.processor_check import check_service, expiry
from app.modules.processor_check.model import SupplierLicense
from app.modules.supplier.service import count_references
from hop_dong_giay_phep_factory_cr818 import (add_contract, add_license, add_processor, add_supplier, client_as, data, fk_db,  # noqa: F401
                                              grant, today)
from san_pham_p3_factory_cr812 import TODAY as P3_TODAY
from san_pham_p3_factory_cr812 import add_product, make_checked_product

VALID, SOON, NO_DATE, RENEWING, EXPIRED = expiry.VALID, expiry.SOON, expiry.NO_DATE, expiry.RENEWING, expiry.EXPIRED
D7 = int(LegalDocType.PROCESSOR_CONTRACT)


def _codes(result: dict) -> list[str]:
    return [i["code"] for i in result["items"]]


# ── Tình trạng hạn (phase-01 mục 3) ─────────────────────────────────────────────
@pytest.mark.parametrize("days,perpetual,renewing,expected", [
    (91, False, False, VALID), (90, False, False, SOON), (0, False, False, SOON), (-1, False, False, EXPIRED),
    (-1, False, True, RENEWING), (None, False, False, NO_DATE), (None, True, False, VALID), (-30, True, False, VALID),
])
def test_k01_compute_expiry_state_boundaries(days, perpetual, renewing, expected):
    day = date(2026, 12, 14)
    _, warn_until = expiry.window(90, day)
    valid_to = None if days is None else day + timedelta(days=days)
    assert expiry.compute_expiry_state(valid_to, perpetual, renewing, day, warn_until) == expected


@pytest.mark.parametrize("end,renewing", [
    ("2027-03-14", False), ("2027-03-13", False), ("2026-12-14", False), ("2026-12-13", False), ("2026-12-13", True),
    ("", False), (None, False), ("14/12/2026", False), ("2026-1-5", False), ("abc", True), ("2026-13-40", False),
])
def test_k02_contract_state_python_and_sql_agree(db, end, renewing):
    """N13: bản Python và bản SQL cùng kết quả, kể cả chuỗi sai dạng."""
    day = date(2026, 12, 14)
    _, warn_until = expiry.window(90, day)
    c = Contract(code="DEMOHD99", party_type="supplier", end_date=end, is_processing=True, is_renewing=renewing)
    db.add(c)
    db.commit()
    py = expiry.compute_contract_expiry_state(end, renewing, day, warn_until)
    sql = db.execute(select(expiry.contract_expiry_state_expr(Contract.end_date, Contract.is_renewing, day, warn_until))
                     .where(Contract.id == c.id)).scalar()
    assert py == sql
    for state in (VALID, SOON, NO_DATE, RENEWING, EXPIRED):
        hit = db.execute(select(Contract.id).where(Contract.id == c.id, expiry.contract_state_filter(
            Contract.end_date, Contract.is_renewing, [state], day, warn_until))).first()
        assert bool(hit) == (state == py), state


# ── Danh sách hợp đồng: trường mới, lọc và xếp theo nhãn đang hiện (N1) ─────────
def _contract_client(world, client_as, key="a1", scope="company", actions=("read", "create", "write")):  # noqa: F811
    grant(world, key, contract=(actions, scope), supplier=("read",))
    return client_as(world.actor(key))


def test_k06_k07_k08_processing_contract_uses_90_days(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    co = world.co["A"]
    hd_proc = add_contract(fk_db, sup, "DEMOHD01", 45, company_id=co)
    hd_norm = add_contract(fk_db, sup, "DEMOHD02", 45, company_id=co, processing=False)
    add_contract(fk_db, sup, "DEMOHD03", 200, company_id=co)
    c = _contract_client(world, client_as)
    items = {i["code"]: i for i in data(c.get("/api/contracts", params={"size": 50}))["items"]}
    assert items["DEMOHD02"]["expiry"] == "valid" and items["DEMOHD02"]["processor_expiry"] is None       # K06
    assert items["DEMOHD01"]["processor_expiry"] == SOON and items["DEMOHD01"]["days_left"] == 45           # K07
    assert items["DEMOHD01"]["is_processing"] is True and items["DEMOHD01"]["processor_expiry_label"]
    got = data(c.get("/api/contracts", params={"expiry": "expiring_soon"}))["items"]                       # K08
    assert [i["id"] for i in got] == [hd_proc.id]
    ranked = data(c.get("/api/contracts", params={"sort_by": "expiry", "sort_dir": "asc"}))["items"]
    assert [i["code"] for i in ranked][0] == "DEMOHD01" and hd_norm.id in [i["id"] for i in ranked]


def test_list_filters_is_processing_company_renewing_no_end(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    a = world.co["A"]
    add_contract(fk_db, sup, "DEMOHD01", -5, company_id=a, renewing=True)
    add_contract(fk_db, sup, "DEMOHD02", None, company_id=a)
    add_contract(fk_db, sup, "DEMOHD03", -5, company_id=a, processing=False)
    c = _contract_client(world, client_as, scope="all")
    codes = lambda **p: sorted(i["code"] for i in data(c.get("/api/contracts", params=p))["items"])  # noqa: E731
    assert codes(expiry="renewing") == ["DEMOHD01"]
    assert codes(expiry="no_end") == ["DEMOHD02"]
    assert codes(expiry="expired") == ["DEMOHD03"]
    assert codes(is_processing="false") == ["DEMOHD03"]
    assert codes(is_processing="true") == ["DEMOHD01", "DEMOHD02"]
    assert codes(company_id=str(world.co["B"])) == []


def test_create_sets_processing_from_supplier_flag_unless_sent(fk_db, world, client_as):  # noqa: F811
    proc = add_processor(fk_db)
    plain = add_supplier(fk_db, "DEMONCC")
    c = _contract_client(world, client_as)
    body = {"party_type": "supplier", "company_id": world.co["A"], "title": "Hợp đồng thử"}
    assert data(c.post("/api/contracts", json={**body, "party_code": proc.code}))["is_processing"] is True
    assert data(c.post("/api/contracts", json={**body, "party_code": proc.code, "is_processing": False}))["is_processing"] is False
    assert data(c.post("/api/contracts", json={**body, "party_code": plain.code}))["is_processing"] is False
    res = c.post("/api/contracts", json={**body, "party_code": plain.code, "is_renewing": True})
    assert res.status_code == 422


def test_old_patch_rejects_renewing_on_normal_contract(fk_db, world, client_as):  # noqa: F811
    sup = add_supplier(fk_db, "DEMONCC")
    hd = add_contract(fk_db, sup, "DEMOHD01", -3, company_id=world.co["A"], processing=False)
    c = _contract_client(world, client_as)
    assert c.patch(f"/api/contracts/{hd.id}", json={"is_renewing": True}).status_code == 422
    fk_db.refresh(hd)
    assert hd.is_renewing is False


def test_can_edit_follows_write_scope(fk_db, world, client_as):  # noqa: F811
    """S10: người có `contract` read, create (công ty) và write (`own`) sửa được hợp đồng mình lập, không sửa được hợp đồng khác."""
    sup = add_processor(fk_db)
    me = world.user_id("a1")
    mine = add_contract(fk_db, sup, "DEMOHD01", 100, company_id=world.co["A"], created_by=me)
    other = add_contract(fk_db, sup, "DEMOHD02", 100, company_id=world.co["A"], created_by=0)
    grant(world, "a1", contract=(("read", "create"), "company"))
    grant(world, "a1", contract=(("write",), "own"))
    c = client_as(world.actor("a1"))
    assert data(c.get(f"/api/contracts/{mine.id}"))["can_edit"] is True
    assert data(c.get(f"/api/contracts/{other.id}"))["can_edit"] is False
    assert c.patch(f"/api/contracts/{other.id}", json={"note": "x"}).status_code in (403, 404)
    assert c.patch(f"/api/contracts/{mine.id}", json={"note": "x"}).status_code == 200


# ── Ba đường riêng phòng Sản xuất (phase-01 mục 2.4) ────────────────────────────
def _prod_client(world, client_as, key="a1"):  # noqa: F811
    grant(world, key, supplier_license=("read", "create", "write"), contract=(("read", "create"), "company"), supplier=("read",))
    return client_as(world.actor(key))


def test_k30_flags_route_rejects_extra_fields(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    hd = add_contract(fk_db, sup, "DEMOHD01", 100, company_id=world.co["A"])
    c = _prod_client(world, client_as)
    for extra in ({"title": "x"}, {"company_id": 9}, {"signed": False}, {"party_code": "X"}):
        assert c.patch(f"/api/contracts/{hd.id}/processing-flags", json={"is_renewing": False, **extra}).status_code == 422, extra


def test_flags_route_out_of_read_scope_is_404(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    hd_b = add_contract(fk_db, sup, "DEMOHD01", 100, company_id=world.co["B"])
    c = _prod_client(world, client_as)
    assert c.patch(f"/api/contracts/{hd_b.id}/processing-flags", json={"is_processing": False}).status_code == 404


def test_k31_renewing_on_normal_contract_is_422(fk_db, world, client_as):  # noqa: F811
    sup = add_supplier(fk_db, "DEMONCC")
    hd = add_contract(fk_db, sup, "DEMOHD01", -5, company_id=world.co["A"], processing=False)
    c = _prod_client(world, client_as)
    assert c.patch(f"/api/contracts/{hd.id}/processing-flags", json={"is_renewing": True}).status_code == 422
    fk_db.refresh(hd)
    assert hd.is_renewing is False


def test_k32_end_date_rules(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    a = world.co["A"]
    proc = add_contract(fk_db, sup, "DEMOHD01", -5, company_id=a, renewing=True, start_date="2025-01-01")
    plain = add_contract(fk_db, sup, "DEMOHD02", -5, company_id=a, processing=False, start_date="2025-01-01")
    c = _prod_client(world, client_as)
    url = "/api/contracts/{}/processing-flags"
    new_end = (today() + timedelta(days=365)).isoformat()
    got = data(c.patch(url.format(proc.id), json={"end_date": new_end}))                                    # (a) + (e)
    assert got["end_date"] == new_end and got["is_renewing"] is False
    assert c.patch(url.format(plain.id), json={"end_date": new_end}).status_code == 422                     # (b)
    assert c.patch(url.format(plain.id), json={"end_date": new_end, "is_processing": True}).status_code == 422   # (c)
    assert c.patch(url.format(proc.id), json={"end_date": "2024-12-31"}).status_code == 422                 # (d)
    assert c.patch(url.format(proc.id), json={"end_date": "31/12/2027"}).status_code == 422
    fk_db.refresh(plain)
    assert plain.is_processing is False and plain.end_date != new_end
    from app.modules.audit.model import AuditLog
    log = fk_db.query(AuditLog).filter(AuditLog.entity == "contract", AuditLog.entity_id == proc.id).all()
    assert any(new_end in (row.message or "") for row in log)


def test_k33_mark_only_contracts_in_read_scope(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    a1 = add_contract(fk_db, sup, "DEMOHD01", 100, company_id=world.co["A"], processing=False)
    a2 = add_contract(fk_db, sup, "DEMOHD02", 100, company_id=world.co["A"], processing=False)
    b1 = add_contract(fk_db, sup, "DEMOHD03", 100, company_id=world.co["B"], processing=False)
    c = _prod_client(world, client_as)
    assert data(c.post(f"/api/suppliers/{sup.id}/processing-contracts/mark"))["marked"] == 2
    for row in (a1, a2, b1):
        fk_db.refresh(row)
    assert (a1.is_processing, a2.is_processing, b1.is_processing) == (True, True, False)
    assert data(c.post(f"/api/suppliers/{sup.id}/processing-contracts/mark"))["marked"] == 0


def test_k34_processor_flag_only_turns_on(fk_db, world, client_as):  # noqa: F811
    sup = add_supplier(fk_db, "DEMONCC", tax_code="0101")
    c = _prod_client(world, client_as)
    assert c.patch(f"/api/suppliers/{sup.id}/processor-flag", json={"is_processor": False}).status_code == 422
    assert c.patch(f"/api/suppliers/{sup.id}/processor-flag", json={"is_processor": True, "tax_code": "x"}).status_code == 422
    assert data(c.patch(f"/api/suppliers/{sup.id}/processor-flag", json={"is_processor": True}))["is_processor"] is True
    assert c.patch(f"/api/suppliers/{sup.id}/processor-flag", json={"is_processor": True}).status_code == 200
    fk_db.refresh(sup)
    assert sup.is_processor is True and sup.tax_code == "0101"


def test_special_routes_need_supplier_license_write(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    hd = add_contract(fk_db, sup, "DEMOHD01", 100, company_id=world.co["A"])
    grant(world, "a1", supplier_license=("read",), contract=(("read", "write"), "all"))
    c = client_as(world.actor("a1"))
    assert c.patch(f"/api/contracts/{hd.id}/processing-flags", json={"is_renewing": True}).status_code == 403
    assert c.post(f"/api/suppliers/{sup.id}/processing-contracts/mark").status_code == 403
    assert c.patch(f"/api/suppliers/{sup.id}/processor-flag", json={"is_processor": True}).status_code == 403


# ── Giấy phép (HGP-04) ───────────────────────────────────────────────────────────
def test_k10_license_crud_and_renew(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    grant(world, "a1", supplier_license=("read", "create", "write", "delete"))
    c = client_as(world.actor("a1"))
    valid_to = (today() + timedelta(days=30)).isoformat()
    lic = data(c.post(f"/api/suppliers/{sup.id}/licenses", json={"license_type": 2, "license_no": "PB-01", "valid_to": valid_to}))
    assert lic["expiry_state"] == SOON and lic["days_left"] == 30
    reg = data(c.post(f"/api/suppliers/{sup.id}/licenses", json={"license_type": 1}))
    assert reg["is_perpetual"] is True and reg["expiry_state"] == VALID
    assert c.post(f"/api/suppliers/{sup.id}/licenses", json={"license_type": 9}).status_code == 422          # Khác thiếu tên
    renewed = data(c.post(f"/api/supplier-licenses/{lic['id']}/renew", json={"license_type": 2, "license_no": "PB-02",
                                                                            "valid_to": (today() + timedelta(days=700)).isoformat()}))
    assert renewed["replaces_id"] == lic["id"]
    assert c.post(f"/api/supplier-licenses/{lic['id']}/renew", json={"license_type": 2}).status_code == 409
    assert c.patch(f"/api/supplier-licenses/{lic['id']}", json={"note": "x"}).status_code == 409
    assert c.delete(f"/api/supplier-licenses/{renewed['id']}").status_code == 400                          # nằm trong chuỗi
    listed = data(c.get(f"/api/suppliers/{sup.id}/licenses", params={"include_inactive": "true"}))
    old = next(i for i in listed if i["id"] == lic["id"])
    assert old["is_active"] is False and old["replaced_by_no"] == "PB-02"
    assert data(c.post(f"/api/supplier-licenses/{reg['id']}/deactivate", json={"reason": "đổi giấy"}))["is_active"] is False
    assert c.delete(f"/api/supplier-licenses/{reg['id']}").status_code == 200


def test_license_routes_need_supplier_license(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    lic = add_license(fk_db, sup)
    grant(world, "a1", supplier=("read", "write"))
    c = client_as(world.actor("a1"))
    assert c.get(f"/api/suppliers/{sup.id}/licenses").status_code == 403
    assert c.post(f"/api/suppliers/{sup.id}/licenses", json={"license_type": 2}).status_code == 403
    assert c.patch(f"/api/supplier-licenses/{lic.id}", json={"note": "x"}).status_code == 403
    assert c.delete(f"/api/supplier-licenses/{lic.id}").status_code == 403


def test_supplier_delete_counts_licenses(fk_db):  # noqa: F811
    sup = add_processor(fk_db)
    add_license(fk_db, sup)
    assert ("giấy phép nơi gia công", 1) in count_references(fk_db, sup.code)


# ── Hàm kiểm (HGP-08) ────────────────────────────────────────────────────────────
def _checker(world, key="a1", *, contract=True, legal=False, bom=False, scope="company"):
    grant(world, key, supplier=("read",), product=("read",))
    if contract:
        grant(world, key, contract=(("read",), scope))
    if legal:
        grant(world, key, legal_name=("read",))
    if bom:
        grant(world, key, bom=("read",))
    return world.actor(key).user


def _check(db, user, sup, **kw):
    kw.setdefault("on_date", today())
    return check_service.check_processor(db, user, sup.id, **kw)


def test_c01_all_good_is_ok(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_contract(fk_db, sup, "DEMOHD01", 200, company_id=world.co["A"])
    add_license(fk_db, sup, 2, 300)
    add_license(fk_db, sup, 1, None, is_perpetual=True)
    res = _check(fk_db, _checker(world), sup, company_id=world.co["A"])
    assert res["level"] == "ok" and res["items"] == []


def test_c02_c08_c09_missing_everything(fk_db, world):  # noqa: F811
    sup = add_supplier(fk_db, "DEMONCC")
    res = _check(fk_db, _checker(world), sup)
    assert _codes(res) == ["supplier_not_processor", "contract_missing", "license_none"] and res["level"] == "warn"


def test_c03_best_contract_is_the_furthest(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_contract(fk_db, sup, "DEMOHD01", -10, company_id=world.co["A"])
    add_contract(fk_db, sup, "DEMOHD02", 30, company_id=world.co["A"])
    add_license(fk_db, sup)
    res = _check(fk_db, _checker(world), sup, company_id=world.co["A"])
    item = res["items"][0]
    assert item["code"] == "contract_expiring" and item["days_left"] == 30 and "DEMOHD02" in item["message"]


def test_c04_c21_company(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_license(fk_db, sup)
    add_contract(fk_db, sup, "DEMOHD01", 100, company_id=world.co["B"])
    user = _checker(world, scope="all")
    assert _codes(_check(fk_db, user, sup, company_id=world.co["A"])) == ["contract_other_company"]
    add_contract(fk_db, sup, "DEMOHD02", 100, company_id=0)
    assert _codes(_check(fk_db, user, sup, company_id=world.co["A"])) == ["contract_company_unknown"]


def test_c05_not_effective_contracts(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_license(fk_db, sup)
    add_contract(fk_db, sup, "DEMOHD01", 100, signed=False)
    add_contract(fk_db, sup, "DEMOHD02", 100, status="liquidated")
    add_contract(fk_db, sup, "DEMOHD03", 100, status="expired")
    res = _check(fk_db, _checker(world, scope="all"), sup)
    assert _codes(res) == ["contract_missing"]
    assert "chưa ký" in res["items"][0]["message"] and "thanh lý" in res["items"][0]["message"]


def test_c06_c07_renewing_contract_and_expired_license(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_contract(fk_db, sup, "DEMOHD01", -3, company_id=world.co["A"], renewing=True, renewal_note="đã gửi bản ký lại")
    add_license(fk_db, sup, 2, -13)
    res = _check(fk_db, _checker(world, scope="all"), sup)
    assert _codes(res) == ["contract_renewing", "license_expired"] and res["level"] == "danger"
    assert "đã gửi bản ký lại" in res["items"][0]["message"]


def test_c16_contract_out_of_scope_is_masked(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_license(fk_db, sup)
    add_contract(fk_db, sup, "DEMOHD01", 30, company_id=world.co["B"])
    for user in (_checker(world, "a1", contract=False), _checker(world, "a2", scope="company")):
        item = _check(fk_db, user, sup)["items"][0]
        assert item["code"] == "contract_expiring" and "DEMOHD01" not in item["message"] and item["ref"] is None
        assert item["days_left"] == 30


def test_c12_more_than_200_products_is_422(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    grant(world, "a1", supplier=("read",))
    c = client_as(world.actor("a1"))
    assert c.post("/api/processor-checks", json={"supplier_id": sup.id, "product_ids": list(range(1, 202))}).status_code == 422
    assert c.post("/api/processor-checks", json={"supplier_id": 999999}).status_code == 404                 # C22
    assert data(c.post("/api/processor-checks", json={"supplier_id": sup.id}))["supplier"]["id"] == sup.id    # C15


def test_c10_c17_legal_lines_masked_without_legal_read(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_contract(fk_db, sup, "DEMOHD01", 200)
    add_license(fk_db, sup)
    bad = make_checked_product(fk_db, [(2, -5, {"doc_no": "GP-9"})], code="DEMOHH01", name="Tên thử A")
    soon = make_checked_product(fk_db, [(2, 10)], code="DEMOHH02", name="Tên thử B")
    good = make_checked_product(fk_db, [(2, 900)], code="DEMOHH03", name="Tên thử C")
    ids = [bad.id, soon.id, good.id]
    full = _check(fk_db, _checker(world, "a1", legal=True, scope="all"), sup, product_ids=ids, on_date=P3_TODAY)
    lines = [i for i in full["items"] if i["group"] == "product_legal"]
    assert [i["code"] for i in lines] == ["product_legal_expired", "product_legal_expiring"]
    assert "GP-9" in lines[0]["message"] and lines[0]["ref"] == {"type": "product", "id": bad.id}
    hidden = _check(fk_db, _checker(world, "a2", scope="all"), sup, product_ids=ids, on_date=P3_TODAY)
    lines = [i for i in hidden["items"] if i["group"] == "product_legal"]
    assert [i["code"] for i in lines] == ["product_legal_expired", "product_legal_expiring"]
    assert all("GP-9" not in i["message"] and "hồ sơ số" not in i["message"] and i["ref"] is None for i in lines)
    assert _codes(hidden)[-1] == "legal_hidden"                                                             # C18


def test_c11_c20_processor_not_allowed_one_line(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    other = add_processor(fk_db, "DEMOGCB")
    add_contract(fk_db, sup, "DEMOHD01", 200, company_id=world.co["A"])
    add_license(fk_db, sup)
    p = make_checked_product(fk_db, [(2, 900)], code="DEMOHH01", scopes={1: [("supplier_id", other.id)]})
    res = _check(fk_db, _checker(world, legal=True, scope="all"), sup, product_ids=[p.id], on_date=P3_TODAY)
    assert _codes(res) == ["processor_not_allowed"]


def test_c19_product_out_of_scope_is_dropped(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_contract(fk_db, sup, "DEMOHD01", 200)
    add_license(fk_db, sup)
    p = make_checked_product(fk_db, [(2, -5)], code="DEMOHH01")
    grant(world, "a1", supplier=("read",), legal_name=("read",), bom=("read",), contract=(("read",), "all"))
    res = _check(fk_db, world.actor("a1").user, sup, product_ids=[p.id], on_date=P3_TODAY)     # không có `product.read`
    assert [i for i in res["items"] if i["group"] == "product_legal"] == []


def test_c23_c25a_type7_documents_are_dropped(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_contract(fk_db, sup, "DEMOHD01", 200)
    add_license(fk_db, sup)
    only7_plus_good = make_checked_product(fk_db, [(D7, -5), (2, 900)], code="DEMOHH01", name="Tên thử A")
    with_soon = make_checked_product(fk_db, [(D7, -5), (2, 10)], code="DEMOHH02", name="Tên thử B")
    res = _check(fk_db, _checker(world, legal=True, scope="all"), sup, product_ids=[only7_plus_good.id, with_soon.id], on_date=P3_TODAY)
    lines = [i for i in res["items"] if i["group"] == "product_legal"]
    assert [i["code"] for i in lines] == ["product_legal_expiring"] and "DEMOHH02" in lines[0]["message"]


@pytest.mark.parametrize("legal_status,expected_display,expected_warning", [
    (2, 2, ""),                                                     # (b) đủ giấy tờ: theo trạng thái tay, không câu hết hạn
    (1, 1, "Mã đang được đánh dấu thiếu giấy tờ pháp lý"),          # (c)
])
def test_c25bc_record_with_only_type7(fk_db, legal_status, expected_display, expected_warning):  # noqa: F811
    p = make_checked_product(fk_db, [(D7, -5)], code="DEMOHH01", legal_status=legal_status)
    check = check_service.check_product_legal(fk_db, [p.id], today=P3_TODAY, warn_days=180, detail=True)[p.id]
    out = check_service._drop_processor_contract_docs(check, legal_status, check_service.PROCESSOR_CONTRACT_DOC_TYPES)
    assert (out.display, out.warning) == (expected_display, expected_warning)


def test_c24_canary_drop_with_nothing_matches_p3(fk_db):  # noqa: F811
    """S8, S13: mọi nhánh của `_assemble`; P3 đổi luật thì bài này đỏ, phải chép lại `_drop_processor_contract_docs`."""
    sup = add_supplier(fk_db, "DEMOGCX")
    specs = [
        {"docs": [], "legal_status": 0}, {"docs": [], "legal_status": 1}, {"docs": [], "legal_status": 2},        # nhánh 3: hồ sơ không giấy
        {"docs": [(2, -5)]}, {"docs": [(2, 10)]}, {"docs": [(2, None)]}, {"docs": [(2, -5, {"is_renewing": True})]},
        {"docs": [(2, 900)]}, {"docs": [(3, None)]}, {"docs": [(6, -5, {"doc_no": "X1"})]},
        {"docs": [(2, 10, {"doc_no": "A"}), (2, 20, {"doc_no": "B"})]},                                     # hai giấy cùng tình trạng
        {"records": [[(2, 10)], [(2, 20)]]},                                                               # hai hồ sơ cùng tình trạng
        {"records": [[(2, -5)], [(2, 900)]]}, {"records": [[(2, None)], [(2, -5)]]},
        {"docs": [(2, -5)], "scopes": {1: [("supplier_id", sup.id)]}, "processor": True},                         # nhánh 2 (không áp dụng)
        {"docs": [(2, -5)], "legal_status": 1}, {"docs": [(D7, -5)], "legal_status": 1}, {"docs": [(D7, 10)]},
    ]
    pids, processor_of = [], {}
    for n, spec in enumerate(specs, start=1):
        p = make_checked_product(fk_db, spec.get("docs", ()), records=spec.get("records"), code=f"DEMOHH{n:02d}", name=f"Tên thử {n}",
                                 legal_status=spec.get("legal_status", 0), scopes=spec.get("scopes"))
        pids.append(p.id)
        processor_of[p.id] = spec.get("processor", False)
    bare = add_product(fk_db, "DEMOHH99", legal_status=1)                                                   # nhánh 1: chưa gắn tên
    pids.append(bare.id)
    other = add_supplier(fk_db, "DEMOGCY")
    for pid in pids:
        processor_id = other.id if processor_of.get(pid) else None
        base = check_service.check_product_legal(fk_db, [pid], processor_id=processor_id, today=P3_TODAY, warn_days=180, detail=True)[pid]
        status = fk_db.get(type(bare), pid).legal_status
        out = check_service._drop_processor_contract_docs(base, int(status or 0), frozenset())
        assert (out.display, out.label, out.warning) == (base.display, base.label, base.warning), pid
    seen = {check_service.check_product_legal(fk_db, [pid], today=P3_TODAY, warn_days=180)[pid].display for pid in pids}
    assert {1, 4, 5, 6, 7}.issubset(seen)


def _selects(db, fn):
    seen = []
    engine = db.get_bind()
    listener = lambda conn, cur, stmt, *a: seen.append(stmt)   # noqa: E731
    event.listen(engine, "before_cursor_execute", listener)
    try:
        fn()
    finally:
        event.remove(engine, "before_cursor_execute", listener)
    return len([s for s in seen if s.lstrip().upper().startswith("SELECT")])


def test_c13_c26_query_count_does_not_grow_with_products(fk_db, world):  # noqa: F811
    sup = add_processor(fk_db)
    add_contract(fk_db, sup, "DEMOHD01", 30)
    add_license(fk_db, sup, 2, 10)
    one = make_checked_product(fk_db, [(D7, -5), (2, 10)], code="DEMOHH00", name="Tên thử 0")
    many = [one.id] + [make_checked_product(fk_db, [(D7, -5), (2, 10)] if n % 2 else [(2, -5)], code=f"DEMOHH{n:03d}",
                                            name=f"Tên thử {n}").id for n in range(1, 60)]
    user = _checker(world, legal=True, bom=True, scope="all")
    _check(fk_db, user, sup, product_ids=[one.id])     # nạp sẵn bộ đệm quyền
    n_one = _selects(fk_db, lambda: _check(fk_db, user, sup, product_ids=[one.id]))
    n_many = _selects(fk_db, lambda: _check(fk_db, user, sup, product_ids=many))
    assert n_one == n_many and n_one <= 15


# ── Chuông và màn hạn gộp ────────────────────────────────────────────────────────
def test_k_alerts_processing_contract_and_license(fk_db, world):  # noqa: F811
    from app.modules.alert.controller import build
    sup = add_processor(fk_db)
    proc = add_contract(fk_db, sup, "DEMOHD01", 45)
    norm = add_contract(fk_db, sup, "DEMOHD02", 45, processing=False)
    renew = add_contract(fk_db, sup, "DEMOHD03", -2, renewing=True)
    lic = add_license(fk_db, sup, 2, -13)
    keys = {i["key"] for i in build(fk_db)["items"]}
    assert f"contract:{proc.id}:warn" in keys
    assert not any(k.startswith(f"contract:{norm.id}:") for k in keys)
    assert f"contract:{renew.id}:renewing" in keys
    assert f"supplier_license:{lic.id}:danger" in keys


def test_due_list_counts_and_sections(fk_db, world, client_as):  # noqa: F811
    sup = add_processor(fk_db)
    add_contract(fk_db, sup, "DEMOHD01", 30, company_id=world.co["A"])
    add_contract(fk_db, sup, "DEMOHD02", 300, company_id=world.co["A"])
    add_contract(fk_db, sup, "DEMOHD03", -3, company_id=world.co["B"])
    add_license(fk_db, sup, 2, -13)
    add_license(fk_db, sup, 3, None)
    grant(world, "a1", supplier_license=("read",), contract=(("read",), "company"))
    c = client_as(world.actor("a1"))
    got = data(c.get("/api/processor-documents/due"))
    assert got["counts"] == {"soon": 1, "missing_date": 1, "renewing": 0, "expired": 1}
    assert [i["kind"] for i in got["items"]] == ["license", "contract", "license"]      # ngày tăng dần, ô trống cuối
    assert data(c.get("/api/processor-documents/due", params={"kind": "contract"}))["total"] == 1
    grant(world, "a2", supplier_license=("read",))
    only_license = data(client_as(world.actor("a2")).get("/api/processor-documents/due"))
    assert {i["kind"] for i in only_license["items"]} == {"license"} and only_license["sections"]["contract"] is False


# ── Vai trò mẫu (phase-01 mục 7) ────────────────────────────────────────────────
def test_seed_roles():
    from app.seed import _SYS_ENTITIES, ROLE_DESCRIPTIONS, STD_ROLES
    owner = STD_ROLES["processing_contract_owner"]["perms"]
    assert owner["contract"] == (["write"], "own") and "supplier_license" not in owner
    assert ROLE_DESCRIPTIONS["processing_contract_owner"]
    assert STD_ROLES["stock_coordinator"]["perms"]["supplier_license"] == (["read", "create", "write"], "all")
    assert STD_ROLES["stock_manager"]["perms"]["contract"] == (["read", "create"], "company")
    assert "supplier_license" in _SYS_ENTITIES
    assert not any("delete" in STD_ROLES[r]["perms"].get("contract", ([], ""))[0]
                   for r in ("stock_coordinator", "stock_manager", "processing_contract_owner"))
    assert SupplierLicense.__tablename__ == "tab_supplier_license"


# ── Script dữ liệu giả (phase-01 mục 9.2, K20) ─────────────────────────────────
def _demo_script():
    import importlib.util
    from pathlib import Path
    path = Path(__file__).resolve().parents[2] / "backend" / "scripts" / "seed_demo_processor_docs.py"
    if not path.exists():
        path = Path("/app/scripts/seed_demo_processor_docs.py")
    spec = importlib.util.spec_from_file_location("seed_demo_processor_docs", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("app_env,dev_mode,db_arg,db_name,ok,hint", [
    ("dev", False, "procurement_dev", "procurement_dev", True, ""),
    ("", True, "procurement_local", "procurement_local", True, ""),
    ("prod", True, "procurement_dev", "procurement_dev", False, "APP_ENV=dev"),
    ("", False, "procurement_local", "procurement_local", False, "DEV_MODE"),
    ("dev", False, None, "procurement_dev", False, "--db procurement_dev"),
    ("dev", False, "khac", "procurement_dev", False, "--db procurement_dev"),
    ("", True, "procurement", "procurement", False, "procurement_local"),
])
def test_k20_demo_script_whitelist(app_env, dev_mode, db_arg, db_name, ok, hint):
    reason = _demo_script().check_environment(app_env, dev_mode, db_arg, db_name)
    assert (reason is None) == ok and hint in (reason or "")


def test_k21_demo_load_twice_then_remove_keeps_referenced_supplier(fk_db, world):  # noqa: F811
    import json
    from pathlib import Path

    from app.modules.purchase_order.model import PurchaseOrder
    from app.modules.supplier.model import Supplier
    mod = _demo_script()
    root = Path(__file__).resolve().parents[2]
    candidates = [root / "doc/erp/san-xuat/du-lieu/hop-dong-giay-phep-gia-cong-demo.json"]
    src = next((p for p in candidates if p.exists()), None)
    if src is None:
        pytest.skip("không thấy tệp dữ liệu giả trong container (thư mục doc không được gắn)")
    payload = json.loads(src.read_text(encoding="utf-8"))
    first = mod.load(fk_db, payload, apply=True)
    assert (first["suppliers"], first["contracts"], first["licenses"]) == (4, 7, 8)
    again = mod.load(fk_db, payload, apply=True)
    assert (again["suppliers"], again["contracts"], again["licenses"]) == (0, 0, 0)
    old = fk_db.query(SupplierLicense).filter(SupplierLicense.license_no == "DEMO-ISO-0123").one()
    new = fk_db.query(SupplierLicense).filter(SupplierLicense.license_no == "DEMO-ISO-0456").one()
    assert new.replaces_id == old.id and old.is_active is False
    fk_db.add(PurchaseOrder(code="DEMOPO1", supplier_code="DEMOGCD"))
    fk_db.commit()
    gone = mod.remove(fk_db, payload, apply=True)
    assert gone["suppliers"] == 3 and any("DEMOGCD" in s for s in gone["skipped"])
    assert fk_db.query(Supplier).filter(Supplier.code.like("DEMO%")).count() == 1
    assert fk_db.query(SupplierLicense).count() == 0

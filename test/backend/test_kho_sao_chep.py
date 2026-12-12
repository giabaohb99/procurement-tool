"""bao-CR-810 — sao chép phiếu kho thành phiếu nháp mới; chép từ phiếu đã hủy thì ghi *thay cho phiếu nào*.

Việc 10 của tệp 05 (hủy rồi lập lại) dựa vào nút này; cách ERPNext làm là *Cancel and Amend*.
"""
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả

ALL = ("read", "create", "write", "delete", "approve", "cancel")


def _env(db, world):
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product, ProductBrand
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons

    kho = Warehouse(code="HL", name="Kho Hà Long", warehouse_type=2, uses_stock_ledger=True)
    chai = Product(code="CPT0001", name="Chai PET", unit="Cái")
    nap = Product(code="NAP0001", name="Nắp đỏ", unit="Cái")
    brand = ProductBrand(code="DEGO", name="DEGO", default_company_id=world.co["A"])
    db.add_all([kho, chai, nap, brand, Unit(code="DVT01", name="Cái")])
    ensure_stock_reasons(db)
    db.commit()
    reason = db.query(StockReason).filter(StockReason.code == "NHAP_KHAC").one()
    return kho, chai, nap, brand, reason


def _actors(world):
    maker = world.actor("a1")
    maker.grant("stock_doc", "company", actions=ALL)
    checker = world.actor("a2")
    checker.grant("stock_doc", "company", actions=ALL)
    return maker, checker


def _make(client, world, kho, chai, nap, brand, reason):
    res = client.post("/api/stock/docs", json={
        "doc_type": 1, "company_id": world.co["A"], "warehouse_id": kho.id, "reason_id": reason.id,
        "invoice_no": "HD-77", "note": "nhập bổ sung",
        "lines": [{"product_id": chai.id, "brand_id": brand.id, "qty": "100", "unit_cost": "2000", "note": "thùng móp"},
                  {"product_id": nap.id, "brand_id": brand.id, "qty": "50", "unit_cost": "300"}]})
    assert res.status_code == 201, res.text
    return res.json()["data"]


def test_sao_chep_ra_phieu_nhap_moi_cung_dong_ngay_hom_nay(db, world, client_as):
    from app.core.vn_time import vn_today

    kho, chai, nap, brand, reason = _env(db, world)
    maker, _ = _actors(world)
    client = client_as(maker)
    source = _make(client, world, kho, chai, nap, brand, reason)

    res = client.post(f"/api/stock/docs/{source['id']}/copy")

    assert res.status_code == 201, res.text
    copy = res.json()["data"]
    assert copy["id"] != source["id"] and copy["code"] == f"PN{copy['id']:05d}"
    assert (copy["status"], copy["doc_date"]) == (1, vn_today().isoformat())
    assert (copy["invoice_no"], copy["note"], copy["reason_id"]) == ("HD-77", "nhập bổ sung", reason.id)
    assert copy["replaces_doc_id"] is None and copy["replaces_doc_no"] == ""
    pairs = [(ln["product_id"], str(ln["qty"]), ln["note"]) for ln in copy["lines"]]
    assert [(p, float(q), n) for p, q, n in pairs] == [(chai.id, 100.0, "thùng móp"), (nap.id, 50.0, "")]
    assert {ln["id"] for ln in copy["lines"]}.isdisjoint({ln["id"] for ln in source["lines"]})   # dòng mới, không dùng chung


def test_sao_chep_phieu_da_huy_ghi_thay_cho_hai_chieu(db, world, client_as):
    kho, chai, nap, brand, reason = _env(db, world)
    maker, checker = _actors(world)
    source = _make(client_as(maker), world, kho, chai, nap, brand, reason)
    confirmed = client_as(checker).post(f"/api/stock/docs/{source['id']}/confirm", json={"acknowledged": True})
    assert confirmed.status_code == 200 and confirmed.json()["data"]["posted"], confirmed.text
    cancelled = client_as(checker).post(f"/api/stock/docs/{source['id']}/cancel", json={"reason": "sai giá"})
    assert cancelled.status_code == 200, cancelled.text

    copy = client_as(maker).post(f"/api/stock/docs/{source['id']}/copy").json()["data"]

    assert copy["replaces_doc_id"] == source["id"] and copy["replaces_doc_no"] == source["code"]
    origin = client_as(maker).get(f"/api/stock/docs/{source['id']}").json()["data"]
    assert origin["replaced_by_docs"] == [{"id": copy["id"], "doc_no": copy["code"]}]


def test_khong_sao_chep_phieu_huy(db, world, client_as):
    kho, chai, nap, brand, reason = _env(db, world)
    maker, checker = _actors(world)
    source = _make(client_as(maker), world, kho, chai, nap, brand, reason)
    client_as(checker).post(f"/api/stock/docs/{source['id']}/confirm", json={"acknowledged": True})
    client_as(checker).post(f"/api/stock/docs/{source['id']}/cancel", json={"reason": "sai"})
    reversal_id = client_as(maker).get(f"/api/stock/docs/{source['id']}").json()["data"]["reversed_by_doc_id"]

    res = client_as(maker).post(f"/api/stock/docs/{reversal_id}/copy")

    assert res.status_code == 400 and "phiếu hủy" in res.text


def test_sao_chep_can_quyen_tao_va_phieu_trong_pham_vi(db, world, client_as):
    from app.modules.stock.model import StockDoc

    kho, chai, nap, brand, reason = _env(db, world)
    maker, _ = _actors(world)
    source = _make(client_as(maker), world, kho, chai, nap, brand, reason)
    reader = world.actor("a3")
    reader.grant("stock_doc", "company", actions=("read",))
    outsider = world.actor("b1")
    outsider.grant("stock_doc", "company", actions=ALL)
    before = db.query(StockDoc).count()

    assert client_as(reader).post(f"/api/stock/docs/{source['id']}/copy").status_code == 403
    assert client_as(outsider).post(f"/api/stock/docs/{source['id']}/copy").status_code in (403, 404)
    assert db.query(StockDoc).count() == before

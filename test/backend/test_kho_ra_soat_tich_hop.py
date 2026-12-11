"""bao-CR-810 — bài kiểm canh từ lượt rà độc lập ngày 11/12/2026, phần tích hợp, quyền, đầu vào (bước L1 đến L3).

Mỗi bài từng ĐỎ trên mã trước khi sửa. Giữ lại để lỗi không quay lại.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401
from kho_factory import CHECKER, MAKER, build_stock_env, make_doc, receipt


def _call(client, method, url, **kw):
    try:
        res = getattr(client, method)(url, **kw)
        return res.status_code, res.text[:300]
    except Exception as exc:  # TestClient ném lỗi máy chủ ra ngoài
        return 500, f"{type(exc).__name__}: {exc}"[:300]


def _setup(db):
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product

    kho = Warehouse(code="HL", name="Kho Hà Long", warehouse_type=2, uses_stock_ledger=True)
    unit = Unit(code="DVT01", name="Cái")
    chai = Product(code="CPT0001", name="Chai PET", unit="Cái")
    db.add_all([kho, unit, chai])
    db.commit()
    return kho, unit, chai


def test_ref_line_cong_ty_khac_lo_gia(db):
    """Phiếu trả NCC của công ty A trỏ dòng nhập của công ty B: giá của B lộ qua xem trước."""
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDocLine

    env = build_stock_env(db)
    doc_b = receipt(env, 10, 7777, company_id=env.company_b.id)
    line_b = db.query(StockDocLine).filter(StockDocLine.doc_id == doc_b.id).one()
    receipt(env, 100, 1000)
    #  Lưu nháp đã chặn: dòng gốc phải thuộc phiếu của chính công ty này.
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as exc:
        make_doc(env, 2, "XUAT_TRA", [{"qty": "1", "ref_line_id": line_b.id}], source_type=5, source_code="SC1")
    assert "công ty này" in str(exc.value.detail)
    db.rollback()
    #  Dữ liệu cũ lọt qua (ghi thẳng): lúc xem trước, xác nhận vẫn bị chặn, không lộ giá.
    doc_a = make_doc(env, 2, "XUAT_TRA", [{"qty": "1"}], source_type=5, source_code="SC1")
    db.query(StockDocLine).filter(StockDocLine.doc_id == doc_a.id).update({"ref_line_id": line_b.id})
    db.commit()
    result = posting_service.preview_stock_doc(db, doc_a, CHECKER)
    out = str(result.as_dict(show_value=True))
    assert "7777" not in out and not result.posted and result.errors[0].rule == 18, out[:600]


@pytest.mark.parametrize("extra", [
    {"lines": [{"product_id": None, "entry_qty": "999999999999999.999", "entry_factor": "999999999999.999999"}]},
    {"requested_by": 2 ** 63},
    {"lines": [{"product_id": None, "owner_id": 2 ** 63}]},
])
def test_dau_vao_tran_so(db, world, client_as, extra):
    kho, _, chai = _setup(db)
    actor = world.actor("a1")
    actor.grant("stock_doc", "company", actions=("read", "create"))
    body = {"doc_type": 1, "company_id": world.co["A"], "warehouse_id": kho.id,
            "lines": [{"product_id": chai.id, "qty": "1"}]}
    for k, v in extra.items():
        if k == "lines":
            v = [{**line, "product_id": chai.id} for line in v]
        body[k] = v
    status, text = _call(client_as(actor), "post", "/api/stock/docs", json=body)
    assert status in (400, 422), (status, text)


def test_nhap_csv_ngung_kho_di_vong_luat(db, world, client_as):
    from app.modules.catalog.model import Warehouse

    kho, _, chai = _setup(db)
    maker = world.actor("a1")
    maker.grant("stock_doc", "company", actions=("read", "create"))
    assert client_as(maker).post("/api/stock/docs", json={
        "doc_type": 1, "company_id": world.co["A"], "warehouse_id": kho.id,
        "lines": [{"product_id": chai.id, "qty": "1"}]}).status_code == 201
    admin = world.actor("a2")
    admin.grant("warehouse", "all", actions=("read", "write", "import"))
    client = client_as(admin)
    res = client.patch(f"/api/warehouses/{kho.id}", json={"is_active": False})
    assert res.status_code == 400, res.text           # luật chặn đúng ở đường sửa
    csv_body = "Mã,Tên kho,Hành động\nHL,Kho Hà Long,ngừng\n".encode("utf-8")
    res = client.post("/api/warehouses/import/csv", files={"file": ("k.csv", csv_body, "text/csv")})
    db.expire_all()
    still_active = db.query(Warehouse).filter(Warehouse.id == kho.id).one().is_active
    assert still_active, f"CSV ngừng kho còn phiếu nháp: {res.status_code} {res.text[:200]}"


def test_stock_value_bo_qua_pham_vi_cong_ty(db, world, client_as):
    """Có `stock_value.read` chỉ công ty A, đọc được phiếu xuất công ty B: giá B có lộ không."""
    from app.modules.stock.model import StockDoc, StockDocLine

    kho, unit, chai = _setup(db)
    doc = StockDoc(code="PX2612-09999", doc_type=2, status=2, doc_date=__import__("datetime").date(2026, 12, 1),
                   company_id=world.co["B"], warehouse_id=kho.id, created_by=0, updated_by=0, doc_no="PX26-00001")
    db.add(doc)
    db.flush()
    db.add(StockDocLine(doc_id=doc.id, line_no=1, product_id=chai.id, product_code=chai.code, unit_id=unit.id,
                        qty=Decimal("1"), unit_cost=Decimal("5555"), amount=Decimal("5555"), created_by=0, updated_by=0))
    db.commit()
    actor = world.actor("a1")
    actor.grant("stock_doc", "all", actions=("read",))
    actor.grant("stock_value", "company", actions=("read",))
    res = client_as(actor).get(f"/api/stock/docs/{doc.id}")
    assert res.status_code == 200, res.text
    assert res.json()["data"]["lines"][0]["unit_cost"] is None, "giá phiếu công ty B hiện cho người chỉ có stock_value của A"


def test_pham_vi_own_tao_phieu_cong_ty_khac(db, world, client_as):
    kho, _, chai = _setup(db)
    actor = world.actor("a1")
    actor.grant("stock_doc", "own", actions=("read", "create"))
    res = client_as(actor).post("/api/stock/docs", json={
        "doc_type": 1, "company_id": world.co["B"], "warehouse_id": kho.id, "lines": [{"product_id": chai.id, "qty": "1"}]})
    assert res.status_code == 403, res.status_code

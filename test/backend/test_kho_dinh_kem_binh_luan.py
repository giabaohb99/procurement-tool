"""bao-CR-810 — khung chung của phiếu kho: tệp đính kèm (đầu phiếu và từng dòng), bình luận, xóa phiếu nháp gỡ tệp.

Phạm vi của cả ba đi theo `stock_doc` (công ty + người lập) qua `apply_scope`, không viết luật riêng.
"""
from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả

DOC_ACTIONS = ("read", "create", "write", "delete")


def _setup(db, world):
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product

    kho = Warehouse(code="HL", name="Kho Hà Long", warehouse_type=2, uses_stock_ledger=True)
    chai = Product(code="CPT0001", name="Chai PET", unit="Cái")
    db.add_all([kho, chai, Unit(code="DVT01", name="Cái")])
    db.commit()
    return kho, chai


def _make_doc(client, world, kho, chai, company="A"):
    res = client.post("/api/stock/docs", json={
        "doc_type": 1, "company_id": world.co[company], "warehouse_id": kho.id,
        "lines": [{"product_id": chai.id, "qty": "10"}, {"product_id": chai.id, "qty": "5"}]})
    assert res.status_code == 201, res.text
    return res.json()["data"]


def test_khai_du_o_bo_dang_ky_dinh_kem_va_binh_luan():
    from app.core.comment_registry import doc_model, policy
    from app.core.file_registry import FILE_POLICY
    from app.modules.stock.model import StockDoc

    assert FILE_POLICY["stock_doc"][0] == "stock_doc" and FILE_POLICY["stock_doc_line"][0] == "stock_doc"
    assert FILE_POLICY["stock_doc"][2] >= 50                    # sàn 50MB cho ô nhận PDF (CR-148)
    assert policy("stock_doc") == ("stock_doc", "Phiếu kho", "/inventory/docs")
    assert doc_model("stock_doc") is StockDoc


def test_tep_cua_dong_tra_ve_dung_phieu_cha(db, world, client_as):
    from app.core import attachment_scope as asc
    from app.modules.stock.model import StockDoc

    kho, chai = _setup(db, world)
    actor = world.actor("a1")
    actor.grant("stock_doc", "company", actions=DOC_ACTIONS)
    doc = _make_doc(client_as(actor), world, kho, chai)

    model, ids = asc.parent_records(db, "stock_doc_line", doc["lines"][1]["id"])
    assert (model, ids) == (StockDoc, [doc["id"]])
    assert asc.parent_records(db, "stock_doc", doc["id"]) == (StockDoc, [doc["id"]])


def test_tep_phieu_kho_ngoai_pham_vi_cong_ty_bi_chan(db, world, client_as):
    from fastapi import HTTPException

    from app.modules.attachment import controller as ac

    kho, chai = _setup(db, world)
    owner = world.actor("a1")
    owner.grant("stock_doc", "company", actions=DOC_ACTIONS)
    doc = _make_doc(client_as(owner), world, kho, chai, company="A")

    outsider = world.actor("b1")                               # người của công ty B, phạm vi công ty
    outsider.grant("stock_doc", "company", actions=DOC_ACTIONS)
    user = outsider.user

    try:
        ac._check(db, user, "stock_doc_line", "read", doc["lines"][0]["id"])
    except HTTPException as exc:
        assert exc.status_code in (403, 404)
    else:
        raise AssertionError("người ngoài phạm vi vẫn xem được tệp của dòng phiếu kho")


def test_binh_luan_tren_phieu_kho(db, world, client_as):
    kho, chai = _setup(db, world)
    actor = world.actor("a1")
    actor.grant("stock_doc", "company", actions=DOC_ACTIONS)
    client = client_as(actor)
    doc = _make_doc(client, world, kho, chai)

    res = client.post("/api/comments", json={"entity": "stock_doc", "entity_id": doc["id"], "body": "Hàng về thiếu 2 thùng"})
    assert res.status_code == 201, res.text
    listed = client.get("/api/comments", params={"entity": "stock_doc", "entity_id": doc["id"]})
    assert listed.status_code == 200, listed.text
    assert "Hàng về thiếu 2 thùng" in listed.text


def test_xoa_phieu_nhap_go_tep_cua_phieu_va_cua_dong(db, world, client_as):
    from app.modules.attachment.model import FileLink, StoredFile
    from app.modules.stock.model import StockDocLine

    kho, chai = _setup(db, world)
    actor = world.actor("a1")
    actor.grant("stock_doc", "company", actions=DOC_ACTIONS)
    client = client_as(actor)
    doc = _make_doc(client, world, kho, chai)
    keep = _make_doc(client, world, kho, chai)                  # phiếu khác: tệp của nó phải còn nguyên

    files = [StoredFile(filename=f"t{i}.pdf", file_key=f"k{i}") for i in range(4)]
    db.add_all(files)
    db.flush()
    db.add_all([
        FileLink(file_id=files[0].id, entity="stock_doc", entity_id=doc["id"]),
        FileLink(file_id=files[1].id, entity="stock_doc_line", entity_id=doc["lines"][0]["id"]),
        FileLink(file_id=files[2].id, entity="stock_doc_line", entity_id=doc["lines"][1]["id"]),
        FileLink(file_id=files[3].id, entity="stock_doc", entity_id=keep["id"]),
    ])
    db.commit()

    res = client.delete(f"/api/stock/docs/{doc['id']}")

    assert res.status_code == 200, res.text
    left = {(lk.entity, lk.entity_id) for lk in db.query(FileLink).all()}
    assert left == {("stock_doc", keep["id"])}
    assert db.query(StockDocLine).filter(StockDocLine.doc_id == doc["id"]).count() == 0


def _link(db, entity, entity_id, name="t.pdf"):
    from app.modules.attachment.model import FileLink, StoredFile

    stored = StoredFile(filename=name, file_key=f"k-{entity}-{entity_id}-{name}")
    db.add(stored)
    db.flush()
    db.add(FileLink(file_id=stored.id, entity=entity, entity_id=entity_id))
    db.commit()


def test_bo_dong_khoi_phieu_nhap_go_tep_cua_dong_do(db, world, client_as):
    #  Lượt rà 12/12/2026: bỏ dòng có tệp rồi lưu phiếu thì tệp của dòng nằm lại mãi, trỏ vào id không còn.
    from app.modules.attachment.model import FileLink

    kho, chai = _setup(db, world)
    actor = world.actor("a1")
    actor.grant("stock_doc", "company", actions=DOC_ACTIONS)
    client = client_as(actor)
    doc = _make_doc(client, world, kho, chai)
    first, second = doc["lines"]
    _link(db, "stock_doc_line", first["id"], "giu.pdf")
    _link(db, "stock_doc_line", second["id"], "bo.pdf")

    res = client.patch(f"/api/stock/docs/{doc['id']}", json={"lines": [{"id": first["id"], "product_id": chai.id, "qty": "10"}]})

    assert res.status_code == 200, res.text
    left = {(lk.entity, lk.entity_id) for lk in db.query(FileLink).all()}
    assert left == {("stock_doc_line", first["id"])}


def test_nguoi_ngoai_pham_vi_khong_gan_duoc_tep(db, world, client_as):
    from fastapi import HTTPException

    from app.modules.attachment import controller as ac

    kho, chai = _setup(db, world)
    owner = world.actor("a1")
    owner.grant("stock_doc", "company", actions=DOC_ACTIONS)
    doc = _make_doc(client_as(owner), world, kho, chai)
    other_company = world.actor("b1")
    other_company.grant("stock_doc", "company", actions=DOC_ACTIONS)
    own_only = world.actor("a2")                                # cùng công ty A, chỉ phiếu mình lập
    own_only.grant("stock_doc", "own", actions=DOC_ACTIONS)

    for actor in (other_company, own_only):
        for entity, entity_id in (("stock_doc", doc["id"]), ("stock_doc_line", doc["lines"][0]["id"])):
            try:
                ac._check(db, actor.user, entity, "manage", entity_id)
            except HTTPException as exc:
                assert exc.status_code in (403, 404)
            else:
                raise AssertionError(f"{entity} của phiếu người khác vẫn gắn tệp được")


def test_xoa_phieu_nhap_xoa_binh_luan_cua_phieu(db, world, client_as):
    from app.modules.comment.model import Comment

    kho, chai = _setup(db, world)
    actor = world.actor("a1")
    actor.grant("stock_doc", "company", actions=DOC_ACTIONS)
    client = client_as(actor)
    doc = _make_doc(client, world, kho, chai)
    keep = _make_doc(client, world, kho, chai)
    for target in (doc, keep):
        res = client.post("/api/comments", json={"entity": "stock_doc", "entity_id": target["id"], "body": "hỏi"})
        assert res.status_code == 201, res.text

    assert client.delete(f"/api/stock/docs/{doc['id']}").status_code == 200

    assert {(c.entity, c.entity_id) for c in db.query(Comment).all()} == {("stock_doc", keep["id"])}

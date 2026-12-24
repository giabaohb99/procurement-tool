"""duoc-CR-809 P1 đợt B: đường đổi trạng thái (C4, C5 phần P1) và thương hiệu hàng hóa (E8 phần thương hiệu) — (S) SQLite.

Phần *năm đường xóa mã đi qua bộ đếm, dây ảnh đi theo* (C1, E8 phần đơn vị / phân loại) thuộc đợt C, thêm vào tệp này.
"""
import openpyxl
import pytest

from app.core import reference_guard
from app.modules.attachment.model import FileLink
from app.modules.audit.model import AuditLog
from app.modules.import_tool import catalog_import, service as import_service
from app.modules.import_tool.model import ImportModule, ImportStatus
from app.modules.inventory.model import Inventory
from app.modules.product.model import Product, ProductBrand
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_brand, add_group, add_product, add_unit, fk_db  # noqa: F401
from test_san_pham_p1_dong_bo_cot_cr809 import _run

FULL = ("read", "create", "write", "delete")


def _client(world, client_as, actions=FULL):  # noqa: F811
    world.grant("a1", "product", "all", actions=actions)
    #  duoc-CR-816: đổi giá trị `legal_status` cần `legal_name.write` (tách khỏi `product.write`); ca thiếu khóa ở test_san_pham_p6_trang_thai_phap_ly_cr816.
    world.grant("a1", "legal_name", "all", actions=("read", "write"))
    return client_as(world.actor("a1"))


def _status(c, pid, **body):
    return c.post(f"/api/products/{pid}/status", json=body)


def _audit(db, pid):
    return db.query(AuditLog).filter_by(entity="product", entity_id=pid, action="product_status").all()


# ── Đường đổi trạng thái (C4) ───────────────────────────────────────────────────
@pytest.mark.parametrize("field,value", [("biz_status", 3), ("design_status", 5), ("design_status", 6), ("legal_status", 1)])
def test_worse_status_requires_note(db, world, client_as, field, value):  # noqa: F811
    c = _client(world, client_as)
    p = add_product(db, "P")
    res = _status(c, p.id, **{field: value})
    assert res.status_code == 400 and "ghi chú" in res.json()["error"]["message"]
    assert _status(c, p.id, **{field: value, "note": "   "}).status_code == 400          # chỉ khoảng trắng cũng không
    assert db.query(AuditLog).filter_by(action="product_status").count() == 0
    res = _status(c, p.id, **{field: value, "note": "Hết hàng"})
    assert res.status_code == 200, res.text
    assert res.json()["data"][field] == value
    logs = _audit(db, p.id)
    assert len(logs) == 1 and "Hết hàng" in logs[0].message


def test_stopping_sets_inactive_and_restoring_needs_no_note(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    p = add_product(db, "P")
    data = _status(c, p.id, biz_status=3, note="Ngưng bán").json()["data"]
    assert (data["biz_status"], data["is_active"], data["biz_status_label"]) == (3, False, "Ngưng")
    data = _status(c, p.id, biz_status=1).json()["data"]                       # tốt hơn: không cần ghi chú
    assert (data["biz_status"], data["is_active"]) == (1, True)
    assert _status(c, p.id, biz_status=2).status_code == 400                   # duoc-CR-881: tạm ngưng cũng cần lý do
    data = _status(c, p.id, biz_status=2, note="Chờ đổi mẫu").json()["data"]
    assert (data["biz_status"], data["is_active"]) == (2, True)


def test_better_design_and_legal_need_no_note_and_legal_hand_set(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    p = add_product(db, "P")
    data = _status(c, p.id, design_status=3, legal_status=2).json()["data"]
    assert (data["design_status"], data["legal_status"], data["legal_status_label"]) == (3, 2, "Đủ")
    assert _status(c, p.id, legal_status=1, note="Thiếu giấy kiểm nghiệm").status_code == 200   # C5: chuyển tay 1 rồi 2
    assert _status(c, p.id, legal_status=2).json()["data"]["legal_status"] == 2


def test_status_endpoint_validation_and_permissions(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    p = add_product(db, "P")
    assert _status(c, p.id).status_code == 400                                  # không gửi trạng thái nào
    assert _status(c, p.id, biz_status=9).status_code == 422
    assert _status(c, p.id, design_status=7).status_code == 422
    assert _status(c, 999999, biz_status=1).status_code == 404
    assert _status(c, p.id, biz_status=1).json()["message"] == "Không có gì thay đổi"       # cùng giá trị: không ghi nhật ký
    assert _audit(db, p.id) == []
    world.grant("a2", "product", "all", actions=("read",))
    assert _status(client_as(world.actor("a2")), p.id, biz_status=2).status_code == 403


def test_patch_cannot_set_the_three_status_columns_but_is_active_still_syncs(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    p = add_product(db, "P")
    res = c.patch(f"/api/products/{p.id}", json={"biz_status": 3, "design_status": 5, "legal_status": 1, "name": "Mới"})
    assert res.status_code == 200
    data = res.json()["data"]
    assert (data["biz_status"], data["design_status"], data["legal_status"], data["name"]) == (1, 0, 0, "Mới")
    res = c.patch(f"/api/products/{p.id}", json={"is_active": False})          # đường cũ: không ghi chú vẫn lưu
    assert res.status_code == 200 and res.json()["data"]["biz_status"] == 3


def test_patch_and_create_use_sync_end_to_end(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    c = _client(world, client_as)
    u = add_unit(db, "Kg")
    res = c.post("/api/products", json={"code": "NEW", "name": "Mã mới", "unit": "kg", "item_role": 1})   # bao-CR-810: loại mã bắt buộc
    assert res.status_code == 201, res.text
    data = res.json()["data"]
    assert (data["stock_unit_id"], data["unit"]) == (u.id, "Kg")
    res = c.patch(f"/api/products/{data['id']}", json={"stock_unit_id": None})
    assert res.status_code == 200 and res.json()["data"]["unit"] == ""
    res = c.patch(f"/api/products/{data['id']}", json={"brand_id": 999})
    assert res.status_code == 400 and "thương hiệu" in res.json()["error"]["message"]
    res = c.patch(f"/api/products/{data['id']}", json={"item_role": 9})
    assert res.status_code == 422


# ── Thương hiệu hàng hóa ────────────────────────────────────────────────────────
def test_product_brand_crud_and_permissions(db, world, client_as):  # noqa: F811
    c = _client(world, client_as)
    res = c.post("/api/product-brands", json={"code": "IDA", "name": "IDA", "order_dept_code": "ID"})
    assert res.status_code == 201, res.text
    bid = res.json()["data"]["id"]
    assert c.post("/api/product-brands", json={"code": "IDA", "name": "Khác"}).status_code == 400
    assert c.post("/api/product-brands", json={"code": "X" * 26, "name": "Dài"}).status_code == 422
    assert c.get("/api/product-brands").json()["data"]["total"] == 1
    assert c.patch(f"/api/product-brands/{bid}", json={"name": "IDA Việt"}).json()["data"]["name"] == "IDA Việt"
    assert c.get("/api/product-brands/export/csv").status_code in (404, 405)    # không mở CSV
    assert c.delete(f"/api/product-brands/{bid}").status_code == 200
    world.grant("a2", "product", "all", actions=("read",))
    assert client_as(world.actor("a2")).post("/api/product-brands", json={"code": "Z", "name": "Z"}).status_code == 403
    world.grant("a3", "brand", "all", actions=FULL)                              # khóa `brand` là của bộ phận đặt hàng, không gác ở đây
    assert client_as(world.actor("a3")).get("/api/product-brands").status_code == 403


def test_delete_brand_with_products_counts_by_product_brand_registry(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    c = _client(world, client_as)
    brand = add_brand(db)
    add_product(db, "P1", brand_id=brand.id)
    add_product(db, "P2", brand_id=brand.id)
    res = c.delete(f"/api/product-brands/{brand.id}")
    msg = res.json()["error"]["message"]
    assert res.status_code == 400 and "Thương hiệu hàng hóa" in msg and "2 mã sản phẩm" in msg
    assert db.query(ProductBrand).count() == 1


def test_delete_brand_foreign_key_slipping_past_guard_is_still_400(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    c = _client(world, client_as)
    brand = add_brand(db)
    add_product(db, "P1", brand_id=brand.id)
    saved = reference_guard._REGISTRY.pop("product_brand")                     # gỡ tạm đăng ký: chỉ còn khóa ngoài của DB
    try:
        res = c.delete(f"/api/product-brands/{brand.id}")
    finally:
        reference_guard._REGISTRY["product_brand"] = saved
    assert res.status_code == 400 and "được dùng ở nơi khác" in res.json()["error"]["message"]
    db.rollback()
    assert db.query(ProductBrand).count() == 1


def test_brand_registry_is_its_own_entity_not_product():
    assert reference_guard.registered("product_brand")
    assert not reference_guard.registered("product") or all(
        r.column != "brand_id" for r in reference_guard._REGISTRY.get("product", []))


def test_api_docs_describe_brands_as_goods_brands_not_products():
    from app.main import app
    paths = app.openapi()["paths"]
    for method in ("get", "post"):
        text = (paths["/api/product-brands"][method].get("description", "") + paths["/api/product-brands"][method].get("summary", "")).lower()
        assert "thương hiệu hàng hóa" in text and "sản phẩm" not in text
    status = paths["/api/products/{pid}/status"]["post"]
    assert "trạng thái" in status["description"].lower()


# ── Năm đường xóa mã: bộ đếm chứng từ + dây ảnh đi theo (C1 phần P1, đợt C) ───────────────
def _link(db, pid):
    db.add(FileLink(file_id=1, entity="product", entity_id=pid, created_by=1, updated_by=1))
    db.commit()


def _links(db, pid):
    return db.query(FileLink).filter_by(entity="product", entity_id=pid).count()


def _use(db, code):
    """Cho mã một dòng tồn kho = có chứng từ tham chiếu."""
    db.add(Inventory(product_code=code, warehouse_code="K1", qty=1))
    db.commit()


def _wb(rows, delete=False):
    """Tệp Excel danh mục sản phẩm; `delete` thêm cột Hành động = __/delete/__ cho mọi dòng."""
    adapter = catalog_import.ADAPTERS[ImportModule.PRODUCT]
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = adapter["sheet"]
    fields = adapter["fields"]
    for i, f in enumerate(fields, start=1):
        ws.cell(row=1, column=i, value=f["header"])
    if delete:
        ws.cell(row=1, column=len(fields) + 1, value="Hành động")
    for ri, row in enumerate(rows, start=2):
        for i, f in enumerate(fields, start=1):
            if f["attr"] in row:
                ws.cell(row=ri, column=i, value=row[f["attr"]])
        if delete:
            ws.cell(row=ri, column=len(fields) + 1, value=catalog_import.DELETE_SENTINEL)
    return wb


def _csv(c, text):
    return c.post("/api/products/import/csv", files={"file": ("p.csv", text.encode("utf-8"), "text/csv")})


def test_delete_button_removes_image_links_with_the_code(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    c = _client(world, client_as)
    p = add_product(db, "ONLYIMG")
    _link(db, p.id)
    assert c.delete(f"/api/products/{p.id}").status_code == 200
    assert db.query(Product).filter_by(code="ONLYIMG").count() == 0 and _links(db, p.id) == 0


def test_delete_button_blocked_by_document_keeps_links(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    c = _client(world, client_as)
    p = add_product(db, "USED")
    _link(db, p.id)
    _use(db, "USED")
    res = c.delete(f"/api/products/{p.id}")
    assert res.status_code == 400 and "đang được dùng" in res.json()["error"]["message"]
    assert db.query(Product).filter_by(code="USED").count() == 1 and _links(db, p.id) == 1


def test_bulk_delete_removes_links_and_is_all_or_nothing(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    c = _client(world, client_as)
    a, b, used = add_product(db, "BA"), add_product(db, "BB"), add_product(db, "BUSED")
    for p in (a, b, used):
        _link(db, p.id)
    _use(db, "BUSED")
    assert c.delete(f"/api/products?ids={a.id},{used.id}").status_code == 400    # có một mã đang dùng: không xóa dòng nào
    assert db.query(Product).count() == 3 and _links(db, a.id) == 1
    assert c.delete(f"/api/products?ids={a.id},{b.id}").status_code == 200
    assert db.query(Product).filter(Product.code.in_(["BA", "BB"])).count() == 0
    assert _links(db, a.id) == 0 and _links(db, b.id) == 0 and _links(db, used.id) == 1


def test_csv_delete_row_removes_links_or_demotes_used_code(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    c = _client(world, client_as, FULL + ("import",))
    free, used = add_product(db, "CFREE"), add_product(db, "CUSED")
    free_id = free.id
    for p in (free, used):
        _link(db, p.id)
    _use(db, "CUSED")
    res = _csv(c, "Mã VTBB/NL,Tên VTBB/NL,Hành động\nCFREE,Tự do,xóa\nCUSED,Đã dùng,xóa\n")
    assert res.status_code == 200, res.text
    assert db.query(Product).filter_by(code="CFREE").count() == 0 and _links(db, free_id) == 0
    kept = db.query(Product).filter_by(code="CUSED").one()
    assert kept.is_active is False and kept.biz_status == 3 and _links(db, kept.id) == 1   # mã có chứng từ chỉ hạ xuống ngưng


def test_csv_without_action_column_keeps_stopped_code_stopped(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    c = _client(world, client_as, FULL + ("import",))
    add_product(db, "STOPPED", name="Cũ", is_active=False)
    assert _csv(c, "Mã VTBB/NL,Tên VTBB/NL\nSTOPPED,Tên mới\n").status_code == 200
    got = db.query(Product).filter_by(code="STOPPED").one()
    assert got.name == "Tên mới" and got.is_active is False and got.biz_status == 3
    # có cột Hành động mà ô trống: vẫn nghĩa là đang dùng như trước
    assert _csv(c, "Mã VTBB/NL,Tên VTBB/NL,Hành động\nSTOPPED,Tên mới,\n").status_code == 200
    db.refresh(got)
    assert got.is_active is True


def test_excel_delete_row_goes_through_counter_and_removes_links(fk_db):
    db = fk_db
    free, used = add_product(db, "XFREE"), add_product(db, "XUSED")
    free_id = free.id
    for p in (free, used):
        _link(db, p.id)
    _use(db, "XUSED")
    b, logs = _run(db, _wb([{"code": "XFREE"}, {"code": "XUSED"}], delete=True))
    assert b.status == ImportStatus.DONE and b.deleted_count == 1
    assert db.query(Product).filter_by(code="XFREE").count() == 0 and _links(db, free_id) == 0
    blocked = [lg for lg in logs if lg.category == "delete_blocked"]
    assert len(blocked) == 1 and "đang được dùng" in blocked[0].message
    assert db.query(Product).filter_by(code="XUSED").count() == 1 and _links(db, used.id) == 1


def test_revert_batch_removes_links_of_codes_it_created(fk_db):
    db = fk_db
    b, _ = _run(db, _wb([{"code": "RNEW", "name": "Mới do lô"}]))
    created = db.query(Product).filter_by(code="RNEW").one()
    _link(db, created.id)
    res = import_service.revert_batch(db, b, 1)
    assert res["ok"] is True, res
    assert db.query(Product).filter_by(code="RNEW").count() == 0 and _links(db, created.id) == 0


def test_revert_batch_refused_whole_when_created_code_got_documents(fk_db):
    db = fk_db
    b, _ = _run(db, _wb([{"code": "RA", "name": "A"}, {"code": "RB", "name": "B"}]))
    _use(db, "RB")
    res = import_service.revert_batch(db, b, 1)
    assert res["ok"] is False and any(p.startswith("RB:") for p in res["problems"]) and "RB" in res["message"]
    assert db.query(Product).filter(Product.code.in_(["RA", "RB"])).count() == 2     # từ chối CẢ LƯỢT, RA cũng còn
    assert db.get(type(b), b.id).status == ImportStatus.DONE


# ── Xóa danh mục vướng khóa ngoài (E8 phần đơn vị, phân loại) ─────────────────────────────
@pytest.mark.parametrize("kind", ["unit", "group"])
def test_delete_unit_or_group_with_codes_pointing_by_id_is_400_with_places(fk_db, world, client_as, kind):  # noqa: F811
    db = fk_db
    world.grant("a1", "unit", "all", actions=FULL)
    world.grant("a1", "item_group", "all", actions=FULL)
    c = client_as(world.actor("a1"))
    if kind == "unit":
        row = add_unit(db, "Kg")
        add_product(db, "P1", stock_unit_id=row.id)
        url = f"/api/units/{row.id}"
    else:
        row = add_group(db, "Thùng", code="THU")
        add_product(db, "P1", item_group_id=row.id)
        url = f"/api/item-groups/{row.id}"
    res = c.delete(url)
    msg = res.json()["error"]["message"]
    assert res.status_code == 400 and "đang được dùng ở 1 chỗ" in msg and "1 sản phẩm" in msg, msg
    # mã trỏ bằng id mà chữ lệch tên (đường cũ chỉ đếm theo chữ): bộ đếm vẫn bắt được, một dòng chỉ đếm một lần
    db.query(Product).filter_by(code="P1").update({"unit": "lệch", "item_group": "lệch"})
    db.commit()
    assert c.delete(url).status_code == 400


@pytest.mark.parametrize("kind", ["unit", "group"])
def test_delete_unit_or_group_foreign_key_slipping_past_guard_is_400_not_500(fk_db, world, client_as, kind):  # noqa: F811
    db = fk_db
    world.grant("a1", "unit", "all", actions=FULL)
    world.grant("a1", "item_group", "all", actions=FULL)
    c = client_as(world.actor("a1"))
    if kind == "unit":
        row = add_unit(db, "Kg")
        add_product(db, "P1", stock_unit_id=row.id)
        url, entity = f"/api/units/{row.id}", "unit"
    else:
        row = add_group(db, "Thùng", code="THU")
        add_product(db, "P1", item_group_id=row.id)
        url, entity = f"/api/item-groups/{row.id}", "item_group"
    saved = reference_guard._REGISTRY.pop(entity)
    try:
        res = c.delete(url)
    finally:
        reference_guard._REGISTRY[entity] = saved
    assert res.status_code == 400 and "được dùng ở nơi khác" in res.json()["error"]["message"]
    db.rollback()
    assert db.query(type(row)).filter_by(id=row.id).count() == 1


# ── Hoàn tác lô Đơn vị tính / Phân loại khi đã có mã trỏ tới (rà mã 3.1: trước đây IntegrityError -> 500) ──
def _catalog_wb(module, rows):
    adapter = catalog_import.ADAPTERS[module]
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = adapter["sheet"]
    for i, f in enumerate(adapter["fields"], start=1):
        ws.cell(row=1, column=i, value=f["header"])
    for r, (code, name) in enumerate(rows, start=2):
        ws.cell(row=r, column=1, value=code)
        ws.cell(row=r, column=2, value=name)
    return wb


@pytest.mark.parametrize("module,model,field,make", [
    (ImportModule.UNIT, "Unit", "unit", {"unit": "Bao tải"}),
    (ImportModule.ITEM_GROUP, "ItemGroup", "item_group", {"item_group": "Bao tải"}),
])
def test_revert_catalog_batch_refused_when_code_points_to_created_row(fk_db, module, model, field, make):
    from app.modules.catalog import model as catalog_model

    db = fk_db
    b, _ = _run(db, _catalog_wb(module, [("BAO2", "Bao tải"), ("KHAC", "Dòng tự do")]), module)
    entity = getattr(catalog_model, model)
    assert b.created_count == 2
    add_product(db, "PX", **make)                       # bộ đồng bộ gắn id theo tên của dòng do lô tạo
    res = import_service.revert_batch(db, b, 1)         # trước đây: IntegrityError (500)
    assert res["ok"] is False and any(p.startswith("Bao tải:") for p in res["problems"]), res
    assert db.query(entity).filter(entity.code.in_(["BAO2", "KHAC"])).count() == 2      # từ chối CẢ LƯỢT
    assert db.get(type(b), b.id).status == ImportStatus.DONE


def test_revert_catalog_batch_ok_when_nothing_points_to_created_rows(fk_db):
    from app.modules.catalog.model import Unit

    db = fk_db
    b, _ = _run(db, _catalog_wb(ImportModule.UNIT, [("BAO2", "Bao tải")]), ImportModule.UNIT)
    res = import_service.revert_batch(db, b, 1)
    assert res["ok"] is True and db.query(Unit).filter_by(code="BAO2").count() == 0


# ── Nhập CSV: dòng vi phạm luật bộ đồng bộ chỉ bị từ chối riêng, như Excel (rà mã gợi ý 4.3) ──────────────
def test_csv_row_rejected_by_sync_does_not_fail_whole_file(fk_db, world, client_as):  # noqa: F811
    db = fk_db
    c = _client(world, client_as, FULL + ("import",))
    kg, cai = add_unit(db, "Kg"), add_unit(db, "Cái")
    add_product(db, "HASSTOCK", name="Có tồn", stock_unit_id=kg.id)
    _use(db, "HASSTOCK")
    add_product(db, "OKROW", name="Cũ")
    csv_text = ("Mã VTBB/NL,Tên VTBB/NL,ĐVT\n"
                "OKROW,Tên mới,Cái\n"
                "HASSTOCK,Có tồn,Cái\n"           # đổi đơn vị tồn của mã có tồn: bị từ chối
                "NEWROW,Mã mới,Kg\n")
    res = _csv(c, csv_text)
    assert res.status_code == 200, res.text
    msg = res.json()["message"]
    assert "Thêm 1" in msg and "cập nhật 1" in msg and "Từ chối 1 dòng" in msg and "HASSTOCK" in msg, msg
    assert db.query(Product).filter_by(code="OKROW").one().name == "Tên mới"
    assert db.query(Product).filter_by(code="NEWROW").one().stock_unit_id == kg.id
    kept = db.query(Product).filter_by(code="HASSTOCK").one()
    assert kept.unit == "Kg" and kept.stock_unit_id == kg.id      # dòng bị từ chối không ghi gì
    assert cai.id != kept.stock_unit_id


def test_csv_clean_file_message_has_no_rejection_part(fk_db, world, client_as):  # noqa: F811
    c = _client(world, client_as, FULL + ("import",))
    res = _csv(c, "Mã VTBB/NL,Tên VTBB/NL\nNEW1,Mã mới\n")
    assert res.status_code == 200 and "Từ chối" not in res.json()["message"]

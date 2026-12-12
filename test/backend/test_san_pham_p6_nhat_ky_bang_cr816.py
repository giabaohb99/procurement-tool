"""duoc-CR-816 P6 (F7, F8): bộ theo dõi thay đổi thật sự ghi thêm / sửa / xóa của 13 bảng sản phẩm, cột mới của `tab_product`, `tab_supplier`, dòng con theo đầu
phiếu, và lưu lại y nguyên một bản định mức chỉ đổi đúng MỘT ô — (S) SQLite. Ngoài phạm vi (ghi rõ): đường script, nhập liệu gộp
(`actor_kind = 3`) đi qua dòng gộp. Dữ liệu GIẢ."""
import uuid

import pytest
from sqlalchemy.orm import sessionmaker

from app.core.logging_codes import ACTOR_KIND_USER, CHANGE_OP_ADD, CHANGE_OP_DELETE, CHANGE_OP_UPDATE
from app.core.request_context import RequestContext, reset_context, set_context
from app.modules.bom import header_service, line_service
from app.modules.bom.model import BomLine
from app.modules.legal_name import record_service
from app.modules.legal_name.model import LegalRecordParty, LegalRecordScope
from app.modules.product.model import ProductBrand
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue, ItemGroupAttribute
from app.modules.product_supplier_code.model import ProductSupplierCode
from san_pham_p1_factory_cr809 import add_group, add_product, fk_db  # noqa: F401
from san_pham_p3_factory_cr812 import add_doc, add_name, add_record, add_supplier
from san_pham_p4_factory_cr814 import RAW, add_units, line, make_bom, make_products


@pytest.fixture
def ctx(db, monkeypatch):
    Session = sessionmaker(bind=db.get_bind(), autoflush=False, autocommit=False, future=True)
    monkeypatch.setattr("app.core.database.SessionLocal", Session)
    context = RequestContext(request_id=uuid.uuid4().bytes, user_id=7, actor_kind=ACTOR_KIND_USER)
    token = set_context(context)
    try:
        yield context
    finally:
        reset_context(token)


def _rows(ctx, table, op=None):
    return [e for e in ctx.changes if e.committed and e.table_name == table and (op is None or e.op == op)]


def _cycle(db, ctx, table, row, field, value):
    """Thêm, sửa MỘT cột, xóa: mỗi bước một dòng đúng loại, giá trị cũ mới thật."""
    db.add(row)
    db.commit()
    adds = _rows(ctx, table, CHANGE_OP_ADD)
    assert [e.row_id for e in adds] == [row.id], table
    ctx.changes.clear()
    old = getattr(row, field)
    setattr(row, field, value)
    db.commit()
    upd = _rows(ctx, table, CHANGE_OP_UPDATE)
    assert [(e.field, e.before_value, e.after_value) for e in upd if e.field == field] == [(field, str(old), str(value))], table
    ctx.changes.clear()
    rid = row.id
    db.delete(row)
    db.commit()
    assert [e.row_id for e in _rows(ctx, table, CHANGE_OP_DELETE)] == [rid], table
    ctx.changes.clear()


def test_catalog_tables_record_add_update_delete(fk_db, ctx):  # noqa: F811
    db = fk_db
    group = add_group(db, "Nhóm giả 9")
    p = add_product(db, "HH9036")
    sup = add_supplier(db, "NGC9001", "Nơi gia công giả", is_processor=True)
    attr = Attribute(code="co_chai_9", name="Cỡ chai giả", name_key="co chai gia", data_type=1)
    db.add(attr)
    db.commit()
    ctx.changes.clear()
    _cycle(db, ctx, "tab_product_brand", ProductBrand(code="TH9", name="Thương hiệu giả"), "name", "Thương hiệu giả 2")
    _cycle(db, ctx, "tab_attribute", Attribute(code="mau_9", name="Màu giả", name_key="mau gia", data_type=1), "name", "Màu giả 2")
    _cycle(db, ctx, "tab_attribute_option", AttributeOption(attribute_id=attr.id, code="do", label="Đỏ giả", label_key="do gia"), "label", "Đỏ giả 2")
    _cycle(db, ctx, "tab_attribute_value", AttributeValue(source_type=1, source_id=p.id, attribute_id=attr.id, value_text="a"), "value_text", "b")
    _cycle(db, ctx, "tab_item_group_attribute", ItemGroupAttribute(item_group_id=group.id, attribute_id=attr.id), "sort_order", 5)
    _cycle(db, ctx, "tab_product_supplier_code", ProductSupplierCode(product_id=p.id, supplier_id=sup.id, supplier_item_code="A-001"),
           "supplier_item_name", "Tên bên họ giả")


def test_legal_tables_record_add_update_delete(fk_db, ctx):  # noqa: F811
    db = fk_db
    sup = add_supplier(db, "NGC9001", "Nơi gia công giả", is_processor=True)
    name = add_name(db, "Tên pháp lý giả 01")
    rec = add_record(db, name.id, 1)
    ctx.changes.clear()
    _cycle(db, ctx, "tab_legal_record_party", LegalRecordParty(legal_record_id=rec.id, party_role=9, party_name="Bên giả"), "party_role", 1)
    _cycle(db, ctx, "tab_legal_record_scope", LegalRecordScope(legal_record_id=rec.id, supplier_id=sup.id, relation_type=1), "relation_type", 2)
    doc = add_doc(db, rec.id, 2)
    ctx.changes.clear()
    doc.doc_type = 3
    db.commit()
    assert [(e.field, e.before_value, e.after_value) for e in _rows(ctx, "tab_legal_document", CHANGE_OP_UPDATE)] == [("doc_type", "2", "3")]
    ctx.changes.clear()
    rec.record_no = 2
    db.commit()
    assert [e.field for e in _rows(ctx, "tab_legal_record", CHANGE_OP_UPDATE)] == ["record_no"]
    ctx.changes.clear()
    name.name = "Tên pháp lý giả 02"
    db.commit()
    assert "name" in [e.field for e in _rows(ctx, "tab_legal_name", CHANGE_OP_UPDATE)]


def test_new_columns_of_three_old_tables_are_tracked(fk_db, ctx):  # noqa: F811
    db = fk_db
    p = add_product(db, "HH9036")
    sup = add_supplier(db, "NGC9001", "Nơi gia công giả")
    ctx.changes.clear()
    p.legal_status = 2
    sup.is_processor = True
    db.commit()
    assert [(e.field, e.after_value) for e in _rows(ctx, "tab_product", CHANGE_OP_UPDATE) if e.field == "legal_status"] == [("legal_status", "2")]
    assert [(e.field, e.after_value) for e in _rows(ctx, "tab_supplier", CHANGE_OP_UPDATE) if e.field == "is_processor"] == [("is_processor", "True")]


# ── Dòng con theo đầu phiếu (F7) và đúng một ô (F8) ─────────────────────────────
def _draft_bom(db, lines=3):
    u = add_units(db)
    p = make_products(db, u)
    comps = [p.nlt1, p.nlt2, p.ppt][:lines]
    bom = make_bom(db, p.btpr, [line(c, "1", u.kg, RAW) for c in comps], base_qty=100, base_unit=u.kg, activate=False)
    return u, p, bom


def test_deleting_a_draft_bom_records_one_delete_per_line(fk_db, ctx):  # noqa: F811
    db = fk_db
    _u, _p, bom = _draft_bom(db)
    line_ids = sorted(r.id for r in db.query(BomLine).filter_by(bom_id=bom.id))
    ctx.changes.clear()
    header_service.delete_draft(db, bom.id, 7)
    assert sorted(e.row_id for e in _rows(ctx, "tab_bom_line", CHANGE_OP_DELETE)) == line_ids and len(line_ids) == 3
    assert [e.row_id for e in _rows(ctx, "tab_bom", CHANGE_OP_DELETE)] == [bom.id]
    assert all(e.snapshot.get("bom_id") == str(bom.id) for e in _rows(ctx, "tab_bom_line", CHANGE_OP_DELETE))   # khóa cha còn nguyên trong chụp


def test_deleting_a_legal_record_records_children_with_their_parent_key(fk_db, ctx):  # noqa: F811
    db = fk_db
    sup = add_supplier(db, "NGC9001", "Nơi gia công giả")
    rec = add_record(db, add_name(db, "Tên pháp lý giả 01").id, 1)
    add_doc(db, rec.id, 2)
    db.add_all([LegalRecordParty(legal_record_id=rec.id, party_name="Bên giả"), LegalRecordScope(legal_record_id=rec.id, supplier_id=sup.id)])
    db.commit()
    ctx.changes.clear()
    record_service.delete_record(db, rec.id, 7)
    for table in ("tab_legal_document", "tab_legal_record_party", "tab_legal_record_scope"):
        dels = _rows(ctx, table, CHANGE_OP_DELETE)
        assert len(dels) == 1 and dels[0].snapshot["legal_record_id"] == str(rec.id), table


def test_saving_five_lines_with_one_changed_quantity_records_exactly_one_update(fk_db, ctx):  # noqa: F811
    db = fk_db
    u = add_units(db)
    p = make_products(db, u)
    parts = [p.nlt1, p.nlt2, p.ppt, p.cht, p.nap]
    bom = make_bom(db, p.btpr, [line(c, "1", u.kg, RAW) for c in parts], base_qty=100, base_unit=u.kg, activate=False)
    rows = db.query(BomLine).filter_by(bom_id=bom.id).order_by(BomLine.line_no, BomLine.id).all()
    items = [line(r.component_id, "1", u.kg, RAW, id=r.id) for r in rows]
    items[2] = line(rows[2].component_id, "2.5", u.kg, RAW, id=rows[2].id)
    ctx.changes.clear()
    line_service.save_lines(db, bom.id, items, 7)
    ups = _rows(ctx, "tab_bom_line")
    #  Đúng MỘT dòng định mức đổi (dòng 3) và chỉ ô `qty` (kèm `updated_by` của AuditMixin, cột người sửa luôn được ghi); bốn dòng kia không có dòng nào.
    assert {e.row_id for e in ups} == {rows[2].id} and {e.op for e in ups} == {CHANGE_OP_UPDATE}
    assert sorted(e.field for e in ups) == ["qty", "updated_by"]

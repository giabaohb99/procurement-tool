"""Plan Sản xuất điều 61 (bảng rà soát kiểu ô và quyền, A1 chốt 29/12), phần máy chủ của Agent 3:

- L18: kho của lần nhập chỉ nhận kho đúng chỗ (kho nơi gia công / kho công ty của đơn), khác thì lỗi theo ô.
- L20: ngày sản xuất, ngày hóa đơn sau hôm nay; ngày Lab phản hồi trước ngày gửi: nhắc, không chặn.
- L22: đơn giá gia công xét phạm vi công ty của khóa giá; đơn đã đóng, đã hủy thì không sửa.
- L15: ô công ty, đơn vị, mã định mức trong bảy khối có `lookup`, đường gợi ý, chữ ngoài danh mục chỉ nhắc.
- L16: hai ngày đủ của khối Nguyên liệu, Vật tư bao bì sửa được sau khi khối đã duyệt, chỉ người được giao nhánh, có lịch sử.

Dữ liệu giả, không tên khách, không giá thật.
"""
from datetime import timedelta
from decimal import Decimal as D
from types import SimpleNamespace

import pytest

from app.modules.audit.model import AuditLog
from app.modules.production import receipt_service
from app.modules.production.common import FieldErrors
from app.modules.production.dept_seed import ensure_production_depts
from app.modules.production.model import ProductionOrder, ProductionOrderLine, ProductionReceipt
from app.modules.production.schema import ReceiptBatchIn
from san_xuat_factory import ORDER_URL, client_as, data, field_errors, sx  # noqa: F401, F811
from test_don_hang_san_xuat_lat_c import _approved_request, _create_order, _order, _parallel_order_flow
from test_dong_bo_lan_nhap_san_xuat_lat_d import build_world

USER = SimpleNamespace(id=1, employee_id=0)


def _batch(w, **body):
    w.db.expire_all()
    order = w.db.get(ProductionOrder, w.order.id)
    line = w.db.get(ProductionOrderLine, w.line.id)
    return receipt_service.save_batch(w.db, order, line, ReceiptBatchIn(**body), USER)


# ── L18 ─────────────────────────────────────────────────────────────────────


def test_l18_kho_sai_cho_bi_tu_choi_theo_o(db):
    w = build_world(db)
    today = w.today.isoformat()
    with pytest.raises(FieldErrors) as err:
        _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "10", "to_warehouse_id": w.cty},
                          {"kind": 4, "doc_date": today, "qty": "5", "from_warehouse_id": w.cty,
                           "to_warehouse_id": w.ngc}])
    got = {e["field"]: e["message"] for e in err.value.errors}
    assert set(got) == {"create[0].to_warehouse_id", "create[1].from_warehouse_id", "create[1].to_warehouse_id"}
    assert got["create[0].to_warehouse_id"] == "Lần nhập mới 1: kho nhận phải là kho của nơi gia công của đơn"
    assert got["create[1].to_warehouse_id"] == "Lần nhập mới 2: kho nhận phải là kho của công ty của đơn"
    assert db.query(ProductionReceipt).count() == 0, "lỗi thì không ghi gì"


def test_l18_kho_dung_cho_va_kho_xuat_thua_bi_bo_qua(db):
    w = build_world(db)
    today = w.today.isoformat()
    out = _batch(w, create=[{"kind": 1, "doc_date": today, "qty": "10", "to_warehouse_id": w.ngc,
                             "from_warehouse_id": w.cty},
                            {"kind": 4, "doc_date": today, "qty": "5", "from_warehouse_id": w.ngc,
                             "to_warehouse_id": w.cty}])
    assert out["summary"]["failed"] == 0
    rows = db.query(ProductionReceipt).order_by(ProductionReceipt.receipt_no).all()
    assert (rows[0].from_warehouse_id, rows[0].to_warehouse_id) == (None, w.ngc), "loại 1 không có kho xuất"
    assert (rows[1].from_warehouse_id, rows[1].to_warehouse_id) == (w.ngc, w.cty)


def test_l18_kho_ngoai_don_va_lan_cu_khong_kiem_lai(db):
    """Kho của nơi gia công khác bị từ chối; đơn đổi nơi gia công sau đó thì lần cũ sửa ô khác vẫn qua."""
    from app.modules.supplier.model import Supplier

    w = build_world(db)
    rid = _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "10"}])["receipts"][0]["id"]
    other = Supplier(code="NGC-KHAC", name="Nơi gia công khác", is_processor=True, is_active=True)
    db.add(other)
    db.commit()
    order = db.get(ProductionOrder, w.order.id)
    order.processor_id = other.id
    db.commit()
    out = _batch(w, update=[{"id": rid, "note": "đổi ghi chú", "to_warehouse_id": w.ngc}])
    assert out["summary"]["updated"] == 1, "gửi lại đúng kho cũ: không kiểm lại"
    with pytest.raises(FieldErrors) as err:
        _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "1", "to_warehouse_id": w.ngc}])
    assert [e["field"] for e in err.value.errors] == ["create[0].to_warehouse_id"], "kho của nơi gia công cũ"


# ── L20 ─────────────────────────────────────────────────────────────────────


def test_l20_nhac_ngay_khong_chan_va_chi_nhac_o_vua_doi(db):
    w = build_world(db)
    tomorrow = (w.today + timedelta(days=1)).isoformat()
    out = _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "10", "mfg_date": tomorrow,
                             "invoice_date": tomorrow, "lab_sent_date": w.today.isoformat(),
                             "lab_reply_date": (w.today - timedelta(days=1)).isoformat()}])
    got = {(x["code"], x["field"]) for x in out["warnings"] if x["code"] in ("date_after_today", "lab_reply_before_sent")}
    assert got == {("date_after_today", "create[0].mfg_date"), ("date_after_today", "create[0].invoice_date"),
                   ("lab_reply_before_sent", "create[0].lab_reply_date")}
    assert out["summary"]["created"] == 1, "chỉ nhắc, vẫn lưu"
    rid = out["receipts"][0]["id"]
    out = _batch(w, update=[{"id": rid, "note": "ghi chú"}])
    assert not [x for x in out["warnings"] if x["code"] in ("date_after_today", "lab_reply_before_sent")]
    out = _batch(w, update=[{"id": rid, "lab_reply_date": w.today.isoformat()}])
    assert not [x for x in out["warnings"] if x["code"] == "lab_reply_before_sent"]


# ── L22 ─────────────────────────────────────────────────────────────────────


def test_l22_don_gia_xet_pham_vi_cong_ty_va_chan_don_da_dong(sx):
    from app.core.production_codes import ProductionOrderStatus

    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    line_id = data(a2.get(f"{ORDER_URL}/{oid}"))["lines"][0]["id"]
    url = f"{ORDER_URL}/{oid}/lines/{line_id}/price"

    sx.world.grant("b1", "production_order", "all", actions=("read",))
    sx.world.grant("b1", "production_price", "company", actions=("read", "write"))
    b1 = sx.client_as(sx.world.actor("b1"))
    assert data(b1.get(f"{ORDER_URL}/{oid}"))["actions"]["can_edit_price"] is False, "khóa giá chỉ phủ công ty B"
    res = b1.patch(url, json={"unit_price": "900"})
    assert res.status_code == 404 and "Không tìm thấy đơn hàng sản xuất" in res.text

    sx.world.grant("a2", "production_price", "company", actions=("read", "write"))
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["actions"]["can_edit_price"] is True
    assert data(a2.patch(url, json={"unit_price": "1000"}))["warnings"] == []
    order = _order(sx, oid)
    order.status = int(ProductionOrderStatus.CANCELLED)
    sx.db.commit()
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["actions"]["can_edit_price"] is False
    assert a2.patch(url, json={"unit_price": "1100"}).status_code == 409
    assert sx.db.get(ProductionOrderLine, line_id).unit_price == D("1000")


# ── L15 ─────────────────────────────────────────────────────────────────────


def _bom(sx, code: str, product):
    from app.modules.bom.model import Bom
    from app.modules.catalog.model import Unit

    unit = sx.db.query(Unit).filter_by(code="DV61").first() or Unit(code="DV61", name="Đơn vị thử")
    sx.db.add(unit)
    sx.db.flush()
    sx.db.add(Bom(code=code, product_id=product.id, product_code=product.code, base_unit_id=unit.id))
    sx.db.commit()


def test_l15_o_co_danh_muc_va_duong_goi_y(sx):
    ensure_production_depts(sx.db)
    sx.db.commit()
    _bom(sx, "BDM-A01-1", sx.cat.p1)
    _bom(sx, "BDM-A02-1", sx.cat.p2)
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    legal = {f["field_key"]: f["lookup"] for f in data(a2.get(f"{ORDER_URL}/{oid}/depts/PHAP_LY"))["fields"]}
    assert legal["label_maker"] == "company_or_processor" and legal["processor_seller"] == "processor"
    assert legal["composition_company"] == "company" and legal["invoice_company"] == "company"
    assert legal["invoice_line"] is None and legal["print_mfg_date"] is None
    nvl = {f["field_key"]: (f["lookup"], f["data_type"]) for f in data(a2.get(f"{ORDER_URL}/{oid}/depts/NVL"))["fields"]}
    assert nvl["bom_code_internal"] == ("bom", 1) and nvl["comp_tax_own"] == (None, 1), "ô cấu thành giữ là chữ"

    url = f"{ORDER_URL}/meta/dept-lookup"
    boms = data(a2.get(url, params={"source": "bom", "product_id": sx.cat.p1.id}))
    assert boms == [{"value": "BDM-A01-1", "label": "BDM-A01-1 · SXA01"}]
    assert {b["value"] for b in data(a2.get(url, params={"source": "bom", "q": "BDM"}))} == {"BDM-A01-1", "BDM-A02-1"}
    procs = data(a2.get(url, params={"source": "processor", "q": "NGC"}))
    assert procs == [{"value": "Nơi gia công một", "label": "NGC01 · Nơi gia công một"}]
    both = data(a2.get(url, params={"source": "company_or_processor"}))
    assert "Nơi gia công một" in {x["value"] for x in both} and len(both) >= 2
    assert a2.get(url, params={"source": "khac"}).status_code == 400


def test_l15_chu_ngoai_danh_muc_van_luu_kem_nhac(sx):
    from app.modules.approval import action_service, instance_service

    ensure_production_depts(sx.db)
    sx.db.commit()
    _bom(sx, "BDM-A01-1", sx.cat.p1)
    people = _parallel_order_flow(sx)
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    data(a2.post(f"{ORDER_URL}/{oid}/submit"))
    line_id = data(a2.get(f"{ORDER_URL}/{oid}"))["lines"][0]["id"]
    instance = instance_service.running_instance(sx.db, "production_order", oid)
    action_service.approve(sx.db, instance, people["PHAP_LY"], 1, {}, branch_code="PHAP_LY")
    sx.db.commit()
    sx.world.grant("b1", "production_order", "own", actions=("read",))
    nvl = sx.client_as(sx.world.actor("b1"))
    body = {"rows": [{"order_line_id": line_id, "state": 1,
                      "values": {"bom_code_internal": " bdm-a01-1 ", "bom_code_tax": "BDM-CHUA-CO"}}]}
    out = data(nvl.put(f"{ORDER_URL}/{oid}/depts/NVL", json=body))
    notes = [x for x in out["warnings"] if x["code"] == "not_in_list"]
    assert len(notes) == 1 and "BDM-CHUA-CO" in notes[0]["message"] and "bdm-a01-1" not in notes[0]["message"]
    assert out["rows"][0]["values"]["bom_code_tax"] == "BDM-CHUA-CO", "chữ gõ tay vẫn lưu"


# ── L16 ─────────────────────────────────────────────────────────────────────


def test_l16_sua_ngay_du_sau_khi_duyet_chi_nguoi_duoc_giao(sx):
    from app.modules.approval import action_service, instance_service

    ensure_production_depts(sx.db)
    sx.db.commit()
    people = _parallel_order_flow(sx)
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    data(a2.post(f"{ORDER_URL}/{oid}/submit"))
    line_id = data(a2.get(f"{ORDER_URL}/{oid}"))["lines"][0]["id"]
    instance = instance_service.running_instance(sx.db, "production_order", oid)
    action_service.approve(sx.db, instance, people["PHAP_LY"], 1, {}, branch_code="PHAP_LY")
    sx.db.commit()
    sx.world.grant("b1", "production_order", "own", actions=("read",))
    nvl = sx.client_as(sx.world.actor("b1"))
    url = f"{ORDER_URL}/{oid}/depts/NVL/ready-dates"
    dates = {"rows": [{"order_line_id": line_id, "ready_date_internal": "2027-01-12"}]}
    assert nvl.patch(url, json=dates).status_code == 409, "chưa duyệt: sửa trong khung ghi"
    good = {"rows": [{"order_line_id": line_id, "state": 1, "ready_date_internal": "2027-01-05",
                      "ready_date_tax": "2027-01-08", "values": {"formula": "CT-01"}}]}
    data(nvl.post(f"{ORDER_URL}/{oid}/depts/NVL/approve", json={**good, "comment": ""}))

    frame = data(nvl.get(f"{ORDER_URL}/{oid}/depts/NVL"))
    assert frame["locked"] is True and frame["can_edit"] is False and frame["can_edit_dates"] is True, \
        "việc đã xong, ngoài phạm vi đọc mà vẫn mở được khung để sửa ngày"
    assert data(a2.get(f"{ORDER_URL}/{oid}/depts/NVL"))["can_edit_dates"] is False
    assert a2.patch(url, json=dates).status_code == 403, "Chuyên viên không được giao nhánh"
    assert a2.patch(f"{ORDER_URL}/{oid}/depts/PHAP_LY/ready-dates", json=dates).status_code == 400, "khối không có ngày đủ"
    assert field_errors(nvl.patch(url, json={"rows": [{"order_line_id": 999999}]})) == ["rows[0].order_line_id"]

    assert data(nvl.patch(url, json=dates)) == {"changed": 1}
    row = data(nvl.get(f"{ORDER_URL}/{oid}/depts/NVL"))["rows"][0]
    assert (row["ready_date_internal"], row["ready_date_tax"]) == ("2027-01-12", "2027-01-08"), "khóa không gửi: giữ"
    assert row["state"] == 1 and row["values"] == {"formula": "CT-01"}, "trạng thái, ô khác giữ nguyên"
    log = sx.db.query(AuditLog).filter(AuditLog.entity == "production_order", AuditLog.entity_id == oid,
                                       AuditLog.message.like("Ngày đủ khối%")).one()
    assert "nội bộ 05/01/2027 -> 12/01/2027" in log.message and "thuế" not in log.message
    assert data(nvl.patch(url, json=dates)) == {"changed": 0}, "không đổi gì thì không ghi lịch sử"
    clear = {"rows": [{"order_line_id": line_id, "ready_date_tax": None}]}
    assert data(nvl.patch(url, json=clear)) == {"changed": 1}

    order = _order(sx, oid)
    from app.core.production_codes import ProductionOrderStatus

    order.status = int(ProductionOrderStatus.CANCELLED)
    sx.db.commit()
    assert data(nvl.get(f"{ORDER_URL}/{oid}/depts/NVL"))["can_edit_dates"] is False
    assert nvl.patch(url, json=dates).status_code == 409


# ── Ngày đủ NVL của đơn (plan 18.2) và L19 ──────────────────────────────────


def test_ngay_du_nvl_cua_don_la_ngay_muon_nhat_thieu_o_nao_thi_trong(sx):
    from datetime import date

    from app.modules.production.model import ProductionDept, ProductionOrderDeptInfo

    ensure_production_depts(sx.db)
    sx.db.commit()
    _, (l1,) = _approved_request(sx)
    _, (l2,) = _approved_request(sx)
    oid = _create_order(sx, [l1, l2])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    line_ids = [ln["id"] for ln in data(a2.get(f"{ORDER_URL}/{oid}"))["lines"]]
    depts = {d.code: d.id for d in sx.db.query(ProductionDept)}

    def put(line_id, code, day):
        sx.db.add(ProductionOrderDeptInfo(order_line_id=line_id, dept_id=depts[code], state=0, ready_date_internal=day))
        sx.db.commit()

    assert data(a2.get(f"{ORDER_URL}/{oid}"))["material_ready_all_date"] is None
    put(line_ids[0], "NVL", date(2027, 1, 5))
    put(line_ids[0], "VTBB", date(2027, 1, 9))
    put(line_ids[1], "NVL", date(2027, 1, 7))
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["material_ready_all_date"] is None, "dòng 2 chưa có ngày đủ bao bì"
    put(line_ids[1], "VTBB", date(2027, 1, 3))
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["material_ready_all_date"] == "2027-01-09"


def test_l19_ghi_lan_nhap_khi_don_chua_du_duyet_chi_nhac(db):
    w = build_world(db)
    out = _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "10"}])
    assert out["summary"]["created"] == 1 and "order_not_approved" in {x["code"] for x in out["warnings"]}
    order = db.get(ProductionOrder, w.order.id)
    order.approval_state = 3
    db.commit()
    out = _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "5"}])
    assert "order_not_approved" not in {x["code"] for x in out["warnings"]}


def test_l18_kho_vat_ly_cha_ngung_dung_thi_khong_nhan(db):
    from app.modules.catalog.model import Warehouse

    w = build_world(db)
    site = db.get(Warehouse, db.get(Warehouse, w.ngc).parent_id)
    site.is_active = False
    db.commit()
    with pytest.raises(FieldErrors) as err:
        _batch(w, create=[{"kind": 1, "doc_date": w.today.isoformat(), "qty": "1", "to_warehouse_id": w.ngc}])
    assert [e["field"] for e in err.value.errors] == ["create[0].to_warehouse_id"]

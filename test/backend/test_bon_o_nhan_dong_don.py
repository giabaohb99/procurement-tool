"""Hợp đồng 0.9 (plan 0.24): bốn ô nhãn, khảo sát, dự trù trên dòng đơn (mục 6.11), đồng bộ về dòng yêu cầu (5.2), PUT đơn nháp
nhận đủ ô (6.3, L11), trường mới của gói đơn (6.4) và danh sách yêu cầu (5.1).

Vai trong thế giới mẫu (công ty A): a1 Kinh doanh, a2 Chuyên viên, a3 Vật tư bao bì (người duyệt nhánh VTBB), khongphong Nguyên
liệu (người duyệt nhánh NVL), b1 Chuyên viên công ty B.
"""
from datetime import date, timedelta
from decimal import Decimal

from app.core.production_codes import ProductionOrderStatus
from app.modules.audit.model import AuditLog
from app.modules.production.model import ProductionOrder, ProductionOrderLine
from app.modules.supplier.model import Supplier
from san_xuat_factory import ORDER_URL, REQ_URL, client_as, coordinator, data, sales, sx  # noqa: F401
from test_don_hang_san_xuat_lat_c import _approved_request, _create_order, _order_body

CHECKS = {"label_approval": 1, "packaging_survey": 1, "label_plan_ref": "NH-12", "semi_plan_ref": "BTP-7"}


def _flow(sx) -> None:
    """Luồng duyệt đơn có nhánh VTBB (a3) và NVL (khongphong), người duyệt đích danh."""
    from app.modules.approval.flow_model import APPROVER_EMPLOYEE, BRANCH_ALL, ApprovalFlow, ApprovalNode

    flow = ApprovalFlow(entity="production_order", code="SX-DH-4O", name="Duyệt đơn", is_active=True)
    sx.db.add(flow)
    sx.db.flush()
    for key, code, who in (("n1", "VTBB", "a3"), ("n2", "NVL", "khongphong")):
        sx.db.add(ApprovalNode(flow_id=flow.id, seq=2, branch_key=key, name=code, approver_kind=APPROVER_EMPLOYEE,
                               approver_ref=str(sx.world.emp[who]), branch_mode=BRANCH_ALL, branch_code=code))
    sx.db.commit()


def _viewer(sx, key):
    sx.world.grant(key, "production_order", "company", actions=("read",))
    sx.world.grant(key, "production_request", "company", actions=("read",))
    return sx.world.actor(key)


def _order(sx):
    rid, (lid,) = _approved_request(sx)
    out = _create_order(sx, [lid])
    line_id = sx.db.query(ProductionOrderLine.id).filter_by(order_id=out["id"]).scalar()
    return rid, lid, out["id"], line_id


def _url(oid, line_id):
    return f"{ORDER_URL}/{oid}/lines/{line_id}/checks"


def _line(sx, line_id) -> ProductionOrderLine:
    sx.db.expire_all()
    return sx.db.get(ProductionOrderLine, line_id)


# ── đường đổi riêng, ai đổi ô nào ─────────────────────────────────────────────────────────────────────────────────


def test_chuyen_vien_doi_du_bon_o_ghi_lich_su_va_tang_phien_ban(sx):
    _rid, _lid, oid, line_id = _order(sx)
    c = sx.client_as(sx.world.actor("a2"))
    v0 = data(c.get(f"{ORDER_URL}/{oid}"))["content_version"]
    out = data(c.patch(_url(oid, line_id), json=CHECKS))
    line = out["lines"][0]
    assert {k: line[k] for k in CHECKS} == CHECKS and out["warnings"] == []
    assert line["can_set_checks"] == ["label_approval", "packaging_survey", "label_plan_ref", "semi_plan_ref"]
    assert out["content_version"] == v0 + 1
    data(c.patch(_url(oid, line_id), json={"label_approval": 1}))   # không đổi gì: không ghi lịch sử, không tăng số
    messages = [m for (m,) in sx.db.query(AuditLog.message).filter(AuditLog.entity == "production_order",
                                                                   AuditLog.entity_id == oid).order_by(AuditLog.id)]
    assert messages[-1] == ("Dòng 1 (SXA01): Trạng thái NCC duyệt nhãn: Chưa duyệt → Đã duyệt; Khảo sát VTBB: Chưa khảo sát "
                            "→ Đã khảo sát; Dự trù nhãn: (trống) → NH-12; Dự trù BTP: (trống) → BTP-7")
    assert data(c.get(f"{ORDER_URL}/{oid}"))["content_version"] == v0 + 1


def test_vat_tu_bao_bi_ba_o_nguyen_lieu_mot_o(sx):
    _rid, _lid, oid, line_id = _order(sx)
    _flow(sx)
    vt = sx.client_as(_viewer(sx, "a3"))
    assert data(vt.get(f"{ORDER_URL}/{oid}"))["lines"][0]["can_set_checks"] == [
        "label_approval", "packaging_survey", "label_plan_ref"]
    assert vt.patch(_url(oid, line_id), json={"semi_plan_ref": "X"}).status_code == 403
    assert vt.patch(_url(oid, line_id), json={"label_approval": 1, "semi_plan_ref": "X"}).status_code == 403
    assert _line(sx, line_id).label_approval == 0, "403 thì không ô nào được ghi"
    data(vt.patch(_url(oid, line_id), json={"label_approval": 1, "label_plan_ref": "NH-1"}))
    nl = sx.client_as(_viewer(sx, "khongphong"))
    assert data(nl.get(f"{ORDER_URL}/{oid}"))["lines"][0]["can_set_checks"] == ["semi_plan_ref"]
    assert nl.patch(_url(oid, line_id), json={"packaging_survey": 1}).status_code == 403
    data(nl.patch(_url(oid, line_id), json={"semi_plan_ref": "BTP-2"}))
    line = _line(sx, line_id)
    assert (line.label_approval, line.label_plan_ref, line.semi_plan_ref, line.packaging_survey) == (1, "NH-1", "BTP-2", 0)


def test_khong_thuoc_bo_phan_chi_xem_cong_ty_khac_khong_thay(sx):
    _rid, _lid, oid, line_id = _order(sx)
    _flow(sx)
    viewer = sx.client_as(_viewer(sx, "a1"))   # chỉ xem đơn, không thuộc nhánh nào
    assert data(viewer.get(f"{ORDER_URL}/{oid}"))["lines"][0]["can_set_checks"] == []
    assert viewer.patch(_url(oid, line_id), json={"label_approval": 1}).status_code == 403
    other = sx.client_as(coordinator(sx.world, "b1"))
    assert other.patch(_url(oid, line_id), json={"label_approval": 1}).status_code == 404


def test_don_dong_hoac_huy_thi_khong_doi_duoc_than_rong_400(sx):
    _rid, _lid, oid, line_id = _order(sx)
    c = sx.client_as(sx.world.actor("a2"))
    assert c.patch(_url(oid, line_id), json={}).status_code == 400
    assert c.patch(_url(oid, line_id), json={"label_approval": 2}).status_code == 422
    order = sx.db.get(ProductionOrder, oid)
    order.status = int(ProductionOrderStatus.CANCELLED)
    sx.db.commit()
    assert data(c.get(f"{ORDER_URL}/{oid}"))["lines"][0]["can_set_checks"] == []
    assert c.patch(_url(oid, line_id), json={"label_approval": 1}).status_code == 409


# ── PUT đơn nháp nhận đủ ô ────────────────────────────────────────────────────────────────────────────────────────


def test_put_nhan_bon_o_ghi_chu_dong_va_ba_o_chu_dau_don(sx):
    _rid, lid, oid, line_id = _order(sx)
    c = sx.client_as(sx.world.actor("a2"))
    body = _order_body(sx, [lid], "5000")
    body["lines"][0].update({"id": line_id, "note": "ghi chú SX", **CHECKS})
    body.update({"processor_note": "NCC báo", "plan_change_note": "dời lịch"})
    out = data(c.put(f"{ORDER_URL}/{oid}", json=body))
    line = out["lines"][0]
    assert {k: line[k] for k in CHECKS} == CHECKS and line["note"] == "ghi chú SX"
    assert (out["processor_note"], out["plan_change_note"]) == ("NCC báo", "dời lịch")
    body = _order_body(sx, [lid], "4000")   # không gửi ghi chú dòng, bốn ô, hai ô chữ: giữ nguyên
    body["lines"][0]["id"] = line_id
    out = data(c.put(f"{ORDER_URL}/{oid}", json=body))
    line = out["lines"][0]
    assert line["note"] == "ghi chú SX" and line["label_plan_ref"] == "NH-12" and line["qty_ordered"] == "4000.000"
    assert out["processor_note"] == "NCC báo"


def test_put_khong_co_quyen_o_thi_bo_qua_khong_loi(sx):
    _rid, lid, oid, line_id = _order(sx)
    _flow(sx)
    #  Người chỉ là Nguyên liệu không gọi được PUT (cần write); thử bằng Chuyên viên không có quyền đơn giá: đơn giá bỏ qua.
    c = sx.client_as(sx.world.actor("a2"))
    body = _order_body(sx, [lid], "5000")
    body["lines"][0].update({"id": line_id, "unit_price": "1234"})
    out = data(c.put(f"{ORDER_URL}/{oid}", json=body))
    assert _line(sx, line_id).unit_price is None and "unit_price" not in out["lines"][0]
    sx.world.grant("a2", "production_price", "company", actions=("read", "write"))
    out = data(c.put(f"{ORDER_URL}/{oid}", json=body))
    assert out["lines"][0]["unit_price"] == "1234.0000" and _line(sx, line_id).unit_price == Decimal("1234")


def test_doi_noi_gia_cong_thi_duyet_nhan_ve_chua_duyet(sx):
    _rid, lid, oid, line_id = _order(sx)
    c = sx.client_as(sx.world.actor("a2"))
    data(c.patch(_url(oid, line_id), json=CHECKS))
    ngc2 = Supplier(code="NGC02", name="Nơi gia công hai", is_processor=True, is_active=True)
    sx.db.add(ngc2)
    sx.db.commit()
    body = _order_body(sx, [lid], "5000", processor=ngc2.id)
    body["lines"][0]["id"] = line_id
    out = data(c.put(f"{ORDER_URL}/{oid}", json=body))
    assert "label_reset" in [w["code"] for w in out["warnings"]]
    line = _line(sx, line_id)
    assert (line.label_approval, line.packaging_survey, line.label_plan_ref) == (0, 1, "NH-12")


def test_l11_gui_so_thung_thi_ra_so_dat(sx):
    _rid, lid, oid, line_id = _order(sx)
    c = sx.client_as(sx.world.actor("a2"))
    body = _order_body(sx, [lid])
    body["lines"][0] = {"id": line_id, "request_line_id": lid, "product_id": sx.cat.p1.id, "qty_carton": "12",
                        "pack_size": 20}
    line = data(c.put(f"{ORDER_URL}/{oid}", json=body))["lines"][0]
    assert (line["qty_ordered"], line["qty_carton"], line["pack_size"]) == ("240.000", "12.000", 20)


def test_nhan_ban_bon_o_ve_ban_dau(sx):
    _rid, _lid, oid, line_id = _order(sx)
    c = sx.client_as(sx.world.actor("a2"))
    data(c.patch(_url(oid, line_id), json=CHECKS))
    new_id = data(c.post(f"{ORDER_URL}/{oid}/copy"))["id"]
    (nl,) = sx.db.query(ProductionOrderLine).filter_by(order_id=new_id).all()
    assert (nl.label_approval, nl.packaging_survey, nl.label_plan_ref, nl.semi_plan_ref) == (0, 0, "", "")


# ── gói đơn và đồng bộ về yêu cầu ─────────────────────────────────────────────────────────────────────────────────


def test_goi_don_co_truong_moi(sx):
    _rid, lid, oid, _line_id = _order(sx)
    out = data(sx.client_as(sx.world.actor("a2")).get(f"{ORDER_URL}/{oid}"))
    line = out["lines"][0]
    assert out["created_at"] and out["last_return_date"] is None and out["processor_mismatch_codes"] == []
    assert line["need_date"] == (date.today() + timedelta(days=25)).isoformat()
    info = line["request_info"]
    assert info["request_kind"] == 1 and info["request_kind_label"] == "Mới" and info["wish_processor_name"]
    assert info["requester_name"] == "Nhân sự a1"


def test_mot_dong_hai_don_hai_noi_dong_bo_chu_va_ngay(sx):
    rid, (lid,) = _approved_request(sx)
    first = _create_order(sx, [lid], "3000")["id"]
    ngc2 = Supplier(code="NGC02", name="Nơi gia công hai", is_processor=True, is_active=True)
    sx.db.add(ngc2)
    sx.db.commit()
    second = _create_order(sx, [lid], "2000", processor=ngc2.id)["id"]
    c = sx.client_as(sx.world.actor("a2"))
    l1 = sx.db.query(ProductionOrderLine.id).filter_by(order_id=first).scalar()
    data(c.patch(_url(first, l1), json={"label_approval": 1, "label_plan_ref": "NH-12"}))
    need = date.today() + timedelta(days=25)
    order = sx.db.get(ProductionOrder, first)
    order.expected_date = need + timedelta(days=4)
    sx.db.commit()
    assert data(c.get(f"{ORDER_URL}/{second}"))["processor_mismatch_codes"] == ["SXA01"]
    kd = sx.client_as(sales(sx.world, "a1"))
    line = data(kd.get(f"{REQ_URL}/{rid}"))["lines"][0]
    assert (line["order_count"], line["label_approved_count"]) == (2, 1)
    assert line["label_approval_text"] == "Đã duyệt 1/2 đơn" and line["packaging_survey_text"] == "Chưa khảo sát"
    codes = [o["order_code"] for o in line["orders"]]
    assert line["label_plan_text"] == f"{codes[0]}: NH-12; {codes[1]}: chưa ghi"
    assert (line["expected_date"], line["expected_date_count"], line["expected_diff_days"]) == (
        (need + timedelta(days=4)).isoformat(), 1, 4)
    assert "order_id" not in line["orders"][0], "Kinh doanh không mở được đơn thì không có id đơn"
    assert "unit_price" not in line["orders"][0]
    assert not {"label_approval", "packaging_survey", "label_plan_ref", "semi_plan_ref"} & set(line)
    item = next(i for i in data(kd.get(REQ_URL))["items"] if i["id"] == rid)
    assert (item["expected_date"], item["expected_diff_days"], item["expected_need_date"]) == (
        (need + timedelta(days=4)).isoformat(), 4, need.isoformat())


def test_dong_chua_len_don_va_don_huy_khong_tinh(sx):
    rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    order = sx.db.get(ProductionOrder, oid)
    order.status = int(ProductionOrderStatus.CANCELLED)
    sx.db.commit()
    line = data(sx.client_as(sales(sx.world, "a1")).get(f"{REQ_URL}/{rid}"))["lines"][0]
    assert line["order_count"] == 0 and line["label_approval_text"] == "Chưa lên đơn"
    assert line["label_plan_text"] == "Chưa lên đơn" and line["orders"] == [] and line["expected_date"] is None


def test_stale_document_kem_nguoi_va_gio(sx):
    _rid, lid, oid, line_id = _order(sx)
    c = sx.client_as(sx.world.actor("a2"))
    v0 = data(c.get(f"{ORDER_URL}/{oid}"))["content_version"]
    data(c.patch(_url(oid, line_id), json={"label_approval": 1}))
    res = c.put(f"{ORDER_URL}/{oid}", json={**_order_body(sx, [lid]), "content_version": v0})
    assert res.status_code == 409
    err = res.json()["error"]
    assert err["code"] == "stale_document" and err["details"]["updated_by_name"] == "Nhân sự a2"
    assert err["details"]["content_version"] == v0 + 1 and err["details"]["updated_at"]


def test_prefill_co_phan_loai_va_khoi_kinh_doanh_ghi(sx):
    _rid, (lid,) = _approved_request(sx)
    c = sx.client_as(coordinator(sx.world, "a2"))
    line = data(c.get(f"{ORDER_URL}/prefill", params={"request_line_ids": str(lid)}))["lines"][0]
    assert line["category_name"] == "Thành phẩm" and line["request_info"]["request_kind_label"] == "Mới"
    waiting = data(c.get(f"{ORDER_URL}/waiting-lines"))["items"][0]
    assert waiting["request_info"]["requester_name"] == "Nhân sự a1"


def test_l07_goi_y_ma_dinh_muc_cho_kinh_doanh(sx):
    from app.modules.bom.model import Bom
    from app.modules.catalog.model import Unit

    unit = Unit(code="CHAI", name="Chai")
    sx.db.add(unit)
    sx.db.flush()
    sx.db.add(Bom(code="BDM-A01", product_id=sx.cat.p1.id, product_code="SXA01", base_unit_id=unit.id))
    sx.db.commit()
    kd = sx.client_as(sales(sx.world, "a1"))
    out = data(kd.get(f"{REQ_URL}/meta/bom-lookup", params={"q": "A01", "product_id": sx.cat.p1.id}))
    assert out == [{"value": "BDM-A01", "label": "BDM-A01 · SXA01"}]
    assert data(kd.get(f"{REQ_URL}/meta/bom-lookup", params={"product_id": sx.cat.p2.id})) == []
    assert sx.client_as(_viewer(sx, "a3")).get(f"{REQ_URL}/meta/bom-lookup").status_code == 403


# ── rà Agent 3 (A1 chốt 29/12): đơn giá theo phạm vi công ty của khóa đơn giá; mã dự trù giữ từ trước sxdh843 ──────


def test_don_gia_ngoai_pham_vi_cong_ty_khong_xem_khong_ghi(sx):
    _rid, lid, oid, line_id = _order(sx)   # đơn công ty A
    sx.world.grant("a2", "production_price", "all", actions=("read", "write"), inc_company=("B",))
    c = sx.client_as(sx.world.actor("a2"))
    out = data(c.get(f"{ORDER_URL}/{oid}"))
    assert out["actions"]["can_view_price"] is False and out["actions"]["can_edit_price"] is False
    assert "unit_price" not in out["lines"][0]
    assert "unit_price" not in data(c.get(f"{ORDER_URL}/{oid}/lines/{line_id}"))
    assert c.get(f"{ORDER_URL}/{oid}/payables").status_code == 404
    body = _order_body(sx, [lid], "5000")
    body["lines"][0].update({"id": line_id, "unit_price": "999"})
    data(c.put(f"{ORDER_URL}/{oid}", json=body))
    assert _line(sx, line_id).unit_price is None, "PUT ngoài phạm vi giá thì giữ số cũ"
    _rid2, (lid2,) = _approved_request(sx)
    created = data(c.post(ORDER_URL, json={**_order_body(sx, [lid2], "100"),
                                          "lines": [{"request_line_id": lid2, "product_id": sx.cat.p1.id,
                                                     "qty_ordered": "100", "unit_price": "999"}]}))
    new_line = sx.db.query(ProductionOrderLine).filter_by(order_id=created["id"]).one()
    assert new_line.unit_price is None, "lập đơn công ty A với khóa giá chỉ công ty B: không ghi đơn giá"
    sx.world.grant("a2", "production_price", "all", actions=("read", "write"), inc_company=("A",))
    out = data(c.get(f"{ORDER_URL}/{oid}"))
    assert out["actions"]["can_view_price"] is True and "unit_price" in out["lines"][0]


def test_ma_du_tru_giu_tu_truoc_dien_san_khi_len_don(sx):
    from app.modules.production.line_checks import CARRY_KEY
    from app.modules.production.model import ProductionRequestLine

    _rid, (lid,) = _approved_request(sx)
    rl = sx.db.get(ProductionRequestLine, lid)
    rl.extra = {CARRY_KEY: {"label_approval": 1, "packaging_survey": 1, "label_plan_ref": "NH-CU", "semi_plan_ref": "BTP-CU"}}
    sx.db.commit()
    oid = _create_order(sx, [lid])["id"]
    line = sx.db.query(ProductionOrderLine).filter_by(order_id=oid).one()
    assert (line.label_plan_ref, line.semi_plan_ref) == ("NH-CU", "BTP-CU")
    assert (line.label_approval, line.packaging_survey) == (0, 0), "duyệt nhãn, khảo sát theo từng nơi gia công, không điền"


# ── A1 29/12: NCC nhập kho gần nhất chỉ tính thành phẩm, mẫu, dư; nhận về là trường riêng ────────────────────────────


def test_ngay_ncc_nhap_kho_gan_nhat_khong_lay_ngay_nhan_ve(sx):
    from app.modules.production.model import ProductionReceipt
    from app.modules.production.order_status import apply_receipt_totals

    _rid, _lid, oid, line_id = _order(sx)
    d20, d22, d25 = date(2026, 12, 20), date(2026, 12, 22), date(2026, 12, 25)

    def receipt(no, kind, day):
        row = ProductionReceipt(order_id=oid, order_line_id=line_id, receipt_no=no, kind=kind, doc_date=day,
                                qty=Decimal("10"), posted_qty=Decimal("10"), state=2)
        sx.db.add(row)
        return row

    receipt(1, 1, d20)            # nhập thành phẩm 20/12
    receipt(2, 4, d25)            # nhận về kho 25/12
    sx.db.flush()
    apply_receipt_totals(sx.db, [line_id])
    sx.db.commit()
    out = data(sx.client_as(sx.world.actor("a2")).get(f"{ORDER_URL}/{oid}"))
    assert (out["last_receipt_date"], out["last_return_date"]) == (d20.isoformat(), d25.isoformat())
    last = receipt(3, 1, d22)     # nhập thành phẩm 22/12 rồi hủy: về lại 20/12
    sx.db.flush()
    apply_receipt_totals(sx.db, [line_id])
    sx.db.commit()
    assert sx.db.get(ProductionOrder, oid).last_receipt_date == d22
    last.is_cancelled, last.posted_qty = True, Decimal("0")
    sx.db.flush()
    apply_receipt_totals(sx.db, [line_id])
    sx.db.commit()
    sx.db.expire_all()
    assert sx.db.get(ProductionOrder, oid).last_receipt_date == d20


def test_dieu_72_truong_chi_xem_cua_thong_tin_chung(sx):
    rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid], "3000")["id"]
    need = date.today() + timedelta(days=25)
    order = sx.db.get(ProductionOrder, oid)
    order.expected_date = need + timedelta(days=2)
    sx.db.query(Supplier).filter_by(id=order.processor_id).update({"vat": 8})
    sx.db.commit()
    req = data(sx.client_as(sales(sx.world, "a1")).get(f"{REQ_URL}/{rid}"))
    assert (req["earliest_need_date"], req["expected_date"], req["expected_diff_days"]) == (
        need.isoformat(), (need + timedelta(days=2)).isoformat(), 2)
    assert (req["order_count"], req["waiting_line_count"]) == (1, 1), "5.000 chai, lên 3.000: còn chờ một dòng"
    c = sx.client_as(sx.world.actor("a2"))
    out = data(c.get(f"{ORDER_URL}/{oid}"))
    assert out["requests"][0]["brand_name"] == "Thương hiệu một" and out["requests"][0]["requester_name"] == "Nhân sự a1"
    assert out["earliest_need_date"] == need.isoformat() and out["lines"][0]["qty_invoiced_not_received"] == "0.000"
    assert "processor_vat_rate" not in out, "thuế suất chỉ cho người xem được đơn giá"
    sx.world.grant("a2", "production_price", "company", actions=("read",))
    assert data(c.get(f"{ORDER_URL}/{oid}"))["processor_vat_rate"] == "0.08"


def test_danh_muc_noi_gia_cong_kem_thue_suat_theo_quyen_gia(sx):
    sx.db.query(Supplier).filter_by(id=sx.cat.ngc.id).update({"vat": 8})
    sx.db.commit()
    c = sx.client_as(coordinator(sx.world, "a2"))
    item = next(i for i in data(c.get(f"{ORDER_URL}/meta/processors")) if i["id"] == sx.cat.ngc.id)
    assert "vat_rate" not in item
    sx.world.grant("a2", "production_price", "company", actions=("read",))
    item = next(i for i in data(c.get(f"{ORDER_URL}/meta/processors")) if i["id"] == sx.cat.ngc.id)
    assert item["vat_rate"] == "0.08"

"""Lát c: Đơn hàng sản xuất tới bước gửi nơi gia công (hop-dong-api.md mục 6; plan mục 5.1, 15 điều 18–20, 30).

Dữ liệu giả từ `san_xuat_factory`: a1 Kinh doanh lập yêu cầu, a2 Chuyên viên (vai `mfg_coordinator`), a3 Quản lý sản xuất.
"""
from datetime import date, timedelta
from decimal import Decimal

from app.core.production_codes import (DeptCommonState, ProductionApprovalState, ProductionOrderStatus,
                                       ProductionRequestStatus)
from app.modules.production import order_approval_bridge as order_bridge
from app.modules.production import request_approval_bridge as request_bridge
from app.modules.production.dept_seed import SYSTEM_FIELDS, ensure_production_depts
from app.modules.production.model import (ProductionDept, ProductionOrder, ProductionOrderDeptInfo,
                                          ProductionOrderLine, ProductionOrderLineRequest, ProductionStatusLog)
from app.modules.supplier.model import Supplier
from san_xuat_factory import (ORDER_URL, REQ_URL, client_as, coordinator, data, field_errors, lines_of,  # noqa: F401
                              manager, request_body, request_row, sales, selects_during, sx)


class _Instance:
    updated_by = 0
    finish_reason = ""


def _approved_request(sx, lines=None) -> tuple[int, list[int]]:
    c = sx.client_as(sales(sx.world, "a1"))
    out = data(c.post(REQ_URL, json=request_body(sx.world, sx.cat, lines=lines)))
    request_bridge._on_approved(sx.db, out["id"], _Instance())
    return out["id"], [ln.id for ln in lines_of(sx.db, out["id"])]


def _order_body(sx, line_ids, qty="5000", *, processor=None, lines=None) -> dict:
    return {"company_id": sx.world.co["A"], "processor_id": processor or sx.cat.ngc.id,
            "order_date": date.today().isoformat(), "note": "",
            "lines": lines if lines is not None else [
                {"request_line_id": lid, "product_id": sx.cat.p1.id, "qty_ordered": qty, "qty_sample": "20"}
                for lid in line_ids]}


def _create_order(sx, line_ids, qty="5000", who="a2", **kw) -> dict:
    c = sx.client_as(coordinator(sx.world, who))
    return data(c.post(ORDER_URL, json=_order_body(sx, line_ids, qty, **kw)))


def _order(sx, oid: int) -> ProductionOrder:
    sx.db.expire_all()
    return sx.db.get(ProductionOrder, oid)


def _approve_order(sx, oid: int) -> None:
    order_bridge._on_approved(sx.db, oid, _Instance())


def test_cho_len_don_dien_san_lap_don_va_tinh_lai_yeu_cau(sx):
    rid, (lid,) = _approved_request(sx)
    c = sx.client_as(coordinator(sx.world, "a2"))
    waiting = data(c.get(f"{ORDER_URL}/waiting-lines"))
    assert [r["request_line_id"] for r in waiting["items"]] == [lid]
    assert waiting["items"][0]["qty_remaining"] == "5000.000" and waiting["items"][0]["can_skip"] is True
    assert waiting["items"][0]["can_restore"] is False, "Chuyên viên không có quyền hoàn lại"
    pre = data(c.get(f"{ORDER_URL}/prefill", params={"request_line_ids": str(lid)}))
    assert pre["suggested_processor_id"] == sx.cat.ngc.id and pre["lines"][0]["pack_size"] == 100
    out = data(c.post(ORDER_URL, json=_order_body(sx, [lid], "4000")))
    assert out["code"] == f"DHSX{out['id']:05d}" and out["warnings"] == []
    req, line = request_row(sx.db, rid), lines_of(sx.db, rid)[0]
    assert req.status == ProductionRequestStatus.IN_PROGRESS and line.qty_ordered == Decimal("4000")
    assert line.is_open, "còn 1.000 chờ lên đơn"
    assert data(c.get(ORDER_URL))["waiting_line_count"] == 1
    data(c.post(ORDER_URL, json=_order_body(sx, [lid], "1000")))
    pre = data(c.get(f"{ORDER_URL}/prefill", params={"request_line_ids": str(lid)}))
    assert pre["lines"][0]["qty_remaining"] == "0.000", "trang sửa đơn hỏi đích danh: dòng hết số vẫn trả"


def test_canh_bao_dat_vuot_khac_noi_gia_cong_trung_ma(sx):
    _, (lid,) = _approved_request(sx)
    other = Supplier(code="NGC02", name="Nơi gia công hai", is_processor=True, is_active=True)
    sx.db.add(other)
    sx.db.commit()
    body = _order_body(sx, [lid], "6000", processor=other.id)
    body["lines"].append({"request_line_id": None, "product_id": sx.cat.p1.id, "qty_ordered": "10"})
    c = sx.client_as(coordinator(sx.world, "a2"))
    out = data(c.post(ORDER_URL, json=body))
    codes = {w["code"] for w in out["warnings"]}
    assert codes == {"over_request", "processor_mismatch", "duplicate_product"}
    over = next(w for w in out["warnings"] if w["code"] == "over_request")
    assert over["message"] == "Dòng 1: đặt 6.000, còn chờ 5.000"


def test_loi_theo_o_khong_luu_gi(sx):
    _, (lid,) = _approved_request(sx)
    not_processor = Supplier(code="NCC09", name="Nhà cung cấp thường", is_processor=False, is_active=True)
    sx.db.add(not_processor)
    sx.db.commit()
    body = _order_body(sx, [lid], processor=not_processor.id, lines=[
        {"request_line_id": lid, "product_id": sx.cat.p2.id, "qty_ordered": "0"}])
    c = sx.client_as(coordinator(sx.world, "a2"))
    assert set(field_errors(c.post(ORDER_URL, json=body))) == {
        "processor_id", "lines[1].qty_ordered", "lines[1].product_id"}
    assert field_errors(c.post(ORDER_URL, json=_order_body(sx, [], lines=[]))) == ["lines"]
    assert sx.db.query(ProductionOrder).count() == 0


def test_danh_sach_tim_so_cu_loc_tre_va_dem(sx):
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    order = _order(sx, oid)
    order.legacy_code = "SHEET-77"
    order.order_date = date.today() - timedelta(days=8)
    sx.db.commit()
    c = sx.client_as(sx.world.actor("a2"))
    page = data(c.get(ORDER_URL, params={"q": "SHEET"}))
    assert [r["id"] for r in page["items"]] == [oid] and page["items"][0]["warning"] == "late"
    assert page["status_counts"] == {str(int(ProductionOrderStatus.NOT_SENT)): 1}
    assert [r["id"] for r in data(c.get(ORDER_URL, params={"warning": "late"}))["items"]] == [oid]
    assert data(c.get(ORDER_URL, params={"warning": "notice"}))["items"] == []
    assert data(c.get(ORDER_URL, params={"status": "30"}))["items"] == []
    assert [o["id"] for o in data(c.get(f"{ORDER_URL}/meta/owners"))] == [sx.world.emp["a2"]]
    assert [p["code"] for p in data(c.get(f"{ORDER_URL}/meta/processors"))] == ["NGC01"]
    res = c.get(f"{ORDER_URL}/export", params={"ids": str(oid)})
    assert res.status_code == 200 and res.content[:2] == b"PK"


def test_chi_tiet_va_nut_theo_vai(sx):
    rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid], "5000")["id"]
    a2 = data(sx.client_as(sx.world.actor("a2")).get(f"{ORDER_URL}/{oid}"))
    line = a2["lines"][0]
    assert line["qty_sent"] == "5020.000" and line["qty_remaining"] == "5020.000" and line["produce_label"] == "under"
    assert a2["requests"][0]["id"] == rid and a2["processor_check"] == "match"
    assert a2["actions"]["can_edit"] and a2["actions"]["can_change_status"]
    assert not a2["actions"]["can_set_cancelled"] and not a2["actions"]["can_edit_sent_date"]
    a3 = data(sx.client_as(manager(sx.world, "a3")).get(f"{ORDER_URL}/{oid}"))
    assert a3["actions"]["can_set_cancelled"] and a3["actions"]["can_edit"], "Quản lý làm được việc của Chuyên viên"


def test_sua_ca_don_doi_noi_gia_cong_thi_duyet_lai_bo_dong_tra_ve_cho(sx):
    two = [{"product_id": sx.cat.p1.id, "qty_carton": "50", "pack_size": 100},
           {"product_id": sx.cat.p2.id, "qty_carton": "10", "pack_size": 100}]
    rid, (l1, l2) = _approved_request(sx, lines=two)
    body = _order_body(sx, [], lines=[
        {"request_line_id": l1, "product_id": sx.cat.p1.id, "qty_ordered": "5000"},
        {"request_line_id": l2, "product_id": sx.cat.p2.id, "qty_ordered": "1000"}])
    c = sx.client_as(coordinator(sx.world, "a2"))
    out = data(c.post(ORDER_URL, json=body))
    detail = data(c.get(f"{ORDER_URL}/{out['id']}"))
    other = Supplier(code="NGC03", name="Nơi gia công ba", is_processor=True, is_active=True)
    sx.db.add(other)
    sx.db.commit()
    keep = detail["lines"][0]
    body = _order_body(sx, [], processor=other.id, lines=[
        {"id": keep["id"], "request_line_id": l1, "product_id": sx.cat.p1.id, "qty_ordered": "5000"}])
    saved = data(c.put(f"{ORDER_URL}/{out['id']}", json=body))
    assert saved["approval_reset"] is True and len(saved["lines"]) == 1
    second = lines_of(sx.db, rid)[1]
    assert second.qty_ordered == 0 and second.is_open, "dòng bị bỏ quay lại Chờ lên đơn"


def test_ngay_gui_chi_khi_du_duyet_roi_tu_chuyen_trang_thai(sx):
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    c = sx.client_as(sx.world.actor("a2"))
    today = date.today().isoformat()
    assert field_errors(c.patch(f"{ORDER_URL}/{oid}/dates", json={"sent_date": today})) == ["sent_date"]
    _approve_order(sx, oid)
    out = data(c.patch(f"{ORDER_URL}/{oid}/dates", json={"sent_date": today}))
    assert out["status"] == ProductionOrderStatus.NO_SCHEDULE
    assert out["status_changed"] == {"from_label": "Chưa gửi đơn", "to_label": "Chưa có lịch SX"}
    out = data(c.patch(f"{ORDER_URL}/{oid}/dates",
                       json={"expected_date": (date.today() + timedelta(days=14)).isoformat()}))
    assert out["status"] == ProductionOrderStatus.SCHEDULED and out["sent_date"] == today, "ô không gửi thì giữ"
    logs = sx.db.query(ProductionStatusLog).filter_by(order_id=oid).count()
    assert logs == 2


def test_doi_trang_thai_tay_huy_chi_quan_ly_tra_ve_tu_dong(sx):
    rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    out = data(a2.post(f"{ORDER_URL}/{oid}/status", json={"status": 130, "reason": "Nơi gia công báo chờ kiểm nhãn"}))
    assert out["status"] == 130 and out["status_mode"] == 2 and out["auto_status"] == ProductionOrderStatus.NOT_SENT
    assert a2.post(f"{ORDER_URL}/{oid}/status", json={"status": 130, "reason": ""}).status_code == 422
    assert field_errors(a2.post(f"{ORDER_URL}/{oid}/status", json={"status": 170, "reason": "x"})) == ["status"]
    assert a2.post(f"{ORDER_URL}/{oid}/status", json={"status": 180, "reason": "Hủy"}).status_code == 403
    a3 = sx.client_as(manager(sx.world, "a3"))
    out = data(a3.post(f"{ORDER_URL}/{oid}/status", json={"status": 180, "reason": "Khách hủy"}))
    assert out["status"] == ProductionOrderStatus.CANCELLED
    line = lines_of(sx.db, rid)[0]
    assert line.qty_ordered == 0 and line.is_open, "hủy đơn chưa nhận gì thì cả dòng quay lại chờ"
    assert a2.post(f"{ORDER_URL}/{oid}/status/auto").status_code == 403, "đơn đã hủy chỉ Quản lý đổi"
    out = data(a3.post(f"{ORDER_URL}/{oid}/status/auto"))
    assert out["status"] == ProductionOrderStatus.NOT_SENT and out["status_mode"] == 1


def test_dong_don_thieu_phai_co_ly_do_mo_lai_chi_quan_ly(sx):
    rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    assert field_errors(a2.post(f"{ORDER_URL}/{oid}/close", json={"reason": ""})) == ["reason"]
    out = data(a2.post(f"{ORDER_URL}/{oid}/close", json={"reason": "Nơi gia công ngừng làm"}))
    assert out["status"] == ProductionOrderStatus.COMPLETED and out["closed"] is True
    assert a2.post(f"{ORDER_URL}/{oid}/reopen").status_code == 403
    out = data(sx.client_as(manager(sx.world, "a3")).post(f"{ORDER_URL}/{oid}/reopen"))
    assert out["status"] == ProductionOrderStatus.NOT_SENT and out["closed"] is False


def test_dong_don_so_lech_thi_canh_bao_van_dong(sx):
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid], "100")["id"]
    line = sx.db.query(ProductionOrderLine).filter_by(order_id=oid).one()
    line.qty_received = Decimal("100")
    line.qty_produced = Decimal("120")
    sx.db.commit()
    out = data(sx.client_as(sx.world.actor("a2")).post(f"{ORDER_URL}/{oid}/close", json={"reason": ""}))
    assert [w["code"] for w in out["warnings"]] == ["numbers_mismatch"]
    assert out["status"] == ProductionOrderStatus.COMPLETED


def test_tach_don_mang_theo_dong_noi_va_giu_lai_mot_dong(sx):
    two = [{"product_id": sx.cat.p1.id, "qty_carton": "50", "pack_size": 100},
           {"product_id": sx.cat.p2.id, "qty_carton": "10", "pack_size": 100}]
    _, (l1, l2) = _approved_request(sx, lines=two)
    body = _order_body(sx, [], lines=[
        {"request_line_id": l1, "product_id": sx.cat.p1.id, "qty_ordered": "5000"},
        {"request_line_id": l2, "product_id": sx.cat.p2.id, "qty_ordered": "1000"}])
    c = sx.client_as(coordinator(sx.world, "a2"))
    oid = data(c.post(ORDER_URL, json=body))["id"]
    lines = data(c.get(f"{ORDER_URL}/{oid}"))["lines"]
    all_ids = [ln["id"] for ln in lines]
    assert c.post(f"{ORDER_URL}/{oid}/split", json={"line_ids": all_ids}).status_code == 400
    out = data(c.post(f"{ORDER_URL}/{oid}/split", json={"line_ids": [lines[1]["id"]]}))
    target = _order(sx, out["target_order_id"])
    assert target.split_from_id == oid and target.line_count == 1 and _order(sx, oid).line_count == 1
    link = sx.db.query(ProductionOrderLineRequest).filter_by(order_line_id=lines[1]["id"]).one()
    assert link.request_line_id == l2
    detail = data(c.get(f"{ORDER_URL}/{target.id}"))
    assert detail["split_from"] == {"id": oid, "code": f"DHSX{oid:05d}"} and detail["lines"][0]["line_no"] == 1


def test_bo_phan_con_lai_va_hoan_lai(sx):
    rid, (lid,) = _approved_request(sx)
    _create_order(sx, [lid], "4000")
    a2 = sx.client_as(sx.world.actor("a2"))
    assert a2.post(f"{ORDER_URL}/waiting-lines/{lid}/skip", json={"reason": ""}).status_code == 422
    data(a2.post(f"{ORDER_URL}/waiting-lines/{lid}/skip", json={"reason": "Kinh doanh chỉ cần 4.000"}))
    line = lines_of(sx.db, rid)[0]
    assert line.qty_skipped == Decimal("1000") and not line.is_open
    assert data(a2.get(f"{ORDER_URL}/waiting-lines"))["items"] == []
    assert a2.post(f"{ORDER_URL}/waiting-lines/{lid}/restore").status_code == 403
    a3 = sx.client_as(manager(sx.world, "a3"))
    skipped = data(a3.get(f"{ORDER_URL}/waiting-lines", params={"skipped": 1}))["items"]
    assert skipped[0]["can_restore"] and skipped[0]["skipped_by_name"] == "Nhân sự a2"
    data(a3.post(f"{ORDER_URL}/waiting-lines/{lid}/restore"))
    line = lines_of(sx.db, rid)[0]
    assert line.qty_skipped == 0 and line.is_open


def test_gui_duyet_chua_khai_luong_khong_chan(sx):
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    out = data(sx.client_as(sx.world.actor("a2")).post(f"{ORDER_URL}/{oid}/submit"))
    assert [w["code"] for w in out["warnings"]] == ["no_flow"]
    assert out["approval_state"] == ProductionApprovalState.NOT_SUBMITTED


def test_pham_vi_va_khong_co_khoa(sx):
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    b1 = sx.client_as(coordinator(sx.world, "b1"))
    assert data(b1.get(ORDER_URL))["items"] == []
    assert b1.get(f"{ORDER_URL}/{oid}").status_code == 404
    assert data(b1.get(f"{ORDER_URL}/waiting-lines"))["items"] == [], "dòng chờ của công ty khác không hiện"
    assert b1.post(f"{ORDER_URL}/waiting-lines/{lid}/skip", json={"reason": "x"}).status_code == 404
    a1 = sx.client_as(sx.world.actor("a1"))
    assert a1.get(ORDER_URL).status_code == 403, "Kinh doanh không có quyền đơn"


def test_phap_ly_chua_du_thong_tin_thi_bo_sung_phap_ly(sx):
    ensure_production_depts(sx.db)
    sx.db.commit()
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    legal = sx.db.query(ProductionDept).filter_by(code="PHAP_LY").one()
    line = sx.db.query(ProductionOrderLine).filter_by(order_id=oid).one()
    sx.db.add(ProductionOrderDeptInfo(order_line_id=line.id, dept_id=legal.id, state=int(DeptCommonState.NOT_ENOUGH)))
    sx.db.commit()
    c = sx.client_as(sx.world.actor("a2"))
    out = data(c.patch(f"{ORDER_URL}/{oid}", json={"note": "Chờ Pháp lý"}))
    assert out["status"] == ProductionOrderStatus.LEGAL_SUPPLEMENT and out["note"] == "Chờ Pháp lý"


def test_nap_bo_phan_chi_chen_them(sx):
    first = ensure_production_depts(sx.db)
    assert first == 7 + sum(len(f) for f in SYSTEM_FIELDS.values())
    sx.db.query(ProductionDept).filter_by(code="QLDL").one().name = "Tên quản trị đã sửa"
    sx.db.commit()
    assert ensure_production_depts(sx.db) == 0
    assert sx.db.query(ProductionDept).filter_by(code="QLDL").one().name == "Tên quản trị đã sửa"


def test_so_cau_doc_danh_sach_va_chi_tiet_trong_nguong(sx):
    """Hợp đồng mục 6.1 (6 câu) và 6.4 (8 câu), không tăng theo số dòng."""
    lines = [{"product_id": sx.cat.p1.id, "qty_carton": "1", "pack_size": 10} for _ in range(6)]
    _, line_ids = _approved_request(sx, lines=lines)
    oid = _create_order(sx, line_ids, "10")["id"]
    for _ in range(3):
        _, ids = _approved_request(sx)
        _create_order(sx, ids)
    c = sx.client_as(sx.world.actor("a2"))
    c.get(ORDER_URL)
    _, n_list = selects_during(sx.db, lambda: data(c.get(ORDER_URL)))
    _, n_detail = selects_during(sx.db, lambda: data(c.get(f"{ORDER_URL}/{oid}")))
    assert n_list <= 6, n_list
    assert n_detail <= 8, n_detail

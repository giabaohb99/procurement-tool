"""Lát c: Đơn hàng sản xuất tới bước gửi nơi gia công (hop-dong-api.md mục 6; plan mục 5.1, 15 điều 18–20, 30).

Dữ liệu giả từ `san_xuat_factory`: a1 Kinh doanh lập yêu cầu, a2 Chuyên viên (vai `mfg_coordinator`), a3 Quản lý sản xuất.
"""
from datetime import date, timedelta
from decimal import Decimal

from app.core.production_codes import (DeptCommonState, ProductionApprovalState, ProductionOrderStatus,
                                       ProductionRequestStatus)
from app.modules.production import order_approval_bridge as order_bridge  # noqa: F401  (nạp cầu nối để đăng ký hook)
from app.modules.production import request_approval_bridge as request_bridge
from app.modules.production.dept_seed import SYSTEM_FIELDS, ensure_production_depts
from app.modules.production.model import (ProductionDept, ProductionOrder, ProductionOrderDeptInfo,
                                          ProductionOrderLine, ProductionOrderLineRequest, ProductionRequest,
                                          ProductionStatusLog)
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
    """Đặt thẳng đơn đủ duyệt (phần chạy qua bộ máy thật ở bài duyệt nhiều nhánh)."""
    order = _order(sx, oid)
    order.approval_state = int(ProductionApprovalState.APPROVED)
    sx.db.commit()


def test_cho_len_don_dien_san_lap_don_va_tinh_lai_yeu_cau(sx):
    rid, (lid,) = _approved_request(sx)
    c = sx.client_as(coordinator(sx.world, "a2"))
    waiting = data(c.get(f"{ORDER_URL}/waiting-lines"))
    assert [r["request_line_id"] for r in waiting["items"]] == [lid]
    assert waiting["items"][0]["qty_remaining"] == "5000.000" and waiting["items"][0]["can_skip"] is True
    assert waiting["items"][0]["can_restore"] is False, "Chuyên viên không có quyền hoàn lại"
    code = sx.db.get(ProductionRequest, rid).code
    assert [r["request_line_id"] for r in data(c.get(f"{ORDER_URL}/waiting-lines", params={"q": code}))["items"]] == [lid]
    assert data(c.get(f"{ORDER_URL}/waiting-lines", params={"q": "KHONGCO%"}))["items"] == []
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
    order = _order(sx, out["id"])
    order.approval_state = int(ProductionApprovalState.RETURNED)   # đã gửi duyệt và bị trả lại
    sx.db.commit()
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
    assert field_errors(a2.post(f"{ORDER_URL}/{oid}/status", json={"status": 160, "reason": ""})) == ["reason"], \
        "điều 70: Tạm ngưng bắt lý do"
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


def _receive(sx, oid: int, qty: str) -> None:
    line = sx.db.query(ProductionOrderLine).filter_by(order_id=oid).first()
    line.qty_received = Decimal(qty)
    line.qty_produced = Decimal(qty)
    line.qty_invoiced = Decimal(qty)
    sx.db.commit()


def test_dong_don_thieu_phai_co_ly_do_mo_lai_chi_quan_ly(sx):
    rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["actions"]["can_close"] is False, "chưa nhận gì thì không có nút"
    assert a2.post(f"{ORDER_URL}/{oid}/close", json={"reason": "x"}).status_code == 409
    _receive(sx, oid, "3000")
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["actions"]["can_close"] is True
    assert field_errors(a2.post(f"{ORDER_URL}/{oid}/close", json={"reason": ""})) == ["reason"]
    out = data(a2.post(f"{ORDER_URL}/{oid}/close", json={"reason": "Nơi gia công ngừng làm"}))
    assert out["status"] == ProductionOrderStatus.COMPLETED and out["closed"] is True and out["warning"] is None
    assert a2.post(f"{ORDER_URL}/{oid}/reopen").status_code == 403
    out = data(sx.client_as(manager(sx.world, "a3")).post(f"{ORDER_URL}/{oid}/reopen"))
    assert out["status"] == ProductionOrderStatus.RECEIVING and out["closed"] is False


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
    assert field_errors(a2.post(f"{ORDER_URL}/waiting-lines/{lid}/skip", json={"reason": ""})) == ["reason"]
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



def test_lap_va_sua_ngoai_pham_vi_bi_chan_khong_lo_so(sx):
    """Rà lát c điểm chặn 1: Chuyên viên công ty B không lập đơn cho công ty A, không dùng dòng yêu cầu của A."""
    rid, (lid,) = _approved_request(sx)
    b1 = sx.client_as(coordinator(sx.world, "b1"))
    res = b1.post(ORDER_URL, json=_order_body(sx, [lid], "6000"))
    assert field_errors(res) == ["lines[1].request_line_id"]
    assert "5.000" not in res.text and "YCSX" not in res.text, "không lộ số chờ hay mã yêu cầu"
    assert lines_of(sx.db, rid)[0].qty_ordered == 0
    free = _order_body(sx, [], lines=[{"request_line_id": None, "product_id": sx.cat.p1.id, "qty_ordered": "5"}])
    assert field_errors(b1.post(ORDER_URL, json=free)) == ["company_id"], "công ty A ngoài phạm vi của b1"
    assert sx.db.query(ProductionOrder).count() == 0
    free["company_id"] = sx.world.co["B"]
    own = data(b1.post(ORDER_URL, json=free))["id"]
    free["company_id"] = sx.world.co["A"]
    assert field_errors(b1.put(f"{ORDER_URL}/{own}", json=free)) == ["company_id"]
    assert _order(sx, own).company_id == sx.world.co["B"]
    res = b1.post(f"{ORDER_URL}/{own}/lines", json={"request_line_id": lid, "product_id": sx.cat.p1.id,
                                                   "qty_ordered": "1000"})
    assert field_errors(res) == ["lines[2].request_line_id"], "thêm dòng lẻ cũng kiểm phạm vi (Q28)"
    assert lines_of(sx.db, rid)[0].qty_ordered == 0


def test_huy_don_dang_duyet_tra_ve_chua_gui_duyet(sx):
    """Rà lát c điểm chặn 2: hủy đơn đang duyệt thì đơn không kẹt ở *đang duyệt*."""
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    order = _order(sx, oid)
    order.approval_state = int(ProductionApprovalState.APPROVING)
    sx.db.commit()
    a3 = sx.client_as(manager(sx.world, "a3"))
    data(a3.post(f"{ORDER_URL}/{oid}/status", json={"status": 180, "reason": "Khách hủy"}))
    out = data(a3.post(f"{ORDER_URL}/{oid}/status/auto"))
    assert out["approval_state"] == ProductionApprovalState.NOT_SUBMITTED
    assert out["actions"]["can_edit"] and out["actions"]["can_submit"]
    assert data(a3.get(ORDER_URL, params={"approving": 1}))["items"] == []


def test_bien_canh_bao_tre_3_4_5_6_ngay(sx):
    from app.modules.production.order_rules import order_warning

    class _O:
        status = int(ProductionOrderStatus.NOT_SENT)
        sent_date = None
        send_delay_days = None

    today = date.today()
    expected = {3: None, 4: "notice", 5: "notice", 6: "late"}
    for days, want in expected.items():
        order = _O()
        order.order_date = today - timedelta(days=days)
        assert order_warning(order, today) == want, days
    order.status = int(ProductionOrderStatus.CANCELLED)
    assert order_warning(order, today) is None, "đơn hủy không cảnh báo"


def test_sua_ca_don_khi_dang_hoac_du_duyet_bi_chan(sx):
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    c = sx.client_as(sx.world.actor("a2"))
    for state in (ProductionApprovalState.APPROVING, ProductionApprovalState.APPROVED):
        order = _order(sx, oid)
        order.approval_state = int(state)
        sx.db.commit()
        assert c.put(f"{ORDER_URL}/{oid}", json=_order_body(sx, [lid])).status_code == 409


def test_chuyen_vien_khong_doi_trang_thai_don_da_huy(sx):
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    data(sx.client_as(manager(sx.world, "a3")).post(f"{ORDER_URL}/{oid}/status",
                                                     json={"status": 180, "reason": "Hủy"}))
    a2 = sx.client_as(sx.world.actor("a2"))
    assert a2.post(f"{ORDER_URL}/{oid}/status", json={"status": 130, "reason": "Mở lại"}).status_code == 403
    assert a3_reason_blank(sx, oid) == ["reason"]


def test_dat_tay_roi_ghi_ngay_may_khong_de_va_dong_don_khi_dat_tay(sx):
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    _approve_order(sx, oid)
    c = sx.client_as(sx.world.actor("a2"))
    data(c.post(f"{ORDER_URL}/{oid}/status", json={"status": 160, "reason": "Nơi gia công tạm dừng"}))
    out = data(c.patch(f"{ORDER_URL}/{oid}/dates", json={"sent_date": date.today().isoformat()}))
    assert out["status"] == 160 and out["auto_status"] == ProductionOrderStatus.NO_SCHEDULE
    _receive(sx, oid, "5000")
    out = data(c.post(f"{ORDER_URL}/{oid}/close", json={"reason": ""}))
    assert out["status"] == ProductionOrderStatus.COMPLETED and out["status_mode"] == 1
    assert out["manual_by_name"] == "", "đóng đơn xóa người đặt tay"


def test_ngay_du_kien_khi_chua_gui_thi_nhac_khong_chan(sx):
    """Điều 26: chưa có ngày gửi mà ghi ngày dự kiến thì nhắc, vẫn lưu."""
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    c = sx.client_as(sx.world.actor("a2"))
    later = (date.today() + timedelta(days=10)).isoformat()
    out = data(c.patch(f"{ORDER_URL}/{oid}/dates", json={"expected_date": later}))
    assert [w["code"] for w in out["warnings"]] == ["no_sent_date"] and out["expected_date"] == later


def test_tach_don_mo_khoa_phan_bo_phan_ghi(sx):
    """Điều 35: dòng chuyển sang đơn mới mang theo phần bộ phận đã ghi nhưng mở khóa."""
    from datetime import datetime

    ensure_production_depts(sx.db)
    sx.db.commit()
    two = [{"product_id": sx.cat.p1.id, "qty_carton": "50", "pack_size": 100},
           {"product_id": sx.cat.p2.id, "qty_carton": "10", "pack_size": 100}]
    _, (l1, l2) = _approved_request(sx, lines=two)
    body = _order_body(sx, [], lines=[
        {"request_line_id": l1, "product_id": sx.cat.p1.id, "qty_ordered": "5000"},
        {"request_line_id": l2, "product_id": sx.cat.p2.id, "qty_ordered": "1000"}])
    c = sx.client_as(coordinator(sx.world, "a2"))
    oid = data(c.post(ORDER_URL, json=body))["id"]
    moving = data(c.get(f"{ORDER_URL}/{oid}"))["lines"][1]["id"]
    nvl = sx.db.query(ProductionDept).filter_by(code="NVL").one()
    sx.db.add(ProductionOrderDeptInfo(order_line_id=moving, dept_id=nvl.id, state=1, locked_at=datetime.now(),
                                      data={"formula": "CT-01"}))
    sx.db.commit()
    data(c.post(f"{ORDER_URL}/{oid}/split", json={"line_ids": [moving]}))
    sx.db.expire_all()
    info = sx.db.query(ProductionOrderDeptInfo).filter_by(order_line_id=moving).one()
    assert info.locked_at is None and info.data == {"formula": "CT-01"}


def test_sua_them_bo_dong_le(sx):
    two = [{"product_id": sx.cat.p1.id, "qty_carton": "50", "pack_size": 100},
           {"product_id": sx.cat.p2.id, "qty_carton": "10", "pack_size": 100}]
    rid, (l1, l2) = _approved_request(sx, lines=two)
    oid = _create_order(sx, [l1], "5000")["id"]
    c = sx.client_as(sx.world.actor("a2"))
    out = data(c.post(f"{ORDER_URL}/{oid}/lines",
                      json={"request_line_id": l2, "product_id": sx.cat.p2.id, "qty_ordered": "1000"}))
    assert [ln["product_code"] for ln in out["lines"]] == ["SXA01", "SXA02"]
    second = out["lines"][1]["id"]
    out = data(c.patch(f"{ORDER_URL}/{oid}/lines/{second}", json={"qty_ordered": "800"}))
    assert out["lines"][1]["qty_ordered"] == "800.000" and lines_of(sx.db, rid)[1].qty_ordered == Decimal("800")
    out = data(c.delete(f"{ORDER_URL}/{oid}/lines/{second}"))
    assert len(out["lines"]) == 1 and lines_of(sx.db, rid)[1].qty_ordered == 0
    first = out["lines"][0]["id"]
    assert c.delete(f"{ORDER_URL}/{oid}/lines/{first}").status_code == 400, "đơn phải còn một dòng"


def test_tach_sang_don_dich_co_san(sx):
    two = [{"product_id": sx.cat.p1.id, "qty_carton": "50", "pack_size": 100},
           {"product_id": sx.cat.p2.id, "qty_carton": "10", "pack_size": 100}]
    _, (l1, l2) = _approved_request(sx, lines=two)
    body = _order_body(sx, [], lines=[
        {"request_line_id": l1, "product_id": sx.cat.p1.id, "qty_ordered": "5000"},
        {"request_line_id": l2, "product_id": sx.cat.p2.id, "qty_ordered": "1000"}])
    c = sx.client_as(coordinator(sx.world, "a2"))
    oid = data(c.post(ORDER_URL, json=body))["id"]
    target = data(c.post(ORDER_URL, json=_order_body(sx, [], lines=[
        {"request_line_id": None, "product_id": sx.cat.p1.id, "qty_ordered": "10"}])))["id"]
    assert [t["id"] for t in data(c.get(f"{ORDER_URL}/{oid}/split-targets"))] == [target]
    moving = data(c.get(f"{ORDER_URL}/{oid}"))["lines"][1]["id"]
    out = data(c.post(f"{ORDER_URL}/{oid}/split", json={"line_ids": [moving], "target_order_id": target}))
    assert out["target_order_id"] == target
    lines = data(c.get(f"{ORDER_URL}/{target}"))["lines"]
    assert [(ln["line_no"], ln["product_code"]) for ln in lines] == [(1, "SXA01"), (2, "SXA02")]


def test_so_cau_chi_tiet_don_dat_tay_va_dien_san(sx):
    """Đơn đặt tay, tách từ đơn khác: vẫn trong 8 câu; điền sẵn trong 4 câu (hợp đồng 6.3)."""
    two = [{"product_id": sx.cat.p1.id, "qty_carton": "50", "pack_size": 100},
           {"product_id": sx.cat.p2.id, "qty_carton": "10", "pack_size": 100}]
    _, (l1, l2) = _approved_request(sx, lines=two)
    body = _order_body(sx, [], lines=[
        {"request_line_id": l1, "product_id": sx.cat.p1.id, "qty_ordered": "5000"},
        {"request_line_id": l2, "product_id": sx.cat.p2.id, "qty_ordered": "1000"}])
    c = sx.client_as(coordinator(sx.world, "a2"))
    oid = data(c.post(ORDER_URL, json=body))["id"]
    moving = data(c.get(f"{ORDER_URL}/{oid}"))["lines"][1]["id"]
    target = data(c.post(f"{ORDER_URL}/{oid}/split", json={"line_ids": [moving]}))["target_order_id"]
    data(c.post(f"{ORDER_URL}/{target}/status", json={"status": 130, "reason": "Kiểm nhãn"}))
    c.get(ORDER_URL)
    _, n_detail = selects_during(sx.db, lambda: data(c.get(f"{ORDER_URL}/{target}")))
    _, n_prefill = selects_during(sx.db, lambda: data(c.get(f"{ORDER_URL}/prefill",
                                                            params={"request_line_ids": f"{l1},{l2}"})))
    assert n_detail <= 8, n_detail
    assert n_prefill <= 4, n_prefill


def a3_reason_blank(sx, oid: int) -> list[str]:
    """Lý do toàn khoảng trắng coi như thiếu (điều 37), xét bằng tài khoản có quyền đổi trạng thái đơn đã hủy."""
    return field_errors(sx.client_as(sx.world.actor("a3")).post(f"{ORDER_URL}/{oid}/status",
                                                                json={"status": 160, "reason": "   "}))


def test_t43_may_chu_18_gio_utc_lap_don_ngay_hom_sau(sx, monkeypatch):
    """Phiếu T43: máy chủ 18:00 UTC ngày D (01:00 giờ VN ngày D+1): lập yêu cầu và lập đơn ngày D+1 lưu được; cảnh báo trễ
    tính theo D+1."""
    from datetime import datetime as real_datetime
    from datetime import time

    from app.core import vn_time

    utc_evening = real_datetime.combine(date.today(), time(18, 0))

    class _Clock(real_datetime):
        @classmethod
        def utcnow(cls):
            return utc_evening

    monkeypatch.setattr(vn_time, "datetime", _Clock)
    d1 = date.today() + timedelta(days=1)
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat)
    body["request_date"] = d1.isoformat()
    rid = data(c.post(REQ_URL, json=body))["id"]
    request_bridge._on_approved(sx.db, rid, _Instance())
    lid = lines_of(sx.db, rid)[0].id
    order_body = _order_body(sx, [lid])
    order_body["order_date"] = d1.isoformat()
    a2 = sx.client_as(coordinator(sx.world, "a2"))
    oid = data(a2.post(ORDER_URL, json=order_body))["id"]
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["delay_days"] == 0, "đơn lập hôm nay theo lịch VN"
    order = _order(sx, oid)
    order.order_date = d1 - timedelta(days=4)
    sx.db.commit()
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["warning"] == "notice", "4 ngày tính tới D+1"
    assert [r["id"] for r in data(a2.get(ORDER_URL, params={"warning": "notice"}))["items"]] == [oid]


def test_danh_muc_cong_ty_lap_don_theo_pham_vi(sx):
    """Điều 34: ô Công ty chỉ hiện công ty người xem lập đơn được, khớp với điều kiện máy chủ kiểm khi lưu."""
    a2 = sx.client_as(coordinator(sx.world, "a2"))
    assert [c["id"] for c in data(a2.get(f"{ORDER_URL}/meta/companies"))] == [sx.world.co["A"]]
    a3 = sx.client_as(manager(sx.world, "a3"))
    assert {c["id"] for c in data(a3.get(f"{ORDER_URL}/meta/companies"))} >= {sx.world.co["A"], sx.world.co["B"]}
    assert sx.client_as(sx.world.actor("a1")).get(f"{ORDER_URL}/meta/companies").status_code == 403


def test_cong_so_lan_nhap_vao_dong_don_va_yeu_cau(sx):
    """Chuỗi tính lại sau lần nhập (thiết kế mục 6, 7): đã làm loại 1-3, có hóa đơn, nhận về loại 4 trừ 5, lần đã bỏ không tính."""
    from app.modules.production.model import ProductionReceipt
    from app.modules.production.order_status import apply_receipt_totals

    rid, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid], "5000")["id"]
    line = sx.db.query(ProductionOrderLine).filter_by(order_id=oid).one()
    today = date.today()
    rows = [(1, "3000", "HD01", False), (2, "20", "", False), (4, "2500", "", False), (5, "100", "", False),
            (1, "999", "", True)]
    for no, (kind, qty, invoice, cancelled) in enumerate(rows, start=1):
        sx.db.add(ProductionReceipt(order_id=oid, order_line_id=line.id, receipt_no=no, kind=kind, doc_date=today,
                                    qty=Decimal(qty), posted_qty=Decimal(0) if cancelled else Decimal(qty),
                                    invoice_no=invoice, is_cancelled=cancelled, state=3 if cancelled else 2))
    sx.db.commit()
    apply_receipt_totals(sx.db, [line.id])
    sx.db.commit()
    sx.db.expire_all()
    line = sx.db.get(ProductionOrderLine, line.id)
    assert (line.qty_produced, line.qty_invoiced, line.qty_received, line.qty_returned) == (
        Decimal("3020"), Decimal("3000"), Decimal("2400"), Decimal("100"))
    order = _order(sx, oid)
    assert order.status == ProductionOrderStatus.RECEIVING and order.last_receipt_date == today
    assert lines_of(sx.db, rid)[0].qty_received == Decimal("2400")


def _parallel_order_flow(sx, with_incident: bool = False):
    """Như cấu hình thật: chặng 1 Pháp lý, chặng 2 các bộ phận chạy cùng lúc. Người duyệt đích danh trong thế giới mẫu."""
    from app.modules.approval.flow_model import APPROVER_EMPLOYEE, BRANCH_ALL, SKIP_NONE, ApprovalFlow, ApprovalNode
    from app.modules.approval.flow_model import ApprovalSwitch

    flow = ApprovalFlow(entity="production_order", code="SX-DH", name="Duyệt đơn", is_active=True,
                        keep_approved_on_resubmit=True)
    sx.db.add(flow)
    sx.db.flush()
    people = {"PHAP_LY": sx.world.emp["khongtk"], "NVL": sx.world.emp["b1"], "VTBB": sx.world.emp["khongphong"],
              "SU_CO": sx.world.emp["khongcty"]}
    steps = [(1, "PHAP_LY", "", 0), (2, "NVL", "n1", BRANCH_ALL), (2, "VTBB", "n2", BRANCH_ALL)]
    if with_incident:
        steps.append((2, "SU_CO", "n3", BRANCH_ALL))
    for seq, code, key, mode in steps:
        sx.db.add(ApprovalNode(flow_id=flow.id, seq=seq, branch_key=key, name=code, approver_kind=APPROVER_EMPLOYEE,
                               approver_ref=str(people[code]), skip_duplicate=SKIP_NONE, branch_mode=mode,
                               branch_code=code))
    sx.db.add(ApprovalSwitch(entity="production_order", is_enabled=True))
    sx.db.commit()
    return people


def test_duyet_nhieu_nhanh_khoa_phan_bo_phan_va_dem_nhanh(sx):
    """Cầu nối G1: mỗi nhánh đủ duyệt khóa phần bộ phận đó, đếm số nhánh; đủ ba nhánh thì đơn đủ duyệt."""
    from app.modules.approval import action_service, instance_service
    from app.modules.approval.entity_hooks import branch_codes

    ensure_production_depts(sx.db)
    sx.db.commit()
    assert [b["code"] for b in branch_codes(sx.db, "production_order")][:3] == ["PHAP_LY", "NVL", "VTBB"]
    people = _parallel_order_flow(sx)
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    line = sx.db.query(ProductionOrderLine).filter_by(order_id=oid).one()
    depts = {d.code: d.id for d in sx.db.query(ProductionDept)}
    for code in ("PHAP_LY", "NVL", "VTBB"):
        sx.db.add(ProductionOrderDeptInfo(order_line_id=line.id, dept_id=depts[code], state=1))
    sx.db.commit()
    out = data(sx.client_as(sx.world.actor("a2")).post(f"{ORDER_URL}/{oid}/submit"))
    assert out["approval_state"] == ProductionApprovalState.APPROVING
    assert (out["approval_done"], out["approval_total"]) == (0, 3)

    codes = {dept_id: code for code, dept_id in depts.items()}

    def locked() -> set[str]:
        sx.db.expire_all()
        return {codes[info.dept_id] for info in sx.db.query(ProductionOrderDeptInfo).filter_by(order_line_id=line.id)
                if info.locked_at}

    instance = instance_service.running_instance(sx.db, "production_order", oid)
    action_service.approve(sx.db, instance, people["PHAP_LY"], 1, {}, branch_code="PHAP_LY")
    sx.db.commit()
    assert locked() == {"PHAP_LY"} and _order(sx, oid).approval_done == 1
    action_service.approve(sx.db, instance, people["NVL"], 1, {}, branch_code="NVL")
    sx.db.commit()
    assert locked() == {"PHAP_LY", "NVL"} and _order(sx, oid).approval_done == 2
    action_service.approve(sx.db, instance, people["VTBB"], 1, {}, branch_code="VTBB")
    sx.db.commit()
    order = _order(sx, oid)
    assert order.approval_state == ProductionApprovalState.APPROVED and order.approval_done == 3
    assert locked() == {"PHAP_LY", "NVL", "VTBB"}


def test_doi_noi_gia_cong_sau_tra_lai_thi_lan_gui_sau_duyet_lai_tu_dau(sx, monkeypatch):
    from app.modules.approval import instance_service

    _parallel_order_flow(sx)
    other = Supplier(code="NGC04", name="Nơi gia công bốn", is_processor=True, is_active=True)
    sx.db.add(other)
    sx.db.commit()
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    order = _order(sx, oid)
    order.approval_state = int(ProductionApprovalState.RETURNED)
    sx.db.commit()
    c = sx.client_as(sx.world.actor("a2"))
    line_id = data(c.get(f"{ORDER_URL}/{oid}"))["lines"][0]["id"]
    body = _order_body(sx, [], processor=other.id, lines=[
        {"id": line_id, "request_line_id": lid, "product_id": sx.cat.p1.id, "qty_ordered": "5000"}])
    assert data(c.put(f"{ORDER_URL}/{oid}", json=body))["approval_reset"] is True
    assert _order(sx, oid).approval_restart is True
    seen = {}
    real_start = instance_service.start

    def spy(*args, **kwargs):
        seen["restart"] = kwargs.get("restart_approvals")
        return real_start(*args, **kwargs)

    monkeypatch.setattr(instance_service, "start", spy)
    data(c.post(f"{ORDER_URL}/{oid}/submit"))
    assert seen["restart"] is True and _order(sx, oid).approval_restart is False


def test_su_co_sua_so_mau_va_bao_nguoi_da_duyet_khi_doi_so_dat(sx):
    """Điều 36: người đang duyệt nhánh Sự cố chỉ sửa được số mẫu; đổi số đặt lúc đang duyệt thì báo người đã duyệt."""
    from app.modules.approval import action_service, instance_service
    from app.modules.notification.model import Notification

    people = _parallel_order_flow(sx, with_incident=True)
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    data(a2.post(f"{ORDER_URL}/{oid}/submit"))
    instance = instance_service.running_instance(sx.db, "production_order", oid)
    action_service.approve(sx.db, instance, people["PHAP_LY"], 1, {}, branch_code="PHAP_LY")
    action_service.approve(sx.db, instance, people["NVL"], 1, {}, branch_code="NVL")
    sx.db.commit()
    line_id = data(a2.get(f"{ORDER_URL}/{oid}"))["lines"][0]["id"]

    sx.world.grant("khongcty", "production_order", "own", actions=("read",))
    incident = sx.client_as(sx.world.actor("khongcty"))
    out = data(incident.patch(f"{ORDER_URL}/{oid}/lines/{line_id}", json={"qty_sample": "30"}))
    assert out["lines"][0]["qty_sample"] == "30.000"
    assert incident.patch(f"{ORDER_URL}/{oid}/lines/{line_id}", json={"qty_ordered": "1"}).status_code == 403
    sx.world.grant("khongphong", "production_order", "own", actions=("read",))
    other = sx.client_as(sx.world.actor("khongphong"))
    assert other.patch(f"{ORDER_URL}/{oid}/lines/{line_id}", json={"qty_sample": "1"}).status_code == 403

    before = sx.db.query(Notification).count()
    data(a2.patch(f"{ORDER_URL}/{oid}/lines/{line_id}", json={"qty_ordered": "4500"}))
    notes = sx.db.query(Notification).order_by(Notification.id).all()[before:]
    approved_users = {sx.world.user_id("b1")}   # Pháp lý (khongtk) không có tài khoản
    assert {n.user_id for n in notes} == approved_users
    assert "5.000 -> 4.500" in notes[0].body and notes[0].link == f"/production/orders/{oid}"


def test_khung_ghi_bo_phan_luu_kiem_kieu_duyet_thi_khoa(sx):
    """Mục 6.9: người đang duyệt nhánh NVL mở khung, lưu (kiểm kiểu ô, ô lạ chỉ nhắc), Lưu và duyệt thì phần đó khóa."""
    from app.modules.approval import action_service, instance_service

    ensure_production_depts(sx.db)
    sx.db.commit()
    people = _parallel_order_flow(sx)
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    data(a2.post(f"{ORDER_URL}/{oid}/submit"))
    line_id = data(a2.get(f"{ORDER_URL}/{oid}"))["lines"][0]["id"]
    frame = data(a2.get(f"{ORDER_URL}/{oid}/depts/NVL"))
    assert frame["can_edit"] is False and frame["has_ready_dates"] is True
    assert "formula" in [f["field_key"] for f in frame["fields"]]
    assert {o["label"] for o in frame["state_options"]} >= {"Đủ tồn", "Mua"}

    instance = instance_service.running_instance(sx.db, "production_order", oid)
    action_service.approve(sx.db, instance, people["PHAP_LY"], 1, {}, branch_code="PHAP_LY")
    sx.db.commit()
    sx.world.grant("b1", "production_order", "own", actions=("read",))
    nvl = sx.client_as(sx.world.actor("b1"))
    assert data(nvl.get(f"{ORDER_URL}/{oid}/depts/NVL"))["can_edit"] is True, "ngoài phạm vi vẫn mở qua việc duyệt"
    bad = {"rows": [{"order_line_id": line_id, "state": 3, "ready_date_internal": "2027-01-05",
                     "values": {"semi_mfg_date": "không phải ngày", "formula": "CT-01"}}]}
    assert field_errors(nvl.put(f"{ORDER_URL}/{oid}/depts/NVL", json=bad)) == ["rows[1].values.semi_mfg_date"]
    good = {"rows": [{"order_line_id": line_id, "state": 3, "ready_date_internal": "2027-01-05",
                      "values": {"formula": "CT-01", "o_la": "x"}}]}
    out = data(nvl.put(f"{ORDER_URL}/{oid}/depts/NVL", json=good))
    assert [w["code"] for w in out["warnings"]] == ["unknown_field"]
    assert out["rows"][0]["values"] == {"formula": "CT-01"} and out["rows"][0]["ready_date_internal"] == "2027-01-05"
    assert nvl.put(f"{ORDER_URL}/{oid}/depts/VTBB", json=good).status_code == 403, "không giữ việc nhánh VTBB"
    out = data(nvl.post(f"{ORDER_URL}/{oid}/depts/NVL/approve", json={**good, "comment": "Đã kiểm nguyên liệu"}))
    assert [w["code"] for w in out["warnings"]] == ["unknown_field", "not_passing"], "trạng thái Mua chưa đạt: nhắc"
    view = data(a2.get(f"{ORDER_URL}/{oid}/depts/NVL"))
    assert view["locked"] is True and view["approved_by_name"] == "Nhân sự b1" and view["can_edit"] is False
    assert _order(sx, oid).approval_done == 2


def test_ra_rap_agent6_tach_trung_dong_va_nhac_vuot(sx):
    """Rà ráp của Agent 6: tách sang đơn đã có cùng dòng yêu cầu bị từ chối theo ô; sửa đơn đặt vượt vẫn nhắc;
    khôi phục đơn đã hủy mà dòng đã lên đơn khác thì nhắc vượt; mã hàng danh sách không lặp."""
    rid, (lid,) = _approved_request(sx)   # 5.000
    c = sx.client_as(coordinator(sx.world, "a2"))
    target = data(c.post(ORDER_URL, json=_order_body(sx, [lid], "500")))["id"]
    src = data(c.post(ORDER_URL, json=_order_body(sx, [], lines=[
        {"request_line_id": lid, "product_id": sx.cat.p1.id, "qty_ordered": "100"},
        {"request_line_id": None, "product_id": sx.cat.p1.id, "qty_ordered": "5"}])))["id"]
    moving = data(c.get(f"{ORDER_URL}/{src}"))["lines"][0]["id"]
    res = c.post(f"{ORDER_URL}/{src}/split", json={"line_ids": [moving], "target_order_id": target})
    assert field_errors(res) == ["target_order_id"]
    assert data(c.get(ORDER_URL, params={"q": f"DHSX{src:05d}"}))["items"][0]["product_codes"] == ["SXA01"]

    line = data(c.get(f"{ORDER_URL}/{target}"))["lines"][0]
    body = _order_body(sx, [], lines=[{"id": line["id"], "request_line_id": lid, "product_id": sx.cat.p1.id,
                                       "qty_ordered": "5500"}])
    out = data(c.put(f"{ORDER_URL}/{target}", json=body))
    assert [w["code"] for w in out["warnings"]] == ["over_request"]
    out = data(c.put(f"{ORDER_URL}/{target}", json=body))
    assert [w["code"] for w in out["warnings"]] == ["over_request"], "đã đặt vượt rồi sửa lại vẫn nhắc"
    assert out["warnings"][0]["message"] == "Dòng 1: đặt 5.500, còn chờ 4.900"

    a3 = sx.client_as(manager(sx.world, "a3"))
    data(a3.post(f"{ORDER_URL}/{target}/status", json={"status": 180, "reason": "Hủy"}))
    data(c.post(ORDER_URL, json=_order_body(sx, [lid], "4900")))
    out = data(a3.post(f"{ORDER_URL}/{target}/status/auto"))
    assert [w["code"] for w in out["warnings"]] == ["over_request"]


def test_dieu_41_dong_thieu_tra_phan_thieu_ve_cho_mo_lai_thi_tinh_lai(sx):
    """Đặt 2.100, nhận 500, đóng: 1.600 quay lại chờ. Mở lại: lại tính đã lên 2.100; đã lên nơi khác thì nhắc vượt."""
    lines = [{"product_id": sx.cat.p1.id, "qty_carton": "21", "pack_size": 100}]
    rid, (lid,) = _approved_request(sx, lines=lines)
    oid = _create_order(sx, [lid], "2100")["id"]
    _receive(sx, oid, "500")
    from app.modules.production.order_status import refresh_order

    refresh_order(sx.db, _order(sx, oid))
    sx.db.commit()
    c = sx.client_as(sx.world.actor("a2"))
    data(c.post(f"{ORDER_URL}/{oid}/close", json={"reason": "Nơi gia công chỉ làm được 500"}))
    line = lines_of(sx.db, rid)[0]
    assert line.qty_ordered == Decimal("500") and line.is_open, "1.600 quay lại Chờ lên đơn"
    assert data(c.get(f"{ORDER_URL}/waiting-lines"))["items"][0]["qty_remaining"] == "1600.000"
    data(c.post(ORDER_URL, json=_order_body(sx, [lid], "1600")))
    out = data(sx.client_as(manager(sx.world, "a3")).post(f"{ORDER_URL}/{oid}/reopen"))
    assert [w["code"] for w in out["warnings"]] == ["over_request"], "1.600 đã lên đơn khác: nhắc, không chặn"
    assert lines_of(sx.db, rid)[0].qty_ordered == Decimal("3700")


def test_phap_ly_luu_chua_du_tt_thi_bo_sung_phap_ly(sx):
    """Rà ráp lượt hai của Agent 6: lưu khối Pháp lý ở *Chưa đủ TT duyệt* thì đơn sang *Bổ sung Pháp lý* ngay; sửa lại thì về."""
    ensure_production_depts(sx.db)
    sx.db.commit()
    people = _parallel_order_flow(sx)
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    data(a2.post(f"{ORDER_URL}/{oid}/submit"))
    line_id = data(a2.get(f"{ORDER_URL}/{oid}"))["lines"][0]["id"]
    #  Người duyệt Pháp lý trong luồng mẫu là nhân sự không tài khoản; đổi sang a3 để gọi API.
    from app.modules.approval.instance_model import ApprovalTask

    sx.db.query(ApprovalTask).filter(ApprovalTask.assignee_employee_id == people["PHAP_LY"]).update(
        {ApprovalTask.assignee_employee_id: sx.world.emp["a3"]}, synchronize_session=False)
    sx.db.commit()
    legal = sx.client_as(manager(sx.world, "a3"))
    body = {"rows": [{"order_line_id": line_id, "state": int(DeptCommonState.NOT_ENOUGH), "values": {}}]}
    out = data(legal.put(f"{ORDER_URL}/{oid}/depts/PHAP_LY", json=body))
    assert out["rows"][0]["state"] == int(DeptCommonState.NOT_ENOUGH)
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["status"] == ProductionOrderStatus.LEGAL_SUPPLEMENT
    body["rows"][0]["state"] = int(DeptCommonState.OK)
    data(legal.put(f"{ORDER_URL}/{oid}/depts/PHAP_LY", json=body))
    assert data(a2.get(f"{ORDER_URL}/{oid}"))["status"] == ProductionOrderStatus.NOT_SENT


def test_tien_do_san_xuat_mot_dong_moi_lan_nhap_va_dong_chua_nhap(sx):
    """Mục 7.4: đơn hai dòng, dòng 1 có hai lần nhập (một đã bỏ), dòng 2 chưa nhập: ra ba dòng; lọc, sắp, xuất Excel."""
    from app.modules.production.model import ProductionReceipt

    two = [{"product_id": sx.cat.p1.id, "qty_carton": "50", "pack_size": 100},
           {"product_id": sx.cat.p2.id, "qty_carton": "10", "pack_size": 100}]
    _, (l1, l2) = _approved_request(sx, lines=two)
    body = _order_body(sx, [], lines=[
        {"request_line_id": l1, "product_id": sx.cat.p1.id, "qty_ordered": "5000"},
        {"request_line_id": l2, "product_id": sx.cat.p2.id, "qty_ordered": "1000"}])
    c = sx.client_as(coordinator(sx.world, "a2"))
    oid = data(c.post(ORDER_URL, json=body))["id"]
    first, second = data(c.get(f"{ORDER_URL}/{oid}"))["lines"]
    today = date.today()
    for no, (kind, qty, cancelled) in enumerate([(1, "3000", False), (4, "999", True), (4, "2000", False)], start=1):
        sx.db.add(ProductionReceipt(order_id=oid, order_line_id=first["id"], receipt_no=no, kind=kind, doc_date=today,
                                    qty=Decimal(qty), posted_qty=Decimal(0) if cancelled else Decimal(qty),
                                    lab_sent_date=today if no == 1 else None, is_cancelled=cancelled,
                                    state=3 if cancelled else 2))
    line = sx.db.get(ProductionOrderLine, first["id"])
    line.qty_received = Decimal("2000")
    sx.db.commit()
    url = "/api/production-progress"
    page = data(c.get(url))
    assert page["total"] == 3
    keys = {(r["order_line_id"], r["receipt_id"] is not None) for r in page["items"]}
    assert keys == {(first["id"], True), (second["id"], False)} and len(page["items"]) == 3
    row = next(r for r in page["items"] if r["receipt_kind"] == 1)
    assert row["lab_sent_date"] == today.isoformat() and row["receive_state"] == "partial"
    assert row["request_code"].startswith("YCSX") and row["processor_name"] == "Nơi gia công một"
    assert data(c.get(url, params={"receive_state": "none"}))["total"] == 1
    assert data(c.get(url, params={"q": "SXA02"}))["total"] == 1
    ordered = data(c.get(url, params={"sort": "doc_date", "order": "asc"}))["items"]
    assert ordered[-1]["receipt_id"] is None, "dòng chưa có lần nhập nằm cuối khi sắp theo cột lần nhập"
    assert data(c.get(url, params={"sort": "warning"}))["total"] == 3
    res = c.get(f"{url}/export")
    assert res.status_code == 200 and res.content[:2] == b"PK"
    #  Plan mục 11 (A1 nhắc 26/12): Kinh doanh xem được tiến độ của yêu cầu trong phạm vi mình, không xem đơn của người khác.
    assert {r["order_line_id"] for r in data(sx.client_as(sx.world.actor("a1")).get(url))["items"]} == {
        first["id"], second["id"]}
    b1 = sx.client_as(coordinator(sx.world, "b1"))
    assert data(b1.get(url))["total"] == 0


def test_ra_lat_d_so_cau_popup_va_the_null_va_bao_khi_sua_so_dat(sx):
    """Rà lát d của Agent 4: popup dòng và thẻ Nhập kho trong ngân sách câu; sửa lần nhập gửi null ô bắt buộc báo theo ô;
    sửa số đặt ở popup lúc đang duyệt cũng báo người đã duyệt."""
    from app.modules.approval import action_service, instance_service
    from app.modules.notification.model import Notification
    from app.modules.production.model import ProductionReceipt

    people = _parallel_order_flow(sx)
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    c = sx.client_as(sx.world.actor("a2"))
    line_id = data(c.get(f"{ORDER_URL}/{oid}"))["lines"][0]["id"]
    for no in (1, 2, 3):
        sx.db.add(ProductionReceipt(order_id=oid, order_line_id=line_id, receipt_no=no, kind=1, doc_date=date.today(),
                                    qty=Decimal("10"), posted_qty=Decimal("10"), state=2))
    sx.db.commit()
    c.get(f"{ORDER_URL}/{oid}")
    popup, n_popup = selects_during(sx.db, lambda: data(c.get(f"{ORDER_URL}/{oid}/lines/{line_id}")))
    card, n_card = selects_during(sx.db, lambda: data(c.get(f"{ORDER_URL}/{oid}/receipts")))
    assert len(popup["receipts"]) == 3 and card["active_count"] == 3
    assert n_popup <= 5, n_popup   # phạm vi xem, quyền ghi, dòng, lần nhập, kho điền sẵn
    assert n_card <= 4, n_card

    rid = popup["receipts"][0]["id"]
    res = c.post(f"{ORDER_URL}/{oid}/lines/{line_id}/receipts", json={"update": [{"id": rid, "qty": None}]})
    assert "update[0].qty" in field_errors(res), "null ở ô bắt buộc: 400 theo ô, không 500"

    data(c.post(f"{ORDER_URL}/{oid}/submit"))
    instance = instance_service.running_instance(sx.db, "production_order", oid)
    action_service.approve(sx.db, instance, people["PHAP_LY"], 1, {}, branch_code="PHAP_LY")
    action_service.approve(sx.db, instance, people["NVL"], 1, {}, branch_code="NVL")
    sx.db.commit()
    before = sx.db.query(Notification).count()
    data(c.post(f"{ORDER_URL}/{oid}/lines/{line_id}/receipts", json={"qty_ordered": "4000"}))
    notes = sx.db.query(Notification).order_by(Notification.id).all()[before:]
    assert {n.user_id for n in notes} == {sx.world.user_id("b1")}, "người duyệt NVL có tài khoản được báo"


def test_dieu_42_loi_cong_ty_cung_luot_voi_loi_dong(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat, company="B", submit=True,
                        lines=[{"product_id": sx.cat.p1.id, "qty_carton": "0", "pack_size": 1}])
    assert set(field_errors(c.post(REQ_URL, json=body))) >= {"company_id", "lines[1].qty_carton"}


def test_chua_co_kho_bat_so_van_luu_lan_nhap_ghi_so_loi(sx):
    """Rà chéo Agent 3: nơi gia công chưa có kho bật sổ thì lần nhập vẫn lưu, ghi sổ lỗi kèm câu; dựng kho xong bấm Làm lại."""
    from app.core.production_codes import ProductionReceiptState

    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    c = sx.client_as(sx.world.actor("a2"))
    line_id = data(c.get(f"{ORDER_URL}/{oid}"))["lines"][0]["id"]
    out = data(c.post(f"{ORDER_URL}/{oid}/lines/{line_id}/receipts",
                      json={"create": [{"kind": 1, "doc_date": date.today().isoformat(), "qty": "100"}]}))
    assert out["summary"] == {"created": 0, "updated": 0, "cancelled": 0, "failed": 1, "pending": 0}
    assert out["receipts"][0]["state"] == ProductionReceiptState.FAILED and out["receipts"][0]["sync_error"]


def test_the_cong_no_can_khoa_gia_va_sua_don_gia(sx):
    """Hợp đồng 8.1: thẻ Công nợ và sửa đơn giá cần `production_price`; Chuyên viên không có khóa giá thì 403."""
    _, (lid,) = _approved_request(sx)
    oid = _create_order(sx, [lid])["id"]
    a2 = sx.client_as(sx.world.actor("a2"))
    line_id = data(a2.get(f"{ORDER_URL}/{oid}"))["lines"][0]["id"]
    assert a2.get(f"{ORDER_URL}/{oid}/payables").status_code == 403
    assert a2.patch(f"{ORDER_URL}/{oid}/lines/{line_id}/price", json={"unit_price": "1000"}).status_code == 403
    sx.world.grant("a2", "production_price", "company", actions=("read", "write"))
    out = data(a2.patch(f"{ORDER_URL}/{oid}/lines/{line_id}/price", json={"unit_price": "1000"}))
    assert out["warnings"] == []
    card = data(a2.get(f"{ORDER_URL}/{oid}/payables"))
    assert card["lines"][0]["unit_price"] == "1000.0000" and card["entries"] == [] and card["payable"] == "0"
    pre = data(a2.get(f"{ORDER_URL}/{oid}/payment-request-prefill"))
    assert pre["source_type"] == "production" and pre["payable_ids"] == []

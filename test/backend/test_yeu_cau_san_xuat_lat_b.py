"""Lát b: Yêu cầu sản xuất (hop-dong-api.md mục 5; plan mục 15 điều 18, 19, 20, 22). Dữ liệu giả từ `san_xuat_factory`."""
from datetime import date, timedelta
from decimal import Decimal

from app.core.production_codes import ProductionOrderStatus, ProductionRequestStatus
from app.modules.production import request_approval_bridge as bridge
from app.modules.production.recompute import recompute_requests
from san_xuat_factory import (REQ_URL, add_order_for, client_as, data, field_errors, lines_of, request_body,  # noqa: F401
                              request_row, sales, sx)


class _Instance:
    updated_by = 0
    finish_reason = ""


def _create(sx, key="a1", **kw) -> dict:
    c = sx.client_as(sales(sx.world, key))
    return data(c.post(REQ_URL, json=request_body(sx.world, sx.cat, **kw)))


def _approve(sx, request_id: int) -> None:
    bridge._on_approved(sx.db, request_id, _Instance())


def test_lap_nhap_cap_so_tinh_so_le_va_ghi_nguoi_lap(sx):
    out = _create(sx)
    assert out["code"] == f"YCSX{out['id']:05d}"
    assert out["status"] == ProductionRequestStatus.DRAFT and out["status_label"] == "Nháp"
    line = out["lines"][0]
    assert line["qty"] == "5000.000" and line["qty_remaining"] == "5000.000"
    assert data(sx.client_as(sx.world.actor("a1")).put(f"{REQ_URL}/{out['id']}", json=request_body(
        sx.world, sx.cat, lines=[{"product_id": sx.cat.p1.id, "qty_carton": "0", "pack_size": 1}])))[
        "lines"][0]["qty_remaining"] == "0.000", "số 0 cũng ba số lẻ như mọi ô số lượng"
    assert line["lead_days"] == 25 and line["product_name"] == "Thành phẩm A01"
    assert line["legal_name"] == "Tên pháp lý A01" and line["wish_processor_name"] == "Nơi gia công một"
    assert out["requester_name"] == "Nhân sự a1" and out["department_name"] == "Phòng Kế toán"
    assert out["actions"]["can_edit"] and out["actions"]["can_cancel"] and not out["actions"]["can_approve"]


def test_gui_duyet_kiem_du_va_tra_het_loi_theo_o(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat, submit=True, lines=[
        {"product_id": sx.cat.p1.id, "qty_carton": "0", "pack_size": 10, "need_date": None},
        {"product_id": 999999, "qty_carton": "5", "pack_size": 10, "need_date": None},
    ])
    fields = field_errors(c.post(REQ_URL, json=body))
    assert set(fields) == {"lines[1].qty_carton", "lines[1].need_date", "lines[2].product_id", "lines[2].need_date"}
    assert sx.db.query(bridge.ProductionRequest).count() == 0, "lỗi thì không lưu gì"


def test_so_am_va_qua_dai_bi_chan_o_schema(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat)
    body["lines"][0]["min_sale_price"] = "-1"
    assert c.post(REQ_URL, json=body).status_code == 422
    body = request_body(sx.world, sx.cat)
    body["note"] = "x" * 501
    assert c.post(REQ_URL, json=body).status_code == 422


def test_chua_khai_luong_thi_khong_chan_luu_va_bao_canh_bao(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    out = data(c.post(REQ_URL, json=request_body(sx.world, sx.cat, submit=True)))
    assert out["status"] == ProductionRequestStatus.DRAFT
    assert [w["code"] for w in out["warnings"]] == ["no_flow"]


def test_pham_vi_cung_phong_chi_xem_khac_cong_ty_khong_thay(sx):
    out = _create(sx, "a1")
    rid = out["id"]
    a2 = sx.client_as(sales(sx.world, "a2"))
    assert data(a2.get(f"{REQ_URL}/{rid}"))["actions"]["can_edit"] is False
    assert a2.put(f"{REQ_URL}/{rid}", json=request_body(sx.world, sx.cat)).status_code == 404
    assert [r["id"] for r in data(a2.get(REQ_URL))["items"]] == [rid]
    b1 = sx.client_as(sales(sx.world, "b1"))
    assert data(b1.get(REQ_URL))["items"] == []
    assert b1.get(f"{REQ_URL}/{rid}").status_code == 404
    assert b1.get(f"{REQ_URL}/{rid}/orders").status_code == 404


def test_khong_co_khoa_thi_403(sx):
    c = sx.client_as(sx.world.actor("a3"))
    assert c.get(REQ_URL).status_code == 403
    assert c.post(REQ_URL, json=request_body(sx.world, sx.cat)).status_code == 403


def test_danh_sach_loc_dem_theo_trang_thai_va_tran_200(sx):
    first = _create(sx, "a1")
    second = _create(sx, "a1", lines=[{"product_id": sx.cat.p2.id, "qty_carton": "1", "pack_size": 12,
                                       "need_date": date.today().isoformat()}])
    _approve(sx, second["id"])
    c = sx.client_as(sx.world.actor("a1"))
    page = data(c.get(REQ_URL, params={"status": "30"}))
    assert [r["id"] for r in page["items"]] == [second["id"]]
    assert page["status_counts"] == {"10": 1, "30": 1}, "đếm theo trạng thái bỏ qua chính ô trạng thái"
    assert page["items"][0]["received_pct"] == "0.00"
    found = data(c.get(REQ_URL, params={"q": "SXA01"}))
    assert [r["id"] for r in found["items"]] == [first["id"]]
    assert found["items"][0]["received_pct"] is None, "chưa duyệt thì chưa có phần trăm"
    assert c.get(REQ_URL, params={"page_size": 201}).status_code == 422
    ordered = data(c.get(REQ_URL, params={"sort": "code", "order": "asc"}))
    assert [r["id"] for r in ordered["items"]] == [first["id"], second["id"]]


def test_duyet_mo_cho_len_don_roi_tinh_lai_theo_don(sx):
    out = _create(sx)
    rid = out["id"]
    _approve(sx, rid)
    req, line = request_row(sx.db, rid), lines_of(sx.db, rid)[0]
    assert req.status == ProductionRequestStatus.APPROVED and line.is_open
    order = add_order_for(sx.db, line, qty=Decimal("4000"), processor_id=sx.cat.ngc.id, company_id=sx.world.co["A"])
    recompute_requests(sx.db, [rid])
    sx.db.commit()
    line = lines_of(sx.db, rid)[0]
    assert request_row(sx.db, rid).status == ProductionRequestStatus.IN_PROGRESS
    assert line.qty_ordered == Decimal("4000") and line.is_open, "còn 1.000 chờ lên đơn"
    # Bỏ phần còn lại 1.000 và nhận đủ 4.000 thì Hoàn thành (điều 18, 19).
    line.qty_skipped = Decimal("1000")
    from app.modules.production.model import ProductionOrderLine
    order_line = sx.db.query(ProductionOrderLine).filter_by(order_id=order.id).one()
    order_line.qty_received = Decimal("4000")
    recompute_requests(sx.db, [rid])
    sx.db.commit()
    assert request_row(sx.db, rid).status == ProductionRequestStatus.IN_PROGRESS, "đơn chưa đóng thì chưa xong"
    sx.db.get(type(order), order.id).status = int(ProductionOrderStatus.COMPLETED)
    recompute_requests(sx.db, [rid])
    sx.db.commit()
    req, line = request_row(sx.db, rid), lines_of(sx.db, rid)[0]
    assert req.status == ProductionRequestStatus.COMPLETED and not line.is_open
    assert req.received_pct == Decimal("100.00"), "4.000 nhận trên 4.000 còn hiệu lực (đã bỏ 1.000)"


def test_don_huy_van_tinh_so_da_nhan_phan_chua_nhan_quay_lai_cho(sx):
    out = _create(sx)
    rid = out["id"]
    _approve(sx, rid)
    line = lines_of(sx.db, rid)[0]
    add_order_for(sx.db, line, status=ProductionOrderStatus.CANCELLED, processor_id=sx.cat.ngc.id,
                  company_id=sx.world.co["A"], received=Decimal("3000"))
    recompute_requests(sx.db, [rid])
    sx.db.commit()
    line = lines_of(sx.db, rid)[0]
    assert line.qty_received == Decimal("3000") and line.qty_ordered == Decimal("3000")
    assert line.is_open and request_row(sx.db, rid).status == ProductionRequestStatus.IN_PROGRESS


def test_don_tam_ngung_lam_yeu_cau_dang_vuong(sx):
    out = _create(sx)
    rid = out["id"]
    _approve(sx, rid)
    add_order_for(sx.db, lines_of(sx.db, rid)[0], status=ProductionOrderStatus.PAUSED, processor_id=sx.cat.ngc.id,
                  company_id=sx.world.co["A"])
    recompute_requests(sx.db, [rid])
    sx.db.commit()
    c = sx.client_as(sx.world.actor("a1"))
    page = data(c.get(REQ_URL, params={"blocked": 1}))
    assert [r["id"] for r in page["items"]] == [rid]
    assert page["items"][0]["blocked_statuses"] == [ProductionOrderStatus.PAUSED]


def test_the_don_lien_ket_kinh_doanh_khong_co_ma_don(sx):
    out = _create(sx)
    rid = out["id"]
    _approve(sx, rid)
    order = add_order_for(sx.db, lines_of(sx.db, rid)[0], processor_id=sx.cat.ngc.id, company_id=sx.world.co["A"])
    c = sx.client_as(sx.world.actor("a1"))
    card = data(c.get(f"{REQ_URL}/{rid}/orders"))
    assert card["can_open_order"] is False and card["order_count"] == 1
    assert "order_id" not in card["items"][0] and card["items"][0]["order_code"] == order.code
    sx.world.grant("a1", "production_order", "company", actions=("read",))
    card = data(c.get(f"{REQ_URL}/{rid}/orders"))
    assert card["can_open_order"] is True and card["items"][0]["order_id"] == order.id
    assert data(c.get(f"{REQ_URL}/{rid}/receipts")) == {"doc_count": 0, "can_open_order": True, "items": []}


def test_huy_chan_khi_da_len_don_va_khong_xoa_dong_da_len_don(sx):
    out = _create(sx)
    rid = out["id"]
    c = sx.client_as(sx.world.actor("a1"))
    assert field_errors(c.post(f"{REQ_URL}/{rid}/cancel", json={"reason": "   "})) == ["reason"], "điều 37"
    line = lines_of(sx.db, rid)[0]
    add_order_for(sx.db, line, processor_id=sx.cat.ngc.id, company_id=sx.world.co["A"])
    recompute_requests(sx.db, [rid])
    sx.db.commit()
    assert c.post(f"{REQ_URL}/{rid}/cancel", json={"reason": "Không cần nữa"}).status_code == 409
    body = request_body(sx.world, sx.cat, lines=[{"product_id": sx.cat.p2.id, "qty_carton": "1", "pack_size": 1}])
    fields = field_errors(c.put(f"{REQ_URL}/{rid}", json=body))
    assert fields == ["lines"]
    assert len(lines_of(sx.db, rid)) == 1


def test_huy_khi_chua_len_don(sx):
    rid = _create(sx)["id"]
    c = sx.client_as(sx.world.actor("a1"))
    out = data(c.post(f"{REQ_URL}/{rid}/cancel", json={"reason": "Khách đổi ý"}))
    assert out["status"] == ProductionRequestStatus.CANCELLED and out["decision_reason"] == "Khách đổi ý"
    assert out["actions"]["can_edit"] is False and out["actions"]["can_cancel"] is False


def test_sua_doi_thu_tu_dong_them_dong_xoa_dong(sx):
    two = [{"product_id": sx.cat.p1.id, "qty_carton": "1", "pack_size": 10},
           {"product_id": sx.cat.p2.id, "qty_carton": "2", "pack_size": 10}]
    out = _create(sx, lines=two)
    rid = out["id"]
    first, second = out["lines"]
    c = sx.client_as(sx.world.actor("a1"))
    body = request_body(sx.world, sx.cat, lines=[
        {"id": second["id"], "product_id": sx.cat.p2.id, "qty_carton": "3", "pack_size": 10},
        {"product_id": sx.cat.p1.id, "qty_carton": "4", "pack_size": 6,
         "need_date": (date.today() + timedelta(days=3)).isoformat()},
    ])
    out = data(c.put(f"{REQ_URL}/{rid}", json=body))
    assert [(ln["line_no"], ln["product_code"], ln["qty"]) for ln in out["lines"]] == [
        (1, "SXA02", "30.000"), (2, "SXA01", "24.000")]
    assert out["lines"][0]["id"] == second["id"]
    assert first["id"] not in {ln["id"] for ln in out["lines"]}


def test_xuat_excel_theo_bo_loc(sx):
    _create(sx)
    c = sx.client_as(sx.world.actor("a1"))
    res = c.get(f"{REQ_URL}/export")
    assert res.status_code == 200 and res.content[:2] == b"PK"


def test_truong_phong_sua_nhap_cua_phong_minh_khong_sua_phong_khac(sx):
    """Phiếu kiểm Q25: dùng phạm vi dữ liệu sẵn có (vai trưởng phòng phạm vi phòng), không luật riêng."""
    rid = _create(sx, "a1")["id"]
    sx.world.grant("a2", "production_request", "dept", actions=("read", "write"))
    sx.world.grant("a3", "production_request", "dept", actions=("read", "write"))
    body = request_body(sx.world, sx.cat)
    body["note"] = "Trưởng phòng sửa"
    assert data(sx.client_as(sx.world.actor("a2")).put(f"{REQ_URL}/{rid}", json=body))["note"] == "Trưởng phòng sửa"
    assert sx.client_as(sx.world.actor("a3")).put(f"{REQ_URL}/{rid}", json=body).status_code == 404


def test_phan_tram_da_nhan_la_trung_binh_tung_dong(sx):
    """Plan điều 28: dòng 5.000 nhận đủ, dòng 1.000 chưa nhận ra 50,00 (không cộng số lượng: 83,33 là sai)."""
    two = [{"product_id": sx.cat.p1.id, "qty_carton": "50", "pack_size": 100},
           {"product_id": sx.cat.p2.id, "qty_carton": "10", "pack_size": 100}]
    rid = _create(sx, lines=two)["id"]
    _approve(sx, rid)
    big, small = lines_of(sx.db, rid)
    add_order_for(sx.db, big, processor_id=sx.cat.ngc.id, company_id=sx.world.co["A"], received=Decimal("5000"))
    add_order_for(sx.db, small, processor_id=sx.cat.ngc.id, company_id=sx.world.co["A"])
    recompute_requests(sx.db, [rid])
    sx.db.commit()
    assert request_row(sx.db, rid).received_pct == Decimal("50.00")


def test_huy_het_don_chua_nhan_gi_thi_huy_duoc_yeu_cau(sx):
    """Phiếu kiểm T04: nút Hủy và máy chủ dùng chung một điều kiện (số đã lên đơn)."""
    rid = _create(sx)["id"]
    _approve(sx, rid)
    add_order_for(sx.db, lines_of(sx.db, rid)[0], status=ProductionOrderStatus.CANCELLED,
                  processor_id=sx.cat.ngc.id, company_id=sx.world.co["A"])
    recompute_requests(sx.db, [rid])
    sx.db.commit()
    c = sx.client_as(sx.world.actor("a1"))
    assert data(c.get(f"{REQ_URL}/{rid}"))["actions"]["can_cancel"] is True
    out = data(c.post(f"{REQ_URL}/{rid}/cancel", json={"reason": "Không làm nữa"}))
    assert out["status"] == ProductionRequestStatus.CANCELLED
    assert not lines_of(sx.db, rid)[0].is_open


def test_cung_cong_ty_khac_phong_khong_thay(sx):
    """Phiếu kiểm Q03."""
    rid = _create(sx, "a1")["id"]
    a3 = sx.client_as(sales(sx.world, "a3"))
    assert a3.get(f"{REQ_URL}/{rid}").status_code == 404
    assert data(a3.get(REQ_URL))["items"] == []


def test_tai_khoan_chua_co_phong_khong_lap_duoc(sx):
    c = sx.client_as(sales(sx.world, "khongphong"))
    assert field_errors(c.post(REQ_URL, json=request_body(sx.world, sx.cat))) == ["requester_id"]


def test_so_cau_doc_danh_sach_va_chi_tiet_trong_nguong(sx):
    """Hợp đồng mục 5.1 (6 câu) và 5.2 (8 câu), không tăng theo số dòng."""
    from san_xuat_factory import selects_during

    lines = [{"product_id": sx.cat.p1.id if i % 2 else sx.cat.p2.id, "qty_carton": "1", "pack_size": 10}
             for i in range(6)]
    rid = _create(sx, lines=lines)["id"]
    for _ in range(3):
        _create(sx)
    c = sx.client_as(sx.world.actor("a1"))
    c.get(REQ_URL)   # nạp sẵn bộ nhớ quyền như lúc người dùng đã mở màn
    _, n_list = selects_during(sx.db, lambda: data(c.get(REQ_URL)))
    _, n_detail = selects_during(sx.db, lambda: data(c.get(f"{REQ_URL}/{rid}")))
    assert n_list <= 6, n_list
    assert n_detail <= 8, n_detail


def test_phan_tram_tinh_tren_so_con_hieu_luc_va_danh_muc_nguoi_lap(sx):
    """Cần 5.000, bỏ 2.000, nhận 3.000 thì 100,00 (A1 chốt); dòng bỏ hết không tính vào trung bình."""
    two = [{"product_id": sx.cat.p1.id, "qty_carton": "50", "pack_size": 100},
           {"product_id": sx.cat.p2.id, "qty_carton": "10", "pack_size": 100}]
    rid = _create(sx, lines=two)["id"]
    _approve(sx, rid)
    big, small = lines_of(sx.db, rid)
    add_order_for(sx.db, big, qty=Decimal(3000), processor_id=sx.cat.ngc.id, company_id=sx.world.co["A"],
                  received=Decimal(3000))
    big, small = lines_of(sx.db, rid)
    big.qty_skipped = Decimal(2000)
    small.qty_skipped = small.qty
    recompute_requests(sx.db, [rid])
    sx.db.commit()
    assert request_row(sx.db, rid).received_pct == Decimal("100.00")
    c = sx.client_as(sx.world.actor("a1"))
    assert data(c.get(f"{REQ_URL}/meta/requesters")) == [{"id": sx.world.emp["a1"], "name": "Nhân sự a1"}]


def test_gui_duyet_bat_buoc_thuong_hieu_nhap_thi_khong(sx):
    """Plan điều 33: nháp được thiếu thương hiệu; gửi duyệt (lưu kèm submit hoặc POST /submit) báo theo ô brand_id."""
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat)
    body["brand_id"] = None
    rid = data(c.post(REQ_URL, json=body))["id"]
    assert field_errors(c.post(f"{REQ_URL}/{rid}/submit")) == ["brand_id"]
    body["submit"] = True
    assert field_errors(c.put(f"{REQ_URL}/{rid}", json=body)) == ["brand_id"]


def test_nhap_nhan_quy_cach_0_gui_duyet_thi_doi(sx):
    """Điều 31: nháp được thiếu quy cách thùng (mã chưa có quy cách); gửi duyệt báo theo ô."""
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat, lines=[{"product_id": sx.cat.p1.id, "qty_carton": "5", "pack_size": 0,
                                                  "need_date": date.today().isoformat()}])
    rid = data(c.post(REQ_URL, json=body))["id"]
    #  Plan điều 59: không gửi `qty` thì số chai = số thùng x quy cách = 0, nên cũng báo thiếu số lượng.
    assert field_errors(c.post(f"{REQ_URL}/{rid}/submit")) == ["lines[1].qty", "lines[1].pack_size"]


def test_trao_doi_tren_yeu_cau_theo_pham_vi(sx):
    """Thẻ Trao đổi: bình luận được trên yêu cầu trong phạm vi; ngoài phạm vi không đọc được."""
    rid = _create(sx)["id"]
    c = sx.client_as(sx.world.actor("a1"))
    assert c.post("/api/comments", json={"entity": "production_request", "entity_id": rid,
                                         "body": "Nhờ trưởng phòng xem"}).status_code < 300
    assert c.get("/api/comments", params={"entity": "production_request", "entity_id": rid}).status_code == 200
    b1 = sx.client_as(sales(sx.world, "b1"))
    assert b1.get("/api/comments", params={"entity": "production_request", "entity_id": rid}).status_code in (403, 404)


def test_mot_gio_sang_gio_viet_nam_tinh_dung_ngay(sx, monkeypatch):
    """Container chạy UTC: 01:00 giờ Việt Nam là 18:00 UTC hôm trước. Ngày lập bằng hôm nay giờ VN phải được nhận, cảnh báo
    trễ tính theo ngày VN (A1 báo 26/12)."""
    from datetime import datetime as real_datetime
    from datetime import time

    from app.core import vn_time
    from app.modules.production.order_rules import order_warning

    utc_evening = real_datetime.combine(date.today(), time(18, 0))   # 01:00 giờ VN ngày mai theo UTC

    class _Clock(real_datetime):
        @classmethod
        def utcnow(cls):
            return utc_evening

    monkeypatch.setattr(vn_time, "datetime", _Clock)
    vn_day = date.today() + timedelta(days=1)
    assert vn_time.vn_today() == vn_day
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat)
    body["request_date"] = vn_day.isoformat()
    assert data(c.post(REQ_URL, json=body))["request_date"] == vn_day.isoformat()

    class _O:
        status = int(ProductionOrderStatus.NOT_SENT)
        sent_date = None
        send_delay_days = None
        order_date = vn_day - timedelta(days=4)

    assert order_warning(_O(), vn_time.vn_today()) == "notice", "4 ngày theo lịch VN"


def test_quy_cach_thung_goi_y_ma_chua_co_tra_0(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    out = data(c.get(f"{REQ_URL}/meta/pack-sizes", params={"product_ids": f"{sx.cat.p1.id},{sx.cat.p2.id}"}))
    assert out == [{"product_id": sx.cat.p1.id, "pack_size": 0}, {"product_id": sx.cat.p2.id, "pack_size": 0}]


def test_dieu_42_cong_ty_ngoai_pham_vi_khong_lap_duoc(sx):
    """Kinh doanh công ty A lập yêu cầu cho công ty B: 400 theo ô company_id, không lưu; danh sách công ty chỉ có A."""
    from app.modules.production.model import ProductionRequest

    c = sx.client_as(sales(sx.world, "a1"))   # vai mẫu: lập phạm vi *của mình*, không ràng công ty
    assert [co["id"] for co in data(c.get(f"{REQ_URL}/meta/companies"))] == [sx.world.co["A"]]
    assert field_errors(c.post(REQ_URL, json=request_body(sx.world, sx.cat, company="B"))) == ["company_id"]
    assert sx.db.query(ProductionRequest).count() == 0
    rid = data(c.post(REQ_URL, json=request_body(sx.world, sx.cat)))["id"]
    assert field_errors(c.put(f"{REQ_URL}/{rid}", json=request_body(sx.world, sx.cat, company="B"))) == ["company_id"]
    assert request_row(sx.db, rid).company_id == sx.world.co["A"]
    sx.world.grant("a2", "production_request", "dept", actions=("read", "write"))   # sửa được, không lập được
    a2 = sx.client_as(sx.world.actor("a2"))
    assert [co["id"] for co in data(a2.get(f"{REQ_URL}/meta/companies", params={"request_id": rid}))] == [
        sx.world.co["A"]]


def test_dieu_42_dung_pham_vi_truong_phong_van_thay_sau_khi_tra_lai(sx):
    """Phiếu Q29 ca hai: yêu cầu đúng công ty thì trưởng phòng cùng phòng vẫn thấy sau khi bị trả lại."""
    rid = _create(sx, "a1")["id"]
    bridge._on_returned(sx.db, rid, _Instance())
    sx.world.grant("a2", "production_request", "dept", actions=("read", "write"))
    assert data(sx.client_as(sx.world.actor("a2")).get(f"{REQ_URL}/{rid}"))["status"] == ProductionRequestStatus.RETURNED

"""Plan điều 59 (hop-dong-api.md 0.4 mục 5.5): số chai là số gốc, loại yêu cầu là mã số; lập và sửa bỏ qua duyệt nhãn,
khảo sát (bản 0.10 chuyển hai ô sang dòng đơn hàng). a1 là Kinh doanh (SX_KD) công ty A.
"""
from decimal import Decimal

from app.modules.production.model import ProductionRequest
from san_xuat_factory import REQ_URL, client_as, data, field_errors, lines_of, request_body, sales, sx  # noqa: F401


def _line(sx, **kw) -> dict:
    out = {"product_id": sx.cat.p1.id, "qty_carton": "0", "pack_size": 12, "need_date": "2099-01-20",
           "wish_processor_id": sx.cat.ngc.id, "request_kind": 1}
    out.update(kw)
    return out


def _create(sx, lines=None) -> dict:
    c = sx.client_as(sales(sx.world, "a1"))
    return data(c.post(REQ_URL, json=request_body(sx.world, sx.cat, lines=lines)))


# ── số chai là số gốc ─────────────────────────────────────────────────────────────────────────────────────────────


def test_gui_qty_thi_luu_dung_so_chai_khong_nhan_nguoc(sx):
    out = _create(sx, [_line(sx, qty="1000", qty_carton="83.333")])
    line = out["lines"][0]
    assert line["qty"] == "1000.000", "1.000 chai quy cách 12 phải lưu 1.000, không thành 999,996"
    assert line["qty_carton"] == "83.333"


def test_qty_tinh_so_thung_lam_tron_ba_so_bo_qua_so_thung_gui_len(sx):
    out = _create(sx, [_line(sx, qty="250", qty_carton="999", pack_size=20)])
    assert (out["lines"][0]["qty"], out["lines"][0]["qty_carton"]) == ("250.000", "12.500")


def test_chua_co_quy_cach_giu_so_thung_gui_len(sx):
    out = _create(sx, [_line(sx, qty="250", qty_carton="7", pack_size=0)])
    assert (out["lines"][0]["qty"], out["lines"][0]["qty_carton"]) == ("250.000", "7.000")


def test_khong_gui_qty_thi_tinh_nhu_cu(sx):
    out = _create(sx, [_line(sx, qty_carton="50", pack_size=100)])
    assert (out["lines"][0]["qty"], out["lines"][0]["qty_carton"]) == ("5000.000", "50.000")


def test_qty_am_bi_chan_o_schema(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    assert c.post(REQ_URL, json=request_body(sx.world, sx.cat, lines=[_line(sx, qty="-1")])).status_code == 422


def test_gui_duyet_doi_qty_lon_hon_0_va_quy_cach_tu_1(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    body = request_body(sx.world, sx.cat, submit=True, lines=[_line(sx, qty="0", qty_carton="5"),
                                                              _line(sx, qty="10", pack_size=0)])
    assert set(field_errors(c.post(REQ_URL, json=body))) == {"lines[1].qty", "lines[2].pack_size"}


def test_nhan_ban_giu_so_chai_goc(sx):
    rid = _create(sx, [_line(sx, qty="1000")])["id"]
    new_id = data(sx.client_as(sx.world.actor("a1")).post(f"{REQ_URL}/{rid}/copy"))["id"]
    (line,) = lines_of(sx.db, new_id)
    assert line.qty == Decimal("1000") and line.qty_carton == Decimal("83.333")


# ── loại yêu cầu là mã số ─────────────────────────────────────────────────────────────────────────────────────────


def test_loai_yeu_cau_so_kem_nhan_mac_dinh_moi(sx):
    no_kind = _line(sx, qty="10")
    no_kind.pop("request_kind")
    out = _create(sx, [_line(sx, qty="10", request_kind=2), no_kind])
    assert [(ln["request_kind"], ln["request_kind_label"]) for ln in out["lines"]] == [(2, "Xử lý"), (1, "Mới")]


def test_loai_yeu_cau_chu_hoac_so_la_bi_chan(sx):
    c = sx.client_as(sales(sx.world, "a1"))
    for bad in ("Mới", 3, 0, None):
        res = c.post(REQ_URL, json=request_body(sx.world, sx.cat, lines=[_line(sx, request_kind=bad)]))
        assert res.status_code == 422, bad


def test_excel_xuat_co_cot_loai_yeu_cau(sx):
    from io import BytesIO

    from openpyxl import load_workbook

    _create(sx, [_line(sx, qty="10", request_kind=2)])
    res = sx.client_as(sx.world.actor("a1")).get(f"{REQ_URL}/export")
    assert res.status_code == 200, res.text[:300]
    rows = list(load_workbook(BytesIO(res.content)).active.iter_rows(values_only=True))
    header = next(r for r in rows if r and "Loại yêu cầu" in r)
    col = header.index("Loại yêu cầu")
    assert "Xử lý" in [r[col] for r in rows[rows.index(header) + 1:]]


# ── duyệt nhãn, khảo sát: lập và sửa bỏ qua ───────────────────────────────────────────────────────────────────────


def test_lap_va_sua_bo_qua_hai_o_theo_doi(sx):
    out = _create(sx, [_line(sx, qty="10", label_approval=1, packaging_survey=1)])
    line = out["lines"][0]
    assert (line["label_approval"], line["packaging_survey"]) == (0, 0), "dòng mới luôn Chưa duyệt, Chưa khảo sát"
    rid, lid = out["id"], line["id"]
    row = lines_of(sx.db, rid)[0]
    row.label_approval = 1
    sx.db.commit()
    body = request_body(sx.world, sx.cat, lines=[_line(sx, id=lid, qty="10", label_approval=0, packaging_survey=1)])
    line = data(sx.client_as(sx.world.actor("a1")).put(f"{REQ_URL}/{rid}", json=body))["lines"][0]
    assert (line["label_approval"], line["packaging_survey"]) == (1, 0), "sửa giữ số đang lưu"


def test_sua_khong_gui_hai_ma_du_tru_thi_ma_cu_con_nguyen(sx):
    out = _create(sx, [_line(sx, qty="10", label_plan_ref="NH-1", semi_plan_ref="BTP-1")])
    rid, lid = out["id"], out["lines"][0]["id"]
    assert (out["lines"][0]["label_plan_ref"], out["lines"][0]["semi_plan_ref"]) == ("", ""), "dòng mới để trống"
    row = lines_of(sx.db, rid)[0]
    row.label_plan_ref, row.semi_plan_ref = "NH-12", "BTP-7"
    sx.db.commit()
    body = request_body(sx.world, sx.cat, lines=[_line(sx, id=lid, qty="20")])   # màn mới không gửi hai ô
    line = data(sx.client_as(sx.world.actor("a1")).put(f"{REQ_URL}/{rid}", json=body))["lines"][0]
    assert (line["label_plan_ref"], line["semi_plan_ref"], line["qty"]) == ("NH-12", "BTP-7", "20.000")


# ── L25: hai người cùng sửa một phiếu nháp (phiếu kiểm T58) ─────────────────────────────────────────────────────────


def _put(c, sx, rid, version, *, submit=False, qty="10"):
    body = request_body(sx.world, sx.cat, submit=submit, lines=[_line(sx, qty=qty)])
    if version is not None:
        body["content_version"] = version
    return c.put(f"{REQ_URL}/{rid}", json=body)


def _stale(res) -> bool:
    return res.status_code == 409 and res.json()["error"]["code"] == "stale_document"


def test_l25_yeu_cau_luu_ban_cu_bi_409_luu_xong_tra_so_moi(sx):
    out = _create(sx, [_line(sx, qty="10")])
    rid, v0 = out["id"], out["content_version"]
    assert v0 == 1
    c = sx.client_as(sx.world.actor("a1"))
    v1 = data(_put(c, sx, rid, v0, qty="20"))["content_version"]
    assert v1 == 2, "lưu xong trả số mới"
    res = _put(c, sx, rid, v0, qty="30")
    assert _stale(res) and "vừa có người khác lưu" in res.json()["error"]["message"]
    assert lines_of(sx.db, rid)[0].qty == Decimal("20"), "409 thì không đổi gì"
    v2 = data(_put(c, sx, rid, v1, qty="40"))["content_version"]
    assert v2 == 3 and data(_put(c, sx, rid, v2, qty="41"))["lines"][0]["qty"] == "41.000", "lưu liên tiếp cùng khung"
    assert _put(c, sx, rid, None, qty="50").status_code == 200, "không gửi content_version thì không kiểm"


def test_l25_yeu_cau_gui_duyet_ban_cu_bi_chan(sx):
    out = _create(sx, [_line(sx, qty="10")])
    rid, v0 = out["id"], out["content_version"]
    c = sx.client_as(sx.world.actor("a1"))
    v1 = data(_put(c, sx, rid, v0))["content_version"]
    assert _stale(_put(c, sx, rid, v0, submit=True))
    assert _stale(c.post(f"{REQ_URL}/{rid}/submit", json={"content_version": v0}))
    sx.db.expire_all()
    assert sx.db.get(ProductionRequest, rid).status == 10, "409 thì vẫn nháp"
    res = c.post(f"{REQ_URL}/{rid}/submit", json={"content_version": v1})
    assert res.status_code == 200 and [w["code"] for w in data(res)["warnings"]] == ["no_flow"]
    assert data(res)["content_version"] == v1, "gửi duyệt không đổi nội dung nên không tăng số"
    assert c.post(f"{REQ_URL}/{rid}/submit").status_code == 200, "không gửi thân thì không kiểm"


def test_l25_don_luu_sua_nhanh_va_gui_duyet_ban_cu_bi_409(sx):
    from san_xuat_factory import ORDER_URL
    from test_don_hang_san_xuat_lat_c import _approved_request, _create_order, _order_body

    _rid, (lid,) = _approved_request(sx)
    out = _create_order(sx, [lid])
    oid, v0 = out["id"], out["content_version"]
    c = sx.client_as(sx.world.actor("a2"))
    v1 = data(c.put(f"{ORDER_URL}/{oid}", json={**_order_body(sx, [lid], "4000"), "content_version": v0}))[
        "content_version"]
    assert v1 == v0 + 1
    assert _stale(c.put(f"{ORDER_URL}/{oid}", json={**_order_body(sx, [lid], "3000"), "content_version": v0}))
    assert _stale(c.post(f"{ORDER_URL}/{oid}/submit", json={"content_version": v0}))
    #  Sửa nhanh đầu đơn cũng là nội dung: số tăng, bản màn đang cầm thành cũ.
    v2 = data(c.patch(f"{ORDER_URL}/{oid}", json={"note": "ghi chú mới"}))["content_version"]
    assert v2 == v1 + 1
    assert _stale(c.post(f"{ORDER_URL}/{oid}/submit", json={"content_version": v1}))
    assert c.post(f"{ORDER_URL}/{oid}/submit", json={"content_version": v2}).status_code == 200

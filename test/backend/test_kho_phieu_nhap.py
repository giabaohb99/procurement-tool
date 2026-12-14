"""bao-CR-810 — phần Kho cho Sản xuất gia công, bước L2: phiếu kho NHÁP (tạo, sửa, xóa, danh sách), quyền và phạm vi.

Tình huống nghiệm thu ở `doc/erp/kho/tai-lieu-ky-thuat/03-nghiem-thu.md`: NT-10, NT-80 (nửa quyền), NT-82. Xác nhận phiếu, hủy
phiếu thuộc bước L3, L4.
"""
from decimal import Decimal

import pytest
from pydantic import ValidationError

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả

DOC_ACTIONS = ("read", "create", "write", "delete")


def _setup(db, world):
    """Một kho bật sổ mới, hai mã (một có đơn vị, một chưa), một thương hiệu."""
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product, ProductBrand

    kho = Warehouse(code="HL", name="Kho Hà Long", warehouse_type=2, uses_stock_ledger=True)
    unit = Unit(code="DVT01", name="Cái")
    chai = Product(code="CPT0001", name="Chai PET", unit="Cái")
    chua_dvt = Product(code="NHD0001", name="Nhãn chưa có đơn vị", unit="")
    brand = ProductBrand(code="DEGO", name="DEGO", default_company_id=world.co["A"])
    db.add_all([kho, unit, chai, chua_dvt, brand])
    db.commit()
    return kho, unit, chai, chua_dvt, brand


def _actor(world, key="a1", scope="company", actions=DOC_ACTIONS, value=False):
    actor = world.actor(key)
    actor.grant("stock_doc", scope, actions=actions)
    if value:
        actor.grant("stock_value", scope, actions=("read",))
    return actor


def _body(world, kho, product, **over):
    body = {"doc_type": 1, "company_id": world.co["A"], "warehouse_id": kho.id,
            "lines": [{"product_id": product.id, "qty": "100", "unit_cost": "2000"}]}
    body.update(over)
    return body


def _message(res) -> str:
    return res.json()["error"]["message"]


def test_nt10_luu_nhap_chi_co_cong_ty_kho_va_mot_dong_co_ma(db, world, client_as):
    from app.modules.stock.model import StockBalance, StockLedger

    kho, unit, chai, _, _ = _setup(db, world)
    client = client_as(_actor(world))

    res = client.post("/api/stock/docs", json={"doc_type": 1, "company_id": world.co["A"], "warehouse_id": kho.id,
                                               "lines": [{"product_id": chai.id}]})

    assert res.status_code == 201, res.text
    data = res.json()["data"]
    assert data["code"] == f"PN{data['id']:05d}"                                     # số phiếu = tiền tố + id
    assert data["doc_no"] is None                                                  # chưa có số chính thức
    assert (data["status"], data["status_label"], data["doc_type_label"]) == (1, "Nháp", "Phiếu nhập")
    assert data["reason_id"] is None and data["warehouse_name"] == "Kho Hà Long" and data["company_name"] == "Công ty A"
    line = data["lines"][0]
    assert (line["line_no"], line["product_code"], line["unit_id"], line["unit_name"]) == (1, "CPT0001", unit.id, "Cái")
    assert (line["condition"], line["condition_label"], line["owner_type"]) == (1, "Dùng được", 1)
    assert db.query(StockLedger).count() == 0 and db.query(StockBalance).count() == 0   # tồn chưa đổi


def test_so_phieu_la_tien_to_loai_phieu_cong_id(db, world, client_as):
    #  Chủ dự án chốt 11/12/2026: số phiếu gọn dạng PN00001, PX00002 (tiền tố + id năm chữ số), cấp lúc tạo.
    kho, _, chai, _, _ = _setup(db, world)
    client = client_as(_actor(world))

    docs = [client.post("/api/stock/docs", json=_body(world, kho, chai, doc_type=t)).json()["data"] for t in (1, 1, 2, 3, 4)]

    assert [d["code"] for d in docs] == [f"{p}{d['id']:05d}" for p, d in zip(["PN", "PN", "PX", "PC", "PD"], docs)]


def test_ma_chua_co_don_vi_va_cot_tro_sai_bi_chan_khi_luu_nhap(db, world, client_as):
    kho, _, chai, chua_dvt, _ = _setup(db, world)
    client = client_as(_actor(world))

    res = client.post("/api/stock/docs", json=_body(world, kho, chua_dvt))
    assert res.status_code == 400 and "chưa có đơn vị tính" in _message(res) and "NHD0001" in _message(res)
    for over, fragment in (({"warehouse_id": 999}, "Kho không tồn tại"), ({"company_id": 999}, "Công ty không tồn tại"),
                           ({"reason_id": 999}, "Loại nhập xuất không tồn tại"),
                           ({"lines": [{"product_id": 999}]}, "mã hàng không tồn tại"),
                           ({"lines": [{"product_id": chai.id, "brand_id": 999}]}, "thương hiệu không tồn tại"),
                           ({"lines": [{"product_id": chai.id, "lot_id": 999}]}, "lô không tồn tại")):
        res = client.post("/api/stock/docs", json=_body(world, kho, chai, **over))
        assert res.status_code == 400 and fragment in _message(res), res.text
    assert client.get("/api/stock/docs").json()["data"]["total"] == 0


def test_sua_nhap_thay_ca_bo_dong_va_chi_ghi_o_gui_len(db, world, client_as):
    from app.modules.stock.model import StockDocLine

    kho, _, chai, _, brand = _setup(db, world)
    client = client_as(_actor(world))
    doc = client.post("/api/stock/docs", json=_body(world, kho, chai, note="ghi chú đầu", lines=[
        {"product_id": chai.id, "qty": "100", "unit_cost": "2000"},
        {"product_id": chai.id, "qty": "5", "condition": 2}])).json()["data"]
    first, second = doc["lines"]

    res = client.patch(f"/api/stock/docs/{doc['id']}", json={"invoice_no": "HD001", "lines": [
        {"id": second["id"], "product_id": chai.id, "qty": "7", "condition": 2, "brand_id": brand.id},
        {"product_id": chai.id, "qty": "1.5", "note": "dòng mới"}]})

    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["invoice_no"] == "HD001" and data["note"] == "ghi chú đầu"          # ô không gửi giữ nguyên
    assert [(ln["id"] == second["id"], ln["line_no"], Decimal(str(ln["qty"]))) for ln in data["lines"]] == [
        (True, 1, Decimal("7")), (False, 2, Decimal("1.5"))]
    assert data["lines"][0]["brand_name"] == "DEGO"
    assert db.query(StockDocLine).filter(StockDocLine.id == first["id"]).first() is None    # dòng vắng mặt bị xóa
    #  Không gửi `lines` thì bộ dòng giữ nguyên.
    res = client.patch(f"/api/stock/docs/{doc['id']}", json={"note": "sửa ghi chú"})
    assert len(res.json()["data"]["lines"]) == 2 and res.json()["data"]["note"] == "sửa ghi chú"
    #  Dòng của phiếu khác không gắn được vào phiếu này.
    other = client.post("/api/stock/docs", json=_body(world, kho, chai)).json()["data"]
    res = client.patch(f"/api/stock/docs/{doc['id']}", json={"lines": [{"id": other["lines"][0]["id"], "product_id": chai.id}]})
    assert res.status_code == 400 and "không thuộc phiếu này" in _message(res)


def test_chi_sua_xoa_duoc_phieu_nhap_khong_dung_phieu_he_thong_sinh(db, world, client_as):
    from app.modules.stock.model import StockDoc, StockDocLine

    kho, _, chai, _, _ = _setup(db, world)
    client = client_as(_actor(world))
    posted = client.post("/api/stock/docs", json=_body(world, kho, chai)).json()["data"]
    auto = client.post("/api/stock/docs", json=_body(world, kho, chai)).json()["data"]
    draft = client.post("/api/stock/docs", json=_body(world, kho, chai)).json()["data"]
    db.query(StockDoc).filter(StockDoc.id == posted["id"]).update({"status": 2})
    db.query(StockDoc).filter(StockDoc.id == auto["id"]).update({"is_auto": True})
    db.commit()

    for doc, fragment, body in ((posted, "đã xác nhận", {"warehouse_id": kho.id}), (auto, "hệ thống sinh", {"note": "x"})):
        res = client.patch(f"/api/stock/docs/{doc['id']}", json=body)
        assert res.status_code == 400 and fragment in _message(res), res.text
        res = client.delete(f"/api/stock/docs/{doc['id']}")
        assert res.status_code == 400 and ("phiếu nháp" in _message(res) or "hệ thống sinh" in _message(res)), res.text
    res = client.delete(f"/api/stock/docs/{draft['id']}")
    assert res.status_code == 200, res.text
    assert db.query(StockDoc).filter(StockDoc.id == draft["id"]).first() is None
    assert db.query(StockDocLine).filter(StockDocLine.doc_id == draft["id"]).count() == 0


def test_nt80_thieu_quyen_thi_bi_tu_choi_tung_hanh_dong(db, world, client_as):
    kho, _, chai, _, _ = _setup(db, world)
    doc = client_as(_actor(world, "a1")).post("/api/stock/docs", json=_body(world, kho, chai)).json()["data"]
    chi_xem = client_as(_actor(world, "a2", actions=("read",)))

    assert chi_xem.get(f"/api/stock/docs/{doc['id']}").status_code == 200
    assert chi_xem.post("/api/stock/docs", json=_body(world, kho, chai)).status_code == 403
    assert chi_xem.patch(f"/api/stock/docs/{doc['id']}", json={"note": "x"}).status_code == 403
    assert chi_xem.delete(f"/api/stock/docs/{doc['id']}").status_code == 403
    khong_quyen = client_as(world.actor("a3"))
    assert khong_quyen.get("/api/stock/docs").status_code == 403


def test_nt82_nguoi_cong_ty_a_khong_thay_phieu_cong_ty_b_o_danh_sach_lan_theo_id(db, world, client_as):
    kho, _, chai, _, _ = _setup(db, world)
    client_a = client_as(_actor(world, "a1"))
    client_b = client_as(_actor(world, "b1"))
    doc_a = client_a.post("/api/stock/docs", json=_body(world, kho, chai)).json()["data"]
    doc_b = client_b.post("/api/stock/docs", json=_body(world, kho, chai, company_id=world.co["B"])).json()["data"]

    listed = client_a.get("/api/stock/docs").json()["data"]
    assert listed["total"] == 1 and [d["id"] for d in listed["items"]] == [doc_a["id"]]
    assert client_a.get(f"/api/stock/docs/{doc_b['id']}").status_code == 404
    assert client_a.patch(f"/api/stock/docs/{doc_b['id']}", json={"note": "x"}).status_code == 404
    assert client_a.delete(f"/api/stock/docs/{doc_b['id']}").status_code == 404
    #  Không lập được phiếu cho công ty ngoài phạm vi, cũng không chuyển phiếu của mình sang công ty đó.
    res = client_a.post("/api/stock/docs", json=_body(world, kho, chai, company_id=world.co["B"]))
    assert res.status_code == 403 and "ngoài phạm vi" in _message(res)
    res = client_a.patch(f"/api/stock/docs/{doc_a['id']}", json={"company_id": world.co["B"]})
    assert res.status_code == 403 and "ngoài phạm vi" in _message(res)
    assert client_b.get("/api/stock/docs").json()["data"]["total"] == 1      # phiếu bị từ chối không lọt xuống


def test_pham_vi_nguoi_lap_chi_thay_phieu_minh_lap(db, world, client_as):
    from app.modules.catalog.model import Warehouse, WarehouseKeeper

    kho, _, chai, _, _ = _setup(db, world)
    #  Cụm b lượt 3 (C2 a): phạm vi *của mình* chỉ lập phiếu ở kho được giao; a2 giữ một kho khác nên không thấy phiếu của a1.
    kho_2 = Warehouse(code="BS", name="Kho Basel", warehouse_type=2, uses_stock_ledger=True)
    db.add(kho_2)
    db.flush()
    db.add_all([WarehouseKeeper(warehouse_id=kho.id, user_id=world.user_id("a1")),
                WarehouseKeeper(warehouse_id=kho_2.id, user_id=world.user_id("a2"))])
    db.commit()
    client_1 = client_as(_actor(world, "a1", scope="own"))
    client_2 = client_as(_actor(world, "a2", scope="own"))
    res = client_1.post("/api/stock/docs", json=_body(world, kho, chai))
    assert res.status_code == 201, res.text
    doc_1 = res.json()["data"]

    assert client_2.get("/api/stock/docs").json()["data"]["total"] == 0
    assert client_2.get(f"/api/stock/docs/{doc_1['id']}").status_code == 404
    assert client_1.get(f"/api/stock/docs/{doc_1['id']}").status_code == 200


def test_loc_danh_sach_theo_loai_trang_thai_kho_ngay_va_tu_khoa(db, world, client_as):
    from app.modules.catalog.model import Warehouse

    kho, _, chai, _, _ = _setup(db, world)
    kho_2 = Warehouse(code="BS", name="Kho Basel", warehouse_type=2, uses_stock_ledger=True)
    db.add(kho_2)
    db.commit()
    client = client_as(_actor(world))
    nhap = client.post("/api/stock/docs", json=_body(world, kho, chai, doc_date="2026-12-01", invoice_no="HD-777")).json()["data"]
    xuat = client.post("/api/stock/docs", json=_body(world, kho, chai, doc_type=2, doc_date="2026-12-05")).json()["data"]
    chuyen = client.post("/api/stock/docs", json=_body(world, kho_2, chai, doc_type=3, to_warehouse_id=kho.id,
                                                       doc_date="2026-12-09")).json()["data"]

    def ids(**params):
        return [d["id"] for d in client.get("/api/stock/docs", params=params).json()["data"]["items"]]

    assert ids() == [chuyen["id"], xuat["id"], nhap["id"]]                  # mặc định: ngày phiếu mới nhất trước
    assert ids(doc_type=2) == [xuat["id"]]
    assert ids(status=2) == []
    assert ids(warehouse_id=kho_2.id) == [chuyen["id"]]
    assert set(ids(warehouse_id=kho.id)) == {nhap["id"], xuat["id"], chuyen["id"]}   # kho nhận của phiếu chuyển cũng tính
    assert ids(date_from="2026-12-02", date_to="2026-12-05") == [xuat["id"]]
    assert ids(q="HD-777") == [nhap["id"]] and ids(q=xuat["code"]) == [xuat["id"]]
    assert ids(sort_by="doc_date", sort_dir="asc") == [nhap["id"], xuat["id"], chuyen["id"]]
    assert client.get("/api/stock/docs", params={"date_from": "12/2026"}).status_code == 400


def test_khong_co_quyen_xem_gia_thi_khong_nhan_gia_cua_phieu_xuat_va_phieu_chuyen(db, world, client_as):
    from app.modules.stock.model import StockDocLine

    kho, _, chai, _, _ = _setup(db, world)
    client = client_as(_actor(world, "a1"))
    nhap = client.post("/api/stock/docs", json=_body(world, kho, chai)).json()["data"]
    xuat = client.post("/api/stock/docs", json=_body(world, kho, chai, doc_type=2)).json()["data"]
    db.query(StockDocLine).filter(StockDocLine.doc_id == xuat["id"]).update({"unit_cost": Decimal("2100"),
                                                                             "amount": Decimal("210000")})
    db.commit()

    nhap_line = client.get(f"/api/stock/docs/{nhap['id']}").json()["data"]["lines"][0]
    assert nhap_line["unit_cost"] is None              # bao-CR-810 D18: thiếu quyền thì không thấy giá, kể cả phiếu nhập thường
    xuat_data = client.get(f"/api/stock/docs/{xuat['id']}").json()["data"]
    assert xuat_data["can_see_value"] is False
    assert xuat_data["lines"][0]["unit_cost"] is None and xuat_data["lines"][0]["amount"] is None

    co_quyen = client_as(_actor(world, "a2", actions=("read",), value=True))
    line = co_quyen.get(f"/api/stock/docs/{xuat['id']}").json()["data"]["lines"][0]
    assert Decimal(str(line["unit_cost"])) == Decimal("2100") and Decimal(str(line["amount"])) == Decimal("210000")


def test_schema_phieu_kho_chan_do_dai_so_le_va_so_dong():
    from app.modules.stock.schema import MAX_DOC_LINES, StockDocCreate, StockDocLineIn

    base = {"doc_type": 1, "company_id": 1, "warehouse_id": 1}
    for field, limit in (("note", 500), ("invoice_no", 255), ("vehicle_no", 30), ("source_code", 50), ("driver_name", 100)):
        with pytest.raises(ValidationError):
            StockDocCreate(**base, **{field: "x" * (limit + 1)})
    with pytest.raises(ValidationError):
        StockDocCreate(**{**base, "doc_type": 5})
    with pytest.raises(ValidationError):
        StockDocLineIn(product_id=1, qty="1.2345")            # số lượng tối đa ba số lẻ
    with pytest.raises(ValidationError):
        StockDocLineIn(product_id=1, unit_cost="-1")
    with pytest.raises(ValidationError):
        StockDocLineIn(product_id=1, condition=5)
    with pytest.raises(ValidationError):
        StockDocCreate(**base, lines=[{"product_id": 1}] * (MAX_DOC_LINES + 1))
    assert StockDocLineIn(product_id=1, qty="-3.5").qty == Decimal("-3.5")   # phiếu điều chỉnh cho số âm


def test_dem_tham_chieu_kho_va_cong_ty_tinh_ca_phieu_kho(db, world, client_as):
    from app.core import reference_guard as rg
    from app.modules.catalog.model import Warehouse
    from app.modules.company.model import Company

    kho, _, chai, _, _ = _setup(db, world)
    client_as(_actor(world)).post("/api/stock/docs", json=_body(world, kho, chai))

    labels_kho = dict(rg.count_references(db, "warehouse", db.query(Warehouse).filter(Warehouse.id == kho.id).one()))
    labels_cty = dict(rg.count_references(db, "company", db.query(Company).filter(Company.id == world.co["A"]).one()))
    assert labels_kho.get("phiếu kho") == 1
    assert labels_cty.get("phiếu kho") == 1 and labels_cty.get("thương hiệu hàng hóa") == 1


def test_sua_phieu_gui_dong_thieu_o_khong_lam_mat_o_cu(db, world, client_as):
    """Lượt rà giao diện 11/12: màn chỉ gửi vài ô của dòng; sửa ghi chú rồi lưu không được xóa ngày hàng về, chủ hàng, lô..."""
    from app.modules.stock.model import StockDocLine

    kho, _, chai, _, brand = _setup(db, world)
    client = client_as(_actor(world, value=True))      # thuế suất là ô tiền: chỉ người có stock_value.read nhập được (D18)
    doc = client.post("/api/stock/docs", json=_body(world, kho, chai, lines=[
        {"product_id": chai.id, "qty": "100", "unit_cost": "2000", "aged_from": "2026-06-01", "owner_type": 2, "owner_id": 7,
         "qty_requested": "120", "pack_qty": "4", "pack_size": 25, "vat_rate": "8", "brand_id": brand.id}])).json()["data"]
    line_id = doc["lines"][0]["id"]

    res = client.patch(f"/api/stock/docs/{doc['id']}", json={"note": "sửa ghi chú", "lines": [
        {"id": line_id, "product_id": chai.id, "qty": "90"}]})

    assert res.status_code == 200, res.text
    db.expire_all()
    line = db.query(StockDocLine).filter(StockDocLine.id == line_id).one()
    assert (str(line.aged_from), line.owner_type, line.owner_id, line.brand_id, line.pack_size) == (
        "2026-06-01", 2, 7, brand.id, 25)
    assert (float(line.qty), float(line.qty_requested), float(line.vat_rate)) == (90.0, 120.0, 8.0)
    #  Dòng mới không gửi ô nào thì lấy mặc định.
    res = client.patch(f"/api/stock/docs/{doc['id']}", json={"lines": [{"id": line_id, "product_id": chai.id},
                                                                     {"product_id": chai.id}]})
    new_line = res.json()["data"]["lines"][1]
    assert (new_line["condition"], new_line["owner_type"], new_line["owner_id"], new_line["aged_from"]) == (1, 1, 0, None)

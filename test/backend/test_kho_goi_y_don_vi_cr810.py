"""bao-CR-810 — màn Kho > Mã chưa có đơn vị: gợi ý đơn vị tồn theo các lần mua, người dùng tick rồi ghi
(plan `doc/erp/kho/plans/261224-goi-y-don-vi-theo-dmh/plan.md` bản 0.4, khóa API thống nhất với Agent 2).

Nguồn: dòng ĐMH (bỏ ĐMH hủy / từ chối / nháp, dòng hủy), sổ giá nguồn 1 (Excel cũ) và 3 (Misa). Không bao giờ đọc
`PODelivery.ship_unit`. Ghi `stock_unit_id` qua ORM, từng mã một savepoint, có nhật ký.
"""
from datetime import date
from io import BytesIO

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import build_stock_env, grant, make_po, make_user

URL = "/api/stock/unit-suggestions"


@pytest.fixture
def env(db):
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product

    env = build_stock_env(db)
    env.box = Unit(code="THUNG", name="Thùng", category=6)
    env.set_ = Unit(code="BO", name="Bộ", category=1)
    db.add_all([env.box, env.set_])
    env.a = Product(code="GYA0001", name="Nắp nhựa", unit="", item_group="Nắp")
    env.b = Product(code="GYB0001", name="Bộ vòi", unit="", item_group="Vòi")
    env.c = Product(code="GYC0001", name="Tem dán", unit="", item_group="Tem")
    db.add_all([env.a, env.b, env.c])
    db.commit()
    return env


def _ledger(env, product, unit, source_type=3, day=date(2025, 10, 15), qty=5, supplier="NCC Misa"):
    from app.modules.product_price.model import ProductPriceLedger

    n = env.db.query(ProductPriceLedger).count() + 1
    env.db.add(ProductPriceLedger(source_type=source_type, source_id=n, line_stage=2, product_code=product.code,
                                  supplier_name=supplier, price_date=day, unit=unit, qty=qty, price=1))
    env.db.commit()


def _po(env, product, unit="Cái", status="approved", day="2026-12-01", **over):
    po, item, rows = make_po(env, product=product, unit=unit, status=status, **over)
    po.order_date = day
    env.db.commit()
    return po, item, rows


def _client(env, client_as, name, grants):  # noqa: F811
    user = make_user(env, name)
    for entity, actions in grants.items():
        grant(env, user, entity, "all", actions)
    return user, client_as(user)


def _full(env, client_as, name="goi_y_du"):  # noqa: F811
    return _client(env, client_as, name, {"stock": ("read",), "purchase_order": ("read",), "supplier": ("read",),
                                          "product": ("read", "write", "import")})


def _list(client, **params):
    res = client.get(URL, params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _row(data, product):
    return next(r for r in data["items"] if r["product_id"] == product.id)


def test_mot_don_vi_tu_dong_dmh_co_ly_do_va_so_dmh_gan_nhat(env, client_as):  # noqa: F811
    _po(env, env.a, day="2026-10-01")
    _po(env, env.a, day="2026-11-01")
    po3, _, _ = _po(env, env.a, day="2026-12-03")
    _, client = _full(env, client_as)
    row = _row(_list(client), env.a)
    assert row["kind"] == "one" and row["suggested_unit_id"] == env.unit.id and row["warnings"] == []
    assert row["options"] == [{"unit_id": env.unit.id, "name": "Cái", "count": 3, "last_date": "2026-12-03"}]
    assert "3 lần mua đều ghi Cái" in row["reason"] and po3.code in row["reason"] and "03/12/2026" in row["reason"]
    assert row["code"] == "GYA0001" and row["item_group"] == "Nắp" and row["unit_text"] is None and row["is_active"] is True


def test_nhieu_don_vi_hien_het_xep_theo_so_lan_khong_chon_san(env, client_as):  # noqa: F811
    _ledger(env, env.b, "Bộ", day=date(2025, 1, 2))
    _po(env, env.b, unit="Cái", day="2026-11-01")
    _po(env, env.b, unit="cái", day="2026-11-05")
    _, client = _full(env, client_as)
    row = _row(_list(client), env.b)
    assert row["kind"] == "many" and row["suggested_unit_id"] is None
    assert [(o["name"], o["count"]) for o in row["options"]] == [("Cái", 2), ("Bộ", 1)]
    assert " · " in row["reason"]


def test_dmh_khong_mua_that_va_so_gia_nguon_2_khong_dem(env, client_as):  # noqa: F811
    _po(env, env.a, status="cancelled")
    _po(env, env.a, status="rejected")
    _po(env, env.a, status="draft")
    _, item, _ = _po(env, env.a, unit="Bộ")
    item.progress_status = "cancelled"
    env.db.commit()
    _ledger(env, env.a, "Cái", source_type=2)                    # chính là dòng ĐMH: không đếm hai lần
    _, client = _full(env, client_as)
    row = _row(_list(client), env.a)
    assert row["kind"] == "none" and row["options"] == [] and row["reason"] == "Chưa mua lần nào trên hệ thống"


def test_ship_unit_khong_bao_gio_doc_nhung_kien_o_cot_don_vi_van_dem(env, client_as):  # noqa: F811
    _, _, (delivery,) = _po(env, env.a, unit="Cái")
    delivery.ship_unit = "Kiện"
    env.db.commit()
    _ledger(env, env.c, "Kiện", source_type=1)
    _, client = _full(env, client_as)
    data = _list(client)
    assert [o["name"] for o in _row(data, env.a)["options"]] == ["Cái"]
    (opt,) = _row(data, env.c)["options"]
    assert opt["name"] == "Kiện" and opt["unit_id"] is None    # tên chưa có trong danh mục: hiện, không chọn được
    assert _row(data, env.c)["suggested_unit_id"] is None


def test_don_vi_dong_goi_co_canh_bao_khong_chon_san_loc_packaging(env, client_as):  # noqa: F811
    _po(env, env.a, unit="Thùng")
    _po(env, env.b, unit="Cái")
    _, client = _full(env, client_as)
    row = _row(_list(client), env.a)
    assert row["kind"] == "one" and row["suggested_unit_id"] is None
    assert row["warnings"] and "Thùng là đơn vị đóng gói" in row["warnings"][0]
    assert [r["product_id"] for r in _list(client, kind="packaging")["items"]] == [env.a.id]
    assert [r["product_id"] for r in _list(client, kind="one")["items"]] == [env.a.id, env.b.id]


def test_cap_ma_ncc_khai_quy_cach_thi_canh_bao(env, client_as):  # noqa: F811
    from app.modules.product_supplier_code.model import ProductSupplierCode

    env.db.add(ProductSupplierCode(supplier_id=env.supplier.id, supplier_item_code="NCC-01", product_id=env.a.id,
                                   supplier_unit_id=env.box.id, conversion_factor=24))
    env.db.commit()
    _po(env, env.a, unit="Cái")
    _, client = _full(env, client_as)
    row = _row(_list(client), env.a)
    assert row["suggested_unit_id"] is None
    assert any("NCC-01" in w and "24" in w for w in row["warnings"])


def test_tap_ma_theo_id_bo_ma_khong_quan_ton_phi_va_ma_ngung_dung(env, client_as):  # noqa: F811
    from app.core.product_codes import ItemRole
    from app.modules.product.model import Product

    fee = Product(code="GYF0001", name="Phí vận chuyển", unit="", item_role=int(ItemRole.FEE_SERVICE))
    nostock = Product(code="GYN0001", name="Không quản tồn", unit="", is_stock_item=False)
    odd = Product(code="GYO0001", name="Chữ lạ", unit="Cái lớn")         # chữ không khớp danh mục: id trống
    stopped = Product(code="GYS0001", name="Ngưng", unit="", is_active=False)
    env.db.add_all([fee, nostock, odd, stopped])
    env.db.commit()
    _, client = _full(env, client_as)
    ids = {r["product_id"] for r in _list(client, page_size=200)["items"]}
    assert {env.a.id, env.b.id, env.c.id, odd.id} <= ids
    assert not ids & {fee.id, nostock.id, stopped.id, env.chai.id, env.nhan.id}   # chai, nhãn đã có đơn vị
    assert _row(_list(client, page_size=200), odd)["unit_text"] == "Cái lớn"
    assert stopped.id in {r["product_id"] for r in _list(client, include_inactive=True, page_size=200)["items"]}


def test_dem_loc_nhom_theo_ten_loc_don_vi_va_phan_trang(env, client_as):  # noqa: F811
    _po(env, env.a, unit="Cái")
    _ledger(env, env.b, "Bộ")
    _po(env, env.c, unit="Thùng")
    _, client = _full(env, client_as)
    data = _list(client, page_size=2)
    assert data["total"] == 3 and len(data["items"]) == 2 and data["page_size"] == 2
    assert data["summary"] == {"missing": 3, "one": 3, "many": 0, "packaging": 1, "none": 0}
    assert [r["product_id"] for r in _list(client, item_group="nắp")["items"]] == [env.a.id]
    assert [r["product_id"] for r in _list(client, unit_id=env.set_.id)["items"]] == [env.b.id]
    assert _list(client, kind="none")["summary"]["missing"] == 3   # dòng đếm không theo kind


def test_ghi_don_vi_qua_orm_chu_khop_id_co_nhat_ky_va_dem_lai(env, client_as):  # noqa: F811
    from app.modules.audit.model import AuditLog
    from app.modules.product.model import Product

    _po(env, env.a)
    _po(env, env.b)
    user, client = _full(env, client_as)
    res = client.post(URL + "/apply", json={"items": [{"product_id": env.a.id, "unit_id": env.unit.id}]})
    assert res.status_code == 200, res.text
    out = res.json()["data"]
    assert out["written"] == 1 and out["skipped"] == [] and out["remaining"]["missing"] == 2
    env.db.expire_all()
    a = env.db.get(Product, env.a.id)
    assert (a.stock_unit_id, a.unit, a.updated_by) == (env.unit.id, "Cái", user.id)
    log = env.db.query(AuditLog).filter(AuditLog.entity == "product", AuditLog.entity_id == env.a.id).all()
    assert any("Ghi đơn vị tồn Cái" in (row.message or "") and row.created_by == user.id for row in log)


def test_ma_vua_co_don_vi_thi_bo_qua_khong_ghi_de(env, client_as):  # noqa: F811
    from app.modules.product.model import Product

    _, client = _full(env, client_as)
    env.a.stock_unit_id = env.roll.id                             # người khác vừa ghi Cuộn
    env.db.commit()
    out = client.post(URL + "/apply", json={"items": [{"product_id": env.a.id, "unit_id": env.unit.id}]}).json()["data"]
    assert out["written"] == 0 and out["skipped"][0]["code"] == "GYA0001" and "Cuộn" in out["skipped"][0]["reason"]
    env.db.expire_all()
    assert env.db.get(Product, env.a.id).stock_unit_id == env.roll.id


def test_ma_chu_la_ghi_duoc_va_mot_ma_loi_khong_lam_hong_ma_khac(env, client_as):  # noqa: F811
    from app.modules.product.model import Product

    odd = Product(code="GYO0002", name="Chữ lạ", unit="Cái lớn")
    env.db.add(odd)
    env.db.commit()
    _, client = _full(env, client_as)
    body = {"items": [{"product_id": odd.id, "unit_id": env.unit.id}, {"product_id": env.b.id, "unit_id": 999999},
                      {"product_id": env.c.id, "unit_id": env.set_.id}]}
    out = client.post(URL + "/apply", json=body).json()["data"]
    assert out["written"] == 2 and [s["code"] for s in out["skipped"]] == ["GYB0001"]
    env.db.expire_all()
    assert (env.db.get(Product, odd.id).stock_unit_id, env.db.get(Product, odd.id).unit) == (env.unit.id, "Cái")
    assert env.db.get(Product, env.c.id).stock_unit_id == env.set_.id
    assert env.db.get(Product, env.b.id).stock_unit_id is None


def test_qua_500_ma_mot_lan_la_422(env, client_as):  # noqa: F811
    _, client = _full(env, client_as)
    items = [{"product_id": env.a.id, "unit_id": env.unit.id}] * 501
    assert client.post(URL + "/apply", json={"items": items}).status_code == 422


def test_quyen_xem_ghi_nhap_va_so_dmh_ncc_theo_quyen_rieng(env, client_as):  # noqa: F811
    po, _, _ = _po(env, env.a)
    _, nhan_su = _client(env, client_as, "nhan_su", {"product": ("read",)})
    assert nhan_su.get(URL).status_code == 403
    _, kho = _client(env, client_as, "kho", {"stock": ("read",)})
    row = _row(_list(kho), env.a)
    assert po.code not in row["reason"] and "1 lần mua" in row["reason"]
    detail = kho.get(f"{URL}/{env.a.id}").json()["data"]
    assert detail["purchases"] == [] and detail["hidden_purchases"] == 1    # không có purchase_order.read: ĐMH chỉ được đếm
    assert kho.post(URL + "/apply", json={"items": [{"product_id": env.a.id, "unit_id": env.unit.id}]}).status_code == 403
    assert kho.post(URL + "/import", files={"file": ("a.xlsx", b"x")}).status_code == 403
    _, san_pham = _client(env, client_as, "san_pham", {"product": ("read", "write")})
    assert san_pham.get(URL).status_code == 200                   # product write cũng mở được màn
    _, full = _full(env, client_as, "du_quyen")
    detail = full.get(f"{URL}/{env.a.id}").json()["data"]
    assert detail["purchases"][0]["doc_no"] == po.code and detail["purchases"][0]["supplier_name"]
    assert detail["purchases"][0]["source"] == "po"


def test_chon_nhanh_theo_bo_loc_bo_dong_canh_bao(env, client_as):  # noqa: F811
    _po(env, env.a, unit="Cái")
    _po(env, env.b, unit="Thùng")
    _ledger(env, env.c, "Bộ")
    _, client = _full(env, client_as)
    res = client.get(URL + "/quick-pick")
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["total"] == 2
    assert data["items"] == [{"product_id": env.a.id, "unit_id": env.unit.id}, {"product_id": env.c.id, "unit_id": env.set_.id}]
    assert client.get(URL + "/quick-pick", params={"unit_id": env.set_.id}).json()["data"]["total"] == 1


def _xlsx(rows):
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.append(["Mã", "Tên", "Đơn vị gợi ý", "Đơn vị chọn"])
    for row in rows:
        ws.append(row)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_nhap_excel_chi_xem_truoc_khong_ghi(env, client_as):  # noqa: F811
    from app.modules.product.model import Product

    _, client = _full(env, client_as)
    raw = _xlsx([["GYA0001", "", "", "cái"], ["CHT9001", "", "", "Cái"], ["KHONGCO", "", "", "Cái"],
                 ["GYB0001", "", "", "Lít"], ["GYC0001", "", "", ""]])
    res = client.post(URL + "/import", files={"file": ("don-vi.xlsx", raw)})
    assert res.status_code == 200, res.text
    rows = res.json()["data"]["rows"]
    assert [(r["code"], r["status"]) for r in rows] == [("GYA0001", "ready"), ("CHT9001", "has_unit"), ("KHONGCO", "not_found"),
                                                       ("GYB0001", "unit_unknown"), ("GYC0001", "empty")]
    assert rows[0]["unit_id"] == env.unit.id and rows[0]["product_id"] == env.a.id and rows[0]["row_no"] == 2
    env.db.expire_all()
    assert env.db.get(Product, env.a.id).stock_unit_id is None


def test_xuat_excel_theo_bo_loc_va_duong_khong_nham_voi_id(env, client_as):  # noqa: F811
    from openpyxl import load_workbook

    _po(env, env.a)
    _, client = _client(env, client_as, "kho_xuat", {"stock": ("read",)})
    res = client.get(URL + "/export", params={"kind": "one"})
    assert res.status_code == 200, res.text
    ws = load_workbook(BytesIO(res.content)).active
    values = [list(row) for row in ws.iter_rows(values_only=True)]
    header = next(r for r in values if r and "Mã" in r)
    assert "Đơn vị chọn" in header and "Lý do" in header
    assert any(r and "GYA0001" in r for r in values)
    assert not any(r and "GYB0001" in r for r in values)


def test_thu_tu_mac_dinh_mot_don_vi_roi_nhieu_roi_chua_mua_ca_xuat_va_chon_nhanh(env, client_as):  # noqa: F811
    """Trang đầu phải là mã làm được ngay: một đơn vị, rồi nhiều đơn vị, cuối cùng chưa mua; trong nhóm xếp theo mã."""
    from openpyxl import load_workbook

    _po(env, env.c)                      # GYC0001: một đơn vị
    _po(env, env.b)                      # GYB0001: hai đơn vị
    _po(env, env.b, unit="Bộ")
    _, client = _full(env, client_as)    # GYA0001: chưa mua lần nào
    ours = {env.a.id: "a", env.b.id: "b", env.c.id: "c"}
    order = [ours[r["product_id"]] for r in _list(client)["items"] if r["product_id"] in ours]
    assert order == ["c", "b", "a"]
    res = client.get(URL + "/export")
    assert res.status_code == 200, res.text
    codes = [row[0] for row in load_workbook(BytesIO(res.content)).active.iter_rows(values_only=True)
             if row and row[0] in ("GYA0001", "GYB0001", "GYC0001")]
    assert codes == ["GYC0001", "GYB0001", "GYA0001"]
    assert client.get(URL + "/quick-pick").json()["data"]["items"][0]["product_id"] == env.c.id


# ── Kiểm dev 24/12 (doc/erp/kho/kiem-thu/261224-ket-qua-kiem-dev.md): U2, U3, U1 ─────────────────────────────────────

def test_u2_chu_cai_thua_dau_to_hop_roi_van_la_mot_don_vi(env, client_as):  # noqa: F811
    _ledger(env, env.a, "Cá\u0301i", day=date(2025, 2, 7))       # á dựng sẵn + dấu sắc rời, như CHT0169 trên dev
    _ledger(env, env.a, "Cái", day=date(2025, 9, 26))
    _, client = _full(env, client_as)
    row = _row(_list(client), env.a)
    assert row["kind"] == "one"
    assert [(o["name"], o["count"]) for o in row["options"]] == [("Cái", 2)]


def test_u3_mot_lan_mua_o_ca_so_cu_va_misa_chi_dem_mot_lan(env, client_as):  # noqa: F811
    _ledger(env, env.a, "Cái", source_type=1, day=date(2025, 12, 6), qty=2075, supplier=None)
    _ledger(env, env.a, "Cái", source_type=3, day=date(2025, 12, 9), qty=2075)          # lệch 3 ngày: cùng một lần mua
    _ledger(env, env.a, "Cái", source_type=1, day=date(2025, 3, 1), qty=200, supplier=None)
    _ledger(env, env.a, "Cái", source_type=3, day=date(2025, 3, 5), qty=200)            # lệch 4 ngày: hai lần
    _ledger(env, env.a, "Cái", source_type=1, day=date(2025, 5, 5), qty=1000, supplier=None)
    _ledger(env, env.a, "Cái", source_type=3, day=date(2025, 5, 5), qty=999)            # khác số lượng: hai lần
    _, client = _full(env, client_as)
    row = _row(_list(client), env.a)
    assert row["options"][0]["count"] == 5 and row["reason"].startswith("5 lần mua đều ghi Cái")
    sources = [p["source"] for p in client.get(f"{URL}/{env.a.id}").json()["data"]["purchases"]]
    assert sources.count("misa") == 3 and sources.count("legacy") == 2


def test_u1_danh_sach_phan_loai_cua_ma_chua_co_don_vi_khong_theo_bo_loc(env, client_as):  # noqa: F811
    env.c.item_group = "nắp"                                     # trùng "Nắp" khác hoa thường: một tên
    env.db.commit()
    _, client = _full(env, client_as)
    data = _list(client, item_group="Vòi", kind="none")
    assert data["item_groups"] == ["Nắp", "Vòi"]
    env.b.is_active = False
    env.db.commit()
    assert _list(client)["item_groups"] == ["Nắp"]
    assert _list(client, include_inactive=True)["item_groups"] == ["Nắp", "Vòi"]


def test_mot_lan_mua_thi_ly_do_khong_ghi_chu_deu(env, client_as):  # noqa: F811
    _ledger(env, env.a, "Cái")
    _, client = _full(env, client_as)
    assert _row(_list(client), env.a)["reason"].startswith("1 lần mua ghi Cái; gần nhất sổ Misa")


def test_s1_dmh_ngoai_pham_vi_van_tinh_goi_y_nhung_khong_hien_chi_tiet(env, client_as):  # noqa: F811
    """Rà chéo 25/12 S1 (A1 chốt): có `purchase_order.read` nhưng phạm vi chỉ đơn của mình thì ĐMH người khác lập vẫn tính vào
    gợi ý và số lần mua, nhưng không hiện số đơn, ngày, nhà cung cấp, số lượng; chỉ đếm số lần ngoài phạm vi."""
    po, _, _ = _po(env, env.a)                                # created_by=999, không phải người xem
    user, client = _client(env, client_as, "dmh_cua_minh", {"stock": ("read",)})
    grant(env, user, "purchase_order", "own", ("read",))
    row = _row(_list(client), env.a)
    assert row["kind"] == "one" and row["options"][0]["count"] == 1 and row["options"][0]["last_date"] is None
    assert po.code not in row["reason"] and "01/12/2026" not in row["reason"]
    assert "ngoài phạm vi xem của bạn" in row["reason"]
    detail = client.get(f"{URL}/{env.a.id}").json()["data"]
    assert detail["purchases"] == [] and detail["hidden_purchases"] == 1
    mine, _, _ = _po(env, env.a, day="2026-12-05", created_by=user.id)
    detail = client.get(f"{URL}/{env.a.id}").json()["data"]
    assert [p["doc_no"] for p in detail["purchases"]] == [mine.code] and detail["hidden_purchases"] == 1
    row = _row(_list(client), env.a)
    assert row["options"][0]["count"] == 2 and mine.code in row["reason"] and "trong đó 1 lần" in row["reason"]
    assert po.code not in client.get(URL + "/export").content.decode("latin-1", "ignore")


def test_s2_tap_ma_nho_loc_o_sql_cung_ket_qua_quet_ca_bang(env, client_as, monkeypatch):  # noqa: F811
    from app.modules.stock import unit_suggest

    _po(env, env.a, unit="Cái")
    _po(env, env.b, unit="Thùng")
    _ledger(env, env.a, "Cái", source_type=1)
    _ledger(env, env.c, "Bộ")
    _, client = _full(env, client_as)
    small = [client.get(f"{URL}/{p.id}").json()["data"] for p in (env.a, env.b, env.c)]
    monkeypatch.setattr(unit_suggest, "SQL_FILTER_CODES", 0)    # ép đường quét cả bảng
    assert [client.get(f"{URL}/{p.id}").json()["data"] for p in (env.a, env.b, env.c)] == small
    assert small[0]["options"][0]["count"] == 2 and small[2]["options"][0]["name"] == "Bộ"


def test_s3_nhap_excel_qua_tran_dong_thi_dung(env, client_as, monkeypatch):  # noqa: F811
    from app.modules.stock import unit_suggest

    monkeypatch.setattr(unit_suggest, "MAX_IMPORT_ROWS", 2)
    _, client = _full(env, client_as)
    ok = client.post(URL + "/import", files={"file": ("a.xlsx", _xlsx([["GYA0001", "", "", "Cái"], ["GYB0001", "", "", "Cái"]]))})
    assert ok.status_code == 200 and [r["row_no"] for r in ok.json()["data"]["rows"]] == [2, 3]
    res = client.post(URL + "/import", files={"file": ("a.xlsx", _xlsx([["GYA0001", "", "", "Cái"]] * 3))})
    assert res.status_code == 400 and "quá 2 dòng" in res.json()["error"]["message"]


def test_n5_ma_ncc_chi_hien_khi_co_quyen_xem_ncc(env, client_as):  # noqa: F811
    from app.modules.product_supplier_code.model import ProductSupplierCode

    env.db.add(ProductSupplierCode(supplier_id=env.supplier.id, supplier_item_code="NCC-01", product_id=env.a.id,
                                   supplier_unit_id=env.box.id, conversion_factor=24))
    env.db.commit()
    _, kho = _client(env, client_as, "kho_khong_ncc", {"stock": ("read",)})
    warnings = _row(_list(kho), env.a)["warnings"]
    assert warnings and all("NCC-01" not in w for w in warnings) and any("Một cặp mã NCC" in w for w in warnings)

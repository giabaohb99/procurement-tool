"""bao-CR-810 (A1 giao 22/12/2026): chỗ người dùng đọc thì ghi tên kho vật lý, không ghi tên ngăn trần.

Hai nơi gia công có ngăn Dùng được cùng tên *Hàng DEGO*: danh sách Nhận hàng, KB08, thông báo, bản in ĐMH, lần nhận phải ra hai tên
khác nhau; ngăn Lỗi ghi *Kho › Lỗi*.
"""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc, post, receipt
from nhan_hang_factory import build_stock_env, grant, make_po, make_user
from test_soat_bao_cao_kho_cr810 import _processor_site

AGAMA, THU_LOAN = "Gia công Agama", "Gia công Thu Loan"


@pytest.fixture
def world(db):
    env = build_stock_env(db)
    env.agama, env.agama_defect = _processor_site(db, "AGM", AGAMA, env.supplier.id)
    env.loan, _ = _processor_site(db, "TLN", THU_LOAN, None)
    env.boss = make_user(env, "quan_ly_kho")
    for entity in ("goods_receipt", "stock", "stock_doc", "purchase_order"):
        grant(env, env.boss, entity, "all", ("read",))
    return env


def test_danh_sach_nhan_hang_hai_noi_cung_ten_ngan(world, client_as):  # noqa: F811
    env = world
    first, *_ = make_po(env, warehouse="AGM1")
    second, *_ = make_po(env, warehouse="TLN1")
    both, *_ = make_po(env, warehouse="AGM1", deliveries=((60, 0, "TLN1"), (40, 0, None)))
    same, *_ = make_po(env, warehouse="AGM", deliveries=((60, 0, "AGM1"), (30, 0, "AGM2"), (10, 0, None)))    # mã kho vật lý lẫn mã ngăn
    odd, *_ = make_po(env, warehouse="MA-CU")                                          # mã kho không còn trong danh mục
    rows = client_as(env.boss).get("/api/goods-receipt/purchase-orders", params={"limit": 100}).json()["data"]["items"]
    names = {r["id"]: [w["name"] for w in r["warehouses"]] for r in rows}
    assert names == {first.id: [AGAMA], second.id: [THU_LOAN], both.id: [AGAMA, THU_LOAN], same.id: [AGAMA, f"{AGAMA} › Lỗi"],
                     odd.id: [""]}
    assert next(r["warehouses"] for r in rows if r["id"] == odd.id) == [{"code": "MA-CU", "name": ""}]


def test_kb08_hai_noi_cung_ten_ngan(world, client_as):  # noqa: F811
    env = world
    receipt(env, 5, 1000, warehouse_id=env.agama.id)
    receipt(env, 7, 1000, warehouse_id=env.loan.id)
    rows = client_as(env.boss).get("/api/stock/reports/KB08").json()["data"]["items"]
    assert sorted(r["warehouse_name"] for r in rows) == [AGAMA, THU_LOAN]


def test_thong_bao_phieu_kho_ghi_ten_kho_vat_ly(world):
    from app.modules.stock import notify_service

    env = world
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}], warehouse_id=env.agama.id)
    assert notify_service._describe_doc(env.db, doc).endswith(f"tại {AGAMA}")
    move = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "to_brand_id": env.ida.id}], warehouse_id=env.agama.id,
                    to_warehouse_id=env.agama_defect.id)
    assert notify_service._describe_doc(env.db, move).endswith(f"từ {AGAMA} sang {AGAMA} › Lỗi")


def test_canh_bao_khac_kho_va_lan_nhan_tren_don_mua_hang(world):
    from app.modules.stock import po_receipt_sync, posting_service
    from kho_factory import CHECKER

    env = world
    po, item, (delivery,) = make_po(env, warehouse="AGM1")
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "5", "unit_cost": "1000", "source_line_id": delivery.id}], warehouse_id=env.loan.id,
                   source_type=1, source_id=po.id, partner_id=env.supplier.id)
    result = posting_service.post_stock_doc(env.db, doc.id, CHECKER, acknowledged=False)
    texts = [i.message for i in result.warnings if i.rule == 26]
    assert texts and all(AGAMA in t and "Hàng DEGO" not in t for t in texts), [i.message for i in result.errors + result.warnings]
    env.db.rollback()
    receipts = po_receipt_sync.summarize_deliveries(env.db, [delivery], {item.id: item})[delivery.id]["receipts"]
    assert [r["warehouse_name"] for r in receipts] == [THU_LOAN]


def test_ban_in_don_mua_hang_ghi_ten_kho_vat_ly(world, client_as):  # noqa: F811
    env = world
    po, *_ = make_po(env, warehouse="AGM1", deliveries=((60, 0, "TLN1"), (40, 0, None)))
    grant(env, env.boss, "purchase_order", "all", ("read", "print"))
    res = client_as(env.boss).get(f"/api/purchase-orders/{po.id}/print")
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["warehouse"]["name"] == AGAMA and data["wh_names"] == {"AGM1": AGAMA, "TLN1": THU_LOAN}


# ── Trường thêm cho giao diện: tên kho đến và loại ngăn (Agent 2 nhờ 22/12) ───────────────────────────

def test_phieu_gui_nhap_tra_ten_va_loai_kho_den(world, client_as):  # noqa: F811
    env = world
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "to_brand_id": env.ida.id}], warehouse_id=env.agama.id,
                    to_warehouse_id=env.agama_defect.id)
    send.dest_warehouse_id = env.loan.id
    plain = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}])
    env.db.commit()
    client = client_as(env.boss)
    rows = {r["id"]: r for r in client.get("/api/stock/docs", params={"limit": 100}).json()["data"]["items"]}
    detail = client.get(f"/api/stock/docs/{send.id}").json()["data"]
    for row in (rows[send.id], detail):
        assert (row["dest_warehouse_site_name"], row["dest_warehouse_kind"], row["dest_warehouse_name"]) == (THU_LOAN, 1, "Hàng DEGO")
        assert (row["warehouse_site_name"], row["to_warehouse_site_name"]) == (AGAMA, AGAMA)
    assert (rows[plain.id]["dest_warehouse_site_name"], rows[plain.id]["dest_warehouse_kind"]) == ("", None)


def test_danh_sach_seri_tra_loai_ngan(world, client_as):  # noqa: F811
    env = world
    receipt(env, 1, 1000, warehouse_id=env.agama.id, line={"serial_nos": ["SN-DD"]})
    receipt(env, 1, 1000, warehouse_id=env.agama_defect.id, line={"serial_nos": ["SN-LOI"], "condition": 2})
    receipt(env, 1, 1000, line={"serial_nos": ["SN-RA"]})
    issue = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1", "serial_nos": ["SN-RA"]}])
    assert post(env, issue).posted
    rows = client_as(env.boss).get("/api/stock/serials").json()["data"]["items"]
    assert {r["serial_no"]: (r["site_name"], r["warehouse_kind"]) for r in rows} == {
        "SN-DD": (AGAMA, 1), "SN-LOI": (AGAMA, 3), "SN-RA": (None, None)}

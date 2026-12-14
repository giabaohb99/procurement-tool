"""Kho lõi (QLSX đợt đầu, kế hoạch 261128 P3): phiếu kho, ghi sổ chặn âm, ba nhóm tồn, chuyển kho, loại giao dịch.

Loại giao dịch nạp từ đúng danh sách của `scripts/nap_loai_giao_dich_kho.py`. Đường nhận hàng từ ĐMH (`apply_delivery`) phải
giữ nguyên: dòng sổ cũ là nhóm THỰC TẾ.

Từ lát 2 (chốt 01/12/2026) mọi phiếu qua Trưởng bộ phận duyệt: `_post` đi đủ trình → duyệt → ghi sổ, trả về phản hồi của bước
đầu tiên bị chặn. Thiếu tồn chặn ngay lúc trình (409). Luồng duyệt và chuyển công ty kiểm ở `test_phieu_kho_duyet_qlsx261201.py`.
"""
import sys
from datetime import date
from types import SimpleNamespace

import pytest

from app.core.decision_codes import DecisionAction as A
from app.core.item_master_codes import ItemCodeRule as R, ItemKind as K
from app.core.stock_codes import StockDocStatus as S
from app.modules.catalog.model import Warehouse
from app.modules.decision_log.model import DecisionLog
from app.modules.inventory import service as inv
from app.modules.inventory.model import Inventory, InventoryMove
from app.modules.item_master.model import ItemCodeType
from app.modules.product.model import Product
from app.modules.stock_doc.model import StockTxnType
from app.modules.user.model import User
from hdld_factory import client_as  # noqa: F401  (fixture)

URL = "/api/stock-docs"
TODAY = date(2026, 11, 30).isoformat()


@pytest.fixture
def kho(db, seed, cap_quyen, client_as):  # noqa: F811
    sys.path.insert(0, "scripts")
    from nap_loai_giao_dich_kho import TYPES

    for i, (code, name, d, b, g, flags, scope, desc, *_src) in enumerate(TYPES, start=1):
        db.add(StockTxnType(code=code, name=name, direction=int(d), bucket=int(b), txn_group=int(g), item_scope=scope,
                            description=desc, sort_order=i, is_active=True, **flags))
    cost = ItemCodeType(code="PPT", name="Phí phối trộn", item_kind=int(K.COST), code_rule=int(R.SEQUENCE),
                        is_stocked=False)
    db.add(cost)
    db.flush()
    db.add_all([Warehouse(code="VTBB_DEGO", name="Kho VTBB"), Warehouse(code="KHO_HL", name="Kho tại Hà Long"),
                Product(code="CPT0001", name="Chai PET tròn", unit="Cái"), Product(code="NAP0001", name="Nắp", unit="Cái"),
                Product(code="PPT0001", name="Phí phối", code_type_id=cost.id)])
    db.commit()
    cap_quyen(seed.u_req_id, "stock_doc", scope="all", read=True, create=True, write=True, cancel=True)
    tp = db.query(User).filter_by(email="DEMOTP").one()
    cap_quyen(tp.id, "stock_doc", scope="all", read=True, approve=True)
    types = {t.code: t.id for t in db.query(StockTxnType)}
    return SimpleNamespace(c=client_as(db.get(User, seed.u_req_id)), boss=client_as(tp), boss_id=tp.id, t=types,
                           company=seed.company_id)


def _doc(k, type_code, lines, **over):
    body = {"doc_date": TODAY, "txn_type_id": k.t[type_code], "company_id": k.company, "approver_user_id": k.boss_id,
            "lines": lines}
    body.update(over)
    r = k.c.post(URL, json=body)
    assert r.status_code == 200, r.text
    return r.json()["data"]


def _post(k, doc_id):
    """Trình → duyệt → ghi sổ; trả phản hồi của bước đầu tiên không thành công (hoặc của bước ghi sổ)."""
    for client, step in ((k.c, "submit"), (k.boss, "approve"), (k.c, "post")):
        r = client.post(f"{URL}/{doc_id}/{step}")
        if r.status_code != 200:
            return r
    return r


def _row(db, wh, code, company=None):
    from app.modules.company.model import Company

    db.expire_all()
    company = company or db.query(Company.id).filter_by(code="CT01").scalar()
    return db.query(Inventory).filter_by(company_id=company, warehouse_code=wh, product_code=code).first()


def test_nhap_roi_xuat_tinh_dung_ton_va_gia_tri(db, kho):
    d = _doc(kho, "NHAP_KHAC", [{"product_code": "cpt0001", "qty": 100, "unit_price": 2000}], to_warehouse_code="VTBB_DEGO")
    assert d["lines"][0]["product_code"] == "CPT0001"
    assert _post(kho, d["id"]).json()["data"]["status"] == S.POSTED
    row = _row(db, "VTBB_DEGO", "CPT0001")
    assert float(row.qty) == 100 and float(row.avg_cost) == 2000 and float(row.value) == 200000
    x = _doc(kho, "XUAT_MAU_THU", [{"product_code": "CPT0001", "qty": 30}], from_warehouse_code="VTBB_DEGO")
    assert _post(kho, x["id"]).status_code == 200
    row = _row(db, "VTBB_DEGO", "CPT0001")
    assert float(row.qty) == 70 and float(row.value) == 140000
    actions = [d.action for d in db.query(DecisionLog).filter_by(entity="stock_doc", entity_id=x["id"])]
    assert actions == [A.SUBMIT, A.APPROVE, A.POST]


def test_xuat_vuot_ton_bi_chan_va_khong_ghi_gi(db, kho):
    d = _doc(kho, "NHAP_KHAC", [{"product_code": "CPT0001", "qty": 10}], to_warehouse_code="VTBB_DEGO")
    _post(kho, d["id"])
    moves_before = db.query(InventoryMove).count()
    #  Hai dòng cùng mã: mỗi dòng không vượt, cộng lại vượt.
    x = _doc(kho, "XUAT_KHAC", [{"product_code": "CPT0001", "qty": 6}, {"product_code": "CPT0001", "qty": 6},
                                {"product_code": "NAP0001", "qty": 1}], from_warehouse_code="VTBB_DEGO")
    r = _post(kho, x["id"])
    assert r.status_code == 409
    msg = r.json()["error"]["message"]
    assert "dòng 1 mã CPT0001" in msg and "cần 12" in msg and "thiếu 2" in msg and "mã NAP0001" in msg
    assert db.query(InventoryMove).count() == moves_before
    assert kho.c.get(f"{URL}/{x['id']}").json()["data"]["status"] == S.DRAFT


def test_ghi_so_van_chan_am_khi_ton_doi_sau_luc_duyet(db, kho):
    """Hai phiếu xuất cùng đủ tồn lúc trình và được duyệt; ghi sổ phiếu đầu xong thì phiếu sau bị chặn ở bước ghi sổ."""
    _post(kho, _doc(kho, "NHAP_KHAC", [{"product_code": "CPT0001", "qty": 10}], to_warehouse_code="VTBB_DEGO")["id"])
    a = _doc(kho, "XUAT_KHAC", [{"product_code": "CPT0001", "qty": 8}], from_warehouse_code="VTBB_DEGO")
    b = _doc(kho, "XUAT_KHAC", [{"product_code": "CPT0001", "qty": 8}], from_warehouse_code="VTBB_DEGO")
    for d in (a, b):
        assert kho.c.post(f"{URL}/{d['id']}/submit").status_code == 200
        assert kho.boss.post(f"{URL}/{d['id']}/approve").status_code == 200
    assert kho.c.post(f"{URL}/{a['id']}/post").status_code == 200
    r = kho.c.post(f"{URL}/{b['id']}/post")
    assert r.status_code == 409 and "Ghi sổ làm tồn âm" in r.json()["error"]["message"]
    assert kho.c.get(f"{URL}/{b['id']}").json()["data"]["status"] == S.APPROVED


def test_chuyen_kho_sinh_hai_dong_cung_don_gia(db, kho):
    d = _doc(kho, "NHAP_KHAC", [{"product_code": "CPT0001", "qty": 50, "unit_price": 1500}], to_warehouse_code="VTBB_DEGO")
    _post(kho, d["id"])
    t = _doc(kho, "XUAT_CHUYEN_KHO", [{"product_code": "CPT0001", "qty": 20}],
             from_warehouse_code="VTBB_DEGO", to_warehouse_code="KHO_HL")
    assert _post(kho, t["id"]).status_code == 200
    moves = db.query(InventoryMove).filter_by(doc_id=t["id"]).order_by(InventoryMove.qty).all()
    assert [(m.warehouse_code, float(m.qty)) for m in moves] == [("VTBB_DEGO", -20), ("KHO_HL", 20)]
    assert moves[1].txn_type_id == kho.t["NHAP_CHUYEN_KHO"] and float(moves[1].unit_price) == 1500
    assert float(_row(db, "VTBB_DEGO", "CPT0001").qty) == 30 and float(_row(db, "KHO_HL", "CPT0001").value) == 30000


def test_nhom_tam_va_loi_tach_khoi_ton_thuc_te(db, kho, cap_quyen, seed):
    cap_quyen(seed.u_req_id, "inventory", scope="all", read=True)
    for code, qty in (("NHAP_TAM", 40), ("NHAP_LOI", 5)):
        _post(kho, _doc(kho, code, [{"product_code": "NAP0001", "qty": qty}], to_warehouse_code="VTBB_DEGO")["id"])
    row = _row(db, "VTBB_DEGO", "NAP0001")
    assert (float(row.qty), float(row.qty_temp), float(row.qty_defect)) == (0, 40, 5)
    #  Xuất tạm vượt tồn tạm bị chặn; xuất thực tế khi tồn thực tế bằng 0 cũng bị chặn.
    assert _post(kho, _doc(kho, "XUAT_TAM", [{"product_code": "NAP0001", "qty": 41}],
                           from_warehouse_code="VTBB_DEGO")["id"]).status_code == 409
    assert _post(kho, _doc(kho, "XUAT_KHAC", [{"product_code": "NAP0001", "qty": 1}],
                           from_warehouse_code="VTBB_DEGO")["id"]).status_code == 409
    item = kho.c.get("/api/inventory", params={"product_code": "NAP0001"}).json()["data"]["items"][0]
    assert (item["qty_temp"], item["qty_defect"], item["qty_available"]) == (40, 5, 40)


def test_phieu_da_ghi_so_khong_sua_khong_ghi_lai(db, kho):
    d = _doc(kho, "NHAP_KHAC", [{"product_code": "CPT0001", "qty": 1}], to_warehouse_code="VTBB_DEGO")
    _post(kho, d["id"])
    assert kho.c.patch(f"{URL}/{d['id']}", json={"reason": "sửa"}).status_code == 400
    assert _post(kho, d["id"]).status_code == 400
    assert kho.c.post(f"{URL}/{d['id']}/cancel", json={"reason": "nhầm"}).status_code == 400


@pytest.mark.parametrize("type_code,extra,lines,needle", [
    ("DON_XUAT_SAN_XUAT", {"from_warehouse_code": "VTBB_DEGO"}, [{"product_code": "CPT0001", "qty": 1}], "theo đơn"),
    ("NHAP_KHAC", {"to_warehouse_code": "VTBB_DEGO"}, [{"product_code": "PPT0001", "qty": 1}], "Mã chi phí"),
    ("NHAP_KHAC", {"to_warehouse_code": "KHONG_CO"}, [{"product_code": "CPT0001", "qty": 1}], "Kho không có"),
    ("NHAP_KHAC", {"to_warehouse_code": "VTBB_DEGO"}, [{"product_code": "XYZ9", "qty": 1}], "không có trong danh mục"),
    ("XUAT_CHUYEN_KHO", {"from_warehouse_code": "VTBB_DEGO", "to_warehouse_code": "VTBB_DEGO"},
     [{"product_code": "CPT0001", "qty": 1}], "phải khác nhau"),
    ("NHAP_CHUYEN_KHO", {"from_warehouse_code": "VTBB_DEGO", "to_warehouse_code": "KHO_HL"},
     [{"product_code": "CPT0001", "qty": 1}], "xuất chuyển kho"),
    ("XUAT_NL_PHOI", {"from_warehouse_code": "VTBB_DEGO"}, [{"product_code": "CPT0001", "qty": 1}], "NL / BTP"),
    ("XUAT_KHAC", {}, [{"product_code": "CPT0001", "qty": 1}], "kho xuất"),
])
def test_lap_phieu_sai_bi_chan(db, kho, type_code, extra, lines, needle):
    from app.modules.item_master.model import ItemCodeType as CT
    if type_code == "XUAT_NL_PHOI":   # CPT phải là vật tư bao bì để bị chặn phạm vi NL / BTP
        ct = CT(code="CPT", name="Chai", item_kind=int(K.PACKAGING), code_rule=int(R.SEQUENCE))
        db.add(ct)
        db.flush()
        db.query(Product).filter_by(code="CPT0001").update({"code_type_id": ct.id})
        db.commit()
    body = {"doc_date": TODAY, "txn_type_id": kho.t[type_code], "company_id": kho.company, "lines": lines, **extra}
    r = kho.c.post(URL, json=body)
    assert r.status_code == 400 and needle in r.json()["error"]["message"], r.text


def test_duong_nhan_hang_tu_dmh_giu_nguyen(db, kho):
    inv.apply_delivery(db, delivery_id=9001, company_id=kho.company, warehouse_code="VTBB_DEGO", product_code="CPT0001",
                       product_name="Chai", unit="Cái", qty=12, price=1000, user_id=1)
    db.commit()
    row = _row(db, "VTBB_DEGO", "CPT0001")
    assert (float(row.qty), float(row.qty_temp), float(row.value)) == (12, 0, 12000)
    assert db.query(InventoryMove).filter_by(ref_type="gr").one().bucket == 1


def test_pham_vi_nguoi_lap_va_huy_nhap(db, kho, cap_quyen, client_as):  # noqa: F811
    d = _doc(kho, "NHAP_KHAC", [{"product_code": "CPT0001", "qty": 1}], to_warehouse_code="VTBB_DEGO")
    other = User(email="kho-khac@example.com", is_active=True)
    db.add(other)
    db.commit()
    cap_quyen(other.id, "stock_doc", scope="own", read=True, create=True)
    c = client_as(other)
    assert c.get(f"{URL}/{d['id']}").status_code == 404
    assert kho.c.post(f"{URL}/{d['id']}/cancel", json={"reason": ""}).status_code == 400
    assert kho.c.post(f"{URL}/{d['id']}/cancel", json={"reason": "Lập nhầm"}).json()["data"]["status"] == S.CANCELLED


def test_loai_giao_dich_da_dung_thi_khong_xoa(db, kho, cap_quyen, seed):
    cap_quyen(seed.u_req_id, "warehouse", scope="all", read=True, delete=True)
    _post(kho, _doc(kho, "NHAP_KHAC", [{"product_code": "CPT0001", "qty": 1}], to_warehouse_code="VTBB_DEGO")["id"])
    r = kho.c.delete(f"/api/stock-txn-types/{kho.t['NHAP_KHAC']}")
    assert r.status_code == 400 and "ngưng dùng" in r.json()["error"]["message"]
    assert kho.c.delete(f"/api/stock-txn-types/{kho.t['NHAP_CHO_TANG']}").status_code == 200

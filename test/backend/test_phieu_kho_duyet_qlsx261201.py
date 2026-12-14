"""Phiếu kho lát 2 (kế hoạch 261128 P3, chốt 01/12/2026).

- Người lập, bộ phận, chức vụ chụp từ tài khoản (khóa cứng); trưởng bộ phận mặc định trưởng phòng; người duyệt mặc định là
  trưởng phòng nếu người đó có quyền duyệt phiếu kho; công ty sở hữu chọn theo danh mục.
- Mọi phiếu qua Trưởng bộ phận duyệt: không tự duyệt, trả lại / từ chối bắt buộc lý do, ghi sổ chỉ phiếu đã duyệt.
- Tồn và giá vốn theo công ty: ABA nhập 300 giá 2.000, ICARE nhập 200 giá 2.600 cùng kho thì ICARE xuất 250 bị chặn lúc trình
  và được gợi ý chuyển từ ABA; chuyển 50 theo giá vốn ABA rồi ICARE mới xuất đủ 250.
"""
import sys
from datetime import date
from types import SimpleNamespace

import pytest

from app.core.decision_codes import DecisionAction as A
from app.core.stock_codes import StockDocStatus as S
from app.modules.catalog.model import Warehouse
from app.modules.company.model import Company
from app.modules.decision_log.model import DecisionLog
from app.modules.department.model import Department
from app.modules.inventory.model import Inventory
from app.modules.product.model import Product
from app.modules.stock_doc.model import StockTxnType
from app.modules.user.model import User
from hdld_factory import client_as  # noqa: F401  (fixture)

URL = "/api/stock-docs"
TODAY = date(2026, 12, 1).isoformat()


@pytest.fixture
def k(db, seed, cap_quyen, client_as):  # noqa: F811
    sys.path.insert(0, "scripts")
    from nap_loai_giao_dich_kho import TYPES

    for i, (code, name, d, b, g, flags, scope, desc, *_src) in enumerate(TYPES, start=1):
        db.add(StockTxnType(code=code, name=name, direction=int(d), bucket=int(b), txn_group=int(g), item_scope=scope,
                            description=desc, sort_order=i, is_active=True, **flags))
    aba, icare = Company(code="ABA", name="Cty ABA", is_active=True), Company(code="ICARE", name="Cty ICARE", is_active=True)
    db.add_all([aba, icare, Warehouse(code="AGAMA", name="Kho Agama"),
                Product(code="CPT0004", name="Chai PET tròn cổ 43", unit="Cái")])
    db.flush()
    db.get(Department, seed.dept_id).manager_id = seed.emp_tp_id
    db.commit()
    cap_quyen(seed.u_req_id, "stock_doc", scope="all", read=True, create=True, write=True, cancel=True)
    cap_quyen(seed.u_req_id, "inventory", scope="all", read=True)
    tp = db.query(User).filter_by(email="DEMOTP").one()
    cap_quyen(tp.id, "stock_doc", scope="all", read=True, approve=True)
    types = {t.code: t.id for t in db.query(StockTxnType)}
    return SimpleNamespace(c=client_as(db.get(User, seed.u_req_id)), boss=client_as(tp), boss_id=tp.id, t=types,
                           aba=aba.id, icare=icare.id, seed=seed)


def _doc(k, type_code, company, lines, **over):
    body = {"doc_date": TODAY, "txn_type_id": k.t[type_code], "company_id": company, "lines": lines, **over}
    r = k.c.post(URL, json=body)
    assert r.status_code == 200, r.text
    return r.json()["data"]


def _run(k, doc_id):
    for client, step in ((k.c, "submit"), (k.boss, "approve"), (k.c, "post")):
        r = client.post(f"{URL}/{doc_id}/{step}")
        assert r.status_code == 200, (step, r.text)
    return r.json()["data"]


def _row(db, company, code="CPT0004"):
    db.expire_all()
    return db.query(Inventory).filter_by(company_id=company, warehouse_code="AGAMA", product_code=code).first()


def _seed_two_companies(k):
    _run(k, _doc(k, "NHAP_KHAC", k.aba, [{"product_code": "CPT0004", "qty": 300, "unit_price": 2000}],
                 to_warehouse_code="AGAMA")["id"])
    _run(k, _doc(k, "NHAP_KHAC", k.icare, [{"product_code": "CPT0004", "qty": 200, "unit_price": 2600}],
                 to_warehouse_code="AGAMA")["id"])


def test_chup_nguoi_lap_va_mac_dinh_truong_bo_phan(db, k):
    d = _doc(k, "NHAP_KHAC", 0, [{"product_code": "CPT0004", "qty": 1}], to_warehouse_code="AGAMA")
    assert (d["requester"], d["department_name"], d["head_of_dept"]) == ("Người YC", "Phòng Test", "Trưởng Phòng")
    assert d["company_id"] == k.seed.company_id          # để trống thì lấy công ty của hồ sơ người lập
    assert d["approver_user_id"] == k.boss_id            # trưởng phòng có quyền duyệt nên được chọn sẵn
    #  Người lập không đổi được người lập / bộ phận qua PATCH (schema không nhận các ô đó).
    r = k.c.patch(f"{URL}/{d['id']}", json={"requester": "Người khác", "department_name": "Phòng khác"})
    assert r.status_code == 200 and r.json()["data"]["requester"] == "Người YC"
    opts = k.c.get(f"{URL}/pick-options").json()["data"]
    assert opts["requester"]["name"] == "Người YC" and k.boss_id in [a["user_id"] for a in opts["approvers"]]
    assert {"ABA", "ICARE"} <= {c["code"] for c in opts["companies"]}


def test_nguoi_duyet_phai_co_quyen(db, k, seed):
    d = _doc(k, "NHAP_KHAC", k.aba, [{"product_code": "CPT0004", "qty": 1}], to_warehouse_code="AGAMA",
             approver_user_id=0)
    k.c.patch(f"{URL}/{d['id']}", json={"approver_user_id": 0})
    r = k.c.post(f"{URL}/{d['id']}/submit")
    assert r.status_code == 422 and "Trưởng phòng phê duyệt" in r.json()["error"]["message"]
    #  Người lập chưa có quyền duyệt thì không chọn mình được.
    r = k.c.patch(f"{URL}/{d['id']}", json={"approver_user_id": seed.u_req_id})
    assert r.status_code == 422 and "không có quyền duyệt" in r.json()["error"]["message"]
    r = k.c.patch(f"{URL}/{d['id']}", json={"approver_user_id": seed.u_nstm_id})
    assert r.status_code == 422 and "không có quyền duyệt" in r.json()["error"]["message"]
    #  Chưa duyệt thì không ghi sổ được.
    assert k.c.post(f"{URL}/{d['id']}/post").status_code == 400


def test_tra_lai_sua_roi_trinh_lai(db, k):
    d = _doc(k, "NHAP_KHAC", k.aba, [{"product_code": "CPT0004", "qty": 5}], to_warehouse_code="AGAMA")
    assert k.c.post(f"{URL}/{d['id']}/submit").json()["data"]["status"] == S.PENDING
    assert k.c.patch(f"{URL}/{d['id']}", json={"reason": "sửa khi chờ duyệt"}).status_code == 400
    assert k.boss.post(f"{URL}/{d['id']}/return", json={"reason": ""}).status_code == 422
    r = k.boss.post(f"{URL}/{d['id']}/return", json={"reason": "Ghi rõ lô hàng"})
    assert r.json()["data"]["status"] == S.RETURNED and r.json()["data"]["return_note"] == "Ghi rõ lô hàng"
    assert k.c.patch(f"{URL}/{d['id']}", json={"reason": "Lô 12/2026"}).status_code == 200
    assert k.c.post(f"{URL}/{d['id']}/submit").json()["data"]["status"] == S.PENDING
    assert k.boss.post(f"{URL}/{d['id']}/reject", json={"reason": "Không cần nhập"}).json()["data"]["status"] == S.CANCELLED
    actions = [x.action for x in db.query(DecisionLog).filter_by(entity="stock_doc", entity_id=d["id"]).order_by(DecisionLog.id)]
    assert actions == [A.SUBMIT, A.RETURN, A.SUBMIT, A.REJECT]


def test_gia_von_tach_theo_cong_ty(db, k):
    _seed_two_companies(k)
    aba, icare = _row(db, k.aba), _row(db, k.icare)
    assert (float(aba.qty), float(aba.avg_cost)) == (300, 2000)
    assert (float(icare.qty), float(icare.avg_cost)) == (200, 2600)


def test_icare_xuat_lo_bi_chan_va_chuyen_tu_aba(db, k):
    _seed_two_companies(k)
    x = _doc(k, "XUAT_KHAC", k.icare, [{"product_code": "CPT0004", "qty": 250}], from_warehouse_code="AGAMA")
    r = k.c.post(f"{URL}/{x['id']}/submit")
    msg = r.json()["error"]["message"]
    assert r.status_code == 409 and "ICARE còn 200, cần 250, thiếu 50" in msg and "ABA có 300" in msg
    av = k.c.get(f"{URL}/{x['id']}/availability").json()["data"]
    line = av["lines"][0]
    assert (line["short"], line["sources"][0]["company_name"], line["sources"][0]["avg_cost"]) == (50, "ABA", 2000)

    t = k.c.post(f"{URL}/{x['id']}/company-transfer", json={"source_company_id": k.aba}).json()["data"]
    assert t["is_company_transfer"] and t["counter_company_id"] == k.aba and t["company_id"] == k.icare
    assert t["source_doc_code"] == x["code"] and (t["lines"][0]["qty"], t["lines"][0]["unit_price"]) == (50, 2000)
    _run(k, t["id"])
    aba, icare = _row(db, k.aba), _row(db, k.icare)
    assert (float(aba.qty), float(aba.avg_cost)) == (250, 2000)          # ABA giữ nguyên giá vốn
    assert (float(icare.qty), float(icare.value)) == (250, 620000)       # 200 × 2.600 + 50 × 2.000

    _run(k, x["id"])
    assert float(_row(db, k.icare).qty) == 0 and float(_row(db, k.aba).qty) == 250


def test_sua_gia_chuyen_cong_ty_phai_co_ly_do(db, k):
    _seed_two_companies(k)
    x = _doc(k, "XUAT_KHAC", k.icare, [{"product_code": "CPT0004", "qty": 250}], from_warehouse_code="AGAMA")
    t = k.c.post(f"{URL}/{x['id']}/company-transfer", json={"source_company_id": k.aba}).json()["data"]
    k.c.patch(f"{URL}/{t['id']}", json={"lines": [{"product_code": "CPT0004", "qty": 50, "unit_price": 2300}]})
    r = k.c.post(f"{URL}/{t['id']}/submit")
    assert r.status_code == 400 and "lý do điều chỉnh giá" in r.json()["error"]["message"]
    k.c.patch(f"{URL}/{t['id']}", json={"price_note": "Cộng phí vận chuyển nội bộ"})
    _run(k, t["id"])
    assert float(_row(db, k.icare).value) == 200 * 2600 + 50 * 2300
    #  Công ty không có hàng cùng kho thì không lập được phiếu chuyển.
    r = k.c.post(f"{URL}/{x['id']}/company-transfer", json={"source_company_id": k.seed.company_id})
    assert r.status_code == 400


def test_nguoi_duyet_duoc_chon_doc_va_duyet_ngoai_pham_vi(db, k, cap_quyen, client_as, seed):  # noqa: F811
    from app.modules.employee.model import Employee

    dept = Department(code="DEPT_KHO", name="Phòng Kho", company_id=seed.company_id, is_active=True)
    db.add(dept)
    db.flush()
    emp = Employee(code="TPKHO", full_name="Trưởng phòng Kho", company_id=seed.company_id, department_id=dept.id,
                   is_active=True)
    db.add(emp)
    db.flush()
    other = User(email="tp-khac@example.com", employee_id=emp.id, is_active=True)
    db.add(other)
    db.commit()
    cap_quyen(other.id, "stock_doc", scope="dept", read=True, approve=True)
    d = _doc(k, "NHAP_KHAC", k.aba, [{"product_code": "CPT0004", "qty": 1}], to_warehouse_code="AGAMA",
             approver_user_id=other.id)
    c = client_as(other)
    k.c.post(f"{URL}/{d['id']}/submit")
    assert c.get(f"{URL}/{d['id']}").status_code == 200
    assert c.post(f"{URL}/{d['id']}/approve").json()["data"]["status"] == S.APPROVED
    #  Người lập có quyền duyệt nhưng đã chọn NGƯỜI KHÁC thì không duyệt thay được.
    cap_quyen(seed.u_req_id, "stock_doc", scope="all", approve=True)
    d2 = _doc(k, "NHAP_KHAC", k.aba, [{"product_code": "CPT0004", "qty": 1}], to_warehouse_code="AGAMA")
    k.c.post(f"{URL}/{d2['id']}/submit")
    assert k.c.post(f"{URL}/{d2['id']}/approve").status_code == 403


def test_truong_bo_phan_tu_chon_minh_va_tu_duyet(db, k, cap_quyen, seed):
    """Chốt 03/12/2026: người lập có quyền duyệt (trưởng bộ phận) chọn chính mình làm người duyệt rồi tự duyệt được."""
    cap_quyen(seed.u_req_id, "stock_doc", scope="dept", read=True, approve=True)
    opts = k.c.get(f"{URL}/pick-options").json()["data"]
    assert seed.u_req_id in [a["user_id"] for a in opts["approvers"]]
    d = _doc(k, "NHAP_KHAC", k.aba, [{"product_code": "CPT0004", "qty": 3}], to_warehouse_code="AGAMA",
             approver_user_id=seed.u_req_id)
    assert d["approver_user_id"] == seed.u_req_id
    assert k.c.post(f"{URL}/{d['id']}/submit").status_code == 200
    assert k.c.post(f"{URL}/{d['id']}/approve").json()["data"]["status"] == S.APPROVED
    assert k.c.post(f"{URL}/{d['id']}/post").json()["data"]["status"] == S.POSTED

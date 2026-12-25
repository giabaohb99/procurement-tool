"""bao-CR-810 phase-02 mục 13 — dữ liệu in phiếu kho (`GET /api/stock/docs/{id}/print`, `stock/print_service.py`,
`stock/print_signature_cells.py`). Tiêu chí: phase-02 mục 14.4 dòng *dữ liệu in* (A1 chuyển cho Agent 4 ngày 15/12/2026).

- Mỗi loại phiếu ra đúng mẫu mở sẵn, đúng danh sách mẫu đổi được; mẫu không đổi sang được: 400 sau khi tra phạm vi.
- Thiếu `stock_value.read` thì không có trường tiền, không có cột tiền.
- Đầu trang: tên, địa chỉ, mã số thuế công ty của phiếu, không có thương hiệu; `has_brand_change` và cột *Thương hiệu*.
- Ô thủ kho in người bấm (cả quản lý nhận thay); cùng người hai kho vẫn hai ô; ô *Người lập* không có giờ.
- Bản đi đường trước khi nhận, bản lưu sau khi nhận.
- Ô kế toán / trưởng bộ phận lấy đúng bước theo vai của PHIÊN MỚI NHẤT, đọc theo ảnh luồng; phiên đã rút thì trống.
"""
import json
from datetime import datetime
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import cancel, make_doc, post
from nhan_hang_factory import assign_keeper, build_stock_env, grant, make_user
from test_chuyen_hai_buoc_cr810 import _api_send, _receive, _send, _stock
from test_kho_ba_cap_cr810 import _site, _subs, _system

D = Decimal
DOC_ALL = ("read", "create", "write", "delete", "approve", "cancel", "print")


@pytest.fixture
def penv(db, client_as):  # noqa: F811
    env = build_stock_env(db)
    (env.total, env.transit, env.transit_sub, env.port, env.port_sub, env.port_qc) = _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write", "delete"))
    grant(env, env.admin, "stock", "all", ("read",))
    env.nm = _site(env, client_as)
    env.tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    env.nms, env.tms = _subs(env, env.nm["id"]), _subs(env, env.tm["id"])
    env.company.address, env.company.tax_code = "12 Trần Phú, Cần Thơ", "1801234567"
    env.db.commit()
    return env


def _keeper(env, name, *sites):
    from app.modules.catalog.model import Warehouse

    user = make_user(env, name)
    grant(env, user, "stock_doc", "own", DOC_ALL)
    grant(env, user, "stock", "own", ("read",))
    for site in sites:
        assign_keeper(env, env.db.get(Warehouse, site["id"]), user.id)
    return user


def _boss(env, name="quan_ly_kho", *, value=True):
    user = make_user(env, name)
    grant(env, user, "stock_doc", "all", DOC_ALL)
    grant(env, user, "stock", "all", ("read",))
    if value:
        grant(env, user, "stock_value", "all", ("read",))
    return user


def _print(client, doc_id, **params):
    res = client.get(f"/api/stock/docs/{doc_id}/print", params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _cells(sheet):
    return {c["key"]: c for c in sheet["signature_cells"]}


def _templates(env, doc):
    from app.modules.stock import print_service
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return print_service.templates_for(env.db, env.db.get(StockDoc, doc.id))


# ── Mẫu mở sẵn (mục 13.2) ──────────────────────────────────────────────────────────────────────────────────────────

def test_moi_loai_phieu_ra_dung_mau_mo_san(penv):
    env = penv
    nm1 = env.nms["NM1"].id
    cases = [
        (make_doc(env, 1, "NHAP_KHAC", [{"qty": "2", "unit_cost": "10"}], warehouse_id=nm1), [2, 8]),
        (make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], warehouse_id=nm1), [1, 4, 5, 8]),
        (make_doc(env, 2, "XUAT_CP", [{"qty": "1"}], warehouse_id=nm1), [4, 1, 8]),
        (make_doc(env, 2, "XUAT_BAN_NB", [{"qty": "1"}], warehouse_id=nm1, counter_company_id=env.company_b.id), [5, 1, 8]),
        (make_doc(env, 3, "CHUYEN_TH", [{"qty": "1", "to_brand_id": env.aba.id}], warehouse_id=nm1, to_warehouse_id=nm1),
         [3, 8]),
        (make_doc(env, 3, "PHAT_HIEN_LOI", [{"qty": "1"}], warehouse_id=nm1, to_warehouse_id=env.nms["NML"].id,
                  note="Rách nhãn"), [7, 3]),
        (_send(env, [{"qty": "1"}]), [6, 3]),
        (make_doc(env, 4, "DC_KHAC", [{"qty": "1", "unit_cost": "10"}], warehouse_id=nm1), [8]),
    ]
    for doc, expected in cases:
        assert _templates(env, doc) == expected, (doc.doc_type, doc.transfer_kind)


def test_mau_khong_doi_sang_duoc_400_sau_khi_tra_pham_vi(penv, client_as):  # noqa: F811
    env = penv
    _stock(env, 10, 10)
    doc = make_doc(env, 4, "DC_KHAC", [{"qty": "1", "unit_cost": "10"}], warehouse_id=env.nms["NM1"].id)
    boss = client_as(_boss(env))
    res = boss.get(f"/api/stock/docs/{doc.id}/print", params={"template": 6})
    assert res.status_code == 400 and "không dùng cho phiếu này" in res.text
    assert boss.get(f"/api/stock/docs/{doc.id}/print", params={"template": 99}).status_code == 400
    #  Ngoài phạm vi: 404 dù mẫu sai.
    outsider = client_as(_keeper(env, "thukho_tm", env.tm))
    assert outsider.get(f"/api/stock/docs/{doc.id}/print", params={"template": 6}).status_code == 404
    data = _print(boss, doc.id)
    assert data["template"] == 8 and data["sheets"][0]["title"] == "PHIẾU ĐIỀU CHỈNH KHO"


# ── Đầu trang, tiền ───────────────────────────────────────────────────────────────────────────────────────────────

def test_dau_trang_cong_ty_cua_phieu_khong_co_thuong_hieu(penv, client_as):  # noqa: F811
    env = penv
    _stock(env, 10, 10)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "2"}], warehouse_id=env.nms["NM1"].id, receiver_name="Anh Tư")
    assert post(env, doc).posted
    data = _print(client_as(_boss(env)), doc.id)
    assert data["company"] == {"name": "Công ty IDA", "address": "12 Trần Phú, Cần Thơ", "tax_code": "1801234567"}
    assert not any("brand" in key for key in (*data["company"], *data["doc"]))     # đầu trang không có thương hiệu
    assert data["has_brand_change"] is False and "brand_label" not in data["sheets"][0]["columns"]
    sheet = data["sheets"][0]
    assert sheet["title"] == "PHIẾU ĐỀ NGHỊ XUẤT KHO" and data["from_label"] == "Nhà máy thử"   # plan 261216: ngăn Dùng được in bằng tên kho vật lý
    assert _cells(sheet)["receiver"]["name"] == "Anh Tư" and _cells(sheet)["receiver"]["signature"] == ""


def test_doi_thuong_hieu_co_cot_thuong_hieu_tung_dong(penv, client_as):  # noqa: F811
    env = penv
    nm1 = env.nms["NM1"].id
    doc = make_doc(env, 3, "CHUYEN_TH", [{"qty": "1", "to_brand_id": env.aba.id}, {"qty": "2", "product_id": env.nhan.id}],
                   warehouse_id=nm1, to_warehouse_id=nm1)
    data = _print(client_as(_boss(env)), doc.id)
    assert data["has_brand_change"] is True
    sheet = data["sheets"][0]
    assert "brand_label" in sheet["columns"]
    assert [ln["brand_label"] for ln in sheet["lines"]] == ["IDA → ABA", ""]


def test_thieu_quyen_xem_tien_khong_co_truong_tien(penv, client_as):  # noqa: F811
    env = penv
    _stock(env, 10, 10)
    doc = make_doc(env, 2, "XUAT_CP", [{"qty": "2"}], warehouse_id=env.nms["NM1"].id)
    assert post(env, doc).posted
    keeper = client_as(_keeper(env, "thukho_nm", env.nm))
    data = _print(keeper, doc.id, show_value="true")         # gửi bật In giá cũng không có tiền
    assert data["show_value"] is False and data["value_toggle"] == {"allowed": False, "default_on": True}
    sheet = data["sheets"][0]
    assert not {"unit_cost", "amount", "sale_price", "sale_amount"} & set(sheet["columns"])
    assert sheet["total_amount"] is None
    assert all(ln[k] is None for ln in sheet["lines"] for k in ("unit_cost", "amount", "sale_price", "sale_amount"))
    boss = _print(client_as(_boss(env)), doc.id)
    assert boss["show_value"] is True and D(str(boss["sheets"][0]["total_amount"])) == 20
    off = _print(client_as(_boss(env, "quan_ly_2")), doc.id, show_value="false")
    assert off["show_value"] is False and off["value_toggle"]["allowed"] is True


def test_phieu_nhap_thu_cong_nhap_nhap_so_thuc_de_trong(penv, client_as):  # noqa: F811
    env = penv
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "10"}], warehouse_id=env.nms["NM1"].id)
    data = _print(client_as(_boss(env)), doc.id)
    sheet = data["sheets"][0]
    assert data["doc"]["is_draft"] is True and sheet["number_line"].endswith("(nháp)")
    assert sheet["lines"][0]["qty"] is None and D(str(sheet["lines"][0]["qty_requested"])) == 5
    assert _cells(sheet)["keeper"]["name"] == ""


def test_dong_co_lo_tra_so_lo_ngay_san_xuat_han_dung(penv, client_as):  # noqa: F811
    from datetime import date

    from app.modules.stock import lot_service

    env = penv
    (lot,) = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "L1", "mfg_date": date(2026, 1, 5), "exp_date": date(2027, 1, 5)}])
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "10", "lot_id": lot.id}, {"qty": "1", "unit_cost": "10"}],
                   warehouse_id=env.nms["NM1"].id)
    lines = _print(client_as(_boss(env)), doc.id)["sheets"][0]["lines"]
    assert [(ln["lot_no"], ln["mfg_date"], ln["exp_date"]) for ln in lines] == [("L1", "2026-01-05", "2027-01-05"), ("", None, None)]


# ── Bộ hai tờ, ô thủ kho, bản đi đường / bản lưu ──────────────────────────────────────────────────────────────────

def test_bo_hai_to_ban_di_duong_roi_ban_luu_o_thu_kho_la_nguoi_bam(penv, client_as):  # noqa: F811
    env = penv
    _stock(env, 10, 10)
    src, boss_user = _keeper(env, "thukho_nm", env.nm), _boss(env)
    _keeper(env, "thukho_tm", env.tm)          # kho đến có thủ kho, nhưng quản lý bấm nhận thay
    boss = client_as(boss_user)
    data = _api_send(env, client_as(src), "5")
    res = client_as(src).post(f"/api/stock/docs/{data['id']}/confirm", json={"acknowledged": True})
    assert res.status_code == 200, res.text
    before = _print(boss, data["id"])
    assert before["template"] == 6 and [s["key"] for s in before["sheets"]] == ["issue", "receipt"]
    assert before["doc"]["copy_kind"] == 2 and before["value_toggle"]["default_on"] is False
    assert all(s["footer_line"].startswith("Bản đi đường") for s in before["sheets"])
    issue, receipt = before["sheets"]
    assert [c["key"] for c in issue["signature_cells"]] == ["maker", "keeper_out", "keeper_in", "receiver_blank", "accountant",
                                                             "head"]
    assert _cells(issue)["keeper_out"]["name"] == "thukho_nm" and _cells(issue)["keeper_out"]["signed_at"]
    assert _cells(issue)["keeper_in"]["name"] == "" and _cells(issue)["maker"]["signed_at"] is None
    assert receipt["date_line"].startswith("Ngày nhận") and receipt["lines"][0]["usable_qty"] is None
    #  Quản lý nhận thay: ô *Thủ kho nhập* in tên quản lý (người bấm).
    body = {"to_sub_id": env.tms["TM1"].id,
            "lines": [{"line_id": data["lines"][0]["id"], "usable_qty": "4", "shortage_action": 2}]}
    assert boss.post(f"/api/stock/docs/{data['id']}/receive", json=body).status_code == 200
    after = _print(boss, data["id"], show_value="true")
    assert after["doc"]["copy_kind"] == 1 and all(s["footer_line"] == "" for s in after["sheets"])
    receipt = after["sheets"][1]
    assert _cells(receipt)["keeper_in"]["name"] == "quan_ly_kho" and _cells(receipt)["keeper_out"]["name"] == "thukho_nm"
    line = receipt["lines"][0]
    assert (D(str(line["qty"])), D(str(line["usable_qty"])), D(str(line["defect_qty"])), D(str(line["diff_qty"]))) == (5, 4, 0, 1)
    assert line["shortage_action_label"] == "Hao hụt" and D(str(line["amount"])) == 40
    assert "nhận: " in receipt["related_line"] and "hao hụt: " in receipt["related_line"]
    assert receipt["to_label"] == "Kho thương mại"          # plan 261216: ngăn Dùng được in bằng tên kho vật lý
    #  In từ phiếu nhận: chỉ tờ phiếu nhập của chính nó, liên kết về phiếu gửi.
    rec_id = next(d["id"] for d in boss.get(f"/api/stock/docs/{data['id']}").json()["data"]["transit"]["followups"]
                  if d["doc_type"] == 3)
    own = _print(boss, rec_id)
    assert own["template"] == 6 and [s["key"] for s in own["sheets"]] == ["receipt"]
    assert own["doc"]["send_doc_id"] == data["id"] and own["doc"]["copy_kind"] == 1


def test_cung_nguoi_giu_hai_kho_van_hai_o(penv, client_as):  # noqa: F811
    env = penv
    _stock(env, 10, 10)
    both = _keeper(env, "thukho_hai_kho", env.nm, env.tm)
    client = client_as(both)
    data = _api_send(env, _boss_client(env, client_as), "3")
    assert client.post(f"/api/stock/docs/{data['id']}/confirm", json={"acknowledged": True}).status_code == 200
    body = {"to_sub_id": env.tms["TM1"].id, "lines": [{"line_id": data["lines"][0]["id"], "usable_qty": "3"}]}
    assert client.post(f"/api/stock/docs/{data['id']}/receive", json=body).status_code == 200
    cells = _cells(_print(client, data["id"])["sheets"][0])
    assert cells["keeper_out"]["name"] == cells["keeper_in"]["name"] == "thukho_hai_kho"


def _boss_client(env, client_as):
    return client_as(_boss(env, "nguoi_lap_phieu"))


# ── Ô duyệt theo phiên mới nhất (mục 13.5) ────────────────────────────────────────────────────────────────────────

def _employee(env, name):
    from app.modules.employee.model import Employee

    row = Employee(code=f"NV{env.db.query(Employee).count() + 1:04d}", full_name=name, company_id=env.company.id, is_active=True)
    env.db.add(row)
    env.db.commit()
    return row


SNAPSHOT = json.dumps({"nodes": [
    {"seq": 1, "name": "Kế toán kiểm", "node_kind": 1, "flow_role": 3},
    {"seq": 2, "name": "Báo thủ kho", "node_kind": 2, "flow_role": 3},
    {"seq": 3, "name": "Trưởng bộ phận", "node_kind": 1, "flow_role": 4},
    {"seq": 4, "name": "Giám đốc", "node_kind": 1, "flow_role": 4},
]})


def _instance(env, doc_id, status, tasks):
    from app.modules.approval.instance_model import ApprovalInstance, ApprovalTask

    inst = ApprovalInstance(entity="stock_doc", entity_id=doc_id, flow_id=1, flow_snapshot=SNAPSHOT, status=status)
    env.db.add(inst)
    env.db.flush()
    for seq, name, employee, task_status, hour in tasks:
        env.db.add(ApprovalTask(instance_id=inst.id, node_seq=seq, node_name=name, assignee_employee_id=employee.id,
                                status=task_status, decided_at=datetime(2026, 12, 15, hour, 0)))
    env.db.commit()
    return inst


def test_o_ke_toan_truong_bo_phan_lay_phien_moi_nhat(penv, client_as):  # noqa: F811
    from app.modules.approval.instance_model import (INSTANCE_APPROVED, INSTANCE_RUNNING, INSTANCE_WITHDRAWN,
                                                     TASK_APPROVED, TASK_PENDING)

    env = penv
    _stock(env, 10, 10)
    doc = make_doc(env, 2, "XUAT_CP", [{"qty": "1"}], warehouse_id=env.nms["NM1"].id)
    assert post(env, doc).posted
    old_kt, new_kt, head, cc, director = (_employee(env, n) for n in ("Kế toán cũ", "Chị Hoa", "Anh Bình", "Thủ kho CC",
                                                                       "Ông Giám đốc"))
    _instance(env, doc.id, INSTANCE_APPROVED, [(1, "Kế toán kiểm", old_kt, TASK_APPROVED, 8),
                                               (3, "Trưởng bộ phận", head, TASK_APPROVED, 9)])
    _instance(env, doc.id, INSTANCE_RUNNING, [(1, "Kế toán kiểm", new_kt, TASK_APPROVED, 10),
                                              (2, "Báo thủ kho", cc, TASK_APPROVED, 10),
                                              (3, "Trưởng bộ phận", head, TASK_PENDING, 11)])
    boss = client_as(_boss(env))
    cells = _cells(_print(boss, doc.id)["sheets"][0])          # mẫu 4: Giám đốc · TP/BP liên quan · TP/BP đề xuất · Người lập
    assert [c["role"] for c in _print(boss, doc.id)["sheets"][0]["signature_cells"]] == \
        ["Giám đốc", "TP/BP liên quan", "TP/BP đề xuất", "Người lập"]
    assert cells["accountant"]["name"] == "Chị Hoa" and cells["accountant"]["signed_at"].startswith("2026-12-15T10")
    assert cells["head"]["name"] == "" and cells["director"]["name"] == ""      # phiên mới chưa tới bước Phê duyệt
    #  Phiên mới nhất duyệt đủ hai bước Phê duyệt: bước đầu là TP/BP đề xuất, bước cuối là Giám đốc.
    _instance(env, doc.id, INSTANCE_APPROVED, [(1, "Kế toán kiểm", new_kt, TASK_APPROVED, 12),
                                               (3, "Trưởng bộ phận", head, TASK_APPROVED, 13),
                                               (4, "Giám đốc", director, TASK_APPROVED, 14)])
    cells = _cells(_print(boss, doc.id)["sheets"][0])
    assert (cells["accountant"]["name"], cells["head"]["name"], cells["director"]["name"]) == \
        ("Chị Hoa", "Anh Bình", "Ông Giám đốc")
    #  Phiên mới nhất đã rút: các ô duyệt trống.
    _instance(env, doc.id, INSTANCE_WITHDRAWN, [(1, "Kế toán kiểm", old_kt, TASK_APPROVED, 15)])
    cells = _cells(_print(boss, doc.id)["sheets"][0])
    assert cells["accountant"]["name"] == cells["head"]["name"] == cells["director"]["name"] == ""


def test_bo_hai_to_o_duyet_doc_phien_cua_phieu_gui(penv, client_as):  # noqa: F811
    from app.modules.approval.instance_model import INSTANCE_APPROVED, TASK_APPROVED

    env = penv
    _stock(env, 10, 10)
    send = _send(env, [{"qty": "2"}])
    assert post(env, send).posted
    assert _receive(env, send, [(2, 0, 1)]).posted
    kt = _employee(env, "Chị Hoa")
    _instance(env, send.id, INSTANCE_APPROVED, [(1, "Kế toán kiểm", kt, TASK_APPROVED, 9)])
    boss = client_as(_boss(env))
    for sheet in _print(boss, send.id)["sheets"]:
        assert _cells(sheet)["accountant"]["name"] == "Chị Hoa"
    rec_id = next(d["id"] for d in boss.get(f"/api/stock/docs/{send.id}").json()["data"]["transit"]["followups"])
    assert _cells(_print(boss, rec_id)["sheets"][0])["accountant"]["name"] == "Chị Hoa"


def test_in_gia_mac_dinh_tat_khi_dinh_noi_gia_cong(penv, client_as):  # noqa: F811
    """Mục 13.8: công tắc *In giá* mặc định tắt khi kho đi hoặc kho đến thuộc kho vật lý loại *Nơi gia công*."""
    env = penv
    site = _site(env, client_as, code="GC", name="Nhà gia công", warehouse_type=2, supplier_id=env.supplier.id)
    sub = next(iter(_subs(env, site["id"]).values()))
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], warehouse_id=sub.id)
    boss = client_as(_boss(env))
    data = _print(boss, doc.id)
    assert data["value_toggle"] == {"allowed": True, "default_on": False} and data["show_value"] is False
    assert _print(boss, doc.id, show_value="true")["show_value"] is True


def test_mau_5_kho_nhan_lay_tu_phieu_nhap_mua_noi_bo_tro_ve(penv, client_as):  # noqa: F811
    env = penv
    _stock(env, 10, 10)
    sale = make_doc(env, 2, "XUAT_BAN_NB", [{"qty": "2", "sale_price": "15"}], warehouse_id=env.nms["NM1"].id,
                    counter_company_id=env.company_b.id)
    assert post(env, sale).posted
    boss = client_as(_boss(env))
    data = _print(boss, sale.id)
    sheet = data["sheets"][0]
    assert data["template"] == 5 and sheet["to_label"] == "" and data["doc"]["counter_company_name"] == "Công ty ABA"
    assert sheet["columns"] == ["no", "request_date", "product_code", "product_name", "unit_name", "qty", "sale_price",
                                "sale_amount"]
    assert sheet["lines"][0]["request_date"] == sale.doc_date.isoformat()
    #  Thành tiền bán không lưu: tính số lượng × giá bán như màn chi tiết; tổng theo cột này.
    assert D(str(sheet["lines"][0]["sale_amount"])) == 30 and D(str(sheet["total_amount"])) == 30
    purchase = make_doc(env, 1, "NHAP_MUA_NB", [{"qty": "2", "unit_cost": "15"}], warehouse_id=env.tms["TM1"].id,
                        company_id=env.company_b.id, source_type=7, source_id=sale.id)
    assert post(env, purchase).posted
    assert _print(boss, sale.id)["sheets"][0]["to_label"] == "Kho thương mại"   # plan 261216: ngăn Dùng được in bằng tên kho vật lý


def test_o_ky_bo_phan_lien_quan_nguoi_nhan_hang_c4(penv, client_as):  # noqa: F811
    """Câu trả lời vòng 2 phòng Sản xuất ý C4: ô mới để trống ký tay, không đọc dữ liệu nào."""
    env = penv
    _stock(env, 10, 10)
    nm1 = env.nms["NM1"].id
    boss_user = _boss(env)
    boss = client_as(boss_user)
    issue = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], warehouse_id=nm1, receiver_name="Anh Tư")
    sale = make_doc(env, 2, "XUAT_BAN_NB", [{"qty": "1", "sale_price": "15"}], warehouse_id=nm1,
                    counter_company_id=env.company_b.id)
    move = make_doc(env, 3, "CHUYEN_TH", [{"qty": "1", "to_brand_id": env.aba.id}], warehouse_id=nm1, to_warehouse_id=nm1)
    for doc in (issue, sale, move):
        assert post(env, doc).posted
    #  Hàm `post` của bài kiểm không ghi người bấm: gán tay để xem ô Thủ kho mẫu 5 in người bấm.
    from datetime import datetime

    from app.modules.stock.model import StockDoc

    row = env.db.get(StockDoc, sale.id)
    row.posted_by, row.posted_at = boss_user.id, row.posted_at or datetime(2026, 12, 25, 9, 0)
    env.db.commit()

    def roles(doc, template):
        sheet = _print(boss, doc.id, template=template)["sheets"][0]
        return [c["role"] for c in sheet["signature_cells"]], _cells(sheet)

    got, cells = roles(issue, 1)
    assert got == ["Người lập phiếu", "Người nhận hàng", "Thủ kho", "Bộ phận liên quan", "Trưởng bộ phận"]
    assert cells["related_dept"]["name"] == "" and cells["receiver"]["name"] == "Anh Tư"
    got, cells = roles(move, 3)
    assert got == ["Trưởng bộ phận", "Người lập phiếu", "Thủ kho xuất", "Thủ kho nhập", "Người nhận hàng", "Kế toán"]
    assert cells["receiver_blank"] == {"key": "receiver_blank", "role": "Người nhận hàng", "name": "", "signature": "",
                                       "signed_at": None}
    got, cells = roles(sale, 5)
    assert got == ["Người duyệt", "Bộ phận liên quan", "Người lập", "Thủ kho", "Người nhận hàng"]
    assert all(cells[k]["name"] == "" and cells[k]["signed_at"] is None for k in ("related_dept", "receiver_blank"))
    #  Thủ kho của mẫu 5 in người bấm xác nhận như các mẫu khác (A1 25/12).
    assert cells["keeper"]["name"] != "" and cells["keeper"]["signed_at"] is not None


# ── Lượt soát 15/12 (Agent 5 bấm trên máy chủ, rà độc lập phần in) ────────────────────────────────────────────────

def _cancel_of(env, doc):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).filter(StockDoc.reverses_doc_id == doc.id).one()


def _nums(sheet, key):
    return [D(str(ln[key])) if ln[key] is not None else None for ln in sheet["lines"]]


def test_phieu_nhap_mau_2_nhap_tai_kho_o_to_label(penv, client_as):  # noqa: F811
    env = penv
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "10"}], warehouse_id=env.nms["NM1"].id)
    assert post(env, doc).posted
    data = _print(client_as(_boss(env)), doc.id)
    label = "Nhà máy thử"                                    # plan 261216: ngăn Dùng được in bằng tên kho vật lý
    assert data["template"] == 2 and data["to_label"] == label and data["sheets"][0]["to_label"] == label
    assert data["value_toggle"]["default_on"] is True and data["doc"]["is_cancelled"] is False


def test_mau_8_dieu_chinh_va_phieu_huy_mang_dau_theo_chieu_ton(penv, client_as):  # noqa: F811
    env = penv
    _stock(env, 10, 10)
    nm1 = env.nms["NM1"].id
    boss = client_as(_boss(env))
    adjust = make_doc(env, 4, "DC_KHAC", [{"qty": "2", "unit_cost": "10"}, {"qty": "-3", "unit_cost": "10"}], warehouse_id=nm1)
    assert post(env, adjust).posted
    sheet = _print(boss, adjust.id)["sheets"][0]
    assert _nums(sheet, "qty") == [2, -3] and _nums(sheet, "amount") == [20, -30]
    assert D(str(sheet["total_qty"])) == -1 and D(str(sheet["total_amount"])) == -10
    #  Hủy phiếu xuất: hàng vào lại, số dương; phiếu gốc mang cờ đã hủy.
    issue = make_doc(env, 2, "XUAT_KHAC", [{"qty": "2"}], warehouse_id=nm1)
    assert post(env, issue).posted
    assert cancel(env, issue).posted
    assert _print(boss, issue.id)["doc"]["is_cancelled"] is True
    rev = _print(boss, _cancel_of(env, issue).id)
    assert rev["template"] == 8 and rev["sheets"][0]["title"] == "PHIẾU HỦY"
    assert _nums(rev["sheets"][0], "qty") == [2] and _nums(rev["sheets"][0], "amount") == [20]
    #  Hủy phiếu nhập: hàng ra, số âm. Mẫu 8 của phiếu xuất thường cũng ghi dấu ra.
    receipt = make_doc(env, 1, "NHAP_KHAC", [{"qty": "5", "unit_cost": "10"}], warehouse_id=nm1)
    assert post(env, receipt).posted
    assert cancel(env, receipt).posted
    sheet = _print(boss, _cancel_of(env, receipt).id)["sheets"][0]
    assert _nums(sheet, "qty") == [-5] and _nums(sheet, "amount") == [-50] and D(str(sheet["total_amount"])) == -50
    other = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], warehouse_id=nm1)
    assert post(env, other).posted
    assert _nums(_print(boss, other.id, template=8)["sheets"][0], "qty") == [-1]
    assert _nums(_print(boss, other.id)["sheets"][0], "qty") == [1]          # mẫu 1 giữ số dương


def test_phieu_gui_nhap_huy_va_chuyen_chi_co_hao_hut(penv, client_as):  # noqa: F811
    env = penv
    _stock(env, 10, 10)
    boss = client_as(_boss(env))
    draft = _send(env, [{"qty": "2"}])
    issue, receipt = _print(boss, draft.id)["sheets"]
    assert _nums(issue, "qty") == [None] and _nums(receipt, "qty") == [None]     # nháp: tờ nhập để trống như tờ xuất
    #  Phiếu gửi đã hủy (chưa nhận): cờ đã hủy, không in bản đi đường.
    assert post(env, draft).posted
    assert cancel(env, draft).posted
    data = _print(boss, draft.id)
    assert data["doc"]["is_cancelled"] is True and data["doc"]["copy_kind"] is None
    assert all(s["footer_line"] == "" for s in data["sheets"])
    #  Chuyến chỉ có hao hụt (mất hết dọc đường): đã khép, bản lưu, ngày lấy theo phiếu hao hụt.
    lost = _send(env, [{"qty": "3"}])
    assert post(env, lost).posted
    assert _receive(env, lost, [(0, 0, 2)]).posted
    data = _print(boss, lost.id)
    assert data["doc"]["copy_kind"] == 1 and all(s["footer_line"] == "" for s in data["sheets"])
    receipt = data["sheets"][1]
    assert not receipt["date_line"].startswith("Ngày nhận") and receipt["lines"][0]["shortage_action_label"] == "Hao hụt"
    #  Phiếu hao hụt in mẫu một tờ: *Xuất tại kho* là kho con Đang vận chuyển mà nó thực xuất.
    loss_id = next(d["id"] for d in boss.get(f"/api/stock/docs/{lost.id}").json()["data"]["transit"]["followups"])
    from app.modules.stock.model import StockDoc

    loss = env.db.get(StockDoc, loss_id)
    assert loss.warehouse_id == env.transit_sub.id
    from_label = _print(boss, loss_id)["from_label"]
    assert from_label and env.transit_sub.name in from_label


def test_ghi_chu_nhan_khong_ghep_trung(penv, client_as):  # noqa: F811
    env = penv
    _stock(env, 10, 10)
    send = _send(env, [{"qty": "4"}])
    assert post(env, send).posted
    assert _receive(env, send, [(3, 1, 1)], note="TT1512C nhan lan 1").posted       # một lần nhận ra hai phiếu: Hàng + Lỗi
    receipt = _print(client_as(_boss(env)), send.id)["sheets"][1]
    assert receipt["receive_note"] == "TT1512C nhan lan 1"

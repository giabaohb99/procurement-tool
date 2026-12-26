"""Lưới an toàn: một luồng trọn Yêu cầu -> Đơn hàng sản xuất -> nhập kho, CHỈ qua API thật, kiểm số khớp nhau từng bước ở dòng
đơn, đơn, dòng yêu cầu, yêu cầu và tồn kho (A1 giao 26/12).

Chạy trên SQLite trong bộ kiểm thường; `test_luong_tron_san_xuat_e2e_mysql.py` chạy lại đúng bài này trên MySQL thật.

Vai trong thế giới mẫu: a2 Kinh doanh lập yêu cầu; a1 là trưởng phòng (duyệt yêu cầu) kiêm Chuyên viên lên đơn, nhập kho; a3
Pháp lý; b1, khongphong, khongcty là sáu bộ phận chặng 2 (một người giữ được nhiều nhánh).
"""
from datetime import timedelta
from decimal import Decimal

import pytest

from app.core.production_codes import ProductionOrderStatus, ProductionReceiptState, ProductionRequestStatus
from app.core.vn_time import vn_today
from san_xuat_factory import ORDER_URL, REQ_URL, client_as, coordinator, data, sales, sx  # noqa: F401

D = Decimal
PROGRESS_URL = "/api/production-progress"
ORDER_BRANCHES = (("PHAP_LY", 1, "a3"), ("NVL", 2, "b1"), ("VTBB", 2, "khongphong"), ("GIA_VON", 2, "khongcty"),
                  ("SU_CO", 2, "b1"), ("QLDL", 2, "khongphong"), ("QLSX", 2, "khongcty"))


def _setup(sx):
    """Kho (hai kho vật lý có ngăn Dùng được), hai luồng duyệt thật, bảy bộ phận, quyền."""
    from kho_factory import build_stock_env
    from test_kho_ba_cap_cr810 import _system

    from app.core.stock_codes import SubWarehouseKind, WarehouseType
    from app.modules.approval.flow_model import (APPROVER_DEPT_HEAD, APPROVER_EMPLOYEE, BRANCH_ALL, SKIP_NONE,
                                                 ApprovalFlow, ApprovalNode, ApprovalSwitch)
    from app.modules.catalog.model import Warehouse
    from app.modules.production.dept_seed import ensure_production_depts
    from app.modules.stock import warehouse_admin

    db, world = sx.db, sx.world
    env = build_stock_env(db)
    _system(db)
    env.supplier.is_processor, env.supplier.is_active = True, True
    for product in (env.chai, env.nhan):
        product.stock_unit_id = env.unit.id
    db.commit()
    usable = {}
    for code, wtype, extra in (("NGCE2E", WarehouseType.PROCESSOR, {"supplier_id": env.supplier.id}),
                               ("CTYE2E", WarehouseType.COMPANY, {})):
        site = warehouse_admin.create_site(db, {"code": code, "name": f"Kho {code}", "warehouse_type": int(wtype),
                                                "company_id": world.co["A"], **extra}, 1)
        db.commit()
        usable[code] = db.query(Warehouse.id).filter(Warehouse.parent_id == site.id,
                                                     Warehouse.sub_kind == int(SubWarehouseKind.USABLE)).scalar()
    ensure_production_depts(db)
    request_flow = ApprovalFlow(entity="production_request", code="E2E-YC", name="Yêu cầu", is_active=True)
    order_flow = ApprovalFlow(entity="production_order", code="E2E-DH", name="Đơn", is_active=True,
                              keep_approved_on_resubmit=True)
    db.add_all([request_flow, order_flow])
    db.flush()
    db.add(ApprovalNode(flow_id=request_flow.id, seq=1, name="Trưởng phòng", approver_kind=APPROVER_DEPT_HEAD,
                        skip_duplicate=SKIP_NONE))
    for index, (code, seq, key) in enumerate(ORDER_BRANCHES):
        db.add(ApprovalNode(flow_id=order_flow.id, seq=seq, branch_key=f"b{index}" if seq == 2 else "", name=code,
                            approver_kind=APPROVER_EMPLOYEE, approver_ref=str(world.emp[key]), skip_duplicate=SKIP_NONE,
                            branch_mode=BRANCH_ALL if seq == 2 else 0, branch_code=code))
    db.add_all([ApprovalSwitch(entity="production_request", is_enabled=True),
                ApprovalSwitch(entity="production_order", is_enabled=True)])
    db.commit()
    for key in ("a3", "b1", "khongphong", "khongcty"):
        world.grant(key, "production_order", "own", actions=("read",))
    return env, usable["NGCE2E"], usable["CTYE2E"]


def _balance(db, warehouse_id: int, product_id: int) -> Decimal:
    from sqlalchemy import func

    from app.modules.stock.model import StockBalance

    db.expire_all()
    return (db.query(func.coalesce(func.sum(StockBalance.qty), 0))
            .filter(StockBalance.warehouse_id == warehouse_id, StockBalance.product_id == product_id).scalar()) or D(0)


def _total(db, product_id: int) -> Decimal:
    from sqlalchemy import func

    from app.modules.stock.model import StockBalance

    db.expire_all()
    return (db.query(func.coalesce(func.sum(StockBalance.qty), 0)).filter(StockBalance.product_id == product_id)
            .scalar()) or D(0)


def _check_consistent(db, order_id: int, request_id: int) -> None:
    """Số khớp nhau: dòng đơn = cộng lần nhập đã khớp sổ theo loại; đơn = cộng dòng; dòng yêu cầu = dòng đơn nối tới."""
    from app.modules.production.model import (ProductionOrder, ProductionOrderLine, ProductionOrderLineRequest,
                                              ProductionReceipt, ProductionRequestLine)

    db.expire_all()
    lines = db.query(ProductionOrderLine).filter_by(order_id=order_id).all()
    for line in lines:
        rows = db.query(ProductionReceipt).filter_by(order_line_id=line.id, is_cancelled=False).all()
        produced = sum((r.posted_qty for r in rows if r.kind in (1, 2, 3)), D(0))
        received = sum((r.posted_qty for r in rows if r.kind == 4), D(0)) - sum(
            (r.posted_qty for r in rows if r.kind == 5), D(0))
        assert (line.qty_produced, line.qty_received) == (produced, received), line.product_code
        for link in db.query(ProductionOrderLineRequest).filter_by(order_line_id=line.id):
            req_line = db.get(ProductionRequestLine, link.request_line_id)
            assert req_line.qty_received == line.qty_received and req_line.qty_produced == line.qty_produced
    order = db.get(ProductionOrder, order_id)
    assert order.qty_produced_total == sum((ln.qty_produced for ln in lines), D(0))
    assert order.qty_received_total == sum((ln.qty_received for ln in lines), D(0))


def test_luong_tron_yeu_cau_den_dong_don_khop_so_tung_buoc(sx):
    from app.modules.approval.instance_service import running_instance

    env, ngc, cty = _setup(sx)
    db, world = sx.db, sx.world
    today = vn_today()

    # 1. Kinh doanh (a2) lập yêu cầu hai dòng, gửi duyệt; trưởng phòng (a1) duyệt qua bộ máy.
    kd = sx.client_as(sales(world, "a2"))
    body = {"company_id": world.co["A"], "brand_id": env.ida.id, "request_date": today.isoformat(), "note": "",
            "submit": True, "lines": [
                {"product_id": env.chai.id, "qty_carton": "50", "pack_size": 100,
                 "need_date": (today + timedelta(days=20)).isoformat(), "wish_processor_id": env.supplier.id},
                {"product_id": env.nhan.id, "qty_carton": "10", "pack_size": 100,
                 "need_date": (today + timedelta(days=20)).isoformat()}]}
    req = data(kd.post(REQ_URL, json=body))
    assert req["status"] == ProductionRequestStatus.PENDING, req.get("warnings")
    head = sx.client_as(coordinator(world, "a1"))
    instance = running_instance(db, "production_request", req["id"])
    data(head.post(f"/api/approvals/{instance.id}/approve", json={"comment": "Đồng ý"}))
    req = data(kd.get(f"{REQ_URL}/{req['id']}"))
    assert req["status"] == ProductionRequestStatus.APPROVED
    rid = req["id"]

    # 2. Chuyên viên (a1) lên đơn hai dòng từ thẻ Chờ lên đơn.
    waiting = data(head.get(f"{ORDER_URL}/waiting-lines"))["items"]
    ids = [w["request_line_id"] for w in waiting]
    assert len(ids) == 2
    pre = data(head.get(f"{ORDER_URL}/prefill", params={"request_line_ids": ",".join(map(str, ids))}))
    order_body = {"company_id": world.co["A"], "processor_id": pre["suggested_processor_id"],
                  "order_date": today.isoformat(), "note": "", "lines": [
                      {"request_line_id": ln["request_line_id"], "product_id": ln["product_id"],
                       "qty_ordered": ln["qty_remaining"], "qty_sample": "20" if i == 0 else "0"}
                      for i, ln in enumerate(pre["lines"])]}
    oid = data(head.post(ORDER_URL, json=order_body))["id"]
    assert data(kd.get(f"{REQ_URL}/{rid}"))["status"] == ProductionRequestStatus.IN_PROGRESS
    _check_consistent(db, oid, rid)

    # 3. Gửi duyệt bảy bộ phận; mỗi bộ phận Lưu và duyệt khối của mình qua khung ghi.
    order = data(head.post(f"{ORDER_URL}/{oid}/submit"))
    assert (order["approval_done"], order["approval_total"]) == (0, 7)
    lines = order["lines"]
    for code, _, key in ORDER_BRANCHES:
        approver = sx.client_as(world.actor(key))
        state = 1 if code == "NVL" else 2   # khối Nguyên liệu dùng bộ trạng thái riêng: 1 Đủ tồn
        rows = [{"order_line_id": ln["id"], "state": state, "values": {}} for ln in lines]
        data(approver.post(f"{ORDER_URL}/{oid}/depts/{code}/approve", json={"rows": rows, "comment": "Đạt"}))
    order = data(head.get(f"{ORDER_URL}/{oid}"))
    assert order["approval_state"] == 3 and order["approval_done"] == 7

    # 4. Ghi ngày gửi đơn NCC: trạng thái sang Chưa có lịch SX.
    order = data(head.patch(f"{ORDER_URL}/{oid}/dates", json={"sent_date": today.isoformat()}))
    assert order["status"] == ProductionOrderStatus.NO_SCHEDULE
    line1 = next(ln for ln in order["lines"] if ln["product_code"] == env.chai.code)

    # 5. Ba lần nhập ở dòng 1: nhập thành phẩm 3.000 (có hóa đơn), nhập mẫu 20, nhận về 2.000.
    out = data(head.post(f"{ORDER_URL}/{oid}/lines/{line1['id']}/receipts", json={"create": [
        {"kind": 1, "doc_date": today.isoformat(), "qty": "3000", "invoice_no": "HD-E2E"},
        {"kind": 2, "doc_date": today.isoformat(), "qty": "20"},
        {"kind": 4, "doc_date": today.isoformat(), "qty": "2000"}]}))
    assert out["summary"]["failed"] == 0, out["receipts"]
    assert out["line"]["qty_produced"] == "3020.000" and out["line"]["qty_received"] == "2000.000"
    assert out["status_changed"]["to_label"] == "Đang nhận hàng"
    assert _balance(db, ngc, env.chai.id) == D("1020")
    assert _total(db, env.chai.id) == D("3020"), "tồn được bảo toàn: 2.000 rời kho nơi gia công"
    _check_consistent(db, oid, rid)
    receipts = {r["kind"]: r for r in data(head.get(f"{ORDER_URL}/{oid}/lines/{line1['id']}"))["receipts"]}

    # 6. Sửa lần nhập thành phẩm 3.000 -> 3.500 (phiếu chênh).
    out = data(head.post(f"{ORDER_URL}/{oid}/lines/{line1['id']}/receipts",
                         json={"update": [{"id": receipts[1]["id"], "qty": "3500"}]}))
    assert out["line"]["qty_produced"] == "3520.000" and _balance(db, ngc, env.chai.id) == D("1520")
    assert _total(db, env.chai.id) == D("3520")
    _check_consistent(db, oid, rid)

    # 7. Bỏ lần nhập mẫu.
    out = data(head.post(f"{ORDER_URL}/{oid}/lines/{line1['id']}/receipts", json={"cancel": [receipts[2]["id"]]}))
    assert out["line"]["qty_produced"] == "3500.000" and _balance(db, ngc, env.chai.id) == D("1500")
    assert _total(db, env.chai.id) == D("3500")
    assert out["receipts"][0]["state"] == int(ProductionReceiptState.REMOVED)
    _check_consistent(db, oid, rid)

    # 8. Màn Tiến độ: hai lần nhập còn hiệu lực ở dòng 1, dòng 2 chưa nhập.
    progress = data(head.get(PROGRESS_URL))
    assert progress["total"] == 3

    # 9. Đóng đơn khi nhận thiếu: phải có lý do; phần chưa nhận quay lại chờ lên đơn (điều 41).
    assert head.post(f"{ORDER_URL}/{oid}/close", json={"reason": ""}).status_code == 400
    order = data(head.post(f"{ORDER_URL}/{oid}/close", json={"reason": "Nơi gia công chỉ giao được một phần"}))
    assert order["status"] == ProductionOrderStatus.COMPLETED
    req = data(kd.get(f"{REQ_URL}/{rid}"))
    chai_line = next(ln for ln in req["lines"] if ln["product_code"] == env.chai.code)
    nhan_line = next(ln for ln in req["lines"] if ln["product_code"] == env.nhan.code)
    assert chai_line["qty_ordered"] == "2000.000" and chai_line["qty_remaining"] == "3000.000"
    assert nhan_line["qty_ordered"] == "0.000" and nhan_line["qty_remaining"] == "1000.000"
    assert req["status"] == ProductionRequestStatus.IN_PROGRESS
    assert req["received_pct"] == "20.00", "dòng 1: 2.000/5.000 = 40%, dòng 2: 0% -> trung bình 20%"
    assert len(data(head.get(f"{ORDER_URL}/waiting-lines"))["items"]) == 2
    receipts_card = data(kd.get(f"{REQ_URL}/{rid}/receipts"))
    assert {i["kind"] for i in receipts_card["items"]} == {1, 4}
    _check_consistent(db, oid, rid)


@pytest.mark.xfail(strict=True, reason="Lỗi đã báo Agent 3 (receipt_sync): Nhận về giữa hai kho vật lý chỉ lập phiếu gửi vào "
                                       "Đang vận chuyển, chưa lập phiếu nhận nên hàng chưa tới kho công ty. Sửa xong thì gỡ dấu này.")
def test_nhan_ve_kho_hang_toi_ngan_kho_cong_ty(sx):
    env, ngc, cty = _setup(sx)
    world, today = sx.world, vn_today()
    from app.modules.production.model import ProductionOrder, ProductionOrderLine

    order = ProductionOrder(company_id=world.co["A"], processor_id=env.supplier.id, order_date=today)
    sx.db.add(order)
    sx.db.flush()
    order.code = f"DHSX{order.id:05d}"
    line = ProductionOrderLine(order_id=order.id, line_no=1, product_id=env.chai.id, product_code=env.chai.code,
                               brand_id=env.ida.id, unit_id=env.unit.id, pack_size=1, qty_ordered=D("100"))
    sx.db.add(line)
    sx.db.commit()
    head = sx.client_as(coordinator(world, "a1"))
    out = data(head.post(f"{ORDER_URL}/{order.id}/lines/{line.id}/receipts", json={"create": [
        {"kind": 1, "doc_date": today.isoformat(), "qty": "100"},
        {"kind": 4, "doc_date": today.isoformat(), "qty": "100"}]}))
    assert out["summary"]["failed"] == 0
    assert _balance(sx.db, cty, env.chai.id) == D("100")

"""Che đơn giá gia công ở lịch sử THEO PHẠM VI CÔNG TY của khóa `production_price` (A1 chốt 29/12, việc sáng 30/12).

Người có quyền đọc đơn giá chỉ ở công ty A: thấy câu giá của đơn công ty A, KHÔNG thấy của đơn công ty B, ở cả thẻ Lịch sử thao
tác (`/api/audit-logs`) lẫn Nhật ký hệ thống (`system_log.service`), cả dòng thay đổi `unit_price`. Người có quyền giá toàn bộ
thấy hết. Phân hệ khác không đổi kết quả, số câu truy vấn không tăng khi trang không có dòng Sản xuất. Dữ liệu giả.
"""
import uuid
from datetime import date

from app.modules.audit.model import AuditLog
from app.modules.change_log.model import ChangeLog
from app.modules.production.model import ProductionOrder, ProductionOrderLine
from san_xuat_factory import client_as, data, manager, selects_during, sx  # noqa: F401

PRICE_A = "Đơn giá gia công dòng 1 (SXA01): (trống) -> 1.111"
PRICE_B = "Đơn giá gia công dòng 1 (SXA01): (trống) -> 2.222"
OLD_B = "Dòng 1 (SXA01): Đơn giá gia công: (trống) → 3.333; Dự trù nhãn: (trống) → NH-9"
HIDDEN = "Sửa đơn giá gia công (không đủ quyền xem số tiền)"


def _order(sx, company: str) -> tuple[int, int]:
    order = ProductionOrder(company_id=sx.world.co[company], processor_id=sx.cat.ngc.id, order_date=date.today(),
                            status=10, status_mode=1, approval_state=1)
    sx.db.add(order)
    sx.db.flush()
    order.code = f"DHSX{order.id:05d}"
    line = ProductionOrderLine(order_id=order.id, line_no=1, product_id=sx.cat.p1.id, product_code="SXA01", pack_size=1)
    sx.db.add(line)
    sx.db.flush()
    return order.id, line.id


def _world(sx):
    """Hai đơn ở hai công ty, mỗi đơn một câu giá; đơn B có thêm câu gộp kiểu cũ. Người xem: Quản lý sản xuất (xem mọi đơn)."""
    oa, la = _order(sx, "A")
    ob, lb = _order(sx, "B")
    for oid, msg in ((oa, PRICE_A), (ob, PRICE_B), (ob, OLD_B)):
        sx.db.add(AuditLog(entity="production_order", entity_id=oid, action="update", message=msg, created_by=0))
    sx.db.commit()
    viewer = manager(sx.world, "khongcty")
    return oa, la, ob, lb, viewer


def _messages(c, oid, **extra):
    return [r["message"] for r in data(c.get("/api/audit-logs", params={"entity": "production_order", "entity_id": oid,
                                                                        **extra}))]


def test_the_lich_su_che_cau_gia_cua_don_ngoai_pham_vi_gia(sx):
    oa, _la, ob, _lb, viewer = _world(sx)
    sx.world.grant("khongcty", "production_price", "all", actions=("read",), inc_company=("A",))
    c = sx.client_as(viewer)
    assert PRICE_A in _messages(c, oa), "đơn công ty A trong phạm vi giá: thấy số"
    msgs_b = _messages(c, ob)
    assert PRICE_B not in msgs_b and HIDDEN in msgs_b, "đơn công ty B ngoài phạm vi giá: câu chung"
    assert not any("3.333" in m for m in msgs_b) and any("Dự trù nhãn" in m for m in msgs_b), "câu gộp: che đoạn giá"
    assert _messages(c, ob, search="2.222") == [] and _messages(c, ob, search="3.333") == [], "ô tìm không lộ"
    assert _messages(c, oa, search="1.111") == [PRICE_A]


def test_quyen_gia_toan_bo_thay_het(sx):
    _oa, _la, ob, _lb, viewer = _world(sx)
    sx.world.grant("khongcty", "production_price", "all", actions=("read",))
    c = sx.client_as(viewer)
    assert PRICE_B in _messages(c, ob) and OLD_B in _messages(c, ob)


def test_khong_co_quyen_gia_van_che_nhu_cu(sx):
    oa, _la, _ob, _lb, viewer = _world(sx)
    assert _messages(sx.client_as(viewer), oa) == [HIDDEN]


def _request_with(sx, audits, changes, user_id: int):
    from app.modules.request_log.model import RequestLog

    rid = uuid.uuid4().bytes
    row = RequestLog(request_id=rid, user_id=user_id, method="PUT", path="/api/production-orders/1", http_status=200,
                     audit_count=len(audits), change_count=len(changes))
    sx.db.add(row)
    for entity_id, msg in audits:
        sx.db.add(AuditLog(entity="production_order", entity_id=entity_id, action="update", message=msg, created_by=0,
                           request_id=rid))
    for table, row_id, field, after in changes:
        sx.db.add(ChangeLog(table_name=table, row_id=row_id, op=2, field=field, before_value=None, after_value=after,
                            request_id=rid))
    sx.db.commit()
    return row


def _viewer_of(sx, key):
    from app.core.auth import get_perm_profile

    user = sx.world.actor(key).user
    return user, get_perm_profile(sx.db, user)


def test_nhat_ky_he_thong_che_cau_va_dong_thay_doi_theo_cong_ty(sx):
    from app.modules.request_log.model import RequestLog
    from app.modules.system_log.service import build_detail, build_page

    oa, la, ob, lb, _viewer = _world(sx)
    sx.world.grant("khongcty", "production_price", "all", actions=("read",), inc_company=("A",))
    viewer = _viewer_of(sx, "khongcty")
    row_a = _request_with(sx, [(oa, PRICE_A)], [("tab_production_order_line", la, "unit_price", "1111.0000")], 0)
    row_b = _request_with(sx, [(ob, PRICE_B)], [("tab_production_order_line", lb, "unit_price", "2222.0000"),
                                                ("tab_production_order", ob, "amount_payable", "2222")], 0)
    detail_a = build_detail(sx.db, row_a, with_change_log=True, viewer=viewer)
    detail_b = build_detail(sx.db, row_b, with_change_log=True, viewer=viewer)
    assert detail_a["audit"][0]["message"] == PRICE_A
    assert detail_a["changes"][0]["after_value"] == "1111.0000"
    assert detail_b["audit"][0]["message"] == HIDDEN
    assert all(ch["after_value"] is None and ch["is_masked"] for ch in detail_b["changes"]), "dòng thay đổi đơn B bị che"
    page = build_page(sx.db, sx.db.query(RequestLog).filter(RequestLog.id.in_([row_a.id, row_b.id])), 0, 10,
                      viewer=viewer)
    summaries = {p["entity_id"]: p["summary"] for p in page}
    assert summaries[oa] == PRICE_A and summaries[ob] == HIDDEN


def test_phan_he_khac_khong_doi_va_so_cau_khong_tang(sx):
    """Trang lịch sử không có dòng Sản xuất: người có quyền giá giới hạn công ty đọc cùng số câu như người không có quyền giá,
    và câu của phân hệ khác (hồ sơ pháp lý bị gác) vẫn che như cũ."""
    sid = sx.cat.ngc.id
    sx.db.add(AuditLog(entity="supplier", entity_id=sid, action="legal_change", message="Đổi giấy phép số GP-1",
                       created_by=0))
    sx.db.add(AuditLog(entity="supplier", entity_id=sid, action="update", message="Sửa tên nhà cung cấp", created_by=0))
    sx.db.commit()
    sx.world.grant("a1", "supplier", "all", actions=("read",))
    sx.world.grant("a2", "supplier", "all", actions=("read",))
    sx.world.grant("a2", "production_price", "all", actions=("read",), inc_company=("A",))
    plain, limited = sx.client_as(sx.world.actor("a1")), sx.client_as(sx.world.actor("a2"))
    params = {"entity": "supplier", "entity_id": sid}
    plain.get("/api/audit-logs", params=params)
    limited.get("/api/audit-logs", params=params)
    out_plain, n_plain = selects_during(sx.db, lambda: data(plain.get("/api/audit-logs", params=params)))
    out_limited, n_limited = selects_during(sx.db, lambda: data(limited.get("/api/audit-logs", params=params)))
    assert [r["message"] for r in out_plain] == [r["message"] for r in out_limited]
    assert "GP-1" not in " ".join(r["message"] for r in out_limited), "hồ sơ pháp lý vẫn che như cũ"
    assert n_limited == n_plain, (n_limited, n_plain)

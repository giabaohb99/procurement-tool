"""Dữ liệu thử nhiều ca Sản xuất (`app/seed_san_xuat_mau.py`): dựng đủ mọi ca qua hàm nghiệp vụ, chạy lại không nhân đôi.
Nền là gói dựng dev (`app/seed_san_xuat_dev.py`) trên dữ liệu giả `scope_factory`."""
from datetime import timedelta

from app import seed_san_xuat_dev as dev
from app import seed_san_xuat_mau as mau
from app.modules.catalog.model import Unit
from app.modules.payment_request.model import PaymentRequest
from app.modules.product.model import ProductBrand
from app.modules.supplier.model import Supplier
from app.modules.production.model import (
    ProductionOrder,
    ProductionReceipt,
    ProductionRequest,
)


def _counts(db):
    return (db.query(ProductionRequest).count(), db.query(ProductionOrder).count(),
            db.query(ProductionReceipt).count(), db.query(PaymentRequest).count())


def test_dung_du_ca_va_chay_lai_khong_nhan_doi(db, world):
    from app.modules.production.dept_seed import ensure_production_depts
    from app.modules.stock.reason_seed import ensure_stock_reasons
    from test_kho_ba_cap_cr810 import _system

    _system(db)              # dòng Kho tổng / Đang vận chuyển của migration (SQLite không chạy migration)
    ensure_stock_reasons(db)  # hai dòng này và bảy bộ phận do `app.seed run` dựng ở môi trường thật
    ensure_production_depts(db)
    db.add(ProductBrand(code="TH-THU", name="Thương hiệu thử"))
    #  Bản seed cũ ghi vat = 8 (phần trăm) cho nơi gia công DEMO: lần chạy mới phải chữa về 0.08.
    db.add(Supplier(code="SXDEMO-NGC01", name="Nơi gia công DEMO 01", is_processor=True, is_active=True, vat=8))
    db.add(Unit(code="DVTCHAI", name="Chai"))   # gói dựng dev gắn đơn vị tồn kho Chai cho mã SXDEMO
    db.commit()
    dev.run(db)
    first = mau.Seeder(db)
    first.run()
    assert first.problems == [], first.problems
    before = _counts(db)
    assert before[0] >= 30 and before[1] >= 60 and before[2] > 0 and before[3] == 4
    _dot4(db, first)
    _gio_lap(db)

    #  Như dữ liệu mẫu nạp ở bản trước: giờ lập là giờ chạy seed. Lượt chạy lại phải sửa về ngày lập.
    from datetime import datetime

    stale = db.query(ProductionOrder).filter(ProductionOrder.note.like("%[SXMAU:DH95]%")).one()
    stale.created_at = datetime.utcnow() + timedelta(hours=3)
    #  Rà Agent 5: seed chạy lúc 08:35 giờ VN, đơn lập hôm nay có việc trước giờ lập dự định 09:15. Giả bằng một đơn ngày hôm
    #  nay mà mọi việc của nó lùi về 08:35.
    from app.core.vn_time import vn_today
    from app.modules.audit.model import AuditLog

    early = mau._utc_at(vn_today(), (8, 35))
    today_order = (db.query(ProductionOrder).filter(ProductionOrder.note.like("%[SXMAU:%"),
                                                    ProductionOrder.order_date == vn_today()).first())
    if today_order is not None:
        today_order.created_at = early
        for log in db.query(AuditLog).filter(AuditLog.entity == "production_order", AuditLog.entity_id == today_order.id):
            log.created_at = early + timedelta(seconds=30)
    db.commit()
    again = mau.Seeder(db)
    again.run()
    assert again.problems == []
    assert _counts(db) == before, "chạy lại bỏ qua ca đã có thẻ"
    assert [r[0] for r in again.rows] == [r[0] for r in first.rows], "bảng tra giữ nguyên số chứng từ"
    #  Mọi nhà cung cấp phải đọc được qua SupplierOut (vat là tỉ lệ < 1): A1 bắt 26/12 danh sách nơi gia công trả 500.
    from app.modules.supplier.schema import SupplierOut

    for supplier in db.query(Supplier).all():
        SupplierOut.model_validate(supplier)
    _gio_lap(db)   # chạy lại vẫn đúng (sửa cả chứng từ nạp lượt trước)
    tagged = db.query(ProductionOrder).filter(ProductionOrder.note.like("%[SXMAU:%")).count()
    assert tagged == before[1], "mọi đơn mang thẻ ca"


def _gio_lap(db):
    """A1 29/12: giờ lập khớp ngày lập theo giờ Việt Nam; việc duyệt, lịch sử không trước giờ lập; ngày gửi không trước ngày
    đơn (seed không có ca cố ý thử cảnh báo này)."""
    from datetime import timedelta

    from app.modules.approval.instance_model import ApprovalInstance, ApprovalTask
    from app.modules.audit.model import AuditLog

    def vn_day(ts):
        return (ts + timedelta(hours=7)).date()

    for entity, model, day_col in (("production_order", ProductionOrder, "order_date"),
                                   ("production_request", ProductionRequest, "request_date")):
        for doc in db.query(model).filter(model.note.like("%[SXMAU:%")):
            assert vn_day(doc.created_at) == getattr(doc, day_col), (doc.code, doc.created_at, getattr(doc, day_col))
            inst_ids = [i.id for i in db.query(ApprovalInstance.id).filter(ApprovalInstance.entity == entity,
                                                                          ApprovalInstance.entity_id == doc.id)]
            for task in db.query(ApprovalTask).filter(ApprovalTask.instance_id.in_(inst_ids or [0])):
                assert task.created_at >= doc.created_at and (task.decided_at is None
                                                             or task.decided_at >= doc.created_at), doc.code
            for log in db.query(AuditLog).filter(AuditLog.entity == entity, AuditLog.entity_id == doc.id):
                assert log.created_at >= doc.created_at, (doc.code, log.action, log.created_at)
            if doc.approved_at is not None:
                assert doc.approved_at >= doc.created_at, doc.code
            if entity == "production_order" and doc.sent_date is not None:
                assert doc.sent_date >= doc.order_date, (doc.code, doc.sent_date, doc.order_date)


def _dot4(db, seeder):
    """Đợt 4 (bản mẫu 2.6): kiểm đúng điều mỗi ca cần minh họa."""
    from decimal import Decimal

    from app.modules.production import payable_service
    from app.modules.production.model import ProductionOrderLine
    from app.modules.production.order_query import _material_ready_all_date

    dh90, dh91 = seeder.find_order("DH90"), seeder.find_order("DH91")
    assert dh90.processor_id != dh91.processor_id and dh90.expected_date and dh91.expected_date is None
    split = payable_service.card(db, seeder.find_order("DH95"))["split"]
    assert all(Decimal(v) > 0 for v in split.values()), split
    dh96 = seeder.find_order("DH96")
    lines = [ln.id for ln in db.query(ProductionOrderLine).filter_by(order_id=dh96.id)]
    assert _material_ready_all_date(db, lines) != dh96.material_ready_date and dh96.material_ready_date
    late, early, on_time = (seeder.find_order(k) for k in ("DH92", "DH93", "DH94"))
    assert late.expected_date and early.expected_date and on_time.expected_date
    assert db.query(ProductionOrderLine).filter_by(order_id=seeder.find_order("DH97").id).count() == 3
    first = {k: db.query(ProductionOrderLine).filter_by(order_id=seeder.find_order(k).id).first() for k in ("DH90", "DH91")}
    assert (first["DH90"].label_approval, first["DH91"].label_approval) == (1, 0), "1/2 đơn đã duyệt nhãn"
    d97 = (db.query(ProductionOrderLine).filter_by(order_id=seeder.find_order("DH97").id)
           .order_by(ProductionOrderLine.line_no).first())
    assert (d97.packaging_survey, d97.label_plan_ref, d97.semi_plan_ref) == (1, "DTN-DEMO-97", "DTB-DEMO-97")


def test_tu_choi_prod(monkeypatch, capsys):
    monkeypatch.setattr(mau.settings, "APP_ENV", "production")
    assert mau.main([]) == 2
    assert "prod" in capsys.readouterr().out

"""Khung dựng dữ liệu cho bài kiểm phần Kho sản xuất (bao-CR-810): một công ty, kho, mã, thương hiệu, loại nhập xuất.

Bài kiểm gọi thẳng service (`doc_service`, `posting_service`) cho nhanh; bài kiểm đường API dùng `client_as` riêng.
"""
from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace

MAKER = 101       # người lập
CHECKER = 102     # người xác nhận (khác người lập, theo luật 21)


def build_stock_env(db) -> SimpleNamespace:
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.company.model import Company
    from app.modules.product.model import Product, ProductBrand
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons
    from app.modules.supplier.model import Supplier

    company = Company(code="IDA", name="Công ty IDA", is_active=True)
    company_b = Company(code="ABA", name="Công ty ABA", is_active=True)
    supplier = Supplier(code="HL", name="Hà Long")
    unit = Unit(code="DVT01", name="Cái")
    roll = Unit(code="DVT02", name="Cuộn")
    db.add_all([company, company_b, supplier, unit, roll])
    db.flush()
    kho = Warehouse(code="HL", name="Hà Long", warehouse_type=2, supplier_id=supplier.id, uses_stock_ledger=True)
    kho_2 = Warehouse(code="BS", name="Basel", warehouse_type=2, uses_stock_ledger=True)
    kho_cu = Warehouse(code="CU", name="Kho cũ chưa bật sổ")
    kho_tong = Warehouse(code="TONG", name="Kho tổng", is_group=True)
    chai = Product(code="CHT9001", name="Chai thử", unit="Cái")
    nhan = Product(code="NHD9001", name="Nhãn thử", unit="Cái")
    ida = ProductBrand(code="IDA", name="IDA", default_company_id=company.id)
    aba = ProductBrand(code="ABA", name="ABA", default_company_id=company_b.id)
    db.add_all([kho, kho_2, kho_cu, kho_tong, chai, nhan, ida, aba])
    ensure_stock_reasons(db)
    db.commit()
    reasons = {r.code: r.id for r in db.query(StockReason).all()}
    return SimpleNamespace(db=db, company=company, company_b=company_b, supplier=supplier, unit=unit, roll=roll, kho=kho,
                           kho_2=kho_2, kho_cu=kho_cu, kho_tong=kho_tong, chai=chai, nhan=nhan, ida=ida, aba=aba,
                           reasons=reasons)


def today():
    from app.core.vn_time import vn_today
    return vn_today()


def days_ago(n: int):
    return today() - timedelta(days=n)


def make_doc(env, doc_type: int, reason: str | None, lines: list[dict], *, actor: int = MAKER, **over):
    """Tạo phiếu nháp. Dòng thiếu `product_id` thì lấy mã chai, thiếu `brand_id` thì lấy thương hiệu IDA."""
    from app.modules.stock import doc_service
    from app.modules.stock.schema import StockDocCreate

    full_lines = []
    for line in lines:
        item = {"product_id": env.chai.id, "brand_id": env.ida.id}
        item.update(line)
        full_lines.append(item)
    body = {"doc_type": doc_type, "company_id": env.company.id, "warehouse_id": env.kho.id,
            "reason_id": env.reasons[reason] if reason else None, "lines": full_lines}
    body.update(over)
    data = StockDocCreate(**body).model_dump()
    doc = doc_service.create_doc(env.db, data, actor)
    env.db.commit()
    return doc


def post(env, doc, *, actor: int = CHECKER, ack: bool = True):
    from app.modules.stock import posting_service

    result = posting_service.post_stock_doc(env.db, doc.id, actor, acknowledged=ack)
    if result.posted:
        env.db.commit()
    env.db.expire_all()
    return result


def receipt(env, qty, cost=None, reason="NHAP_KHAC", **over):
    """Lập và xác nhận một phiếu nhập một dòng; trả kết quả xác nhận."""
    line = {"qty": str(qty)}
    if cost is not None:
        line["unit_cost"] = str(cost)
    line.update(over.pop("line", {}))
    doc = make_doc(env, 1, reason, [line], **over)
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    return doc


def issue(env, qty, reason="XUAT_KHAC", **over):
    line = {"qty": str(qty)}
    line.update(over.pop("line", {}))
    doc = make_doc(env, 2, reason, [line], **over)
    return doc, post(env, doc)


def cancel(env, doc, *, actor: int = CHECKER, reason: str = "lập nhầm", on_date=None):
    from app.modules.stock import posting_service

    result = posting_service.cancel_stock_doc(env.db, doc.id, actor, reason, on_date)
    if result.posted:
        env.db.commit()
    env.db.expire_all()
    return result


def balance(env, *, product=None, brand="ida", condition=1, warehouse=None, company=None, owner_type=1):
    """(tồn, giá trị, bình quân) của một dòng tồn; chưa có dòng thì ba số 0."""
    from app.modules.stock.model import StockBalance

    brand_id = {"ida": env.ida.id, "aba": env.aba.id, None: None}[brand]
    q = env.db.query(StockBalance).filter(
        StockBalance.company_id == (company or env.company).id, StockBalance.warehouse_id == (warehouse or env.kho).id,
        StockBalance.product_id == (product or env.chai).id, StockBalance.condition == condition,
        StockBalance.owner_type == owner_type, StockBalance.lot_id.is_(None))
    q = q.filter(StockBalance.brand_id.is_(None)) if brand_id is None else q.filter(StockBalance.brand_id == brand_id)
    row = q.first()
    if row is None:
        return Decimal("0"), Decimal("0"), Decimal("0")
    return Decimal(str(row.qty)), Decimal(str(row.value)), Decimal(str(row.avg_cost))


def ledger_rows(env, doc):
    from app.modules.stock.model import StockLedger

    rows = env.db.query(StockLedger).filter(StockLedger.doc_id == doc.id).order_by(StockLedger.id).all()
    return [(Decimal(str(r.qty)), Decimal(str(r.amount))) for r in rows]


def assert_balance_matches_ledger(env) -> None:
    """NT-57: bảng tồn phải bằng tổng của sổ kho, từng dòng tồn."""
    from app.modules.stock.model import StockBalance, StockLedger

    totals: dict[tuple, list] = {}
    for r in env.db.query(StockLedger).all():
        key = (r.company_id, r.warehouse_id, r.product_id, r.brand_id, r.condition, r.lot_id, r.owner_type, r.owner_id)
        item = totals.setdefault(key, [Decimal("0"), Decimal("0")])
        item[0] += Decimal(str(r.qty))
        item[1] += Decimal(str(r.amount))
    for b in env.db.query(StockBalance).all():
        key = (b.company_id, b.warehouse_id, b.product_id, b.brand_id, b.condition, b.lot_id, b.owner_type, b.owner_id)
        qty, value = totals.pop(key, [Decimal("0"), Decimal("0")])
        assert (Decimal(str(b.qty)), Decimal(str(b.value))) == (qty, value), key
    assert not totals, f"sổ kho có dòng tồn mà bảng tồn không có: {list(totals)}"

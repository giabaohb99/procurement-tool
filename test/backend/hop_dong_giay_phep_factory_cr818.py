"""Dụng cụ cho bài kiểm bao-CR-818 (hợp đồng và giấy phép nơi gia công). Dữ liệu GIẢ: nơi gia công *DEMOGCA (giả)*, hợp đồng *DEMOHD..*."""
from datetime import date, timedelta

from app.core.vn_time import vn_today
from app.modules.contract.model import Contract
from app.modules.processor_check.model import SupplierLicense
from san_pham_p3_factory_cr812 import add_supplier, client_as, fk_db  # noqa: F401

TODAY = date(2026, 12, 14)


def today() -> date:
    """Hôm nay theo giờ Việt Nam: đường API tự lấy ngày, bài kiểm tính mốc theo cùng đồng hồ."""
    return vn_today()


def add_processor(db, code: str = "DEMOGCA", **over):
    over.setdefault("is_processor", True)
    return add_supplier(db, code, f"Nơi gia công {code} (giả)", **over)


def add_contract(db, supplier, code: str, days: int | None = 200, *, company_id: int = 0, processing: bool = True, signed: bool = True,
                 status: str = "active", renewing: bool = False, end_date: str | None = None, created_by: int = 0,
                 base: date | None = None, **over) -> Contract:
    """Hợp đồng gia công của `supplier`; `days` = số ngày tới hạn tính từ `base` (mặc định hôm nay giờ Việt Nam)."""
    if end_date is None:
        end_date = "" if days is None else ((base or today()) + timedelta(days=days)).isoformat()
    row = Contract(code=code, party_type="supplier", party_code=supplier.code if supplier else "", party_name=supplier.name if supplier else "",
                   company_id=company_id, title=f"Hợp đồng {code}", end_date=end_date, signed=signed, status=status,
                   is_processing=processing, is_renewing=renewing, created_by=created_by, **over)
    db.add(row)
    db.commit()
    return row


def add_license(db, supplier, license_type: int = 2, days: int | None = 300, *, base: date | None = None, **over) -> SupplierLicense:
    over.setdefault("license_no", f"GP-{license_type}-{days}")
    valid_to = None if days is None else (base or today()) + timedelta(days=days)
    row = SupplierLicense(supplier_id=supplier.id, license_type=license_type, valid_to=valid_to, is_active=True, **over)
    db.add(row)
    db.commit()
    return row


def grant(world, key: str, **entities):
    """`grant(world, "a1", supplier_license=("read",), contract=(("read", "create"), "company"))`: mỗi khóa một vai trò."""
    for entity, spec in entities.items():
        if spec and isinstance(spec[0], tuple):
            actions, scope = spec
        else:
            actions, scope = spec, "all"
        world.grant(key, entity, scope, actions=tuple(actions))


def data(res):
    assert res.status_code < 300, (res.status_code, res.text[:500])
    return res.json()["data"]

"""Dụng cụ chung cho bài kiểm bộ GHI P7a (duoc-CR-822): phiên SQLite dùng chung, dữ liệu nền giả, ứng viên mã giả. Toàn dữ liệu giả sinh ra."""
from sqlalchemy.orm import Session

from app.core.product_codes import AttributeDataType
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.product_attribute.model import Attribute
from app.modules.production_data_loader.applier_core import Runner
from app.modules.production_data_loader.db_snapshot import DbSnapshot
from app.modules.production_data_loader.loader_account import ensure_loader_user
from app.modules.production_data_loader.plan_model import Plan
from app.modules.production_data_loader.planner_products import Candidate
from app.modules.production_data_loader.source_rows import SourceRow


def factory_of(db):
    """Phiên mới dùng chung một kết nối SQLite với phiên bài kiểm (StaticPool)."""
    return lambda: Session(bind=db.get_bind(), autoflush=False, expire_on_commit=True)


def base_data(db) -> dict:
    unit = Unit(code="cai", name="Cái", created_by=1, updated_by=1)
    group = ItemGroup(code="NHAN", name="Nhãn", created_by=1, updated_by=1)
    db.add_all([unit, group])
    db.commit()
    attrs = {}
    for code, kind in (("dung_tich", AttributeDataType.NUMBER), ("co_chai", AttributeDataType.CHOICE)):
        a = Attribute(code=code, name=code, name_key=code, data_type=int(kind), created_by=1, updated_by=1)
        db.add(a)
        db.commit()
        attrs[code] = a.id
    return {"unit": unit.id, "group": group.id, "attrs": attrs, "user": ensure_loader_user(db)}


def candidate(code: str, name: str, unit: int, group: int, **extra) -> Candidate:
    values = {"name": name, "stock_unit_id": unit, "item_group_id": group, "item_role": 1}
    values.update(extra.pop("values", {}))
    row = SourceRow("bottle_catalog", 3, raw=extra.pop("raw", {"capacity": "500ml"}))
    return Candidate(code, code.lower(), "bottle_catalog", 3, values=values, rows=[row], **extra)


def runner_for(db, **kw) -> Runner:
    return Runner(factory_of(db), Plan(), **kw)


def snapshot(**kw) -> DbSnapshot:
    snap = DbSnapshot()
    for k, v in kw.items():
        setattr(snap, k, v)
    return snap

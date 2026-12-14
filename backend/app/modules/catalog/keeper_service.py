"""Gán thủ kho với kho: phần dùng chung của đường cũ `/api/warehouses/{id}/keepers` và đường mới theo kho vật lý
`/api/stock/sites/{id}/keepers` (bao-CR-810 cụm b). Tự commit, ghi nhật ký vào kho được gán.
"""
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.audit import record
from app.modules.company.model import Company

from .model import Warehouse, WarehouseKeeper

DUPLICATE = "Tài khoản này đã được gán cho kho với cùng công ty"


def keeper_rows(db: Session, warehouse_ids: list[int]) -> list[dict]:
    """Các dòng gán của các kho (theo thứ tự id dòng): tài khoản, tên, kho, công ty (trống là mọi công ty), ghi chú."""
    from app.modules.stock.doc_service import _user_names

    keepers = (db.query(WarehouseKeeper).filter(WarehouseKeeper.warehouse_id.in_(warehouse_ids))
               .order_by(WarehouseKeeper.id).all()) if warehouse_ids else []
    names = _user_names(db, {k.user_id for k in keepers})
    company_ids = {k.company_id for k in keepers if k.company_id}
    companies = dict(db.query(Company.id, Company.name).filter(Company.id.in_(company_ids)).all()) if company_ids else {}
    warehouses = dict(db.query(Warehouse.id, Warehouse.name).filter(Warehouse.id.in_({k.warehouse_id for k in keepers})).all()
                      ) if keepers else {}
    return [{"id": k.id, "warehouse_id": k.warehouse_id, "warehouse_name": warehouses.get(k.warehouse_id, ""),
             "user_id": k.user_id, "user_name": names.get(k.user_id, ""), "company_id": k.company_id,
             "company_name": companies.get(k.company_id, "") if k.company_id else "Mọi công ty", "note": k.note or ""}
            for k in keepers]


def add_keeper(db: Session, warehouse: Warehouse, user_id: int, company_id: int | None, note: str, actor_id: int) -> None:
    """Gán một tài khoản làm thủ kho của kho. Tài khoản, công ty không có hoặc tài khoản ngưng: 400; trùng (kho, người, công ty): 409."""
    from app.modules.user.model import User

    account = db.query(User.id, User.is_active).filter(User.id == user_id).first()
    if account is None:
        raise HTTPException(400, "Tài khoản không tồn tại")
    if not account.is_active:
        raise HTTPException(400, "Tài khoản đã ngưng hoạt động")
    if company_id and db.query(Company.id).filter(Company.id == company_id).first() is None:
        raise HTTPException(400, "Công ty không tồn tại")
    same = db.query(WarehouseKeeper.id).filter(WarehouseKeeper.warehouse_id == warehouse.id, WarehouseKeeper.user_id == user_id)
    same = (same.filter(WarehouseKeeper.company_id.is_(None)) if company_id is None
            else same.filter(WarehouseKeeper.company_id == company_id))
    if same.first() is not None:
        raise HTTPException(409, DUPLICATE)
    db.add(WarehouseKeeper(warehouse_id=warehouse.id, user_id=user_id, company_id=company_id, note=note,
                           created_by=actor_id, updated_by=actor_id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, DUPLICATE) from None
    record(db, actor_id, "warehouse", warehouse.id, "update", f"Gán thủ kho tài khoản #{user_id} cho kho {warehouse.code}")


def remove_keeper(db: Session, warehouse_ids: list[int], keeper_id: int, actor_id: int) -> None:
    """Gỡ một dòng gán thuộc một trong các kho. Không thuộc: 404."""
    row = db.query(WarehouseKeeper).filter(WarehouseKeeper.id == keeper_id,
                                           WarehouseKeeper.warehouse_id.in_(warehouse_ids)).first()
    if row is None:
        raise HTTPException(404, "Không tìm thấy dòng gán thủ kho")
    warehouse = db.query(Warehouse).filter(Warehouse.id == row.warehouse_id).one()
    target = row.user_id
    db.delete(row)
    db.commit()
    record(db, actor_id, "warehouse", warehouse.id, "update", f"Gỡ thủ kho tài khoản #{target} khỏi kho {warehouse.code}")


# ── Dời dòng gán ở kho con lên kho vật lý (script `kho_doi_thu_kho.py`, cụm b) ─────────────────────────────────────

def plan_keeper_moves(db: Session) -> list[dict]:
    """Việc sẽ làm với mỗi dòng gán đang nằm ở kho con đã xếp: `move` (đổi sang kho vật lý cha) hoặc `merge` (đã có dòng cùng người,
    cùng kho vật lý, cùng công ty: gộp ghi chú vào dòng đó rồi xóa dòng này). Không ghi."""
    from app.core.stock_codes import WarehouseLevel

    sites = {w.id: w for w in db.query(Warehouse).filter(Warehouse.level == int(WarehouseLevel.SITE)).all()}
    subs = {w.id: w for w in db.query(Warehouse).filter(Warehouse.level == int(WarehouseLevel.SUB),
                                                         Warehouse.parent_id.in_(set(sites) or {0})).all()}
    rows = db.query(WarehouseKeeper).order_by(WarehouseKeeper.id).all()
    kept = {(r.user_id, r.warehouse_id, r.company_id): r for r in rows if r.warehouse_id in sites}
    plan = []
    for row in rows:
        sub = subs.get(row.warehouse_id)
        if sub is None:
            continue
        site = sites[sub.parent_id]
        key = (row.user_id, site.id, row.company_id)
        target = kept.get(key)
        plan.append({"keeper_id": row.id, "user_id": row.user_id, "company_id": row.company_id, "from_code": sub.code,
                     "to_id": site.id, "to_code": site.code, "action": "merge" if target else "move",
                     "into_id": target.id if target else None})
        if target is None:
            kept[key] = row          # dòng sau cùng người, cùng kho vật lý, cùng công ty sẽ gộp vào dòng này
    return plan


def apply_keeper_moves(db: Session, plan: list[dict], actor_id: int) -> None:
    """Ghi theo `plan_keeper_moves`, một giao dịch. Không commit."""
    rows = {r.id: r for r in db.query(WarehouseKeeper).filter(
        WarehouseKeeper.id.in_({p["keeper_id"] for p in plan} | {p["into_id"] for p in plan if p["into_id"]})).all()}
    for step in plan:
        row = rows[step["keeper_id"]]
        if step["action"] == "move":
            row.warehouse_id, row.updated_by = step["to_id"], actor_id
            db.flush()
            continue
        into = rows[step["into_id"]]
        notes = [n for n in ((into.note or "").strip(), (row.note or "").strip()) if n]
        into.note = "; ".join(dict.fromkeys(notes))[:255]
        into.updated_by = actor_id
        db.delete(row)
        db.flush()

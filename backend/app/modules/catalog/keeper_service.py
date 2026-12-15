"""Gán thủ kho với kho: phần dùng chung của đường cũ `/api/warehouses/{id}/keepers` và đường mới theo kho vật lý
`/api/stock/sites/{id}/keepers` (bao-CR-810 cụm b). Tự commit, ghi nhật ký vào kho được gán.
"""
from fastapi import HTTPException
from sqlalchemy import or_, true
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


def ensure_assignable(db: Session, warehouse: Warehouse) -> None:
    """Luật chung của hai đường gán thủ kho (cũ theo kho, mới theo kho vật lý): Kho tổng, kho hệ thống (Đang vận chuyển,
    Kho cảng) cùng kho con của chúng không gán; kho con đã xếp thì gán ở kho vật lý cha. Sai: 400."""
    from app.core.stock_codes import WarehouseLevel

    from .warehouse_rules import is_system_warehouse

    level = int(warehouse.level) if warehouse.level is not None else None
    if level == int(WarehouseLevel.TOTAL):
        raise HTTPException(400, "Kho tổng không gán thủ kho: gán thủ kho ở từng kho vật lý")
    if is_system_warehouse(db, warehouse):
        raise HTTPException(400, f"Kho hệ thống {warehouse.name} không gán thủ kho: hàng đang đi đường hoặc nằm ở cảng, "
                                 "thủ kho của kho vật lý nhận khi hàng về")
    if level == int(WarehouseLevel.SUB) and warehouse.parent_id:
        parent = db.get(Warehouse, warehouse.parent_id)
        if parent is not None and int(parent.level or 0) == int(WarehouseLevel.SITE):
            raise HTTPException(400, f"Gán thủ kho ở kho vật lý {parent.name} ({parent.code}): thủ kho của kho vật lý thấy "
                                     "mọi kho con")


def add_keeper(db: Session, warehouse: Warehouse, user_id: int, company_id: int | None, note: str, actor_id: int) -> None:
    """Gán một tài khoản làm thủ kho của kho. Tài khoản, công ty không có hoặc tài khoản ngưng: 400; trùng (kho, người, công ty): 409.
    Gán ở kho vật lý mà người đó còn dòng gán cũ chồng công ty ở một kho con của nó: 409 nêu kho con. Gán ở kho con mà kho vật lý
    cha đã có dòng gán cùng người, chồng công ty: 409. Dòng trống công ty chồng lên mọi công ty."""
    from app.core.stock_codes import WarehouseLevel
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
    #  Dòng trống công ty phủ MỌI công ty (bản rà lượt 4 N3): gán trống thì mọi dòng chồng lên; gán công ty A thì dòng trống hoặc
    #  dòng A chồng lên.
    same_company = (true() if company_id is None
                    else or_(WarehouseKeeper.company_id.is_(None), WarehouseKeeper.company_id == company_id))
    if warehouse.level is not None and int(warehouse.level) == int(WarehouseLevel.SITE):
        #  Bản rà giao diện thủ kho (cụm b lượt 3 + lượt 4): người đã có dòng gán cũ chồng công ty (cùng công ty, hoặc một bên trống
        #  công ty) ở một kho con của kho vật lý này thì bảng hiện hai dòng cho một người. Chặn, nêu kho con đó. Hai công ty khác nhau
        #  là hai dòng gán khác nhau: cho gán.
        old = (db.query(Warehouse.name, Warehouse.code).join(WarehouseKeeper, WarehouseKeeper.warehouse_id == Warehouse.id)
               .filter(Warehouse.parent_id == warehouse.id, WarehouseKeeper.user_id == user_id, same_company)
               .order_by(Warehouse.code).first())
        if old is not None:
            raise HTTPException(409, f"Người này đã được gán ở kho con {old.name} ({old.code}): gỡ ở đó trước hoặc chạy script "
                                     "dời dòng gán lên kho vật lý")
    elif warehouse.parent_id:
        #  Chiều ngược (lượt 4): gán ở kho con mà kho vật lý cha đã có dòng gán cùng người, chồng công ty (đã phủ mọi kho con).
        parent = (db.query(Warehouse.name, Warehouse.code).join(WarehouseKeeper, WarehouseKeeper.warehouse_id == Warehouse.id)
                  .filter(Warehouse.id == warehouse.parent_id, Warehouse.level == int(WarehouseLevel.SITE),
                          WarehouseKeeper.user_id == user_id, same_company).first())
        if parent is not None:
            raise HTTPException(409, f"Người này đã là thủ kho của kho vật lý {parent.name} ({parent.code}), đã gồm mọi kho con: "
                                     "không cần gán thêm ở kho con")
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

NOTE_MAX = 255


def _merge_notes(*notes: str | None) -> str:
    """Ghép ghi chú, bỏ trống và bỏ trùng, giữ thứ tự."""
    return "; ".join(dict.fromkeys(n.strip() for n in notes if n and n.strip()))


def plan_keeper_moves(db: Session) -> list[dict]:
    """Việc sẽ làm với mỗi dòng gán đang nằm ở kho con đã xếp: `move` (đổi sang kho vật lý cha) hoặc `merge` (đã có dòng cùng người,
    cùng kho vật lý, cùng công ty: gộp ghi chú vào dòng đó rồi xóa dòng này). Mỗi bước kèm tên tài khoản, tên kho, ghi chú sau
    khi gộp (`note`) và `truncated` khi ghi chú gộp dài quá 255 ký tự phải cắt. Không ghi."""
    from app.core.stock_codes import WarehouseLevel
    from app.modules.stock.doc_service import _user_names

    sites = {w.id: w for w in db.query(Warehouse).filter(Warehouse.level == int(WarehouseLevel.SITE)).all()}
    subs = {w.id: w for w in db.query(Warehouse).filter(Warehouse.level == int(WarehouseLevel.SUB),
                                                         Warehouse.parent_id.in_(set(sites) or {0})).all()}
    rows = db.query(WarehouseKeeper).order_by(WarehouseKeeper.id).all()
    names = _user_names(db, {r.user_id for r in rows if r.warehouse_id in subs})
    kept = {(r.user_id, r.warehouse_id, r.company_id): r for r in rows if r.warehouse_id in sites}
    notes = {r.id: r.note or "" for r in kept.values()}
    plan = []
    for row in rows:
        sub = subs.get(row.warehouse_id)
        if sub is None:
            continue
        site = sites[sub.parent_id]
        key = (row.user_id, site.id, row.company_id)
        target = kept.get(key)
        step = {"keeper_id": row.id, "user_id": row.user_id, "user_name": names.get(row.user_id, ""),
                "company_id": row.company_id, "from_code": sub.code, "from_name": sub.name, "to_id": site.id,
                "to_code": site.code, "to_name": site.name, "action": "merge" if target else "move",
                "into_id": target.id if target else None, "note": row.note or "", "truncated": False}
        if target is None:
            kept[key] = row          # dòng sau cùng người, cùng kho vật lý, cùng công ty sẽ gộp vào dòng này
            notes[row.id] = row.note or ""
        else:
            full = _merge_notes(notes[target.id], row.note)
            step["note"], step["truncated"] = full[:NOTE_MAX], len(full) > NOTE_MAX
            notes[target.id] = full[:NOTE_MAX]
        plan.append(step)
    return plan


def apply_keeper_moves(db: Session, plan: list[dict], actor_id: int) -> None:
    """Ghi theo `plan_keeper_moves`, một giao dịch, kèm nhật ký vào kho vật lý nhận dòng. Không commit."""
    rows = {r.id: r for r in db.query(WarehouseKeeper).filter(
        WarehouseKeeper.id.in_({p["keeper_id"] for p in plan} | {p["into_id"] for p in plan if p["into_id"]})).all()}
    for step in plan:
        row = rows[step["keeper_id"]]
        who = f"{step['user_name']} (tài khoản #{step['user_id']})" if step.get("user_name") else f"tài khoản #{step['user_id']}"
        if step["action"] == "move":
            row.warehouse_id, row.updated_by = step["to_id"], actor_id
            message = f"Dời thủ kho {who} từ kho con {step['from_code']} lên kho {step['to_code']}"
        else:
            into = rows[step["into_id"]]
            into.note, into.updated_by = step["note"], actor_id
            db.delete(row)
            message = (f"Gộp dòng gán thủ kho {who} ở kho con {step['from_code']} vào dòng #{step['into_id']} của kho "
                       f"{step['to_code']}" + ("; ghi chú gộp bị cắt còn 255 ký tự" if step["truncated"] else ""))
        db.flush()
        record(db, actor_id, "warehouse", step["to_id"], "update", message, commit=False)


def my_warehouse_ids(db: Session, user, profile: dict) -> list[int] | None:
    """Kho người này làm thủ kho, dùng cho ô chọn kho của phiếu kho (bao-CR-810, A1 giao 15/12).

    Có grant `stock_doc.read` phạm vi rộng hơn *của mình* (công ty, phòng, tất cả...) thì trả None: không lọc ô chọn. Chỉ có
    grant tính như *của mình* (`OWN_LIKE_SCOPES`) thì trả id kho vật lý được gán cùng mọi kho con, mọi công ty, xếp tăng;
    chưa được giao kho nào là danh sách rỗng.
    """
    from .warehouse_rules import OWN_LIKE_SCOPES, get_keeper_warehouse_ids

    scopes = {g["perms"]["stock_doc"].get("scope", "all") for g in profile.get("grants", [])
              if (g["perms"].get("stock_doc") or {}).get("read")}
    if not scopes or not scopes <= OWN_LIKE_SCOPES:
        return None
    return sorted(get_keeper_warehouse_ids(db, user.id))

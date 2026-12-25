"""bao-CR-810 — luật của danh mục kho sau khi thêm loại kho, kho tổng và cờ sổ kho mới.

Gắn vào `make_crud_router` của kho qua `before_create` / `before_update`. Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/01-...md`
mục 4.1. SQLite của bộ kiểm không ép khóa ngoài, nên các cột `_id` được kiểm tồn tại ở đây.
"""
from fastapi import HTTPException
from sqlalchemy import event, inspect, or_
from sqlalchemy.orm import Session

from app.core.stock_codes import (NON_PURCHASING_WAREHOUSE_TYPES, SYSTEM_SITE_TYPES, StockDocStatus, SubWarehouseKind,
                                  WarehouseLevel, WarehouseType)
from app.modules.company.model import Company
from app.modules.supplier.model import Supplier

from .model import Warehouse

_WAREHOUSE_TYPES = frozenset(int(t) for t in WarehouseType)


def _stock_models():
    #  Nạp muộn: `stock.model` không được kéo vào lúc `catalog.model` đang dựng.
    from app.modules.stock.model import StockBalance, StockDoc, StockLedger
    return StockBalance, StockDoc, StockLedger


def _doc_uses_warehouse(StockDoc, warehouse_id: int):
    return or_(StockDoc.warehouse_id == warehouse_id, StockDoc.to_warehouse_id == warehouse_id,
               StockDoc.dest_warehouse_id == warehouse_id)


def has_stock_docs(db: Session, warehouse_id: int) -> bool:
    _, StockDoc, _ = _stock_models()
    return db.query(StockDoc.id).filter(_doc_uses_warehouse(StockDoc, warehouse_id)).first() is not None


def has_draft_docs(db: Session, warehouse_id: int) -> bool:
    _, StockDoc, _ = _stock_models()
    return db.query(StockDoc.id).filter(_doc_uses_warehouse(StockDoc, warehouse_id),
                                        StockDoc.status == int(StockDocStatus.DRAFT)).first() is not None


def has_ledger_rows(db: Session, warehouse_id: int) -> bool:
    _, _, StockLedger = _stock_models()
    return db.query(StockLedger.id).filter(StockLedger.warehouse_id == warehouse_id).first() is not None


def has_stock_on_hand(db: Session, warehouse_id: int) -> bool:
    StockBalance, _, _ = _stock_models()
    return db.query(StockBalance.id).filter(StockBalance.warehouse_id == warehouse_id,
                                            StockBalance.qty != 0).first() is not None


def validate_warehouse(db: Session, obj: Warehouse | None, values: dict) -> None:
    """Kiểm một lần tạo (`obj` là None) hoặc sửa kho. `values` là các cột gửi lên; cột không gửi lấy theo `obj`."""

    def effective(name: str, default):
        if name in values:
            return values[name]
        return getattr(obj, name) if obj is not None else default

    warehouse_type = effective("warehouse_type", 0)
    if int(warehouse_type or 0) not in _WAREHOUSE_TYPES:
        raise HTTPException(400, "Loại kho không hợp lệ")
    #  N7: Đang vận chuyển, Kho cảng chỉ do migration tạo. Kho cũ đã mang loại đó (trước bao-CR-810) vẫn sửa được ô khác.
    changes_type = obj is None or int(values.get("warehouse_type", obj.warehouse_type) or 0) != int(obj.warehouse_type or 0)
    if changes_type and int(warehouse_type or 0) in SYSTEM_SITE_TYPES:
        raise HTTPException(400, "Loại Đang vận chuyển, Kho cảng là kho hệ thống do máy tạo: không chọn được")
    is_active = bool(effective("is_active", True))

    if values.get("company_id") is not None and not db.query(Company.id).filter(Company.id == values["company_id"]).first():
        raise HTTPException(400, "Công ty không tồn tại")
    if values.get("supplier_id") is not None and not db.query(Supplier.id).filter(Supplier.id == values["supplier_id"]).first():
        raise HTTPException(400, "Nơi gia công (nhà cung cấp) không tồn tại")
    #  bao-CR-810 phần A: cha, kho tổng, cờ sổ kho không còn ghi qua danh mục kho (cây ba cấp cố định, không kiểm vòng lặp).
    if obj is None:
        return
    ensure_not_system(obj, db)
    #  A1 chốt 25/12: kho vật lý và ngăn đổi công ty, nơi gia công, loại địa điểm ở `/api/stock/sites` (khóa đã có phiếu N3, chép
    #  xuống ngăn). Đường cũ không làm hai việc đó nên từ chối; tên, địa chỉ, bật tắt vẫn sửa được. Kho cũ chưa xếp không đổi.
    owner_changes = [k for k in OWNER_FIELDS if k in values and int(values[k] or 0) != int(getattr(obj, k) or 0)]
    if owner_changes and _in_site_tree(db, obj):
        raise HTTPException(400, OWNER_ON_SITE_SCREEN)
    #  G2-2 bản rà vòng 2: kho con thật (cấp 2 có cha) mang loại địa điểm của kho vật lý; đổi ở `/api/stock/sites`.
    if changes_type and int(obj.level if obj.level is not None else WarehouseLevel.SUB) == int(WarehouseLevel.SUB) and obj.parent_id:
        raise HTTPException(400, "Ngăn mang loại địa điểm của kho vật lý; đổi loại ở màn Danh sách kho mới")
    if "is_active" in values and not is_active and obj.is_active and (why := deactivate_error(db, obj)):
        raise HTTPException(400, why)


def deactivate_error(db: Session, obj: Warehouse) -> str | None:
    """Lý do chưa ngưng dùng được một kho: còn hàng, còn phiếu kho nháp. MỘT luật cho nút sửa và dòng CSV *Ngừng* (A1 chốt 25/12).
    Kho vật lý xét từng ngăn bên dưới (hàng và phiếu nằm ở ngăn), như `warehouse_admin.update_site`."""
    if int(obj.level if obj.level is not None else WarehouseLevel.SUB) == int(WarehouseLevel.SITE):
        for sub in db.query(Warehouse).filter(Warehouse.parent_id == obj.id).order_by(Warehouse.sort_order, Warehouse.id):
            if has_stock_on_hand(db, sub.id):
                return f"Ngăn {sub.code} còn hàng nên chưa ngưng dùng kho vật lý được"
            if has_draft_docs(db, sub.id):
                return f"Ngăn {sub.code} còn phiếu nháp; xác nhận hoặc xóa trước khi ngưng dùng"
    if has_stock_on_hand(db, obj.id):
        return "Kho còn hàng trên sổ kho sản xuất nên chưa ngưng dùng được"
    if has_draft_docs(db, obj.id):
        return "Kho còn phiếu kho nháp; xác nhận hoặc xóa phiếu nháp trước khi ngưng dùng"
    if (code := _incoming_transfer(db, obj)):
        return f"Còn phiếu chuyển {code} đang trên đường tới kho này; nhận xong hoặc hủy phiếu trước khi ngưng dùng"
    return None


def _incoming_transfer(db: Session, obj: Warehouse) -> str | None:
    """Số phiếu gửi còn hàng trên đường tới kho này (hoặc ngăn của kho vật lý này). Hàng đó nằm ở kho Đang vận chuyển nên
    `has_stock_on_hand` không thấy, phiếu cũng không còn nháp (rà Agent 4, 25/12)."""
    from app.modules.stock.transit_service import in_transit_send_ids

    _, StockDoc, _ = _stock_models()
    ids = [obj.id] + [i for (i,) in db.query(Warehouse.id).filter(Warehouse.parent_id == obj.id)]
    row = (db.query(StockDoc.doc_no, StockDoc.code)
           .filter(StockDoc.id.in_(in_transit_send_ids(db)), StockDoc.dest_warehouse_id.in_(ids)).first())
    return (row[0] or row[1]) if row else None


def validate_warehouse_deactivate(db: Session, existing: Warehouse) -> str | None:
    """Dòng CSV *Hành động = Ngừng* trên kho đang dùng: cùng luật nút sửa, báo lỗi dòng thay vì tắt thẳng; qua luật thì ngăn của
    kho vật lý ngừng theo."""
    why = deactivate_error(db, existing)
    if why:
        return f"{existing.code}: {why}"
    deactivate_subs(db, existing)        # dòng này sẽ tắt kho (crud gán ngay sau), ngăn tắt theo trong cùng lần ghi
    return None


OWNER_FIELDS = ("company_id", "supplier_id", "warehouse_type")
OWNER_ON_SITE_SCREEN = "Sửa công ty, nơi gia công, loại của kho vật lý và ngăn ở màn Danh mục kho (Kho > Thiết lập)"


def _in_site_tree(db: Session, obj: Warehouse) -> bool:
    """Kho vật lý, hoặc ngăn có cha là kho vật lý. Kho cũ chưa xếp (cấp 2 không cha) thì không."""
    level = int(obj.level if obj.level is not None else WarehouseLevel.SUB)
    if level == int(WarehouseLevel.SITE):
        return True
    if level != int(WarehouseLevel.SUB) or not obj.parent_id:
        return False
    parent = db.get(Warehouse, obj.parent_id)
    return parent is not None and int(parent.level if parent.level is not None else -1) == int(WarehouseLevel.SITE)


def _is_system_site(row) -> bool:
    return (row is not None and int(row.level if row.level is not None else WarehouseLevel.SUB) == int(WarehouseLevel.SITE)
            and int(row.warehouse_type or 0) in SYSTEM_SITE_TYPES)


def is_system_warehouse(db: Session | None, obj: Warehouse) -> bool:
    """Kho tổng, hai kho hệ thống (Đang vận chuyển, Kho cảng) và kho con của chúng: các dòng migration `stock815` tạo."""
    level = int(obj.level if obj.level is not None else WarehouseLevel.SUB)
    if level == int(WarehouseLevel.TOTAL) or _is_system_site(obj):
        return True
    if level == int(WarehouseLevel.SUB) and obj.parent_id and db is not None:
        return _is_system_site(db.get(Warehouse, obj.parent_id))
    return False


def ensure_not_system(obj: Warehouse, db: Session | None = None) -> None:
    """Dòng kho hệ thống (N3 của bản rà bước 1): không sửa, không xóa qua danh mục kho."""
    if is_system_warehouse(db, obj):
        raise HTTPException(400, "Kho hệ thống do máy tạo: không sửa, không xóa")


def validate_warehouse_import_row(db: Session, existing: Warehouse | None, data: dict) -> str | None:
    """CSV chung không đi qua `before_create` / `before_update`: chặn sửa dòng hệ thống và chọn loại hệ thống (N3, N7)."""
    code = data.get("code") or (existing.code if existing is not None else "")
    if existing is not None and is_system_warehouse(db, existing):
        return f"{code}: kho hệ thống do máy tạo, không sửa"
    if existing is None:
        return f"{code or data.get('name', '')}: {CREATE_ON_NEW_SCREEN}"
    raw = str(data.get("warehouse_type") or "").strip()
    wtype = int(raw) if raw.isdigit() else None
    if wtype in SYSTEM_SITE_TYPES and int(existing.warehouse_type or 0) != wtype:
        return f"{code}: loại Đang vận chuyển, Kho cảng chỉ do máy tạo"
    return None


CREATE_ON_NEW_SCREEN = "Tạo kho ở màn Danh sách kho mới (Kho > Thiết lập)"


def before_create_warehouse(db: Session, data) -> None:
    """bao-CR-810 phần A, N-d (A1 chốt 14/12): đường danh mục cũ không tạo kho mới nữa. Kho tạo ở đây ra cấp 2 không cha, không
    hiện trên cây mới và không còn chỗ bật sổ; kho vật lý và kho con tạo ở `/api/stock/sites`. Sửa kho cũ vẫn được."""
    raise HTTPException(400, CREATE_ON_NEW_SCREEN)


def before_update_warehouse(db: Session, obj: Warehouse, values: dict) -> None:
    validate_warehouse(db, obj, values)
    if "is_active" in values and values["is_active"] is False and obj.is_active:
        deactivate_subs(db, obj)        # A1 chốt 25/12: đường cũ PATCH ngừng kho vật lý thì ngăn ngừng theo


def deactivate_subs(db: Session, site: Warehouse) -> None:
    """Kho vật lý ngưng dùng thì mọi ngăn bên dưới ngưng theo, đúng như `warehouse_admin.update_site` (màn Danh mục kho). Gọi
    SAU khi `deactivate_error` đã cho qua; cùng giao dịch với việc tắt kho. Kho không phải kho vật lý: không làm gì."""
    if int(site.level if site.level is not None else WarehouseLevel.SUB) != int(WarehouseLevel.SITE):
        return
    for sub in db.query(Warehouse).filter(Warehouse.parent_id == site.id, Warehouse.is_active.is_(True)):
        sub.is_active = False


def is_purchasing_warehouse(warehouse: Warehouse, parent_level: int | None = None) -> bool:
    """Kho chọn được ở yêu cầu mua hàng, đơn mua hàng (plan mục 4.4: chỉ kho vật lý, không kho hệ thống).

    - Cấp 1: được, trừ Đang vận chuyển, Kho cảng.
    - Cấp 0 và kho con thật (có loại kho con, hoặc cha là kho cấp 0 / 1): không.
    - Luật chuyển tiếp cho kho cũ chưa xếp (cấp 2, chưa có loại kho con, cha không phải kho cấp 0 / 1): giữ luật cũ, không phải
      kho gom và không mang loại hệ thống. Script chuyển dữ liệu chạy xong thì nhánh này không còn dòng nào.
    `parent_level` là cấp của kho cha (`None` khi không có cha).
    """
    level = int(warehouse.level if warehouse.level is not None else WarehouseLevel.SUB)
    system_type = int(warehouse.warehouse_type or 0) in NON_PURCHASING_WAREHOUSE_TYPES
    if level == int(WarehouseLevel.SITE):
        return not system_type
    if level != int(WarehouseLevel.SUB):
        return False
    real_sub = int(warehouse.sub_kind or 0) != int(SubWarehouseKind.NONE) or parent_level in (int(WarehouseLevel.TOTAL),
                                                                                                int(WarehouseLevel.SITE))
    return not real_sub and not warehouse.is_group and not system_type


def list_site_names(db: Session, warehouse_ids) -> dict[int, str]:
    """Tên kho vật lý chứa mỗi kho con. Không có khi kho là kho vật lý, kho tổng, kho cũ chưa xếp (không cha) hoặc kho con của kho
    hệ thống (Đang vận chuyển, Kho cảng: tên kho con đã đủ nghĩa). MỘT hàm cho màn danh sách phiếu và mọi câu báo (bản rà vòng 3
    N11)."""
    from app.core.stock_codes import SYSTEM_SITE_TYPES

    ids = {i for i in warehouse_ids if i}
    if not ids:
        return {}
    subs = db.query(Warehouse.id, Warehouse.parent_id).filter(
        Warehouse.id.in_(ids), Warehouse.level == int(WarehouseLevel.SUB), Warehouse.parent_id.isnot(None)).all()
    if not subs:
        return {}
    parents = {i: (name, int(wtype or 0)) for i, name, wtype in db.query(Warehouse.id, Warehouse.name, Warehouse.warehouse_type)
               .filter(Warehouse.id.in_({p for _, p in subs}), Warehouse.level == int(WarehouseLevel.SITE)).all()}
    return {i: parents[p][0] for i, p in subs if p in parents and parents[p][1] not in SYSTEM_SITE_TYPES}


def warehouse_labels(db: Session, warehouse_ids) -> dict[int, str]:
    """Tên kho dùng trong câu báo (L7 chạy thử 14/12): kho con của kho vật lý ghi *Kho vật lý › Kho con* (*Kho Lab Dego › Hủy*), vì
    một công ty có hàng chục kho con cùng tên Hủy, Lỗi. Ngăn Dùng được của kho vật lý thường ghi **tên kho vật lý** (*Dego Cần
    Thơ*, plan 261216 rút gọn kho con mục 3.4): người dùng gọi đó là tồn của kho. Kho khác giữ tên (luật ở `list_site_names`)."""
    from app.core.stock_codes import SubWarehouseKind

    ids = {i for i in warehouse_ids if i}
    if not ids:
        return {}
    sites = list_site_names(db, ids)
    out = {}
    for wid, name, kind in db.query(Warehouse.id, Warehouse.name, Warehouse.sub_kind).filter(Warehouse.id.in_(ids)).all():
        if wid not in sites:
            out[wid] = name
        elif int(kind or 0) == int(SubWarehouseKind.USABLE):
            out[wid] = sites[wid]
        else:
            out[wid] = f"{sites[wid]} › {name}"
    return out


def warehouse_label(db: Session, warehouse) -> str:
    """Tên một kho cho câu báo, theo `warehouse_labels`."""
    if warehouse is None:
        return ""
    return warehouse_labels(db, [warehouse.id]).get(warehouse.id, warehouse.name)


def get_descendant_ids(db: Session, warehouse_id: int) -> list[int]:
    """Id của kho đó và mọi kho con bên dưới (mọi tầng). Báo cáo tồn lọc theo kho tổng dùng hàm này."""
    rows = db.query(Warehouse.id, Warehouse.parent_id).all()
    children: dict[int, list[int]] = {}
    for wid, parent_id in rows:
        if parent_id is not None:
            children.setdefault(parent_id, []).append(wid)
    result, queue, seen = [], [warehouse_id], set()
    while queue:
        current = queue.pop()
        if current in seen:      # dữ liệu hỏng có vòng lặp cũng không lặp vô hạn
            continue
        seen.add(current)
        result.append(current)
        queue.extend(children.get(current, []))
    return result


def enrich_warehouse_rows(db: Session, rows: list[dict]) -> None:
    """Gắn nhãn loại kho và tên công ty, nơi gia công, kho tổng vào các dòng trả ra (một truy vấn cho mỗi loại)."""
    from app.core.stock_codes import WAREHOUSE_TYPE_LABELS

    type_labels = {int(k): v for k, v in WAREHOUSE_TYPE_LABELS.items()}
    company_ids = {r["company_id"] for r in rows if r.get("company_id")}
    supplier_ids = {r["supplier_id"] for r in rows if r.get("supplier_id")}
    parent_ids = {r["parent_id"] for r in rows if r.get("parent_id")}
    companies = (dict(db.query(Company.id, Company.name).filter(Company.id.in_(company_ids)).all()) if company_ids else {})
    suppliers = (dict(db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_(supplier_ids)).all()) if supplier_ids else {})
    parent_rows = (db.query(Warehouse.id, Warehouse.name, Warehouse.level).filter(Warehouse.id.in_(parent_ids)).all()
                   if parent_ids else [])
    parents = {pid: name for pid, name, _ in parent_rows}
    parent_levels = {pid: level for pid, _, level in parent_rows}
    for r in rows:
        r["warehouse_type_label"] = type_labels.get(int(r.get("warehouse_type") or 0), "")
        r["company_name"] = companies.get(r.get("company_id"), "")
        r["supplier_name"] = suppliers.get(r.get("supplier_id"), "")
        r["parent_name"] = parents.get(r.get("parent_id"), "")
        #  N2 / N3: ô chọn kho của YCMH, ĐMH chỉ lấy dòng có cờ này; nhãn của dòng cũ vẫn tra trên cả danh sách.
        probe = Warehouse(level=r.get("level"), sub_kind=r.get("sub_kind"), is_group=r.get("is_group"),
                          warehouse_type=r.get("warehouse_type"))
        r["purchasable"] = is_purchasing_warehouse(probe, parent_levels.get(r.get("parent_id")))


@event.listens_for(Session, "before_flush")
def guard_warehouse_deactivation(session: Session, flush_context, instances) -> None:
    """Chốt ở tầng lưu: kho còn hàng hoặc còn phiếu nháp trên sổ kho sản xuất thì không ngưng dùng được, bất kể đường nào ghi.

    Màn (PATCH) đã kiểm ở `validate_warehouse`; chốt này chặn các đường đi vòng như nhập CSV danh mục kho của bản giao diện cũ
    (đường đó không gọi `before_update`, lượt rà 11/12/2026). Phiên không sửa kho nào thì thoát ngay.
    """
    for obj in session.dirty:
        if not isinstance(obj, Warehouse):
            continue
        history = inspect(obj).attrs.is_active.history
        if not history.has_changes() or obj.is_active or True not in (history.deleted or ()):
            continue
        with session.no_autoflush:
            if has_stock_on_hand(session, obj.id):
                raise HTTPException(400, f"Kho \"{obj.name}\" còn hàng trên sổ kho sản xuất nên chưa ngưng dùng được")
            if has_draft_docs(session, obj.id):
                raise HTTPException(400, f"Kho \"{obj.name}\" còn phiếu kho nháp; xác nhận hoặc xóa trước khi ngưng dùng")


# ── Thủ kho được giao kho nào (bao-CR-810, `doc/erp/kho/chuc-nang/03-...md` mục 4.1) ───────────────────

def keeper_warehouses(user_id: int):
    """MỘT định nghĩa *kho mình* (bản rà cụm b lượt 2 N3, A1 chốt): câu SQL đệ quy ra các dòng (`keeper_id`, `warehouse_id`,
    `company_id`): kho của từng dòng gán (dòng ở kho con đã xếp tính lên kho vật lý cha) cùng MỌI kho con, hết cây; `company_id`
    của dòng gán (trống là mọi công ty). Điều kiện phạm vi (`keeper_scope_cond`) và hàm Python (`get_keeper_scopes`) cùng đọc câu
    này. Bỏ luật cũ cộng kho lỗi cùng kho tổng theo cờ `is_defect`: kho con Lỗi nay là kho con của chính kho vật lý."""
    from sqlalchemy import and_, case, select
    from sqlalchemy.orm import aliased

    from .model import WarehouseKeeper

    keeper, row, parent, child = aliased(WarehouseKeeper), aliased(Warehouse), aliased(Warehouse), aliased(Warehouse)
    root_id = case((and_(row.level == int(WarehouseLevel.SUB), parent.level == int(WarehouseLevel.SITE)), parent.id),
                   else_=row.id)
    tree = (select(keeper.id.label("keeper_id"), root_id.label("warehouse_id"), keeper.company_id.label("company_id"))
            .select_from(keeper).join(row, row.id == keeper.warehouse_id).outerjoin(parent, parent.id == row.parent_id)
            .where(keeper.user_id == user_id).cte(recursive=True))
    #  UNION (không ALL): cây kho lỡ có vòng thì câu vẫn dừng.
    return tree.union(select(tree.c.keeper_id, child.id, tree.c.company_id).join(child, child.parent_id == tree.c.warehouse_id))


_KEEPER_CACHE = "keeper_scopes"


def get_keeper_scopes(db: Session, user_id: int) -> list[tuple[frozenset[int], int | None]]:
    """Mỗi dòng gán của thủ kho: (các id kho mình theo dòng đó, công ty của dòng hoặc None là mọi công ty). Đọc `keeper_warehouses`.

    Bản rà cụm b lượt 4 N5: nhớ theo người trong `db.info` của phiên, một lần đọc cho cả yêu cầu; quên khi giao dịch kết thúc
    (commit, rollback) hoặc khi phiên ghi dòng gán thủ kho / kho (`_forget_keeper_scopes`).
    """
    from sqlalchemy import select

    cache = db.info.setdefault(_KEEPER_CACHE, {})
    if user_id in cache:
        return list(cache[user_id])
    mine = keeper_warehouses(user_id)
    groups: dict[int, tuple[set[int], int | None]] = {}
    for keeper_id, warehouse_id, company_id in db.execute(select(mine.c.keeper_id, mine.c.warehouse_id, mine.c.company_id)):
        groups.setdefault(keeper_id, (set(), company_id))[0].add(warehouse_id)
    cache[user_id] = [(frozenset(ids), company_id) for _, (ids, company_id) in sorted(groups.items())]
    return list(cache[user_id])


@event.listens_for(Session, "after_commit")
@event.listens_for(Session, "after_rollback")
@event.listens_for(Session, "after_soft_rollback")
def _forget_keeper_scopes_on_end(session, *_args) -> None:
    session.info.pop(_KEEPER_CACHE, None)


@event.listens_for(Session, "after_flush")
def _forget_keeper_scopes(session, _ctx) -> None:
    """Phiên vừa ghi dòng gán thủ kho hoặc kho (đổi cha, thêm kho con): *kho mình* có thể đổi, đọc lại ở lần sau."""
    from .model import WarehouseKeeper

    if _KEEPER_CACHE in session.info and any(isinstance(o, (WarehouseKeeper, Warehouse))
                                             for o in (*session.new, *session.dirty, *session.deleted)):
        session.info.pop(_KEEPER_CACHE, None)


def get_keeper_warehouse_ids(db: Session, user_id: int, company_id: int | None = None) -> set[int]:
    """*Kho mình* của thủ kho: kho vật lý được gán (dòng gán ở kho con tính lên kho vật lý cha) cùng mọi kho con.

    `company_id` có giá trị thì chỉ tính dòng gán khớp công ty đó (dòng trống công ty khớp mọi công ty; đơn `company_id = 0`
    chỉ khớp dòng trống công ty).
    """
    out: set[int] = set()
    for ids, row_company in get_keeper_scopes(db, user_id):
        if company_id is None or row_company is None or (company_id and row_company == company_id):
            out |= ids
    return out


NO_KEEPER_MESSAGE = "Chưa được giao kho nào"
#  Phạm vi mà `core/scoping._role_scope_cond` tính như *của mình* với `stock` / `stock_doc` (hai khóa chưa có phân bổ).
OWN_LIKE_SCOPES = frozenset({"own", "assigned", "proc"})
#  Cột kho của một dòng: kho đi, kho nhận, kho đến thật của phiếu gửi qua Đang vận chuyển (`stock/transit_service.py`).
KEEPER_WAREHOUSE_COLUMNS = ("warehouse_id", "to_warehouse_id", "dest_warehouse_id")


def keeper_scope_cond(model, user_id: int, *, include_created: bool = False, db: Session | None = None):
    """Điều kiện SQL phạm vi *của mình* cho `stock` / `stock_doc` (bao-CR-810 cụm b, D13 / G5, A1 chốt 14/12).

    Dòng có một cột kho (`KEEPER_WAREHOUSE_COLUMNS` bảng có) thuộc *kho mình* (`keeper_warehouses`) khớp công ty của dòng gán (trống
    là mọi công ty). `include_created`: cộng thêm dòng chính người đó lập (`created_by`). Chưa được giao kho thì chỉ còn phần
    `include_created`, hoặc không thấy gì; KHÔNG lùi về phạm vi công ty. Bảng không có cột kho: không thấy gì.

    Có `db` (đường thường, lượt 4 N2 hiệu năng): đọc danh sách id kho mình MỘT lần (tập nhỏ) rồi lọc `cột IN (...)` từng cột, để
    MySQL dùng chỉ mục của cột kho; không có `db` thì nhúng câu đệ quy (cùng nghĩa, chậm hơn trên bảng lớn).
    """
    from sqlalchemy import and_, false, literal, select, true

    parts = []
    if include_created and hasattr(model, "created_by"):
        parts.append(model.created_by == user_id)
    columns = [getattr(model, name) for name in KEEPER_WAREHOUSE_COLUMNS if hasattr(model, name)]
    if columns and db is not None:
        by_company: dict[int | None, set[int]] = {}
        for ids, company_id in get_keeper_scopes(db, user_id):
            by_company.setdefault(company_id, set()).update(ids)
        for company_id, ids in sorted(by_company.items(), key=lambda kv: (kv[0] is not None, kv[0] or 0)):
            company_ok = true() if company_id is None or not hasattr(model, "company_id") else model.company_id == company_id
            parts.append(and_(company_ok, or_(*(col.in_(sorted(ids)) for col in columns))))
    elif columns:
        mine = keeper_warehouses(user_id)
        company_ok = or_(mine.c.company_id.is_(None), mine.c.company_id == model.company_id) \
            if hasattr(model, "company_id") else literal(True)
        parts.append(select(literal(1)).select_from(mine).where(mine.c.warehouse_id.in_(columns), company_ok).exists())
    return or_(*parts) if parts else false()


def keeper_scope_message(db: Session, user, profile: dict, entity: str) -> str | None:
    """Câu báo cho màn tồn khi mọi grant đọc `entity` của người xem đều tính như *của mình* (`OWN_LIKE_SCOPES`) mà chưa được
    giao kho nào."""
    from .model import WarehouseKeeper

    scopes = [g["perms"][entity].get("scope", "all") for g in profile.get("grants", [])
              if (g["perms"].get(entity) or {}).get("read")]
    if not scopes or any(s not in OWN_LIKE_SCOPES for s in scopes):
        return None             # có grant rộng hơn (công ty, tất cả...): không báo
    has_row = db.query(WarehouseKeeper.id).filter(WarehouseKeeper.user_id == user.id).first() is not None
    return None if has_row else NO_KEEPER_MESSAGE


def before_delete_warehouse(db: Session, obj: Warehouse) -> None:
    """Xóa kho thì xóa tường minh các dòng gán thủ kho, phân loại hàng nhận trước (hai bảng không khai vào `reference_guard`)."""
    from .model import WarehouseItemGroup, WarehouseKeeper

    ensure_not_system(obj, db)
    for row in db.query(WarehouseItemGroup).filter(WarehouseItemGroup.warehouse_id == obj.id).all():
        db.delete(row)

    for row in db.query(WarehouseKeeper).filter(WarehouseKeeper.warehouse_id == obj.id).all():
        db.delete(row)
    db.flush()

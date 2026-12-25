"""Tạo, sửa kho vật lý và kho con theo mô hình ba cấp (bao-CR-810 phần A, màn 4 của plan).

Luật: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md` mục 2.
- Kho vật lý (cấp 1) trỏ Kho tổng; kho con (cấp 2) trỏ kho vật lý. Không có ô chọn kho cha.
- Tạo kho vật lý mà không gửi danh sách kho con thì máy tạo theo mẫu của loại địa điểm (mục 2.4).
- Kho con chép công ty, nơi gia công, loại địa điểm của kho vật lý (N3); kho vật lý đổi công ty thì kho con đổi theo, nhưng công ty
  khóa khi đã có kho con có phiếu.
- Mã và loại kho con khóa sau khi có phiếu (N4); kho con chưa có phiếu thì xóa được, có rồi chỉ ngừng dùng.
- Kho tổng, Đang vận chuyển, Kho cảng do migration `stock815` tạo: không sửa, không xóa ở đây.
- Plan 261216 rút gọn kho con: mỗi kho vật lý đúng MỘT ngăn Dùng được đang dùng (máy luôn tạo, màn không hiện). Không thêm ngăn
  Dùng được thứ hai, không đổi loại sang Dùng được, không bật lại ngăn Dùng được đã tắt khi kho đã có ngăn đang dùng; không tắt,
  không xóa, không đổi loại ngăn Dùng được đang dùng. Phân loại hàng của kho con (`item_group_ids`) API còn nhận nhưng bỏ qua (bảng
  giữ tới CR dọn).
Nơi gọi tự commit.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.code_format import to_plain_code
from app.core.stock_codes import (SUB_CODE_SUFFIX, SUB_TEMPLATES, USER_SITE_TYPES, SubWarehouseKind, WarehouseLevel,
                                  WarehouseType)
from app.modules.catalog.model import ItemGroup, Warehouse, WarehouseItemGroup
from app.modules.catalog.warehouse_rules import has_draft_docs, has_ledger_rows, has_stock_docs, has_stock_on_hand
from app.modules.company.model import Company
from app.modules.supplier.model import Supplier

from .warehouse_tree import mirror_legacy_flags, site_kind, usable_sub_of

SITE_FIELDS = ("name", "company_id", "supplier_id", "misa_code", "alias", "is_active", "address", "ward", "province",
               "contact_name", "contact_phone", "contact_email", "receiving_hours", "note")
_USER_SITE_TYPES = {int(t) for t in USER_SITE_TYPES}


def _total(db: Session) -> Warehouse:
    total = db.query(Warehouse).filter(Warehouse.level == int(WarehouseLevel.TOTAL)).order_by(Warehouse.id).first()
    if total is None:
        raise HTTPException(500, "Chưa có dòng Kho tổng: chạy migration stock815")
    return total


def _code_taken(db: Session, code: str, exclude_id: int | None = None) -> bool:
    query = db.query(Warehouse.id).filter(Warehouse.code == code)
    if exclude_id is not None:
        query = query.filter(Warehouse.id != exclude_id)
    return query.first() is not None


def _ensure_free_code(db: Session, code: str, exclude_id: int | None = None) -> None:
    if _code_taken(db, code, exclude_id):
        raise HTTPException(409, f"Mã kho {code} đã có")


def suggest_sub_code(db: Session, site: Warehouse, kind: int, taken: set[str] | None = None) -> str:
    """Mã gợi ý: mã kho vật lý + hậu tố theo loại (`Q`, `L`, `H`, `G`); Dùng được đánh số 1, 2, ... Tránh mã đã có."""
    taken = taken if taken is not None else set()
    base = to_plain_code(site.code or "")[:22] or "KHO"
    suffix = SUB_CODE_SUFFIX.get(SubWarehouseKind(int(kind)), "")
    candidates = [base + suffix] if suffix else []
    candidates += [f"{base}{suffix}{n}" for n in range(1, 100)]
    for code in candidates:
        if len(code) <= 25 and code not in taken and not _code_taken(db, code):
            return code
    raise HTTPException(400, f"Không gợi ý được mã ngăn cho {site.code}; nhập mã")


def _check_refs(db: Session, values: dict) -> None:
    if values.get("company_id") is not None and not db.query(Company.id).filter(Company.id == values["company_id"]).first():
        raise HTTPException(400, "Công ty không tồn tại")
    if values.get("supplier_id") is not None and not db.query(Supplier.id).filter(Supplier.id == values["supplier_id"]).first():
        raise HTTPException(400, "Nơi gia công (nhà cung cấp) không tồn tại")


def _check_item_groups(db: Session, ids: list[int]) -> list[int]:
    ids = sorted(set(ids or []))
    if not ids:
        return []
    found = {i for (i,) in db.query(ItemGroup.id).filter(ItemGroup.id.in_(ids)).all()}
    missing = [i for i in ids if i not in found]
    if missing:
        raise HTTPException(400, f"Phân loại hàng không tồn tại: {', '.join(map(str, missing))}")
    return ids


def set_item_groups(db: Session, sub: Warehouse, ids: list[int], actor_id: int) -> None:
    """Thay cả bộ phân loại hàng kho con nhận (M1)."""
    ids = _check_item_groups(db, ids)
    current = {row.item_group_id: row for row in db.query(WarehouseItemGroup).filter(WarehouseItemGroup.warehouse_id == sub.id)}
    for group_id, row in current.items():
        if group_id not in ids:
            db.delete(row)
    for group_id in ids:
        if group_id not in current:
            db.add(WarehouseItemGroup(warehouse_id=sub.id, item_group_id=group_id, created_by=actor_id, updated_by=actor_id))


def _site_phrase(site: Warehouse) -> str:
    name = site.name or site.code or ""
    return name if name.casefold().startswith("kho") else f"Kho {name}"


def second_usable_message(site: Warehouse) -> str:
    """Câu chặn ngăn Dùng được thứ hai (plan 261216 rút gọn kho con mục 3.4)."""
    return (f"{_site_phrase(site)} đã có chỗ hàng dùng được; hàng mọi loại mã nằm chung, phân biệt bằng Loại mã của mã "
            "hàng")


def keep_usable_message(site: Warehouse) -> str:
    """Câu chặn tắt, xóa, đổi loại ngăn Dùng được đang dùng."""
    return (f"Không tắt, xóa hay đổi loại được chỗ hàng dùng được của {_site_phrase(site)}: tồn dùng được của kho nằm ở "
            "đây")


def _is_usable(kind) -> bool:
    return int(kind or 0) == int(SubWarehouseKind.USABLE)


def _ensure_no_other_usable(db: Session, site: Warehouse, sub_id: int | None = None) -> None:
    current = usable_sub_of(db, site.id)
    if current is not None and current.id != sub_id:
        raise HTTPException(400, second_usable_message(site))


def _is_live_usable(db: Session, sub: Warehouse) -> bool:
    """Kho con này là ngăn Dùng được đang dùng (ngăn giữ tồn) của kho vật lý."""
    if not sub.is_active or not _is_usable(sub.sub_kind):
        return False
    current = usable_sub_of(db, sub.parent_id) if sub.parent_id else None
    return current is not None and current.id == sub.id


def _inherit(site: Warehouse, sub: Warehouse) -> None:
    """Kho con chép công ty, nơi gia công, loại địa điểm của kho vật lý (N3; cột loại để mã cũ còn đọc theo kho)."""
    sub.company_id = site.company_id
    sub.supplier_id = site.supplier_id
    sub.warehouse_type = site.warehouse_type


def _new_sub(db: Session, site: Warehouse, *, code: str, name: str, kind: int, sort_order: int, actor_id: int,
             misa_code: str = "", alias: str = "") -> Warehouse:
    sub = Warehouse(code=code, name=name, address="", is_active=True, level=int(WarehouseLevel.SUB), sub_kind=int(kind),
                    parent_id=site.id, sort_order=sort_order, uses_stock_ledger=True, misa_code=misa_code, alias=alias,
                    created_by=actor_id, updated_by=actor_id)
    _inherit(site, sub)
    mirror_legacy_flags(sub)
    db.add(sub)
    db.flush()
    return sub


def create_site(db: Session, data: dict, actor_id: int) -> Warehouse:
    values = dict(data)
    subs = values.pop("subs", None)
    wtype = int(values.get("warehouse_type") or 0)
    if wtype not in _USER_SITE_TYPES:
        raise HTTPException(400, "Loại địa điểm phải là Nhà máy, Nơi gia công hoặc Thương mại")
    if wtype == int(WarehouseType.PROCESSOR) and not values.get("supplier_id"):
        raise HTTPException(400, "Kho tại nơi gia công phải chọn nơi gia công")
    _check_refs(db, values)
    _ensure_free_code(db, values["code"])
    site = Warehouse(**values, level=int(WarehouseLevel.SITE), sub_kind=int(SubWarehouseKind.NONE), parent_id=_total(db).id,
                     is_active=True, sort_order=0, created_by=actor_id, updated_by=actor_id)
    mirror_legacy_flags(site)
    db.add(site)
    db.flush()
    if subs is None or len(subs) == 0:
        subs = [{"code": "", "name": name, "sub_kind": int(kind), "sort_order": i + 1, "item_group_ids": []}
                for i, (name, kind) in enumerate(SUB_TEMPLATES.get(wtype, ()))]
    #  Gói gửi thứ tự trống hay 0 thì giữ thứ tự trong danh sách (i + 1), để kho con không bị xếp lại theo mã.
    subs = [{**item, "sort_order": int(item.get("sort_order") or 0) or i + 1} for i, item in enumerate(subs)]
    usable_count = sum(1 for item in subs if _is_usable(item["sub_kind"]))
    if usable_count > 1:
        raise HTTPException(400, second_usable_message(site))
    if usable_count == 0:
        #  Màn không còn hiện ngăn Dùng được: gói gửi thiếu thì máy thêm, đứng đầu.
        from app.core.stock_codes import USABLE_SUB_NAME

        first = min((item["sort_order"] for item in subs), default=1)
        subs.insert(0, {"code": "", "name": USABLE_SUB_NAME, "sub_kind": int(SubWarehouseKind.USABLE),
                        "sort_order": max(first - 1, 0), "item_group_ids": []})
    taken: set[str] = set()
    for i, item in enumerate(subs):
        code = item.get("code") or suggest_sub_code(db, site, item["sub_kind"], taken)
        if code in taken:
            raise HTTPException(409, f"Mã ngăn {code} bị trùng trong danh sách")
        _ensure_free_code(db, code)
        taken.add(code)
        _new_sub(db, site, code=code, name=item["name"], kind=item["sub_kind"], sort_order=item["sort_order"], actor_id=actor_id)
    db.flush()
    return site


def load_site(db: Session, site_id: int) -> Warehouse:
    site = db.get(Warehouse, site_id)
    if site is None or int(site.level or 0) != int(WarehouseLevel.SITE):
        raise HTTPException(404, "Không thấy kho vật lý")
    return site


def load_sub(db: Session, sub_id: int) -> Warehouse:
    sub = db.get(Warehouse, sub_id)
    if sub is None or int(sub.level or 0) != int(WarehouseLevel.SUB):
        raise HTTPException(404, "Không thấy ngăn")
    parent = db.get(Warehouse, sub.parent_id) if sub.parent_id else None
    if parent is None or int(parent.level or 0) != int(WarehouseLevel.SITE):
        raise HTTPException(400, "Ngăn này chưa xếp vào kho vật lý nào (kho cũ chờ chuyển dữ liệu)")
    return sub


def ensure_editable_site(site: Warehouse) -> None:
    if site_kind(site) in ("transit", "port"):
        raise HTTPException(400, "Kho hệ thống do máy tạo: không sửa, không xóa")


def sub_used(db: Session, sub_id: int) -> bool:
    """Kho con đã có phiếu (nháp hoặc đã xác nhận) hoặc dòng sổ: khóa mã, loại; không xóa."""
    return has_stock_docs(db, sub_id) or has_ledger_rows(db, sub_id)


def update_site(db: Session, site: Warehouse, values: dict, actor_id: int) -> Warehouse:
    ensure_editable_site(site)
    values = {k: v for k, v in values.items() if k in SITE_FIELDS}
    _check_refs(db, values)
    subs = db.query(Warehouse).filter(Warehouse.parent_id == site.id).all()
    changes_owner = any(k in values and values[k] != getattr(site, k) for k in ("company_id", "supplier_id"))
    #  N3 (A1 chốt 25/12): kho đang trống công ty thì gắn lần đầu được dù ngăn đã có phiếu (tồn, sổ mang công ty của phiếu nên
    #  không con số nào đổi). Đổi sang công ty khác hoặc bỏ về trống khi ngăn đã có phiếu / dòng sổ thì chặn.
    if ("company_id" in values and values["company_id"] != site.company_id and site.company_id
            and any(sub_used(db, s.id) for s in subs)):
        raise HTTPException(400, "Ngăn đã có phiếu nên không đổi hay bỏ công ty của kho vật lý được")
    if int(site.warehouse_type or 0) == int(WarehouseType.PROCESSOR) and "supplier_id" in values and not values["supplier_id"]:
        raise HTTPException(400, "Kho tại nơi gia công phải chọn nơi gia công")
    if values.get("is_active") is False and site.is_active:
        for sub in subs:
            if has_stock_on_hand(db, sub.id):
                raise HTTPException(400, f"Ngăn {sub.code} còn hàng nên chưa ngưng dùng kho vật lý được")
            if has_draft_docs(db, sub.id):
                raise HTTPException(400, f"Ngăn {sub.code} còn phiếu nháp; xác nhận hoặc xóa trước khi ngưng dùng")
    for key, value in values.items():
        if value is None and key in ("name", "is_active"):   # G2: cột bắt buộc, `null` gửi lên là bỏ qua
            continue
        setattr(site, key, "" if value is None and key not in ("company_id", "supplier_id") else value)
    site.updated_by = actor_id
    if changes_owner:
        for sub in subs:
            _inherit(site, sub)
            sub.updated_by = actor_id
    if values.get("is_active") is False:
        for sub in subs:
            sub.is_active = False
    db.flush()
    return site


def create_sub(db: Session, site: Warehouse, data: dict, actor_id: int) -> Warehouse:
    ensure_editable_site(site)
    if _is_usable(data.get("sub_kind")):
        _ensure_no_other_usable(db, site)
    code = data.get("code") or suggest_sub_code(db, site, data["sub_kind"])
    _ensure_free_code(db, code)
    order = data.get("sort_order")
    if order is None:
        last = max((int(s.sort_order or 0) for s in db.query(Warehouse).filter(Warehouse.parent_id == site.id)), default=0)
        order = last + 1
    sub = _new_sub(db, site, code=code, name=data["name"], kind=data["sub_kind"], sort_order=order, actor_id=actor_id,
                   misa_code=data.get("misa_code") or "", alias=data.get("alias") or "")
    db.flush()
    return sub


def update_sub(db: Session, sub: Warehouse, values: dict, actor_id: int) -> Warehouse:
    site = db.get(Warehouse, sub.parent_id)
    ensure_editable_site(site)
    values = dict(values)
    values.pop("item_group_ids", None)        # bảng phân loại hàng của kho con không ghi nữa (plan 261216 rút gọn kho con)
    used = sub_used(db, sub.id)
    new_kind = values.get("sub_kind")
    kind_changes = new_kind is not None and int(new_kind) != int(sub.sub_kind or 0)
    live_usable = _is_live_usable(db, sub)
    if live_usable and (values.get("is_active") is False or kind_changes):
        raise HTTPException(400, keep_usable_message(site))
    becomes_usable = _is_usable(new_kind) if kind_changes else _is_usable(sub.sub_kind)
    turns_on = values.get("is_active") is True and not sub.is_active
    if becomes_usable and not live_usable and (kind_changes or turns_on) and (sub.is_active or turns_on):
        _ensure_no_other_usable(db, site, sub.id)
    if "code" in values and values["code"] is not None and values["code"] != sub.code:
        if used:
            raise HTTPException(400, "Ngăn đã có phiếu nên không đổi mã được")
        _ensure_free_code(db, values["code"], sub.id)
    if "sub_kind" in values and values["sub_kind"] is not None and int(values["sub_kind"]) != int(sub.sub_kind or 0):
        if used:
            raise HTTPException(400, "Ngăn đã có phiếu nên không đổi loại được; tạo ngăn mới rồi chuyển hàng bằng phiếu")
    if values.get("is_active") is False and sub.is_active:
        if has_stock_on_hand(db, sub.id):
            raise HTTPException(400, "Ngăn còn hàng nên chưa ngưng dùng được")
        if has_draft_docs(db, sub.id):
            raise HTTPException(400, "Ngăn còn phiếu kho nháp; xác nhận hoặc xóa phiếu nháp trước khi ngưng dùng")
    for key in ("code", "name", "sub_kind", "sort_order", "is_active", "misa_code", "alias"):
        if key in values and values[key] is not None:
            setattr(sub, key, values[key])
    mirror_legacy_flags(sub)
    sub.updated_by = actor_id
    db.flush()
    return sub


def delete_sub(db: Session, sub: Warehouse) -> None:
    site = db.get(Warehouse, sub.parent_id)
    ensure_editable_site(site)
    if _is_live_usable(db, sub):
        raise HTTPException(400, keep_usable_message(site))
    if sub_used(db, sub.id) or has_stock_on_hand(db, sub.id):
        raise HTTPException(400, "Ngăn đã có phiếu nên không xóa được; chỉ ngừng dùng")
    from app.core import reference_guard as rg
    from app.modules.catalog.warehouse_rules import before_delete_warehouse

    rg.ensure_deletable(db, "warehouse", sub)
    before_delete_warehouse(db, sub)    # xóa luôn dòng gán thủ kho, phân loại hàng nhận
    db.delete(sub)
    db.flush()

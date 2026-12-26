"""Bộ đồng bộ `before_flush` của `tab_product` (duoc-CR-809, tệp 01 mục 4.1 và luật 1 đến 3).

Cài bằng sự kiện ORM nên đúng với cả tám đường ghi mã (PATCH, CSV, Excel, tự tạo từ đơn, seed, ba script): không đường nào
phải nhớ tự gọi. Gắn ở `core/database.py` NGAY TRƯỚC `install_change_tracker()` để nhật ký thay đổi thấy cả cột do bộ này
suy ra (bộ nghe chạy theo thứ tự đăng ký).

Việc làm (theo thứ tự):
1. Đổi tên phân loại `NL`: chặn (`catalog/item_group_rules.py`).
2. Đổi tên đơn vị / phân loại: lan chữ xuống cột chữ của mọi mã đang trỏ tới id đó.
3. Với mỗi mã mới hoặc đã sửa: chặn đổi `code`; `biz_status` <-> `is_active`; `item_group_id` <-> `item_group`;
   `stock_unit_id` <-> `unit` (kèm chặn đổi đơn vị tồn khi đã có tồn / biến động kho); `brand_id` phải có thật;
   `item_role` thuộc bộ mã và phân loại NL thì ép 2 (mã mới: cả họ `NL ...`, bao-CR-810); dựng lại `search_text`.

Hiệu năng: bộ nghe chạy ở MỌI flush của cả hệ, nên thoát ngay khi phiên không có `Product`, `Unit`, `ItemGroup`;
bảng tra tên -> id để trong `session.info` (dựng một lần cho cả lô nhập Excel, bỏ khi commit / rollback).
Phiên đang có đơn vị / phân loại thay đổi thì dùng bảng tra tạm, không lưu.

Lỗi nghiệp vụ ném `HTTPException(400)`: đường HTTP trả 400, nhập Excel bắt thành lỗi từng dòng, script / Celery thấy ngoại lệ.
Chỉ import model ở đầu tệp; mô hình kho, `reference_guard` import trong thân hàm để khỏi vòng import.
"""
from dataclasses import dataclass, field
from typing import NamedTuple

from fastapi import HTTPException
from sqlalchemy import event, func, inspect, select
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import set_committed_value

from app.core.product_codes import ItemRole, ProductBizStatus
from app.modules.catalog.item_group_rules import check_item_group_rename, is_material_group_name, is_nl_group_name
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.catalog.name_key import normalize_name_key

from app.modules.legal_name.model import LegalName

from .barcode_rules import sync_product_barcode
from .legal_name_sync import propagate_legal_name_rename, sync_product_legal_name
from .model import Product, ProductBrand
from .search_text import build_product_search_text

LOOKUP_INFO_KEY = "product_sync_lookup"
_SEARCH_SOURCE_COLUMNS = ("name", "trade_name", "invoice_name", "hh_code", "hh_name", "barcode")
_VALID_ROLES = frozenset(int(r) for r in ItemRole)
_VALID_BIZ = frozenset(int(s) for s in ProductBizStatus)


@dataclass
class _Lookup:
    """Bảng tra khóa so -> (id, tên chuẩn); đơn vị theo tên, phân loại theo tên rồi theo mã."""

    units_by_key: dict[str, tuple[int, str]] = field(default_factory=dict)
    units_by_id: dict[int, str] = field(default_factory=dict)
    groups_by_key: dict[str, tuple[int, str]] = field(default_factory=dict)
    groups_by_code: dict[str, tuple[int, str]] = field(default_factory=dict)
    groups_by_id: dict[int, str] = field(default_factory=dict)

    def find_unit(self, text: str) -> tuple[int, str] | None:
        return self.units_by_key.get(normalize_name_key(text))

    def find_group(self, text: str) -> tuple[int, str] | None:
        key = normalize_name_key(text)
        return self.groups_by_key.get(key) or self.groups_by_code.get(key)


def _build_lookup(session: Session, renamed: dict) -> _Lookup:
    """Dựng từ DB; `renamed` = {(lớp, id): tên mới} của dòng đang đổi tên trong phiên (tên mới thắng)."""
    lk = _Lookup()
    #  Theo id: hai đơn vị cùng khóa so (*Thùng*, *Thung*) thì đơn vị có trước thắng, như nhau trên mọi CSDL (bao-CR-810).
    for uid, name in session.execute(select(Unit.id, Unit.name).order_by(Unit.id)):
        name = renamed.get((Unit, uid), name)
        lk.units_by_key.setdefault(normalize_name_key(name), (uid, name))
        lk.units_by_id[uid] = name
    for gid, name, code in session.execute(select(ItemGroup.id, ItemGroup.name, ItemGroup.code)):
        name = renamed.get((ItemGroup, gid), name)
        lk.groups_by_key.setdefault(normalize_name_key(name), (gid, name))
        if code:
            lk.groups_by_code.setdefault(normalize_name_key(code), (gid, name))
        lk.groups_by_id[gid] = name
    return lk


def _attr_history(obj, name: str):
    return inspect(obj).attrs[name].history


def _changed(obj, name: str) -> bool:
    return _attr_history(obj, name).has_changes()


def _previous(session: Session, obj, name: str):
    """Giá trị TRƯỚC khi sửa của cột `name`. Không đổi thì là giá trị hiện tại; đổi mà không còn giá trị cũ trong bộ nhớ
    (thuộc tính từng bị hết hạn sau commit) thì đọc DB."""
    hist = _attr_history(obj, name)
    if hist.deleted:
        return hist.deleted[0]
    if not hist.added:
        return getattr(obj, name)
    model = type(obj)
    return session.execute(select(getattr(model, name)).where(model.id == obj.id)).scalar()


def _has_stock_or_moves(session: Session, code: str, product_id: int | None = None) -> bool:
    """Có tồn hoặc biến động ở kho Thu mua cũ (theo mã) hay đã có dòng sổ ở sổ kho mới (theo id mã: dòng tồn, dòng sổ).
    Sổ kho mới là luật 20 của thiết kế Kho (bao-CR-810, bản rà tích hợp N1 ngày 16/12/2026). Phiếu nháp không tính: luật 4
    của Kho bắt phiếu lưu lại khi đơn vị đã đổi."""
    from app.modules.inventory.model import Inventory, InventoryMove
    for model in (Inventory, InventoryMove):
        if session.execute(select(model.id).where(model.product_code == code).limit(1)).first() is not None:
            return True
    if product_id is None:
        return False
    from app.modules.stock.model import StockBalance, StockLedger
    for model in (StockBalance, StockLedger):
        if session.execute(select(model.id).where(model.product_id == product_id).limit(1)).first() is not None:
            return True
    return False


def _rename_units_and_groups(session: Session, units: list, groups: list) -> dict:
    """Bước 1 và 2: chặn đổi tên NL, lan tên xuống mã. Trả {(lớp, id): tên mới} cho bảng tra tạm."""
    renamed: dict = {}
    for model, rows in ((ItemGroup, groups), (Unit, units)):
        for obj in rows:
            if obj.id is None or not _changed(obj, "name"):
                continue
            old, new = _previous(session, obj, "name"), obj.name
            if old == new:
                continue
            if model is ItemGroup:
                err = check_item_group_rename(old, new)
                if err:
                    raise HTTPException(400, err)
            renamed[(model, obj.id)] = new
            id_col, text_col = (("item_group_id", "item_group") if model is ItemGroup else ("stock_unit_id", "unit"))
            for prod in session.query(Product).filter(getattr(Product, id_col) == obj.id).all():
                setattr(prod, text_col, new)
    return renamed


def _sync_status(prod: Product, is_new: bool) -> None:
    biz = prod.biz_status
    if biz is not None and biz not in _VALID_BIZ:
        raise HTTPException(400, f"Trạng thái sử dụng không hợp lệ: {biz}")
    if is_new:
        if biz is None:
            biz = ProductBizStatus.STOPPED if prod.is_active is False else ProductBizStatus.IN_USE
            prod.biz_status = int(biz)
        prod.is_active = int(biz) != ProductBizStatus.STOPPED
        return
    if _changed(prod, "biz_status") and biz is not None:
        prod.is_active = int(biz) != ProductBizStatus.STOPPED          # biz_status thắng
    elif _changed(prod, "is_active"):
        if prod.is_active is False:
            prod.biz_status = int(ProductBizStatus.STOPPED)
        elif biz == ProductBizStatus.STOPPED:
            prod.biz_status = int(ProductBizStatus.IN_USE)             # true khi 1 hoặc 2: giữ nguyên


def _check_unit_change_allowed(session: Session, prod: Product, old_id, new_id) -> None:
    """Luật 3: đổi từ đơn vị này sang đơn vị khác (kể cả về trống) bị chặn khi mã đã có tồn hoặc biến động kho."""
    if old_id is None or new_id == old_id or not prod.code:
        return
    if _has_stock_or_moves(session, prod.code, prod.id):
        raise HTTPException(400, f"Mã {prod.code} đã có tồn hoặc biến động kho, không đổi được đơn vị tồn")
    from app.modules.product_supplier_code.unit_guard import count_open_pairs     # duoc-CR-815: hệ số của cặp tính theo đơn vị tồn

    open_pairs = count_open_pairs(session, prod.id)
    if open_pairs:
        raise HTTPException(400, f"Mã {prod.code} đang có {open_pairs} cặp mã nhà cung cấp quy đổi theo đơn vị tồn này; "
                                 "ngưng các cặp đó trước khi đổi đơn vị")


def _check_stock_flag_change_allowed(session: Session, prod: Product) -> None:
    """Luật 4 của Kho (bản rà tích hợp ngày 16/12/2026): mã còn tồn trong sổ kho thì không tắt *Có quản tồn kho* và không đổi
    sang loại *phí, dịch vụ* được. Nếu cho đổi, phần tồn còn lại không xuất, chuyển, kiểm kê hay điều chỉnh được nữa, vì luật 4
    chặn mọi phiếu của mã không vào sổ kho."""
    turned_off = _changed(prod, "is_stock_item") and prod.is_stock_item is False
    to_fee = (_changed(prod, "item_role") and prod.item_role is not None
              and int(prod.item_role) == int(ItemRole.FEE_SERVICE))
    if not (turned_off or to_fee) or prod.id is None:
        return
    from sqlalchemy import func

    from app.modules.stock.model import StockBalance

    left = session.execute(select(func.count(StockBalance.id)).where(StockBalance.product_id == prod.id,
                                                                    StockBalance.qty != 0)).scalar() or 0
    if left:
        what = "tắt ô Có quản tồn kho" if turned_off else "đổi sang loại phí, dịch vụ"
        raise HTTPException(400, f"Mã {prod.code} còn tồn ở {left} dòng sổ kho; xuất hoặc điều chỉnh hết tồn trước khi {what}")


class _Pair(NamedTuple):
    """Một cặp cột `<id>` <-> `<chữ>` của mã: đơn vị tồn hoặc phân loại."""

    id_col: str
    text_col: str
    by_id_attr: str      # tên dict id -> tên chuẩn trong `_Lookup`
    find_attr: str       # tên hàm tra chữ -> (id, tên chuẩn) trong `_Lookup`
    label: str
    guard_stock: bool    # luật 3: chặn đổi khi mã đã có tồn / biến động kho


_UNIT_PAIR = _Pair("stock_unit_id", "unit", "units_by_id", "find_unit", "đơn vị tính", True)
_GROUP_PAIR = _Pair("item_group_id", "item_group", "groups_by_id", "find_group", "phân loại", False)


def _sync_pair(session: Session, prod: Product, is_new: bool, lk_get, pair: _Pair) -> None:
    """Có id thì id thắng (chữ là tên chép); id gửi về trống thì xóa luôn chữ; chỉ chữ đổi thì tra id (tên, rồi mã),
    không khớp thì giữ chữ và để id trống."""
    new_id = getattr(prod, pair.id_col)
    text = getattr(prod, pair.text_col) or ""
    if is_new:
        by_id, by_text, old_id = new_id is not None, bool(text.strip()), None
        if not (by_id or by_text):
            return
    else:
        id_changed, text_changed = _changed(prod, pair.id_col), _changed(prod, pair.text_col)
        if not (id_changed or text_changed):
            return
        by_id = id_changed and new_id is not None
        by_text = text_changed and not by_id
        old_id = _previous(session, prod, pair.id_col)

    if by_id:
        lk = lk_get()
        if new_id not in getattr(lk, pair.by_id_attr):
            lk = lk_get(refresh=True)                                  # bảng tra có thể cũ (phiên khác vừa thêm)
        name = getattr(lk, pair.by_id_attr).get(new_id)
        if name is None:
            raise HTTPException(400, f"Không có {pair.label} với id {new_id}")
        result_id, result_text = new_id, name
    elif by_text and text.strip():
        hit = getattr(lk_get(), pair.find_attr)(text)
        result_id, result_text = hit if hit else (None, text)          # lạ: giữ chữ, id trống
    else:                                                              # id về trống tường minh, hoặc chữ về trống
        result_id, result_text = None, ""

    if pair.guard_stock:
        _check_unit_change_allowed(session, prod, old_id, result_id)
    if result_id != new_id:
        setattr(prod, pair.id_col, result_id)
    if result_text != text:
        setattr(prod, pair.text_col, result_text)


def _sync_one(session: Session, prod: Product, is_new: bool, lk_get) -> None:
    if not is_new and _changed(prod, "code"):
        old_code = _previous(session, prod, "code")
        if old_code != prod.code:
            raise HTTPException(400, "Không đổi được mã sản phẩm")
    _sync_status(prod, is_new)
    _sync_pair(session, prod, is_new, lk_get, _GROUP_PAIR)
    _sync_pair(session, prod, is_new, lk_get, _UNIT_PAIR)
    sync_product_legal_name(session, prod, is_new)                     # duoc-CR-812: id thắng, đổi id thì chép tên

    if is_new or _changed(prod, "barcode"):
        sync_product_barcode(session, prod)                            # duoc-CR-889

    if prod.brand_id is not None and (is_new or _changed(prod, "brand_id")):
        if session.get(ProductBrand, prod.brand_id) is None:
            raise HTTPException(400, f"Không có thương hiệu hàng hóa với id {prod.brand_id}")

    role = prod.item_role
    if role is not None and role not in _VALID_ROLES:
        raise HTTPException(400, f"Loại mã không hợp lệ: {role}")
    #  Phân loại NL thì loại mã 2. bao-CR-810: mã TẠO MỚI còn khớp cả họ *NL NK*, *NL Icare*...; mã cũ giữ luật đúng chữ NL
    #  (không lặng lẽ đổi loại của mã cũ khi có người sửa ô khác).
    in_material_group = is_nl_group_name(prod.item_group) or (is_new and is_material_group_name(prod.item_group))
    if in_material_group and role != ItemRole.MATERIAL:
        prod.item_role = int(ItemRole.MATERIAL)
    if not is_new:
        _check_stock_flag_change_allowed(session, prod)

    if is_new or any(_changed(prod, c) for c in _SEARCH_SOURCE_COLUMNS):
        prod.search_text = build_product_search_text(
            prod.code, prod.name, prod.trade_name, prod.invoice_name, prod.hh_code, prod.hh_name, prod.barcode)


def _before_flush(session: Session, flush_context, instances) -> None:
    products_new: list[Product] = []
    products_dirty: list[Product] = []
    units: list[Unit] = []
    groups: list[ItemGroup] = []
    legal_names: list[LegalName] = []
    lookup_dirty = False
    for obj in session.new:
        if isinstance(obj, Product):
            products_new.append(obj)
        elif isinstance(obj, (Unit, ItemGroup)):
            lookup_dirty = True
    for obj in session.dirty:
        if isinstance(obj, Product):
            products_dirty.append(obj)
        elif isinstance(obj, Unit):
            units.append(obj)
            lookup_dirty = True
        elif isinstance(obj, ItemGroup):
            groups.append(obj)
            lookup_dirty = True
        elif isinstance(obj, LegalName):
            legal_names.append(obj)
    for obj in session.deleted:
        if isinstance(obj, (Unit, ItemGroup)):
            lookup_dirty = True
    if not (products_new or products_dirty or lookup_dirty or legal_names):
        return                                                         # N1: flush không liên quan, không truy vấn gì

    with session.no_autoflush:
        renamed = _rename_units_and_groups(session, units, groups) if (units or groups) else {}
        if legal_names:
            propagate_legal_name_rename(session, legal_names)          # duoc-CR-812: đổi tên pháp lý lan xuống chữ của mã
        if lookup_dirty:
            session.info.pop(LOOKUP_INFO_KEY, None)
        if not (products_new or products_dirty or renamed):
            return

        local: dict = {}

        def lk_get(refresh: bool = False) -> _Lookup:
            if lookup_dirty:                                           # đang có đơn vị / phân loại đổi: bảng tra tạm
                if "lk" not in local or refresh:
                    local["lk"] = _build_lookup(session, renamed)
                return local["lk"]
            if refresh:
                session.info.pop(LOOKUP_INFO_KEY, None)
            lk = session.info.get(LOOKUP_INFO_KEY)
            if lk is None:
                lk = session.info[LOOKUP_INFO_KEY] = _build_lookup(session, {})
            return lk

        for prod in products_new:
            _sync_one(session, prod, True, lk_get)
        for prod in products_dirty:
            _sync_one(session, prod, False, lk_get)


def _after_flush(session: Session, flush_context) -> None:
    """Có đơn vị mới hoặc đơn vị đổi tên: nối id cho mã đang có chữ mà `stock_unit_id` trống (bao-CR-810, plan Kho
    `261224-don-vi-ton-theo-id` bản 0.3 mục 3 bước 4).

    `_before_flush` chỉ tra đơn vị đã có trong DB, nên hai đường để lại mã có chữ mà thiếu id: mã nhập với chữ chưa có trong danh
    mục rồi sau đó mới thêm đơn vị; mã và đơn vị tạo trong cùng một lần lưu. Kho đọc đơn vị tồn theo id, nên phải nối lại ở đây.
    Nối theo đúng khóa so của bảng tra (`normalize_name_key`), id thắng: chữ thành tên chuẩn. Không ghi nhật ký từng mã: chữ
    không đổi nghĩa. Lần lưu không có đơn vị mới hay đổi tên thì không truy vấn gì.
    """
    keys = {normalize_name_key(obj.name) for obj in session.new
            if isinstance(obj, Unit) and obj.id is not None and (obj.name or "").strip()}
    keys |= {normalize_name_key(obj.name) for obj in session.dirty
             if isinstance(obj, Unit) and obj.id is not None and (obj.name or "").strip() and _changed(obj, "name")}
    if not keys:
        return
    #  Danh mục có thể có hai đơn vị cùng khóa so (đã có *Thùng*, thêm *Thung*): nối vào đúng đơn vị mà bảng tra chọn, không
    #  phải luôn là đơn vị vừa thêm (rà mã của Agent 4, ra-plan.md mục 6). Dựng lại bảng tra từ DB: đơn vị mới đã được ghi.
    lk = _build_lookup(session, {})
    conn = session.connection()
    rows = conn.execute(select(Product.id, Product.unit).where(Product.stock_unit_id.is_(None), func.trim(Product.unit) != ""))
    hits: dict[tuple[int, str], list[int]] = {}
    for pid, text in rows:
        if normalize_name_key(text or "") not in keys:
            continue
        hit = lk.find_unit(text)
        if hit is not None:
            hits.setdefault(hit, []).append(pid)
    table = Product.__table__
    for (unit_id, name), ids in hits.items():
        conn.execute(table.update().where(table.c.id.in_(ids), table.c.stock_unit_id.is_(None))
                     .values(stock_unit_id=unit_id, unit=name))
        for pid in ids:                                                # đối tượng đang trong phiên: đặt lại cho khỏi cũ
            obj = session.identity_map.get(session.identity_key(Product, pid))
            if obj is not None:
                set_committed_value(obj, "stock_unit_id", unit_id)
                set_committed_value(obj, "unit", name)


def _drop_lookup(session: Session, *args) -> None:
    session.info.pop(LOOKUP_INFO_KEY, None)


def _drop_lookup_at_root(session: Session, transaction) -> None:
    """Chỉ bỏ bảng tra khi giao dịch GỐC kết thúc (commit hoặc rollback thật).

    Nhập Excel bọc từng dòng trong `begin_nested()`; nhả savepoint cũng kích `after_commit` / `after_rollback` nên
    gắn thẳng vào hai sự kiện đó thì bảng tra bị dựng lại ở MỖI dòng (duoc-CR-809, rà mã 3.2). `after_transaction_end`
    cho biết giao dịch nào vừa kết thúc: `parent is None` là giao dịch gốc, savepoint và flush con thì có cha.
    """
    if transaction.parent is None:
        session.info.pop(LOOKUP_INFO_KEY, None)


def install_product_sync_listener() -> None:
    """Gắn bộ nghe vào lớp `Session`, gọi lại được. Phải gọi TRƯỚC `install_change_tracker()`."""
    if event.contains(Session, "before_flush", _before_flush):
        return
    event.listen(Session, "before_flush", _before_flush)
    event.listen(Session, "after_flush", _after_flush)                 # bao-CR-810: nối id khi có đơn vị mới
    event.listen(Session, "after_transaction_end", _drop_lookup_at_root)
    # Savepoint bị LÙI (dòng Excel bị từ chối): đơn vị / phân loại chèn trong savepoint đó có thể đã vào bảng tra, bỏ cho chắc.
    # Savepoint được nhả (dòng thành công) thì không kích sự kiện này, nên bảng tra sống suốt lô.
    event.listen(Session, "after_soft_rollback", _drop_lookup)

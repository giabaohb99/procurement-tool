"""Cổng phạm vi của phiếu kho (bao-CR-810): một người có được làm `action` trên một phiếu cụ thể không.

Dùng chung cho đường API (ghi xong phải còn trong phạm vi, nút Xác nhận) và chuông (người lập tự xác nhận được thì không báo
ai). Hai nơi phải cùng một điều kiện: lệch nhau là chuông im trong khi nút Xác nhận chặn, phiếu nằm chờ không ai biết.
"""
from dataclasses import replace

from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile
from app.core.scoping import get_scoped

from .model import StockDoc

ENTITY = "stock_doc"


#  bao-CR-810 cụm b lượt 3 + lượt 4 (A1 chốt sau bản rà lượt 2, lượt 3): luật của grant *của mình* (`OWN_LIKE_SCOPES`) trên
#  `stock_doc`:
#  - xem: phiếu mình lập hoặc phiếu có kho thuộc kho mình (điều kiện ở `warehouse_rules.keeper_scope_cond`);
#  - lập, sửa, xác nhận: phiếu phải có kho đi, kho nhận hoặc kho đến thật thuộc kho mình (C2 a; xác nhận = vai người kiểm);
#    phiếu chuyển thì chỉ thủ kho KHO NGUỒN (bên giao hàng) xác nhận; nguồn là kho con của kho hệ thống (hàng đi đường về) thì
#    thủ kho kho nhận xác nhận;
#  - sửa, xóa, hủy: chỉ phiếu mình lập.
#  Người có nhiều grant: được khi các grant RỘNG (không tính như *của mình*) thấy phiếu, HOẶC luật trên cho phép (lượt 4 C1: vế
#  *phiếu mình lập* của grant *của mình* không được mở đường cho công ty, kho bất kỳ). Luật nằm ở đây (lớp phân hệ Kho), không đổi
#  lõi `core/scoping.apply_scope`.
WAREHOUSE_BOUND_ACTIONS = frozenset({"create", "write", "approve"})
CREATOR_ONLY_ACTIONS = frozenset({"write", "delete", "cancel"})
OUTSIDE_MY_WAREHOUSES = "Phiếu có kho không thuộc kho bạn được giao: chỉ lập, sửa, xác nhận phiếu ở kho mình"
NOT_MY_DOC = "Chỉ sửa, xóa, hủy được phiếu do chính bạn lập"
NOT_SOURCE_KEEPER = "Phiếu chuyển do thủ kho kho giao hàng xác nhận: kho giao không thuộc kho bạn được giao"


def _split_grants(profile: dict, entity: str, action: str) -> tuple[list[dict], list[dict]]:
    """(grant tính như *của mình*, grant rộng hơn) có `entity.action`."""
    from app.modules.catalog.warehouse_rules import OWN_LIKE_SCOPES

    grants = [g for g in profile.get("grants", []) if g["perms"].get(entity, {}).get(action)]
    own = [g for g in grants if g["perms"][entity].get("scope", "all") in OWN_LIKE_SCOPES]
    return own, [g for g in grants if g not in own]


def has_only_own_scope(profile: dict, action: str) -> bool:
    """Người này chỉ giữ `stock_doc.<action>` ở phạm vi tính như *của mình* (không grant nào theo công ty, phòng hay tất cả)."""
    own, others = _split_grants(profile, ENTITY, action)
    return bool(own) and not others


def touches_my_warehouses(db: Session, doc_id: int, user_id: int) -> bool:
    """Phiếu có kho đi, kho nhận hoặc kho đến thật thuộc kho mình (cùng điều kiện SQL với phạm vi xem, không gồm vế người lập)."""
    from app.modules.catalog.warehouse_rules import keeper_scope_cond

    return db.query(StockDoc.id).filter(StockDoc.id == doc_id, keeper_scope_cond(StockDoc, user_id, db=db)).first() is not None


def _get_approving_warehouse_id(db: Session, doc: StockDoc) -> int | None:
    """Kho quyết quyền xác nhận phiếu chuyển: kho nguồn; nguồn là kho con của kho hệ thống (Đang vận chuyển, Kho cảng) thì kho
    nhận."""
    from app.core.stock_codes import SYSTEM_SITE_TYPES
    from app.modules.catalog.model import Warehouse

    source = db.get(Warehouse, doc.warehouse_id) if doc.warehouse_id else None
    parent = db.get(Warehouse, source.parent_id) if source is not None and source.parent_id else None
    if parent is not None and int(parent.warehouse_type or 0) in SYSTEM_SITE_TYPES:
        return doc.to_warehouse_id
    return doc.warehouse_id


def _check_own_rule(db: Session, doc: StockDoc, user, action: str) -> str | None:
    from app.core.stock_codes import StockDocType
    from app.modules.catalog.warehouse_rules import get_keeper_warehouse_ids

    if action in CREATOR_ONLY_ACTIONS and doc.created_by != user.id:
        return NOT_MY_DOC
    if action == "approve" and int(doc.doc_type) == int(StockDocType.TRANSFER):
        target = _get_approving_warehouse_id(db, doc)
        if target not in get_keeper_warehouse_ids(db, user.id, int(doc.company_id or 0)):
            return NOT_SOURCE_KEEPER
        return None
    if action in WAREHOUSE_BOUND_ACTIONS and not touches_my_warehouses(db, doc.id, user.id):
        return OUTSIDE_MY_WAREHOUSES
    return None


def load_scoped_doc(db: Session, doc_id: int, user, action: str) -> tuple[StockDoc | None, str | None]:
    """(phiếu, câu báo) cho `action` trên một phiếu. Phiếu None: ngoài phạm vi (404). Câu báo khác None: thấy phiếu nhưng luật
    *của mình* không cho (403). Luật ở đầu tệp; một lần nạp hồ sơ quyền, tối đa hai lần tra phiếu."""
    profile = get_perm_profile(db, user)
    own, others = _split_grants(profile, ENTITY, action)
    if others:
        doc = get_scoped(db, StockDoc, ENTITY, doc_id, user, {**profile, "grants": others}, action)
        if doc is not None:
            return doc, None
    if not own:
        return None, None
    doc = get_scoped(db, StockDoc, ENTITY, doc_id, user, {**profile, "grants": own}, action)
    if doc is None:
        return None, None
    return doc, _check_own_rule(db, doc, user, action)


def doc_scope_error(db: Session, doc_id: int, user, action: str) -> str | None:
    """Câu báo vì sao người này không được làm `action` trên phiếu (None = được). Phiếu ngoài phạm vi xem: câu rỗng `""`."""
    doc, why = load_scoped_doc(db, doc_id, user, action)
    return "" if doc is None else why


def is_doc_in_scope(db: Session, doc_id: int, user, action: str) -> bool:
    """Phiếu nằm trong phạm vi `action` của người này (luật ở đầu tệp). Không ghi, không cuộn giao dịch."""
    return doc_scope_error(db, doc_id, user, action) is None


NOT_DEST_KEEPER = "Chỉ thủ kho kho đến hoặc người có quyền xác nhận rộng mới nhận hàng của chuyến"
NO_DEST_ON_OLD_SEND = "Phiếu gửi cũ chưa có kho đến: người có quyền xác nhận rộng nhận và chọn kho đến"


def get_receive_error(db: Session, send: StockDoc, user) -> str | None:
    """Luật nhận hàng (phase-02 mục 7.1): grant RỘNG có `stock_doc.approve` thấy phiếu gửi thì được; grant *của mình* thì kho
    vật lý đến của phiếu gửi phải thuộc kho mình theo công ty của phiếu. None = được. Thủ kho kho đi không nhận được."""
    from app.modules.catalog.model import Warehouse
    from app.modules.catalog.warehouse_rules import get_keeper_warehouse_ids

    from .warehouse_tree import parent_site

    profile = get_perm_profile(db, user)
    own, others = _split_grants(profile, ENTITY, "approve")
    if others and get_scoped(db, StockDoc, ENTITY, send.id, user, {**profile, "grants": others}, "approve") is not None:
        return None
    if not own:
        return NOT_DEST_KEEPER
    if not send.dest_warehouse_id:
        return NO_DEST_ON_OLD_SEND
    site = parent_site(db, db.get(Warehouse, send.dest_warehouse_id))
    target = site.id if site is not None else send.dest_warehouse_id
    if target not in get_keeper_warehouse_ids(db, user.id, int(send.company_id or 0)):
        return NOT_DEST_KEEPER
    return None


NOT_MY_DOC_FILES = "Chỉ gắn, gỡ tệp ở phiếu do chính bạn lập"


def get_attach_error(db: Session, doc_id: int, user) -> str | None:
    """Gắn / gỡ tệp đính kèm trên phiếu (lượt 4): grant rộng có `stock_doc.write` hoặc `.create` thấy phiếu thì được; chỉ có
    grant *của mình* thì chỉ phiếu chính mình lập. None = được; phiếu không thấy: câu rỗng `""`."""
    profile = get_perm_profile(db, user)
    seen = False
    for action in ("write", "create"):
        own, others = _split_grants(profile, ENTITY, action)
        if others and get_scoped(db, StockDoc, ENTITY, doc_id, user, {**profile, "grants": others}, action) is not None:
            return None
        doc = get_scoped(db, StockDoc, ENTITY, doc_id, user, {**profile, "grants": own}, action) if own else None
        if doc is not None:
            if doc.created_by == user.id:
                return None
            seen = True
    return NOT_MY_DOC_FILES if seen else ""


def is_warehouse_allowed(db: Session, user, company_id: int, warehouse_id: int | None, action: str) -> bool:
    """Một kho dùng được cho `stock_doc.<action>` của người này: có grant rộng, hoặc kho thuộc kho mình (khớp công ty). Dùng ở
    đường tạo lần giao *Lần nhận mới* (lượt 4 N5)."""
    from app.core.scoping import scope_condition
    from app.modules.catalog.warehouse_rules import get_keeper_warehouse_ids

    profile = get_perm_profile(db, user)
    own, others = _split_grants(profile, ENTITY, action)
    if others:
        cond = scope_condition(StockDoc, ENTITY, user, {**profile, "grants": others}, action)
        if cond is None or _evaluate(db, cond, StockDoc.__table__, {"company_id": int(company_id or 0), "created_by": -1}):
            return True
    return bool(own) and warehouse_id in get_keeper_warehouse_ids(db, user.id, int(company_id or 0))


def _evaluate(db: Session, cond, table, values: dict) -> bool:
    """Chạy một điều kiện phạm vi trên bảng `table` với các cột thay bằng hằng; điều kiện trỏ cột khác thì coi như không thuộc."""
    from sqlalchemy import Column, literal, select
    from sqlalchemy.sql import visitors

    unknown: list[str] = []

    def replace(element):
        if isinstance(element, Column) and element.table is table:
            if element.name in values:
                return literal(values[element.name])
            unknown.append(element.name)
            return literal(None)
        return None

    bound = visitors.replacement_traverse(cond, {}, replace)
    if unknown:
        return False
    return db.execute(select(literal(1)).where(bound)).first() is not None


def is_company_in_scope(db: Session, company_id: int, user, action: str) -> bool:
    """Công ty này nằm trong phạm vi `stock_doc.<action>` của người này (bao-CR-810: nút *Bỏ qua* phần chờ, ô chọn *Theo ĐMH*).

    Grant tính như *của mình*: công ty phải khớp một dòng gán thủ kho của người đó (dòng trống công ty khớp mọi công ty), cùng luật
    kho mình với `is_doc_in_scope`. Grant khác: thay cột công ty của phiếu bằng `company_id` trong điều kiện phạm vi của riêng các
    grant đó rồi hỏi máy chủ. Không ghi, không cuộn giao dịch.
    """
    from app.core.scoping import scope_condition
    from app.modules.catalog.model import WarehouseKeeper
    from app.modules.catalog.warehouse_rules import OWN_LIKE_SCOPES

    if not company_id:
        return False
    profile = get_perm_profile(db, user)
    grants = [g for g in profile.get("grants", []) if g["perms"].get(ENTITY, {}).get(action)]
    if not grants:
        return False
    own_like = [g for g in grants if g["perms"][ENTITY].get("scope", "all") in OWN_LIKE_SCOPES]
    if own_like and db.query(WarehouseKeeper.id).filter(
            WarehouseKeeper.user_id == user.id,
            (WarehouseKeeper.company_id.is_(None)) | (WarehouseKeeper.company_id == company_id)).first() is not None:
        return True
    others = [g for g in grants if g not in own_like]
    if not others:
        return False
    cond = scope_condition(StockDoc, ENTITY, user, {**profile, "grants": others}, action)
    if cond is None:
        return True
    return _evaluate(db, cond, StockDoc.__table__, {"company_id": company_id, "created_by": -1})


def stock_scope_allows(db: Session, user, company_id: int, warehouse_id: int) -> bool:
    """Một kho của một công ty nằm trong phạm vi đọc `stock` của người này (C2 b: đường lấy tồn sổ, xem trước phiếu)."""
    from app.core.scoping import scope_condition

    from .model import StockBalance

    cond = scope_condition(StockBalance, "stock", user, get_perm_profile(db, user), "read")
    return cond is None or _evaluate(db, cond, StockBalance.__table__, {"company_id": company_id, "warehouse_id": warehouse_id})


def make_stock_visibility_check(db: Session, user, company_id: int):
    """Hàm hỏi *kho này người xem có được xem tồn không* (phạm vi `stock.read`), nhớ kết quả từng kho trong một lần gọi."""
    allowed: dict = {}

    def visible(warehouse_id) -> bool:
        if warehouse_id is None:
            return True
        if warehouse_id not in allowed:
            allowed[warehouse_id] = stock_scope_allows(db, user, company_id, warehouse_id)
        return allowed[warehouse_id]

    return visible


def mask_stock_issues(issues, visible) -> list:
    """Câu báo có số tồn của kho ngoài phạm vi `stock.read` (theo `visible`) đổi sang câu không số."""
    return [replace(i, message=i.masked_message) if i.masked_message and not visible(i.warehouse_id) else i for i in issues]


def stock_issue_texts(db: Session, user, company_id: int, issues) -> list[str]:
    """Rà lượt 4 N2: câu lỗi / cảnh báo của hàm xác nhận trả cho người bấm ở đường khác màn Kho (nhận hàng ĐMH): che số tồn
    của kho ngoài phạm vi `stock.read` của người đó."""
    visible = make_stock_visibility_check(db, user, int(company_id or 0))
    return [i.message for i in mask_stock_issues(issues, visible)]

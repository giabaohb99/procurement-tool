"""Phần dùng chung của hai chứng từ Sản xuất: phân trang trần 200, lỗi theo ô, đổi số và tên (hop-dong-api.md mục 2)."""
from decimal import Decimal
from typing import Iterable

from fastapi import HTTPException, Query
from fastapi.routing import APIRoute
from sqlalchemy.orm import Session

from app.core.response import error

MAX_PAGE_SIZE = 200


def page_params(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=MAX_PAGE_SIZE)) -> dict:
    """Phân trang riêng, trần 200 (hàm `pagination` chung cho tới 5.000)."""
    return {"page": page, "page_size": page_size, "offset": (page - 1) * page_size, "limit": page_size}


class FieldErrors(Exception):
    """Lỗi kiểm dữ liệu theo ô. Một lần trả hết lỗi, không dừng ở lỗi đầu."""

    def __init__(self, errors: list[dict]):
        super().__init__(errors[0]["message"] if errors else "")
        self.errors = errors

    def response(self):
        first = self.errors[0]["message"]
        more = len(self.errors) - 1
        message = f"{first} (và {more} lỗi khác)" if more > 0 else first
        return error(message, code="validation_error", status_code=400, details={"errors": self.errors})


def dec(value) -> str | None:
    """Số lượng, tiền trả dạng chuỗi để không mất số lẻ."""
    if value is None:
        return None
    return str(value if isinstance(value, Decimal) else Decimal(str(value)))


def parse_int_list(raw: str | None) -> list[int]:
    """`"10,20"` -> `[10, 20]`; bỏ phần không phải số."""
    if not raw:
        return []
    return [int(p) for p in str(raw).split(",") if p.strip().lstrip("-").isdigit()]


def sort_params(sort: str | None = Query(None), order: str | None = Query(None), sort_by: str | None = Query(None),
                sort_dir: str | None = Query(None)) -> tuple[str, str]:
    """Nhận cả `sort`/`order` (hợp đồng) lẫn `sort_by`/`sort_dir` (bảng dữ liệu chung của ERP v2)."""
    key = (sort or sort_by or "").strip()
    direction = (order or sort_dir or "desc").strip().lower()
    return key, ("asc" if direction == "asc" else "desc")


def order_by(column, direction: str, id_column) -> list:
    """Sắp xếp: ô trống luôn cuối dù chiều nào; bằng nhau thì theo id giảm dần để trang sau không lặp dòng."""
    from app.core.sort_order import build_blank_last_order, with_stable_tiebreak

    return with_stable_tiebreak(build_blank_last_order(column, direction), id_column)


def name_map(db: Session, model, ids: Iterable[int | None], attr: str = "name") -> dict[int, str]:
    """Một câu lấy tên của nhiều id."""
    wanted = {int(i) for i in ids if i}
    if not wanted:
        return {}
    column = getattr(model, attr)
    return {row[0]: row[1] or "" for row in db.query(model.id, column).filter(model.id.in_(wanted))}


def employee_of_user(db: Session, user):
    """Hồ sơ nhân sự gắn với tài khoản (cột chứng từ là id nhân sự). `None` khi tài khoản chưa gắn."""
    from app.modules.employee.model import Employee

    employee_id = getattr(user, "employee_id", 0) or 0
    return db.get(Employee, employee_id) if employee_id else None


def require_reason(reason: str | None) -> str:
    """Plan điều 37: thao tác bắt lý do thì thiếu (kể cả toàn khoảng trắng) báo 400 theo ô `reason`. Trả lý do đã cắt."""
    text = (reason or "").strip()
    if not text:
        raise FieldErrors([{"field": "reason", "message": "Chưa ghi lý do"}])
    return text


def companies_in_scope(db: Session, user, profile: dict, model, entity: str, action: str,
                       fixed: dict | None = None) -> list[dict]:
    """Công ty người xem được ghi chứng từ `entity` vào (plan điều 34, 42): đúng điều kiện phạm vi `action` mà máy chủ kiểm khi
    lưu, viết lại trên bảng công ty. Cột công ty của chứng từ thay bằng id công ty, cột người lập bằng chính người xem, các cột
    khác theo `fixed` (ví dụ phòng của người lập). Dùng chung cho ô Công ty của Yêu cầu và Đơn hàng sản xuất."""
    from sqlalchemy import literal, null
    from sqlalchemy.sql import visitors

    from app.core.scoping import scope_condition
    from app.modules.company.model import Company

    query = db.query(Company.id, Company.name).filter(Company.is_active.is_(True))
    cond = scope_condition(model, entity, user, profile, action)
    if cond is not None:
        table = model.__table__
        swap = {"company_id": Company.__table__.c.id, "created_by": literal(getattr(user, "id", 0) or 0)}
        swap.update({key: literal(value) for key, value in (fixed or {}).items()})   # `fixed` thắng (vd người lập cũ)

        def _replace(el):
            #  Điều kiện mang bản cột đã gắn chú thích của ORM, nên so theo bảng và tên cột, không theo đối tượng. Cột khác của
            #  bảng chứng từ (chưa khai trong `fixed`) thay bằng NULL: chỉ có thể loại bớt công ty, không bao giờ thêm nhầm, và
            #  câu không còn nối chéo sang bảng chứng từ.
            if getattr(el, "table", None) is table and getattr(el, "key", None) is not None:
                return swap.get(el.key, null())
            return None

        query = query.filter(visitors.replacement_traverse(cond, {}, _replace))
    return [{"id": i, "name": n or ""} for i, n in query.order_by(Company.name)]


PRICE = "production_price"


def price_in_scope(db: Session, user, order_id: int, action: str) -> bool:
    """Plan điều 61 L22, A1 chốt 29/12: đơn giá gia công xét phạm vi công ty của khóa `production_price` ở mọi đường xem, ghi."""
    from app.core.auth import get_perm_profile, user_has_permission
    from app.core.scoping import scope_condition

    from .model import ProductionOrder

    if not user_has_permission(db, user, PRICE, action):
        return False
    cond = scope_condition(ProductionOrder, PRICE, user, get_perm_profile(db, user), action)
    if cond is None:
        return True
    return db.query(ProductionOrder.id).filter(ProductionOrder.id == order_id, cond).first() is not None


def price_in_company(db: Session, user, company_id: int, action: str) -> bool:
    """Như `price_in_scope` cho đơn chưa có (lập đơn): công ty gửi lên nằm trong phạm vi `action` của khóa đơn giá."""
    from app.core.auth import get_perm_profile, user_has_permission

    from .model import ProductionOrder

    if not user_has_permission(db, user, PRICE, action):
        return False
    rows = companies_in_scope(db, user, get_perm_profile(db, user), ProductionOrder, PRICE, action)
    return any(r["id"] == company_id for r in rows)


def lock_fresh(db: Session, model, ids) -> None:
    """Khóa các dòng `ids` của `model` làm câu ĐẦU của một giao dịch mới (commit giao dịch đang có trước, nơi gọi chưa ghi
    gì). Hai người làm cùng một chứng từ thì đi lần lượt, và câu đọc sau khóa thấy bản người trước vừa lưu (MySQL REPEATABLE
    READ chụp ảnh ở câu đọc thường đầu tiên). Khóa theo id tăng dần để hai nơi khóa nhiều dòng không khóa chéo nhau."""
    wanted = sorted({int(i) for i in ids if i})
    db.commit()
    if wanted:
        db.query(model.id).filter(model.id.in_(wanted)).order_by(model.id).with_for_update().all()


STALE_MESSAGE = "Phiếu vừa có người khác lưu. Tải lại trang để xem bản mới rồi sửa lại"


class StaleDocument(FieldErrors):
    """Plan điều 61 L25: màn cầm bản cũ. 409, mã `stale_document`, kèm người và giờ lưu sau cùng (hợp đồng 0.9). Kế thừa
    `FieldErrors` để mọi chỗ đang bắt lỗi theo ô (lùi giao dịch rồi trả) bắt luôn lỗi này."""

    status_code = 409

    def __init__(self, details: dict | None = None):
        super().__init__([{"field": "content_version", "message": STALE_MESSAGE}])
        self.details = details or {}

    def response(self):
        return error(STALE_MESSAGE, code="stale_document", status_code=409, details=self.details)


def _last_editor(row) -> dict:
    """Người và giờ lưu sau cùng của phiếu, số phiên bản đang lưu: cho màn ghi *A vừa lưu lúc 10:15*."""
    from sqlalchemy.orm import object_session

    name = ""
    db = object_session(row)
    if db is not None and getattr(row, "updated_by", None):
        from app.modules.employee.model import Employee
        from app.modules.user.model import User

        found = (db.query(Employee.full_name, User.email).select_from(User)
                 .outerjoin(Employee, Employee.id == User.employee_id).filter(User.id == row.updated_by).first())
        if found is not None:
            name = found[0] or found[1] or ""
    return {"updated_by_name": name, "updated_at": row.updated_at.isoformat() if row.updated_at else None,
            "content_version": int(row.content_version or 1)}


def check_fresh(row, sent: int | None) -> None:
    """Plan điều 61 L25: Lưu, Gửi duyệt nhận `content_version` màn đọc lúc tải; khác số đang lưu thì 409 `stale_document`, không
    đổi gì. Không gửi thì không kiểm (màn cũ, gọi API tay). Nơi gọi khóa hàng (`lock_fresh`, `lock_order_tree`) trước khi gọi để
    hai lượt đi lần lượt và lượt sau đọc số mới."""
    if sent is not None and int(row.content_version or 1) != int(sent):
        raise StaleDocument(_last_editor(row))


def bump_content(row) -> None:
    """Nội dung sửa được của phiếu vừa đổi (lưu cả phiếu, sửa đầu đơn, sửa dòng, ngày mốc): tăng `content_version`. Ghi lần nhập,
    duyệt, tính lại trạng thái không tăng, nên màn không bị 409 vì việc không đụng tới chữ người dùng đang gõ."""
    row.content_version = type(row).content_version + 1   # câu UPDATE cộng tại chỗ: hai lượt không khóa vẫn không mất lượt nào


def lock_order_tree(db: Session, order_ids) -> None:
    """Như `lock_fresh` cho đơn, nhưng khóa các DÒNG của đơn trước rồi mới khóa đầu đơn: cùng chiều với ghi sổ lần nhập (khóa
    dòng, lần nhập, phiếu kho, rồi ghi đầu đơn ở `refresh_order`; thiết kế dữ liệu mục 6). Tách, sửa cả đơn, đóng, mở lại,
    đổi trạng thái mà khóa đầu đơn trước là khóa ngược chiều, ra khóa chéo 1213 (rà nhiều người cùng lúc của Agent 4). Khóa
    dòng còn làm lượt lưu lần nhập của dòng đó chờ, rồi thấy đơn đã đóng hoặc đã hủy."""
    from .model import ProductionOrder, ProductionOrderLine

    wanted = sorted({int(i) for i in order_ids if i})
    db.commit()
    if wanted:
        db.query(ProductionOrderLine.id).filter(ProductionOrderLine.order_id.in_(wanted)).order_by(
            ProductionOrderLine.id).with_for_update().all()
        db.query(ProductionOrder.id).filter(ProductionOrder.id.in_(wanted)).order_by(
            ProductionOrder.id).with_for_update().all()


LOCK_ERRORS = (1205, 1213)   # chờ khóa quá hạn, khóa chéo


def is_lock_error(exc) -> bool:
    orig = getattr(exc, "orig", None)
    args = getattr(orig, "args", None) or ()
    return bool(args) and args[0] in LOCK_ERRORS


class LockConflictRoute(APIRoute):
    """Lưới cuối cho đường ghi của Sản xuất: khóa chéo hoặc chờ khóa quá hạn còn lọt thì trả 409 kèm câu thử lại thay vì 500
    (như `crud.flush_or_conflict`). Phiên đã được `get_db` lùi khi lỗi bay qua."""

    def get_route_handler(self):
        original = super().get_route_handler()

        async def handler(request):
            from sqlalchemy.exc import OperationalError

            try:
                return await original(request)
            except OperationalError as exc:
                if is_lock_error(exc):
                    raise HTTPException(409, "Có người đang ghi cùng đơn này, tải lại rồi làm lại sau ít giây") from None
                raise

        return handler

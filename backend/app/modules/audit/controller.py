from datetime import datetime, time
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.core.action_catalog import ACTION_LABELS, label_of_action
from app.core.audit import resolve_actors
from app.core.change_log_read_policy import (audit_message_for_viewer, blocked_actions, blocked_message_parts,
                                             blocked_message_prefixes, price_message_patterns, viewer_gates)
from app.modules.production import price_log_scope
from app.core.auth import get_current_user, get_perm_profile, user_has_permission
from app.core.database import get_db
from app.core.entity_models import model_of
from app.core.permissions import ENTITIES
from app.core.request_context import request_id_text
from app.core.response import success
from app.core.scoping import scope_condition

from .entity_label_service import load_entity_labels
from .model import AuditLog


def _archive_filter(db: Session, user):
    """duoc-CR-629 (review H2): xem `labor_contract_archive_access.audit_row_filter`."""
    from app.modules.document.labor_contract_archive_access import audit_row_filter
    return audit_row_filter(db, user)

router = APIRouter(prefix="/api/audit-logs", tags=["audit"])

#  Entity ghi trong nhật ký -> khóa trong bảng quyền, khi hai bên KHÔNG trùng tên.
#  FAQ của Help Center ghi dấu vết dưới entity `faq` nhưng mọi route của nó gác bằng
#  `help_article` (không có khóa `faq` trong ENTITIES). Thiếu dòng này thì màn
#  "Lịch sử" của Help Center mất sạch phần FAQ sau khi gác.
#  duoc-CR-717: Chính sách nghỉ phép và Ngày cấm nghỉ ghi nhật ký dưới tên riêng nhưng gác bằng `leave_type`.
#  duoc-CR-784: báo giá VTBB ghi nhật ký dưới tên riêng (`audit_entity` của `make_crud_router`) nhưng gác bằng khóa của
#  màn Bảng giá VTBB. bao-CR-792: khóa `packaging_cost` tách theo màn — nhật ký `packaging_bom` (định mức bao bì) nay
#  trùng tên khóa `packaging_bom` nên không cần dòng ánh xạ.
#  duoc-CR-809: Thương hiệu hàng hóa ghi nhật ký dưới tên `product_brand` nhưng gác bằng khóa `product`.
#  duoc-CR-811: Thuộc tính của mã ghi dưới tên `attribute` (dòng hành động `attribute_change`), cũng gác bằng khóa `product`.
PERMISSION_KEY_ALIAS = {"faq": "help_article", "leave_policy": "leave_type", "leave_block_period": "leave_type",
                        "packaging_cost_quote": "packaging_price_list",
                        "product": "product_history",   # duoc-CR-927: nhật ký của mã có khóa riêng
                        "product_brand": "product",
                        "attribute": "product",   # duoc-CR-811: thuộc tính của mã
                        "attribute_template": "product",   # duoc-CR-890: mẫu thuộc tính
                        "attribute_section": "product"}   # duoc-CR-895: nhóm hiển thị của thuộc tính

#  ⚠️ BẢNG NHÃN TỪNG NẰM Ở ĐÂY (khoảng 50 dòng) — đã dời sang
#  `core/action_catalog.py` (bao-CR-358 / NT-4). Ở đó mỗi mã khai một dòng gồm
#  ĐỦ mã + nhãn + nhóm, thay vì nhãn ở tệp này còn nhóm ở `core/logging_codes`.
#  Ba mã Duyệt dấu cổng 2 (seal_completed / seal_return_clerk / seal_reject_clerk)
#  đã thêm vào catalog nhóm APPROVE khi gộp nhánh pltgiang.
#
#  Giữ tên cũ `ACTION_LABEL` vì `work/activity_service.py` và ba bài kiểm đang
#  import theo tên đó.
ACTION_LABEL = ACTION_LABELS

#  Mã hành động do VĂN THƯ thực hiện (cổng 2) — hiện "Tên (Văn thư)" ở dòng nhật ký.
#  `seal_completed` KHÔNG nằm đây: nhãn "Hoàn thành (đóng dấu)" đã ngụ ý văn thư.
_CLERK_ROLE_ACTIONS = {"seal_return_clerk", "seal_reject_clerk"}


def _guard(db: Session, user, entity: str | None, entity_id: int | None):
    """Ai đọc được nhật ký nào. Trả về ĐIỀU KIỆN lọc thêm (hoặc `None`).

    HAI chế độ, cắt theo đúng hai chế độ sẵn có của route.

    Trước 05/09/2026 route này chỉ có `get_current_user`. Không `require`, không
    phạm vi, và `audit` **không nằm trong `ENTITIES`** nên cũng không có khóa nào
    để mà gác. Tài khoản không một grant nào đọc được nhật ký cả hệ — trong đó
    `entity=assistant` trả **nguyên văn câu hỏi mọi người gửi Trợ lý AI**, thứ
    người ta gõ khi tưởng chỉ mình đọc.

    ⚠️ **Không gác được bằng một khóa quản trị duy nhất.** `AuditTimeline` nhúng
    trong `CrudDetailPage` và mọi màn chi tiết của cả hai bản giao diện, nên gác
    thô là giết dòng thời gian nhật ký của mọi người dùng thường. Hai chế độ:

    * **Widget lịch sử** — luôn kèm `entity` (+ `entity_id`). Đòi đúng quyền đọc
      chứng từ đó, rồi soi phạm vi của CHÍNH bản ghi đó. Người mở được trang chi
      tiết thì qua được cả hai, nên không màn nào gãy.
    * **Màn "Nhật ký hệ thống"** — không truyền `entity`. Đây là lối duyệt toàn
      hệ, đòi khóa quản trị. Giao diện v2 đã gác menu đó bằng `setting`
      (`system/routes.tsx:57`); backend nay gác cho khớp. Nhận **`read` HOẶC
      `write`** vì vai trò có thể cấp `write` mà không cấp `read` — chặt hơn
      menu là khóa nhầm đúng người đang dùng thật.

    Ba chốt bổ sung ngày 09/09/2026 (bao-CR-313, chuyển ngược từ nhánh `main`).
    """
    #  Người đọc được toàn hệ thì đọc được từng phần. Không có nhánh này, quản trị
    #  LỌC theo `entity=auth` ngay trên màn Nhật ký hệ thống lại ăn 403, vì `auth`
    #  không phải khóa quyền nên `user_has_permission` luôn trả False — tức là lọc
    #  khắt khe hơn không lọc, đúng cái màn nhật ký đăng nhập cần dùng nhất.
    #  ⚠️ `audit` HOẶC `setting` — cố ý nhận cả hai (bao-CR-407). Khóa `audit` mới
    #  ra đời ở P5, mà seed KHÔNG ghi đè vai trò trên hệ đang chạy (D-018): đổi
    #  hẳn sang khóa mới là mọi quản trị hiện tại mất màn Nhật ký ngay lúc deploy,
    #  và họ chỉ biết khi đi tra một sự cố. Giữ `setting` làm đường cũ, `audit` là
    #  đường đúng để cấp cho người mới. Bỏ `setting` đi được sau khi đã tick tay
    #  `audit` cho các vai trò — khi đó xóa nửa vế sau.
    is_system_admin = (user_has_permission(db, user, "audit", "read")
                       or user_has_permission(db, user, "setting", "read")
                       or user_has_permission(db, user, "setting", "write"))
    if not entity:
        if not is_system_admin:
            raise HTTPException(403, "Không có quyền xem nhật ký toàn hệ thống")
        return None
    if is_system_admin:
        return None

    #  Hồ sơ của CHÍNH MÌNH thì luôn xem được lịch sử, không cần khóa nào.
    #  Trang cá nhân (`/me`) dựng `<AuditTimeline entity="user" entityId={profile.id} />`
    #  cho mọi người dùng, mà `user.read` là khóa QUẢN TRỊ TÀI KHOẢN — nhân viên
    #  thường không có. Thiếu ngoại lệ này thì ai cũng thấy Trang cá nhân của
    #  mình trống lịch sử, và vì 403 trên GET đang im lặng (xem `http-client.ts`)
    #  thì trống đó không phân biệt được với "chưa có thao tác nào".
    is_own_profile = ((entity == "user" and entity_id == user.id)
                      or (entity == "employee" and entity_id
                          and entity_id == getattr(user, "employee_id", 0)))
    if is_own_profile:
        return None

    #  `auth`, `assistant`, chuỗi gõ bừa... không nằm trong bảng quyền nên không vai
    #  trò nào cấp được `read` cho chúng. Nói thẳng thay vì dựa vào việc tra quyền
    #  trả False: mai có người thêm một entity "kỹ thuật" vào ENTITIES thì luật này
    #  vẫn đúng, còn luật ngầm thì không ai nhớ.
    perm_key = PERMISSION_KEY_ALIAS.get(entity, entity)
    if perm_key not in ENTITIES:
        raise HTTPException(403, f"Không có quyền xem nhật ký của: {entity}")
    if not user_has_permission(db, user, perm_key, "read"):
        raise HTTPException(403, f"Không có quyền xem nhật ký của: {entity}")

    #  `model_of` trả None cho entity khai `PUBLIC` (danh mục dùng chung): không
    #  có cột nào để lọc theo dòng, và lớp quyền vai trò ở trên đúng là cổng của
    #  chúng.
    if entity == "bom":
        return _guard_formula_boms(db, user, entity_id)
    model = model_of(entity)
    if model is None:
        return None

    cond = scope_condition(model, entity, user, get_perm_profile(db, user), "read")
    if cond is None:
        return None          # phạm vi "tất cả" — không phải lọc gì thêm

    if entity_id is not None:
        if db.query(model.id).filter(model.id == entity_id, cond).first() is None:
            #  404 chứ không 403, cùng luật với `get_scoped`: người ngoài phạm vi
            #  không cần biết bản ghi đó có thật hay không.
            raise HTTPException(404, "Không tìm thấy bản ghi")
        return None

    #  ⚠️ KHÔNG kèm `entity_id` = lối lọc theo LOẠI chứng từ. Bản vá đầu bỏ qua
    #  nhánh này với lý lẽ "phạm vi từng dòng không áp được, quyền vai trò là
    #  chốt". Đo trên hệ đang chạy 05/09/2026 thì lý lẽ đó sai: tài khoản
    #  `TESTREQ` (phạm vi `own`) thấy **0** phiếu mua hàng trong danh sách, mở
    #  thẳng một phiếu thì 403, mà vẫn đọc được nhật ký của **25** phiếu.
    #  Lọc bằng chính tập id nằm trong phạm vi — cùng điều kiện danh sách dùng.
    return AuditLog.entity_id.in_(select(model.id).where(cond))


def _guard_formula_boms(db: Session, user, entity_id: int | None):
    """Nhật ký định mức: thiếu `bom_formula.read` thì không đọc được dòng của bản nguyên liệu, bán thành phẩm (duoc-CR-931).

    Lọc theo các bản ĐƯỢC thấy, nên nhật ký của bản đã xóa cũng không trả: không còn biết nó thuộc loại nào.
    """
    from app.modules.bom.formula_access import visible_bom_condition
    from app.modules.bom.model import Bom

    cond = visible_bom_condition(db, user)
    if cond is None:
        return None
    if entity_id is not None and db.scalar(select(Bom.id).where(Bom.id == entity_id, cond)) is None:
        raise HTTPException(404, "Không tìm thấy bản ghi")
    return AuditLog.entity_id.in_(select(Bom.id).where(cond))


MAX_ENTITIES = 20
ENTITY_IN_MAX_LENGTH = 500


def _parse_entities(raw: str) -> list[str]:
    """Danh sách đối tượng cách nhau dấu phẩy, bỏ trùng, giữ thứ tự; toàn dấu phẩy hay quá trần là 422."""
    names = list(dict.fromkeys(p.strip() for p in raw.split(",") if p.strip()))
    if not names:
        raise HTTPException(422, "Danh sách đối tượng nhật ký trống")
    if len(names) > MAX_ENTITIES:
        raise HTTPException(422, f"Tối đa {MAX_ENTITIES} đối tượng nhật ký một lượt")
    return names


def _guard_many(db: Session, user, entities: list[str]):
    """Điều kiện lọc cho NHIỀU đối tượng (duoc-CR-915): mỗi đối tượng đi qua đúng `_guard` như khi hỏi riêng nó.

    Đối tượng người này không được xem thì bị BỎ khỏi kết quả; không còn đối tượng nào thì 403. Phạm vi từng dòng của mỗi đối
    tượng đi kèm đúng đối tượng đó, không áp lẫn sang nhau.
    """
    allowed = []
    for name in entities:
        try:
            scope = _guard(db, user, name, None)
        except HTTPException as err:
            if err.status_code != 403:
                raise
            continue
        allowed.append(AuditLog.entity == name if scope is None else and_(AuditLog.entity == name, scope))
    if not allowed:
        raise HTTPException(403, "Không có quyền xem nhật ký của các đối tượng này")
    return or_(*allowed)


@router.get("")
def list_logs(
    entity: str | None = Query(None, description="Tên entity (vd product, contract). Bỏ trống = tất cả"),
    entity_id: int | None = Query(None, description="ID của bản ghi"),
    action: str | None = Query(None, description="Hành động (vd create, update, delete)"),
    include_views: bool = Query(False, description="Mặc định ẩn dòng *Xem công thức* (`formula_view`) cho đỡ ngập dòng thời gian; true để hiện (lọc đúng `action=formula_view` cũng hiện)"),
    search: str | None = Query(None, description="Từ khóa tìm kiếm trong ghi chú hoặc entity"),
    created_by: int | None = Query(None, description="ID người thao tác"),
    from_date: str | None = Query(None, description="Từ ngày (YYYY-MM-DD)"),
    to_date: str | None = Query(None, description="Đến ngày (YYYY-MM-DD)"),
    page: int | None = Query(None, ge=1, description="Số trang (bỏ trống = trả về mảng đơn)"),
    page_size: int = Query(20, ge=1, le=500),
    limit: int = Query(100, ge=1, le=500),
    entity__in: str = Query("", max_length=ENTITY_IN_MAX_LENGTH, description="Nhiều đối tượng cách nhau dấu phẩy, tối đa 20; đối tượng không được xem thì bị bỏ khỏi kết quả. Không dùng chung với `entity` / `entity_id`"),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Nhật ký thao tác, mới nhất trước.

    Quyền: hỏi theo đối tượng thì cần quyền đọc đối tượng đó và chỉ thấy dòng trong phạm vi; xem toàn hệ (không nêu đối tượng)
    cần `audit.read` hoặc `setting.read`. `entity__in` áp luật đó cho TỪNG đối tượng, không xem được đối tượng nào thì 403, và
    mỗi dòng kèm `entity_label` (mã / tên bản ghi; rỗng khi đã xóa hoặc không được xem). Câu của hành động bị gác (mã nhà cung cấp, hồ sơ pháp lý) được che theo người xem.
    """
    #  Bài kiểm cũ gọi thẳng hàm này không truyền `entity__in` nên nhận đối tượng `Query`, không phải chuỗi.
    is_multi = isinstance(entity__in, str) and bool(entity__in)
    if is_multi:
        if entity or entity_id is not None:
            raise HTTPException(422, "Chỉ dùng một trong hai: một đối tượng hoặc danh sách đối tượng")
        loc_pham_vi = _guard_many(db, user, _parse_entities(entity__in))
    else:
        loc_pham_vi = _guard(db, user, entity, entity_id)
    gates = viewer_gates(db, user)       # duoc-CR-816: một lần mỗi lượt

    q = db.query(AuditLog).filter(_archive_filter(db, user))
    if loc_pham_vi is not None:
        q = q.filter(loc_pham_vi)
    if entity:
        q = q.filter(AuditLog.entity == entity)
    if entity_id is not None:
        q = q.filter(AuditLog.entity_id == entity_id)
    if action:
        q = q.filter(AuditLog.action == action)
    elif not include_views:
        q = q.filter(AuditLog.action != "formula_view")       # duoc-CR-816: dấu xem công thức không ngập dòng thời gian
    if created_by:
        q = q.filter(AuditLog.created_by == created_by)
    if search and search.strip():
        k = f"%{search.strip()}%"
        #  duoc-CR-816: câu của hành động bị gác không được dò qua ô tìm (tìm "A-001" ra dòng = lộ mã bên họ).
        blocked = blocked_actions(gates)
        msg_cond = AuditLog.message.like(k)
        if blocked:
            msg_cond = and_(msg_cond, AuditLog.action.notin_(blocked))
        for prefix in blocked_message_prefixes(gates):   # câu mang số tiền của đơn sản xuất (che lúc đọc)
            msg_cond = and_(msg_cond, AuditLog.message.notlike(f"{prefix}%"))
        for part in blocked_message_parts(gates):        # đoạn mang số tiền nằm giữa câu gộp (bản lưu đơn cũ)
            msg_cond = and_(msg_cond, AuditLog.message.notlike(f"%{part}%"))
        #  Sản xuất (A1 30/12): có quyền giá nhưng phạm vi không phủ đơn thì câu giá của đơn đó cũng không dò được.
        price_excl = price_log_scope.search_exclusion(db, user, AuditLog, price_message_patterns())
        if price_excl is not None:
            msg_cond = and_(msg_cond, price_excl)
        q = q.filter(or_(msg_cond, AuditLog.entity.like(k)))

    if from_date:
        try:
            fd = datetime.strptime(from_date[:10], "%Y-%m-%d")
            q = q.filter(AuditLog.created_at >= fd)
        except Exception:
            pass
    if to_date:
        try:
            td = datetime.strptime(to_date[:10], "%Y-%m-%d")
            td_end = datetime.combine(td.date(), time.max)
            q = q.filter(AuditLog.created_at <= td_end)
        except Exception:
            pass

    q = q.order_by(AuditLog.id.desc())

    labels: dict = {}      # chỉ nạp khi hỏi nhiều đối tượng: thẻ lịch sử của MỘT bản ghi đã biết mình là ai
    price_hidden: set = set()   # đơn sản xuất ngoài phạm vi giá của người xem trong trang (che câu giá theo công ty)
    actors: dict = {}      # tên người thao tác của cả trang, một câu (đo H12: trước đây ba câu mỗi dòng)

    def _format(l: AuditLog):
        by = actors[l.created_by or 0]
        #  Chú thích VAI TRÒ sau tên: thao tác cổng-2 do Văn thư thực hiện thì hiện
        #  "Tên (Văn thư)" — vai trò là chú thích của người, không nhét vào nội dung.
        if l.action in _CLERK_ROLE_ACTIONS:
            by = f"{by} (Văn thư)"
        return {
            "id": l.id,
            "entity": l.entity,
            "entity_id": l.entity_id,
            "entity_label": labels.get((l.entity, l.entity_id), ""),
            "action": l.action,
            #  Qua hàm chứ không tra thẳng bảng: hàm còn nhận cả HỌ mã theo tiền
            #  tố (`tool:list_pr` → "Trợ lý AI gọi công cụ ‹list_pr›"), thứ mà
            #  tra bảng phẳng luôn trượt.
            "action_label": label_of_action(l.action),
            "message": audit_message_for_viewer(
                l.action, l.message, price_log_scope.gates_for(gates, price_hidden, l.entity, l.entity_id)),
            "by": by,
            "by_id": l.created_by,
            "at": l.created_at,
            #  bao-CR-407: ba ô để dòng thời gian của từng phiếu nối được sang màn
            #  `/system/logs`. `request_id` RỖNG với dòng ghi trước P1 — giao diện
            #  phải tự ẩn nút "Xem chi tiết" khi rỗng, đừng dựng đường dẫn tới
            #  chuỗi trống. Hai ô còn lại cho biết lượt đó có gì để xem không.
            "request_id": request_id_text(l.request_id),
            "changed_fields": l.changed_fields,
            "change_count": l.change_count,
        }

    # Nếu truyền `page`: trả về dạng phân trang cho màn hình Nhật ký hệ thống
    if page is not None:
        total = q.count()
        items = q.offset((page - 1) * page_size).limit(page_size).all()
        actors.update(resolve_actors(db, [l.created_by for l in items]))
        price_hidden.update(price_log_scope.audit_hidden(db, user, items))
        if is_multi:
            labels.update(load_entity_labels(db, user, items))
        return success({"total": total, "items": [_format(l) for l in items], "page": page, "page_size": page_size})

    # Nếu không truyền `page`: trả về mảng đơn cho các widget lịch sử chi tiết
    logs = q.limit(limit).all()
    actors.update(resolve_actors(db, [l.created_by for l in logs]))
    price_hidden.update(price_log_scope.audit_hidden(db, user, logs))
    if is_multi:
        labels.update(load_entity_labels(db, user, logs))
    return success([_format(l) for l in logs])

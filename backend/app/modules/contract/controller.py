from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.base_model import mark_deleted
from app.core.base_controller import apply_filters, apply_range_filters, apply_sort_from_request, pagination
from app.core.contract_types import CONTRACT_TYPE_LABEL, CONTRACT_TYPES
from app.core.status_codes import (CONTRACT_EXPIRY, CONTRACT_PARTY_TYPE,
                                   CONTRACT_STATUS)
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope
from app.modules.processor_check import expiry as proc_expiry
from app.modules.supplier.model import Supplier

from .model import Contract
from .schema import ContractCreate, ContractUpdate
from .sort_expressions import expiry_code_condition, list_sort_allow

router = APIRouter(prefix="/api/contracts", tags=["contract"])
# end_date nằm trong whitelist để bộ lọc điều kiện lọc theo ngày hết hạn (end_date__lte/between…);
# lọc khoảng kiểu cũ (end_date_from/_to) vẫn do apply_range_filters lo.
FILTERABLE = ["code", "party_type", "party_code", "party_name", "status", "contract_type", "title",
              "end_date"]
# Trường CHỈ mở cho bộ lọc điều kiện, không mở cho param trần:
# - `signed` là cột bool, param trần `signed=true` đã có nhánh riêng trong `list_` bên dưới; để
#   nó vào whitelist trần thì `apply_filters` sẽ dịch thành LIKE '%true%' — sai kiểu.
# - `start_date` không có ô lọc trần nào, chỉ dùng ở bộ lọc nâng cao.
# Thiếu hai tên này thì FE gửi `signed__eq` / `start_date__gte` mà backend BỎ QUA im lặng.
# - `is_processing`, `company_id` (bao-CR-818): ô *Hợp đồng gia công* và *Công ty ký* ở bộ lọc nâng cao; param trần đi nhánh
#   riêng trong `list_`.
FILTER_OPS = FILTERABLE + ["signed", "start_date", "is_processing", "company_id"]


def expiry_state(end_date: str) -> str:
    """MÃ tình trạng hạn, bộ `CONTRACT_EXPIRY` (B-02). Rỗng = hợp đồng không đặt hạn.

    Đây là giá trị TÍNH ra, không phải cột — nên B-02 không cần migration cho nó. Nhưng nó
    từng là chuỗi tiếng Việt đi qua API *và* làm giá trị tham số URL (`?expiry=Hết hạn`),
    tức tiếng Việt có dấu trong query string.
    """
    if not end_date:
        return ""
    try:
        d = datetime.strptime(end_date, "%Y-%m-%d").date()
    except ValueError:
        return ""
    days = (d - datetime.now().date()).days
    if days < 0:
        return "expired"
    if days <= 30:
        return "expiring_soon"
    return "valid"


def _fill_party(db: Session, c: Contract):
    """Điền tên đối tượng: nếu là Nhà cung cấp thì tra theo mã NCC."""
    if c.party_type == "supplier" and c.party_code:
        s = db.query(Supplier).filter(Supplier.code == c.party_code).first()
        if s:
            c.party_name = s.name


def _in_scope(db: Session, cid: int, user, action: str = "read") -> Contract:
    """Lấy hợp đồng NHƯNG chỉ khi nằm trong phạm vi dữ liệu của người gọi.

    `require(...)` chỉ trả lời "vai trò này được làm hành động đó không"; nó KHÔNG biết
    hợp đồng thuộc pháp nhân nào. Thiếu bước này thì đoán đúng `id` là đọc/sửa/xóa được
    hợp đồng của công ty khác dù phạm vi vai trò đặt là `company`.
    """
    c = apply_scope(db.query(Contract).filter(Contract.id == cid),
                    Contract, "contract", user, get_perm_profile(db, user), action).first()
    if not c:
        # Phân biệt "không có" với "có nhưng ngoài phạm vi" — 404 cho cái đầu để người dùng
        # biết là gõ nhầm mã, 403 cho cái sau. ai-CR-177: hợp đồng đã xóa mềm coi như không có.
        raw = db.get(Contract, cid)
        if raw is None or raw.is_deleted:
            raise HTTPException(404, "Không tìm thấy hợp đồng")
        raise HTTPException(403, "Ngoài phạm vi được phép xem")
    return c


def ensure_renewing_rule(c: Contract, sent: dict) -> None:
    """bao-CR-818: *đang gia hạn* chỉ có nghĩa ở hợp đồng gia công.

    Thân gửi rõ `is_renewing = true` cho hợp đồng không gia công: 422 (lọc `expiry=renewing` của Thu mua không đổi). Bỏ cờ gia công
    thì cờ *đang gia hạn* và ghi chú đi theo. Chung cho đường sửa cũ, đường riêng của phòng Sản xuất và bộ nhập Excel.
    """
    if c.is_processing:
        if not c.is_renewing and "renewal_note" not in sent:
            c.renewal_note = ""
        return
    if sent.get("is_renewing"):
        raise HTTPException(422, "Chỉ hợp đồng gia công mới đánh dấu đang gia hạn được")
    c.is_renewing = False
    c.renewal_note = ""


def processing_window() -> tuple:
    """(hôm nay giờ Việt Nam, hôm nay + ngưỡng nhắc hợp đồng gia công); đọc ô cấu hình MỘT lần cho cả lượt."""
    return proc_expiry.window(proc_expiry.read_processor_warn_days())


#  bao-CR-818 (rà cụm 1, N1): mã `expiry` của hợp đồng gia công suy từ tình trạng theo ngưỡng gia công, để nhãn cũ khớp bộ lọc
#  `expiry=` (cùng nhánh ngưỡng) ở cả giao diện cũ `thumua` lẫn v2. Thiếu ngày thì rỗng như hợp đồng không đặt hạn.
_PROCESSOR_TO_EXPIRY = {proc_expiry.VALID: "valid", proc_expiry.SOON: "expiring_soon", proc_expiry.NO_DATE: "",
                        proc_expiry.RENEWING: "expired", proc_expiry.EXPIRED: "expired"}


def _out(c: Contract, window: tuple | None = None) -> dict:
    # B-02: ba trường `party_type` / `status` / `expiry` trả MÃ; nhãn tiếng Việt đi kèm ở
    # `*_label` để giao diện cũ (`frontend/`, service `web` ở dev) chỉ phải đổi chỗ đọc chứ
    # không phải tự khai lại bảng nhãn. Xem `doc/erp/15` §4.1.
    processing = _processing_fields(c, window or processing_window())
    state = processing["processor_expiry"]
    expiry = _PROCESSOR_TO_EXPIRY.get(state, "") if state is not None else expiry_state(c.end_date)
    return {"id": c.id, "code": c.code, "party_type": c.party_type, "party_code": c.party_code,
            "party_name": c.party_name, "company_id": c.company_id, "title": c.title,
            "contract_type": c.contract_type, "start_date": c.start_date, "end_date": c.end_date,
            "signed": bool(c.signed), "status": c.status, "note": c.note, "expiry": expiry,
            "party_type_label": CONTRACT_PARTY_TYPE.label_of(c.party_type),
            "status_label": CONTRACT_STATUS.label_of(c.status),
            "expiry_label": CONTRACT_EXPIRY.label_of(expiry),
            "contract_type_label": CONTRACT_TYPE_LABEL.get(c.contract_type, ""),
            "updated_at": c.updated_at,   # bao-CR-294 — cột "Ngày cập nhật" ở màn danh sách
            **processing}


def contract_out(c: Contract) -> dict:
    """Dạng trả ra của một hợp đồng, dùng chung cho đường riêng của phòng Sản xuất (bao-CR-818)."""
    return _out(c)


def _processing_fields(c: Contract, window: tuple) -> dict:
    """bao-CR-818 — trường CHỈ ĐỌC thêm vào hợp đồng; `expiry` cũ (mốc 30) giữ nguyên.

    `processor_expiry` là số `LegalExpiryState` theo ngưỡng của hợp đồng gia công, chỉ có khi `is_processing`.
    """
    day, warn_until = window
    left = proc_expiry.days_left(proc_expiry.parse_contract_date(c.end_date), day)
    state = (proc_expiry.compute_contract_expiry_state(c.end_date, bool(c.is_renewing), day, warn_until)
             if c.is_processing else None)
    return {"is_processing": bool(c.is_processing), "is_renewing": bool(c.is_renewing), "renewal_note": c.renewal_note or "",
            "days_left": left, "processor_expiry": state,
            "processor_expiry_label": proc_expiry.state_label(state) if state is not None else ""}


@router.get("")
def list_(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
          user=Depends(require("contract", "read"))):
    """Danh sách hợp đồng trong phạm vi được xem; lọc theo khoảng ngày hết hạn và đã ký hay chưa.

    `q` dò cùng lúc số hợp đồng, tên hợp đồng, tên và mã đối tác (duoc-CR-870).
    """
    q = apply_filters(db.query(Contract), Contract, request, FILTERABLE, operator_filterable=FILTER_OPS)
    q = apply_scope(q, Contract, "contract", user, get_perm_profile(db, user))
    q = apply_range_filters(q, Contract, request, ["end_date"])   # khoảng ngày hết hạn
    keyword = (request.query_params.get("q") or "").strip()
    if keyword:
        q = q.filter(or_(*(col.contains(keyword, autoescape=True)
                           for col in (Contract.code, Contract.title, Contract.party_name, Contract.party_code))))
    signed = request.query_params.get("signed")
    if signed in ("true", "false"):
        q = q.filter(Contract.signed == (signed == "true"))
    #  bao-CR-818: hợp đồng gia công hay không (nhánh riêng như `signed`, không vào FILTERABLE) và công ty ký.
    processing = request.query_params.get("is_processing")
    if processing in ("true", "false"):
        q = q.filter(Contract.is_processing.is_(processing == "true"))
    company_id = (request.query_params.get("company_id") or "").strip()
    if company_id.isdigit():
        q = q.filter(Contract.company_id == int(company_id))
    # Tình trạng hạn THEO ĐÚNG NHÃN ĐANG HIỆN ở cột Hiệu lực (bao-CR-818, N1): dòng gia công theo ngưỡng của gia công,
    # dòng thường theo mốc 30 như cũ. Giá trị: expired · expiring_soon · valid · renewing · no_end; giá trị lạ bỏ qua.
    window = processing_window()
    expiry = (request.query_params.get("expiry") or "").strip()
    cond = expiry_code_condition(expiry, window) if expiry else None
    if cond is not None:
        q = q.filter(cond)
    total = q.count()
    q = apply_sort_from_request(q, Contract, request, default=Contract.id.desc(), allow=list_sort_allow(window))
    items = q.offset(pg["offset"]).limit(pg["limit"]).all()
    return success({"total": total, "items": [_out(c, window) for c in items]})


@router.get("/meta/types")
def list_contract_types(user=Depends(require("contract", "read"))):
    """Bộ loại hợp đồng cố định cho FE dựng ô chọn (CR-118).

    Hai đoạn đường dẫn nên không đụng route `/{cid}` (một đoạn, ép kiểu int).
    """
    return success(CONTRACT_TYPES)


@router.get("/{cid}")
def get_(cid: int, db: Session = Depends(get_db), user=Depends(require("contract", "read"))):
    """Chi tiết một hợp đồng; `can_edit` cho biết người xem có sửa được không (cùng điều kiện với `PATCH /api/contracts/{cid}`)."""
    c = _in_scope(db, cid, user)
    return success({**_out(c), "can_edit": can_edit(db, c.id, user)})


def can_edit(db: Session, cid: int, user) -> bool:
    """bao-CR-818: đúng điều kiện của `_in_scope(..., "write")` — có `contract.write` và hợp đồng nằm trong phạm vi ghi."""
    if not user_has_permission(db, user, "contract", "write"):
        return False
    q = apply_scope(db.query(Contract.id).filter(Contract.id == cid), Contract, "contract", user, get_perm_profile(db, user),
                    "write")
    return db.query(q.exists()).scalar()


@router.post("")
def create_(data: ContractCreate, db: Session = Depends(get_db), user=Depends(require("contract", "create"))):
    """Tạo hợp đồng; tự điền thông tin bên ký từ danh mục."""
    sent = data.model_dump(exclude_unset=True)
    c = Contract(**data.model_dump(exclude={"code", "is_processing"}), created_by=user.id, updated_by=user.id)
    if data.code:
        c.code = data.code
    _fill_party(db, c)
    # bao-CR-818: không gửi `is_processing` thì CHỈ người phòng Sản xuất (`supplier_license.write`) được tự đặt theo cờ nơi gia
    # công của bên ký; người khác (Thu mua trên giao diện cũ, không có ô để bỏ) mặc định `false` (rà cụm 1, N2).
    if data.is_processing is None:
        c.is_processing = bool(c.party_type == "supplier" and c.party_code
                               and user_has_permission(db, user, "supplier_license", "write")
                               and db.query(Supplier.is_processor).filter(Supplier.code == c.party_code).scalar())
    else:
        c.is_processing = data.is_processing
    ensure_renewing_rule(c, sent)
    db.add(c)
    # Chặn lập hợp đồng ĐỨNG TÊN công ty ngoài phạm vi của mình: `flush` cấp id nhưng chưa
    # commit, nên hỏi ngược lại đúng bộ lọc phạm vi rồi rollback nếu lọt ra ngoài. Không có
    # bước này thì phạm vi `company` chỉ chặn ĐỌC, người dùng vẫn tạo được hợp đồng cho
    # pháp nhân khác (rồi chính họ không thấy lại nó).
    db.flush()
    if apply_scope(db.query(Contract).filter(Contract.id == c.id), Contract, "contract",
                   user, get_perm_profile(db, user), "create").first() is None:
        db.rollback()
        raise HTTPException(403, "Ngoài phạm vi được phép lập hợp đồng")
    db.commit()
    db.refresh(c)
    if not c.code:
        c.code = f"HD{c.id:05d}"
        db.commit()
    record(db, user.id, "contract", c.id, "create")
    return success(_out(c), "Đã tạo hợp đồng", 201)


@router.patch("/{cid}")
def update_(cid: int, data: ContractUpdate, db: Session = Depends(get_db), user=Depends(require("contract", "write"))):
    """Sửa hợp đồng; tự điền lại thông tin bên ký từ danh mục.

    Quyền `contract.write`, phạm vi kiểm HAI lần: trên hợp đồng cũ và trên giá trị mới.
    Lỗi 403 khi hợp đồng ngoài phạm vi, hoặc khi sửa xong (vd đổi `company_id`) nó lọt ra
    ngoài phạm vi ghi của người sửa (bao-CR-819).
    """
    c = _in_scope(db, cid, user, "write")
    old_company = c.company_id
    sent = data.model_dump(exclude_unset=True)
    for k, v in sent.items():
        if v is None and k in ("is_processing", "is_renewing"):
            continue
        if v is None and k == "renewal_note":   # cột NOT NULL: null hiểu là xóa ghi chú (rà cụm 1, N4)
            v = ""
        setattr(c, k, v)
    _fill_party(db, c)
    try:
        ensure_renewing_rule(c, sent)
    except HTTPException:
        db.rollback()
        raise
    c.updated_by = user.id
    # bao-CR-819: cùng cách `create_` — `flush` rồi hỏi lại bộ lọc phạm vi trên giá trị MỚI.
    # Thiếu bước này thì phạm vi `company` A đổi được hợp đồng sang pháp nhân B.
    # bao-CR-818 (rà cụm 1, C1): hỏi cả phạm vi ĐỌC. Người có vai đọc / lập theo công ty A cộng vai sửa phạm vi `own` thì `own`
    # vẫn khớp sau khi đổi `company_id` sang B; hợp đồng mình sửa xong phải còn nằm trong phạm vi mình xem được.
    # Rà cụm 1 vòng 2, M1: đổi `company_id` là ĐẶT hợp đồng sang pháp nhân mới, nên hỏi thêm phạm vi LẬP trên giá trị mới. Vai
    # tự dựng chỉ đọc phạm vi `all` làm bước hỏi ĐỌC lọt; vai lập theo công ty vẫn chặn được đúng như lúc tạo.
    db.flush()
    profile = get_perm_profile(db, user)
    actions = ("write", "read", "create") if c.company_id != old_company else ("write", "read")
    for action in actions:
        if apply_scope(db.query(Contract).filter(Contract.id == c.id), Contract, "contract",
                       user, profile, action).first() is None:
            db.rollback()
            raise HTTPException(403, "Ngoài phạm vi được phép sửa hợp đồng")
    db.commit()
    record(db, user.id, "contract", cid, "update")
    db.refresh(c)
    return success(_out(c), "Đã cập nhật")


def delete_block_reason(c: Contract, today: str | None = None) -> str:
    """ai-CR-169: lý do KHÔNG cho xóa hợp đồng; rỗng = xóa được.

    Hợp đồng không có trạng thái "nháp" riêng (mặc định tạo ra là `active`, chưa ký), nên
    "nháp / chưa hiệu lực" hiểu là: chưa ký VÀ chưa tới ngày bắt đầu (hoặc đã bị đánh Hủy).
    Đã ký, đang hiệu lực theo ngày, hết hạn, thanh lý → chỉ được đổi trạng thái, không xóa —
    xóa cứng là mất luôn tệp hợp đồng thật đính kèm.
    """
    if c.signed:
        return "đã ký"
    if c.status == "expired":
        return "đã hết hạn"
    if c.status == "liquidated":
        return "đã thanh lý"
    if c.status == "active" and c.start_date:
        today = today or datetime.now().date().isoformat()
        if c.start_date <= today:
            return "đang hiệu lực"
    return ""


def _ensure_deletable(rows: list[Contract]) -> None:
    """Kiểm CẢ LÔ trước khi xóa dòng nào — một dòng sai là từ chối cả lượt (khuôn `ensure_all_draft`)."""
    blocked = [f"{c.code or c.id} ({reason})" for c in rows if (reason := delete_block_reason(c))]
    if blocked:
        raise HTTPException(
            400, "Chỉ xóa được hợp đồng chưa ký và chưa hiệu lực. Không xóa được: " + ", ".join(blocked)
                 + ". Hợp đồng đã ký / đang hiệu lực / đã hết hạn thì đổi trạng thái (Thanh lý, Hủy) thay vì xóa.")


@router.delete("/{cid}")
def delete_(cid: int, db: Session = Depends(get_db), user=Depends(require("contract", "delete"))):
    """Xóa MỀM một hợp đồng (ai-CR-177): đánh cờ `is_deleted` + mốc + người xóa.

    Luật được xóa hay không GIỮ nguyên `delete_block_reason` (ai-CR-169). Tệp đính kèm KHÔNG
    xóa nữa — hợp đồng chỉ biến khỏi danh sách / chi tiết / cảnh báo / tool Trợ lý.
    """
    c = _in_scope(db, cid, user, "delete")
    _ensure_deletable([c])
    mark_deleted(c, user.id)
    db.commit()
    record(db, user.id, "contract", cid, "delete", f"Xóa mềm hợp đồng {c.code}")
    return success(None, "Đã xóa")


@router.delete("")
def bulk_delete_contracts(ids: str, db: Session = Depends(get_db), user=Depends(require("contract", "delete"))):
    """Xóa nhiều hợp đồng theo danh sách id trong phạm vi được xóa."""
    id_list = [int(i.strip()) for i in ids.split(",") if i.strip().isdigit()]
    if not id_list:
        raise HTTPException(400, "Không có ID hợp lệ")
    # Lọc phạm vi TRƯỚC vòng lặp: xóa hàng loạt mà chỉ `db.get` theo id thì gửi đại một dãy
    # id là xóa được hợp đồng của công ty khác.
    rows = apply_scope(db.query(Contract).filter(Contract.id.in_(id_list)),
                       Contract, "contract", user, get_perm_profile(db, user), "delete").all()
    if not rows:
        raise HTTPException(403, "Ngoài phạm vi được phép xóa")
    # ai-CR-169: kiểm từng dòng TRƯỚC, có dòng không được thì không xóa dòng nào.
    _ensure_deletable(rows)
    # ai-CR-177: xóa MỀM cả lô — một commit cho cả lô, tệp đính kèm giữ nguyên.
    for c in rows:
        mark_deleted(c, user.id)
    db.commit()
    # `record` tự commit — ghi SAU khi cả lô đã xóa xong để lô là một giao dịch.
    for c in rows:
        record(db, user.id, "contract", c.id, "delete", f"Xóa mềm hợp đồng {c.code}")
    # Báo đúng số ĐÃ xóa, không báo số đã gửi lên — lệch nhau là có id ngoài phạm vi.
    return success(None, f"Đã xóa {len(rows)} bản ghi")

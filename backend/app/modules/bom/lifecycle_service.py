"""Vòng đời một bản định mức (duoc-CR-814, tệp 01 mục 4.4, phase-01 mục 3.4; plan quyết 3, 12, 18).

Lập bản thay · lên hiệu lực · đặt mặc định · cho hết hiệu lực. Mọi hàm chạy trong `bom_write_guard`, đọc khóa dòng cha, và đổi
nhiều cột có khóa duy nhất theo TỪNG BƯỚC có `flush_or_conflict` giữa chừng: SQLAlchemy xếp `UPDATE` theo khóa chính chứ không theo
thứ tự viết, đẩy gộp một lần là vấp `uq_tab_bom_default` ngay khi bản mới có id nhỏ hơn bản cũ. Rời trạng thái 3 thì xóa cờ mặc
định ở MỌI nhánh. Bản thay lên hiệu lực KHÔNG đụng tới bản cũ (duoc-CR-923), trừ khi bản cũ sai tên nhãn (duoc-CR-937). Không có
đường từ 4 về 3.
Không có đường nào đưa bản vào trạng thái 2 (chờ duyệt): người có `bom.approve` đổi thẳng nháp sang hiệu lực (duoc-CR-929).
"""
from dataclasses import dataclass, field

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.crud import commit_or_conflict, flush_or_conflict
from app.core.row_locking import lock_row, lock_rows
from app.core.vn_time import vn_today

from .common import NOT_FOUND, default_in_set
from .cycle_check import check_bom_graph
from .header_service import _next_code, next_version_no
from .label_check import should_retire_replaced
from .model import Bom, BomLine
from .status_notice import notify_authors_activated
from .validity import is_expired, record_notes, roll_over_product
from .waste_item_service import copy_waste_items
from .write_guard import bom_write_guard, safe_record

COPIED_HEADER = ("product_id", "product_code", "processor_id", "carton_qty", "box_qty", "base_qty", "base_unit_id", "density",
                 "purpose", "company_id", "valid_from", "valid_to", "note")
COPIED_LINE = ("line_no", "line_role", "component_id", "component_code", "component_text", "component_bom_id", "qty", "qty_basis",
               "unit_id", "density", "loss_pct", "supplied_by", "same_as_product_id", "note")
MIN_RETIRE_NOTE = 1
MAX_RETIRE_NOTE = 500


@dataclass
class LifecycleResult:
    bom: Bom
    created: bool = False                       # `revise`: True khi lập bản nháp mới, False khi trả bản nháp đã mở
    warnings: list[dict] = field(default_factory=list)


def copy_content(db: Session, source_id: int, target_id: int, user_id: int) -> None:
    """Chép mọi dòng và khoản hao hụt sang bản đích. Gọi trong giao dịch của nơi gọi, không commit."""
    for line in lock_rows(db, BomLine, BomLine.bom_id == source_id):
        db.add(BomLine(bom_id=target_id, created_by=user_id, updated_by=user_id, **{k: getattr(line, k) for k in COPIED_LINE}))
    copy_waste_items(db, source_id, target_id, user_id)


def revise_bom(db: Session, bom_id: int, user_id: int) -> LifecycleResult:
    """Lập bản thay NHÁP từ bản đang hiệu lực (chép đầu phiếu và mọi dòng). Đã có bản thay đang mở thì TRẢ bản đó.

    Bản thay đã lên hiệu lực mà bản nguồn vẫn hiệu lực (duoc-CR-923) thì vẫn lập được bản sửa nữa, nhưng bản này KHÔNG ghi thay cho bản
    nào: `uq_tab_bom_replaces` chỉ cho mỗi bản một bản thay.
    """
    with bom_write_guard(db):
        src = lock_row(db, Bom, bom_id, NOT_FOUND)
        if src.status == bc.BomStatus.RETIRED:
            raise HTTPException(400, "Bản đã hết hiệu lực, hãy lập bản thay từ bản đang hiệu lực")
        if src.status != bc.BomStatus.ACTIVE:
            raise HTTPException(400, "Chỉ lập bản thay từ bản đang hiệu lực")
        replacements = lock_rows(db, Bom, Bom.replaces_bom_id == src.id)
        open_ones = [r for r in replacements if r.status in (bc.BomStatus.DRAFT, bc.BomStatus.PENDING)]
        if open_ones:
            db.rollback()
            return LifecycleResult(open_ones[0], created=False)
        version_no = next_version_no(db, src.product_id)
        new = Bom(version_no=version_no, status=bc.BomStatus.DRAFT, is_default=False,
                  replaces_bom_id=None if replacements else src.id,
                  code=_next_code(db, src.product_code, version_no), created_by=user_id, updated_by=user_id,
                  **{k: getattr(src, k) for k in COPIED_HEADER})
        db.add(new)
        flush_or_conflict(db, "Bản định mức vừa có bản thay khác hoặc mã bị xóa, tải lại rồi thử lại")
        copy_content(db, src.id, new.id, user_id)
        flush_or_conflict(db, "Không chép được dòng định mức, tải lại rồi thử lại")
        commit_or_conflict(db, "Bản định mức vừa có bản thay khác, tải lại rồi thử lại")
    safe_record(db, user_id, new.id, "bom_status", f"Lập bản thay {new.code} từ {src.code}")
    return LifecycleResult(new, created=True)


def _retire_wrong_label_source(db: Session, bom: Bom, user_id: int, today) -> Bom | None:
    """Bản bị thay mà sai tên nhãn thì hết hiệu lực luôn, nhả cờ mặc định cho bản thay (duoc-CR-937). Trả bản vừa hết hiệu lực.

    Bản thay chưa tới ngày hiệu lực thì giữ bản cũ, để không có khoảng trống không có định mức.
    """
    if not bom.replaces_bom_id or (bom.valid_from and bom.valid_from > today):
        return None
    source = lock_row(db, Bom, bom.replaces_bom_id, NOT_FOUND)
    if source.status != bc.BomStatus.ACTIVE or not should_retire_replaced(db, source, bom):
        return None
    _mark_retired(source, f"nhãn khác tên, thay bằng {bom.code}", user_id)
    flush_or_conflict(db, "Bản định mức vừa bị đổi bởi người khác, tải lại rồi thử lại")
    return source


def _mark_retired(bom: Bom, reason: str, user_id: int) -> None:
    bom.status, bom.is_default, bom.updated_by = bc.BomStatus.RETIRED, False, user_id
    bom.note = (f"Hết hiệu lực: {reason}" + (f". {bom.note}" if bom.note else ""))[:500]


def activate_bom(db: Session, bom_id: int, user_id: int, *, name_chain: bool = False) -> LifecycleResult:
    """Nháp / chờ duyệt -> hiệu lực; chỉ nhận cờ mặc định khi bộ chưa có bản mặc định.

    Bản thay cũng vậy (duoc-CR-923): bản cũ giữ nguyên trạng thái, cờ mặc định và ngày, trừ khi nó sai tên nhãn (duoc-CR-937). Đổi mặc định bằng `set_default_bom`, bỏ bản
    cũ bằng `retire_bom`; bản mặc định đã quá hạn thì máy tự chuyển cờ (duoc-CR-918, xem `validity.py`).
    """
    today = vn_today()
    with bom_write_guard(db):
        bom = lock_row(db, Bom, bom_id, NOT_FOUND)
        if bom.status not in (bc.BomStatus.DRAFT, bc.BomStatus.PENDING):
            raise HTTPException(400, "Chỉ bản nháp hoặc chờ duyệt mới lên hiệu lực")
        if is_expired(bom, today):
            raise HTTPException(400, f"Bản đã quá hạn từ ngày {bom.valid_to:%d/%m/%Y}, hãy sửa ô Hiệu lực đến trước")
        retired, authors = _retire_wrong_label_source(db, bom, user_id, today), {bom.created_by, bom.updated_by}
        taken = default_in_set(db, bom)
        bom.status, bom.is_default, bom.updated_by = bc.BomStatus.ACTIVE, not taken, user_id
        flush_or_conflict(db, "Đã có bản mặc định khác cùng bộ, tải lại rồi thử lại")
        notes = roll_over_product(db, bom.product_id, user_id, today)
        check_bom_graph(db, bom.product_id, name_chain=name_chain)
        commit_or_conflict(db, "Bản định mức vừa bị đổi bởi người khác, tải lại rồi thử lại")
    safe_record(db, user_id, bom.id, "bom_status", f"Lên hiệu lực {bom.code}" + (" (mặc định)" if bom.is_default else ""))
    result = LifecycleResult(bom)
    if retired is not None:
        safe_record(db, user_id, retired.id, "bom_status", f"Hết hiệu lực {retired.code}: nhãn khác tên, thay bằng {bom.code}")
        result.warnings.append({"code": "replaced_retired", "message": f"Bản {retired.code} có nhãn khác tên nên đã chuyển sang Hết hiệu lực"})
    record_notes(db, user_id, notes)
    notify_authors_activated(db, bom, authors, user_id)
    return result


def set_default_bom(db: Session, bom_id: int, user_id: int, *, name_chain: bool = False) -> LifecycleResult:
    """Đặt bản hiệu lực làm mặc định của bộ; cờ của bản đang mặc định bị xóa trước, đẩy xuống rồi mới đặt cờ mới."""
    with bom_write_guard(db):
        bom = lock_row(db, Bom, bom_id, NOT_FOUND)
        if bom.status != bc.BomStatus.ACTIVE:
            raise HTTPException(400, "Chỉ bản đang hiệu lực mới đặt làm mặc định")
        if is_expired(bom, vn_today()):
            raise HTTPException(400, f"Bản đã quá hạn từ ngày {bom.valid_to:%d/%m/%Y}, không đặt làm mặc định được")
        if bom.is_default:
            db.rollback()
            return LifecycleResult(bom)
        for other in default_in_set(db, bom):
            other.is_default, other.updated_by = False, user_id
        flush_or_conflict(db, "Không bỏ được cờ mặc định cũ, tải lại rồi thử lại")
        bom.is_default, bom.updated_by = True, user_id
        flush_or_conflict(db, "Đã có bản mặc định khác cùng bộ, tải lại rồi thử lại")
        check_bom_graph(db, bom.product_id, name_chain=name_chain)
        commit_or_conflict(db, "Bản định mức vừa bị đổi bởi người khác, tải lại rồi thử lại")
    safe_record(db, user_id, bom.id, "bom_status", f"Đặt mặc định {bom.code}")
    return LifecycleResult(bom)


def retire_bom(db: Session, bom_id: int, note: str, user_id: int) -> LifecycleResult:
    """Bản hiệu lực -> hết hiệu lực, BẮT BUỘC ghi chú (quyết 18). Bản đang mặc định thì bộ không còn mặc định, không tự đôn bản khác."""
    note = (note or "").strip()
    if not MIN_RETIRE_NOTE <= len(note) <= MAX_RETIRE_NOTE:
        raise HTTPException(400, f"Phải ghi chú lý do cho hết hiệu lực (1 đến {MAX_RETIRE_NOTE} ký tự)")
    with bom_write_guard(db):
        bom = lock_row(db, Bom, bom_id, NOT_FOUND)
        if bom.status != bc.BomStatus.ACTIVE:
            raise HTTPException(400, "Chỉ bản đang hiệu lực mới cho hết hiệu lực")
        was_default = bom.is_default
        _mark_retired(bom, note, user_id)
        flush_or_conflict(db, "Bản định mức vừa bị đổi bởi người khác, tải lại rồi thử lại")
        commit_or_conflict(db, "Bản định mức vừa bị đổi bởi người khác, tải lại rồi thử lại")
    result = LifecycleResult(bom)
    if was_default:
        result.warnings.append({"code": "default_lost", "message": "Bộ này không còn bản mặc định, hãy đặt một bản khác làm mặc định"})
    safe_record(db, user_id, bom.id, "bom_status", f"Hết hiệu lực {bom.code}: {note}")
    return result

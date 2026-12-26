"""MÁY CHẠY PHIÊN DUYỆT — mở chặng, đi tiếp, kết thúc (I04–I08, I15, I21).

Phần "người dùng bấm gì" nằm ở `action_service`. Ở đây chỉ có *phiếu đang ở đâu
và đi đâu tiếp*.
"""
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import approver_resolver, entity_hooks, flow_service, task_notification
from .flow_model import (APPROVER_EMPLOYEE, BRANCH_ALL, MULTI_ALL, MULTI_ANY,
                         MULTI_QUORUM, MULTI_SEQUENTIAL, NO_APPROVER_FALLBACK,
                         NODE_CC, SKIP_ADJACENT, SKIP_ANY_BEFORE, SKIP_NONE)
from .instance_model import (ACTION_APPROVE, ACTION_BRANCH_DONE, ACTION_FINISH,
                             ACTION_KEEP, ACTION_SKIP_DUPLICATE, ACTION_START,
                             INSTANCE_APPROVED, INSTANCE_BLOCKED,
                             INSTANCE_OPEN_STATUSES, INSTANCE_RETURNED,
                             INSTANCE_RUNNING, TASK_APPROVED, TASK_CANCELLED,
                             TASK_KEPT, TASK_PENDING, TASK_SKIPPED_DUPLICATE,
                             TASK_WAITING, ApprovalAction, ApprovalInstance,
                             ApprovalTask)
from .self_approval_policy import strict_self_exclusion


# ── Tra cứu ─────────────────────────────────────────────────────────────────

def running_instance(db: Session, entity: str, entity_id: int) -> ApprovalInstance | None:
    return (
        db.query(ApprovalInstance)
        .filter(ApprovalInstance.entity == entity,
                ApprovalInstance.entity_id == entity_id,
                ApprovalInstance.status.in_(INSTANCE_OPEN_STATUSES))
        .order_by(ApprovalInstance.id.desc())
        .first()
    )


def latest_instance(db: Session, entity: str, entity_id: int) -> ApprovalInstance | None:
    """Phiên duyệt MỚI NHẤT của chứng từ, kể cả phiên đã kết thúc.

    Khác `running_instance` ở đúng một chỗ: không lọc theo trạng thái. Trang chi
    tiết cần câu hỏi "phiếu này ĐÃ TỪNG vào bộ máy chưa", không phải "có đang
    chạy không" — hỏi nhầm câu thì thẻ Lịch sử phê duyệt biến mất ngay lúc luồng
    duyệt xong, và luồng một bước thì không bao giờ kịp hiện (19/09/2026).
    """
    return (
        db.query(ApprovalInstance)
        .filter(ApprovalInstance.entity == entity,
                ApprovalInstance.entity_id == entity_id)
        .order_by(ApprovalInstance.id.desc())
        .first()
    )


def tasks_of_instance(db: Session, instance_id: int) -> list[ApprovalTask]:
    return (
        db.query(ApprovalTask)
        .filter(ApprovalTask.instance_id == instance_id)
        .order_by(ApprovalTask.node_seq.asc(), ApprovalTask.order_no.asc(),
                  ApprovalTask.id.asc())
        .all()
    )


def record_audit(db: Session, instance: ApprovalInstance, action: int, actor: int,
                node_seq: int = 0, node_name: str = "", comment: str = "",
                task_id: int | None = None, actor_employee_id: int | None = None,
                on_behalf_of_id: int | None = None,
                delegation_id: int | None = None,
                node_id: int | None = None) -> ApprovalAction:
    row = ApprovalAction(
        instance_id=instance.id, task_id=task_id, node_seq=node_seq, node_name=node_name,
        node_id=node_id,
        action=action, actor_employee_id=actor_employee_id,
        on_behalf_of_id=on_behalf_of_id, delegation_id=delegation_id,
        comment=comment, created_by=actor, updated_by=actor,
    )
    db.add(row)
    return row


# ── Bắt đầu ─────────────────────────────────────────────────────────────────

def start(db: Session, entity: str, entity_id: int, subject: dict,
            submitter_employee_id: int | None, actor: int,
            entity_code: str = "", entity_title: str = "", *,
            company_flow_only: bool = False,
            restart_approvals: bool = False) -> ApprovalInstance | None:
    """Trình một phiếu vào bộ máy. `None` = không có luồng nào áp, gọi đường cũ.

    `restart_approvals` (G1, A1 26/12): luồng bật cờ giữ kết quả mà chứng từ muốn lần gửi này DUYỆT LẠI TỪ ĐẦU
    (đơn sản xuất đổi nơi gia công hay công ty sau khi bị trả lại) thì truyền `True`: không giữ nhánh nào.
    Luồng tắt cờ thì tham số không có tác dụng.
    """
    if running_instance(db, entity, entity_id):
        raise HTTPException(400, "Phiếu này đang có một phiên duyệt chưa kết thúc")

    flow = flow_service.pick_flow(
        db, entity, subject, company_only=company_flow_only,
    )
    if flow is None:
        return None

    raw_snapshot = flow_service.snapshot(db, flow)
    stage = flow_service.stages(raw_snapshot)
    if not stage:
        raise HTTPException(400, f"Luồng \"{flow.name}\" chưa khai bước nào")
    previous = None if restart_approvals else _returned_previous(db, entity, entity_id, flow)

    instance = ApprovalInstance(
        entity=entity, entity_id=entity_id,
        entity_code=entity_code, entity_title=entity_title,
        flow_id=flow.id, flow_version=flow.version_no, flow_snapshot=raw_snapshot,
        status=INSTANCE_RUNNING, current_seq=stage[0],
        started_by_employee_id=submitter_employee_id, started_at=datetime.now(),
        previous_instance_id=previous.id if previous is not None else None,
        created_by=actor, updated_by=actor,
    )
    db.add(instance)

    try:
        db.flush()
    except IntegrityError:
        #  Chốt chặn THẬT là `running_slot` + UNIQUE ở tầng dữ liệu; câu kiểm
        #  `phien_dang_chay` bên trên chỉ để có câu báo đẹp cho ca thường.
        #  Rơi vào đây nghĩa là một lượt bấm khác vừa ghi xong giữa hai câu lệnh
        #  của ta — đúng ca NHẤP ĐÚP nút "Gửi duyệt" (dựng lại được 24/08/2026,
        #  trước khi có ràng buộc thì ra HAI phiếu duyệt cùng chạy).
        db.rollback()
        raise HTTPException(
            409, "Phiếu duyệt của chứng từ này vừa được mở bởi một lượt bấm khác. "
                 "Tải lại trang để xem phiếu đang chạy.")

    record_audit(db, instance, ACTION_START, actor,
                actor_employee_id=submitter_employee_id,
                comment=f"Trình duyệt theo luồng \"{flow.name}\" bản {flow.version_no}")
    open_stage(db, instance, subject, stage[0])
    db.commit()
    db.refresh(instance)
    return instance


# ── Mở một chặng ────────────────────────────────────────────────────────────

#  Kết quả mở việc cho MỘT bước (`_open_branch`).
_OPENED = "opened"  # đã có việc chờ người
_DONE = "done"      # xong ngay: bước nhận bản sao, hoặc mọi người đều đã duyệt phía trước
_EMPTY = "empty"    # không ra ai, không có người dự phòng


def open_stage(db: Session, instance: ApprovalInstance, subject: dict, seq: int) -> None:
    """Dựng việc cho chặng `seq`, xử lý trùng người và ca không tìm được ai."""
    if flow_service.stage_mode(instance.flow_snapshot, seq) == BRANCH_ALL:
        _open_parallel_stage(db, instance, subject, seq)
        return

    node = flow_service.step_of_stage(instance.flow_snapshot, seq, subject)
    if node is None:
        #  ⚠️ Không nhánh nào nhận. Đây đúng là ca phiếu biến mất khỏi mọi danh
        #  sách nếu bỏ qua — nên đánh dấu KẸT để nó còn hiện ở đâu đó.
        _finish(db, instance, f"Chặng {seq}: không nhánh nào khớp và luồng không "
                           f"khai nhánh mặc định")
        return

    instance.current_seq = seq

    if _keep_previous(db, instance, node):
        advance(db, instance, subject)
        return

    outcome = _open_branch(db, instance, node, subject)
    if outcome == _DONE:
        #  Bước nhận bản sao, hoặc cả chặng đều là người đã duyệt phía trước → coi như chặng xong.
        if node.node_kind != NODE_CC and flow_service.keeps_approved(instance.flow_snapshot):
            mark_branch_done(db, instance, node)
        advance(db, instance, subject)
    elif outcome == _EMPTY:
        _finish(db, instance, f"Bước \"{node.name or node.seq}\" không tìm được người duyệt")


def _open_parallel_stage(db: Session, instance: ApprovalInstance, subject: dict, seq: int) -> None:
    """G1 — chặng *chạy mọi nhánh cùng lúc*: mở việc cho từng nhánh, xét chặng xong MỘT lần ở cuối.

    Không gọi `advance` trong vòng lặp: nhánh nhận bản sao hay nhánh tự qua vì trùng người xong ngay, nhưng
    chặng chỉ xong khi mọi nhánh xong. Nhánh không ra người thì phiếu KẸT với tên nhánh; các nhánh khác vẫn
    giữ việc và ký được (phiên kẹt vẫn là phiên mở).
    """
    branches = flow_service.branches_of_stage(instance.flow_snapshot, seq, subject)
    if not branches:
        _finish(db, instance, f"Chặng {seq}: không nhánh nào khớp điều kiện")
        return

    instance.current_seq = seq
    empty = []
    for node in branches:
        if _keep_previous(db, instance, node):
            continue
        outcome = _open_branch(db, instance, node, subject)
        if outcome == _DONE and node.node_kind != NODE_CC:
            mark_branch_done(db, instance, node)
        elif outcome == _EMPTY:
            empty.append(node)

    if empty:
        names = ", ".join(node.name or str(node.id) for node in empty)
        _finish(db, instance, f"Chặng {seq}, nhánh {names}: không tìm được người duyệt")
        return
    if stage_done(db, instance, branches[0]):
        advance(db, instance, subject)


def _open_branch(db: Session, instance: ApprovalInstance, node, subject: dict) -> str:
    """Mở việc cho MỘT bước (một nhánh). Trả `_OPENED`, `_DONE` hoặc `_EMPTY`; người gọi tự đi tiếp."""
    seq = node.seq
    if node.node_kind == NODE_CC:
        #  I15 — bước nhận bản sao KHÔNG chặn luồng. Ghi dấu vết rồi đi tiếp
        #  ngay; người nhận biết qua thông báo.
        record_audit(db, instance, ACTION_APPROVE, instance.updated_by or 0,
                    node_seq=seq, node_name=node.name or "",
                    comment="Bước nhận bản sao — không chặn luồng", node_id=node.id)
        return _DONE

    approvers = approver_resolver.resolve(db, node, subject, instance.started_by_employee_id)
    approvers = exclude_submitter_ids(node.approver_kind, instance.started_by_employee_id, approvers,
                                      strict=strict_self_exclusion(instance.entity))
    approvers, any_skipped = _split_duplicate_approvers(db, instance, node, approvers)

    if not approvers:
        if any_skipped:
            return _DONE
        return _OPENED if _handle_no_approver(db, instance, node, subject) else _EMPTY

    due = datetime.now() + timedelta(hours=node.sla_hours) if node.sla_hours else None
    sequential = node.multi_mode == MULTI_SEQUENTIAL

    new_tasks = []
    for order_index, employee_id in enumerate(approvers, start=1):
        task = ApprovalTask(
            instance_id=instance.id, node_seq=seq, node_name=node.name or "",
            order_no=order_index, assignee_employee_id=employee_id,
            #  Bước "lần lượt" chỉ mở việc cho người đầu; những người sau còn
            #  chờ. Mở hết cùng lúc thì "lần lượt" không còn nghĩa gì.
            status=TASK_WAITING if (sequential and order_index > 1) else TASK_PENDING,
            due_at=due, created_by=instance.updated_by or 0,
            updated_by=instance.updated_by or 0, **task_branch_fields(node),
        )
        db.add(task)
        new_tasks.append(task)
    db.flush()
    #  Báo NGAY khi việc mở ra. Không báo thì việc nằm im trong hộp "Việc của
    #  tôi" tới lúc người duyệt tự nhớ ra mà mở hộp — phiếu chết giữa luồng.
    task_notification.notify_new_tasks(db, instance, new_tasks)
    return _OPENED


def task_branch_fields(node) -> dict:
    """Hai ô G1 ghi lên MỌI việc mở cho bước `node` (rà Agent 5 L2: sót một chỗ tạo việc là việc mang
    `node_id` NULL, `approve` đếm sai nhánh)."""
    return {"node_id": getattr(node, "id", None), "branch_code": flow_service.branch_code_of(node)}


def mark_branch_done(db: Session, instance: ApprovalInstance, node) -> None:
    """Một nhánh vừa đủ duyệt: ghi DẤU (lần gửi lại sau Trả lại dựa vào đây) rồi báo chứng từ."""
    record_audit(db, instance, ACTION_BRANCH_DONE, instance.updated_by or 0,
                 node_seq=node.seq, node_name=node.name or "", node_id=node.id,
                 comment=f"Nhánh \"{node.name or node.seq}\" đã đủ duyệt")
    db.flush()
    entity_hooks.fire_branch(db, instance, flow_service.branch_code_of(node))


def _returned_previous(db: Session, entity: str, entity_id: int, flow) -> ApprovalInstance | None:
    """Phiên mà phiên sắp mở được GIỮ KẾT QUẢ (G1, mục 5.1): luồng bật cờ, phiên mới nhất trước đó của chính
    chứng từ bị TRẢ LẠI và chạy cùng luồng. Bị từ chối, bị rút, khác luồng → duyệt lại từ đầu."""
    if not getattr(flow, "keep_approved_on_resubmit", False):
        return None
    previous = latest_instance(db, entity, entity_id)
    if previous is None or previous.status != INSTANCE_RETURNED or previous.flow_id != flow.id:
        return None
    return previous


def _keep_previous(db: Session, instance: ApprovalInstance, node) -> bool:
    """Bước `node` đã đủ duyệt ở phiên bị trả lại trước đó thì chép kết quả sang phiên này (`TASK_KEPT`).

    Chỉ giữ khi phiên trước có DẤU nhánh xong (`ACTION_BRANCH_DONE` / `ACTION_KEEP`) cho đúng bước đó — nhìn
    việc thôi không đủ: việc bị hủy vì phiếu bị trả lại trông y như việc bị hủy vì nhánh đã có người ký.
    Bước không còn trong luồng (đã sửa cấu trúc) thì không có dấu khớp `node_id`, nên duyệt lại.
    """
    if not instance.previous_instance_id or node.node_kind == NODE_CC:
        return False
    marked = (db.query(ApprovalAction.id)
              .filter(ApprovalAction.instance_id == instance.previous_instance_id,
                      ApprovalAction.node_id == node.id,
                      ApprovalAction.action.in_((ACTION_BRANCH_DONE, ACTION_KEEP)))
              .first())
    if marked is None:
        return False
    signed = (db.query(ApprovalTask)
              .filter(ApprovalTask.instance_id == instance.previous_instance_id,
                      ApprovalTask.node_id == node.id,
                      ApprovalTask.status.in_((TASK_APPROVED, TASK_KEPT, TASK_SKIPPED_DUPLICATE)))
              .order_by(ApprovalTask.order_no.asc(), ApprovalTask.id.asc())
              .all())
    if not signed:
        return False
    for row in signed:
        db.add(ApprovalTask(
            instance_id=instance.id, node_seq=node.seq, node_name=node.name or "",
            order_no=row.order_no, assignee_employee_id=row.assignee_employee_id,
            status=TASK_KEPT, decided_at=row.decided_at,
            created_by=instance.updated_by or 0, updated_by=instance.updated_by or 0,
            **task_branch_fields(node),
        ))
    record_audit(db, instance, ACTION_KEEP, instance.updated_by or 0,
                 node_seq=node.seq, node_name=node.name or "", node_id=node.id,
                 comment="Giữ kết quả duyệt của lần gửi trước")
    db.flush()
    entity_hooks.fire_branch(db, instance, flow_service.branch_code_of(node))
    return True


def exclude_submitter_ids(approver_kind: int | None, submitter_employee_id: int | None,
                            ids: list[int], strict: bool = False) -> list[int]:
    """I08 — người nộp không duyệt phiếu của chính mình.

    HÀM THUẦN — tách ra 23/09/2026 để `preview_service.preview_flow` (xem trước
    luồng ở màn tạo văn bản) áp ĐÚNG luật này, không chép lại: lệch một chữ là
    màn xem trước nói một đằng, lúc gửi duyệt thật ra một nẻo.

    Bỏ họ khỏi danh sách chứ không chặn cả bước: bước còn người khác thì vẫn
    chạy bình thường. Bỏ hết thì rơi vào `_handle_no_approver`.

    ⚠️ **KHÔNG áp dụng khi bước KHAI ĐÍCH DANH người duyệt** (`APPROVER_EMPLOYEE`)
    — sửa 05/09/2026. Luật này sinh ra để chặn cái *tình cờ*: người duyệt được
    SUY RA (trưởng bộ phận, vai trò, lên N cấp, đại diện pháp nhân, lấy từ ô
    trên phiếu) rất dễ tra ra đúng người vừa nộp, và không ai cố ý khai như vậy
    cả. Còn khi quản trị gõ thẳng TÊN một người vào bước thì đó là một quyết
    định có chủ ý, đã ghi ra giấy — bộ máy gạt nó đi là tự cãi lại cấu hình.

    Cái giá của bản cũ đã trả hai lần bằng phiếu chết giữa đường:

    * **CR-113** — văn bản #212 khai đúng người trình ở bước 2 → bước rỗng →
      `on_no_approver = dừng phiếu` → phải gỡ bằng script chạy tay;
    * **NP022 (05/09/2026)** — luồng hai chặng cùng một người: chặng 1 sống nhờ
      *người dự phòng* (mà người dự phòng lại chính là người nộp — cùng một luật
      bị bỏ qua ở đường khác), chặng 2 không khai dự phòng nên phiếu **kẹt**:
      dòng thời gian vẫn ghi "đang chờ phản hồi" trong khi KHÔNG AI có nút duyệt.

    Hai chặng cùng một người thì `split_duplicate_approvers` (I06) mới là chỗ
    quyết định — bật *bỏ qua khi trùng người* thì chặng sau tự qua, tắt thì họ
    ký thật lần nữa. Đó là lựa chọn của người khai luồng, không phải của bộ máy.
    """
    if not submitter_employee_id:
        return ids
    #  duoc-CR-713: `strict` (Cài đặt nhân sự "Chặn tự duyệt đơn nghỉ", xem `self_approval_policy`) gạt người nộp
    #  KỂ CẢ ở bước khai đích danh — chủ ý của cấu hình nhân sự thắng chủ ý của người khai luồng.
    if approver_kind == APPROVER_EMPLOYEE and not strict:
        return ids
    return [employee_id for employee_id in ids if employee_id != submitter_employee_id]


def split_duplicate_approvers(ids: list[int], skip_duplicate: int,
                                already_approved: set[int]) -> tuple[list[int], list[int]]:
    """I06 — tách `ids` thành (còn cần duyệt, đã trùng người chặng trước).

    HÀM THUẦN, không đọc/ghi gì — tách ra 23/09/2026 khỏi `_split_duplicate_approvers`
    đúng vì lý do đó: phần NÀY (ai bị coi là trùng) là luật dùng chung với màn
    xem trước; phần GHI (mở việc "tự qua" + dấu vết) chỉ có nghĩa với một phiên
    duyệt THẬT đang chạy, nên vẫn ở lại `_split_duplicate_approvers`.

    `already_approved`: người gọi tự tính — phiên đang chạy hỏi CSDL
    (`_previously_approved`), còn xem trước (`preview_service`) suy ra bằng giả
    định lạc quan "ai được giao việc ở chặng trước rồi cũng sẽ duyệt".
    """
    if skip_duplicate == SKIP_NONE or not ids:
        return ids, []
    remaining, duplicate = [], []
    for employee_id in ids:
        (duplicate if employee_id in already_approved else remaining).append(employee_id)
    return remaining, duplicate


def _split_duplicate_approvers(db: Session, instance: ApprovalInstance, node,
                      ids: list[int]) -> tuple[list[int], bool]:
    """I06 — ai đã duyệt phía trước thì bước này tự qua.

    Việc tự qua được ghi thành **trạng thái riêng** (`TASK_SKIPPED_DUPLICATE`),
    KHÔNG ghi thành "đã duyệt": bản in dấu vết phải phân biệt *người này đã ký*
    với *bước này tự qua vì trùng người*. Gộp làm một là bản in nói dối rằng có
    thêm một người đã xem xét.
    """
    already_approved = _previously_approved(db, instance, node)
    remaining, duplicate = split_duplicate_approvers(ids, node.skip_duplicate, already_approved)

    for employee_id in duplicate:
        db.add(ApprovalTask(
            instance_id=instance.id, node_seq=node.seq, node_name=node.name or "",
            order_no=0, assignee_employee_id=employee_id,
            status=TASK_SKIPPED_DUPLICATE, decided_at=datetime.now(),
            created_by=instance.updated_by or 0, updated_by=instance.updated_by or 0,
            **task_branch_fields(node),
        ))
        record_audit(db, instance, ACTION_SKIP_DUPLICATE, instance.updated_by or 0,
                    node_seq=node.seq, node_name=node.name or "", node_id=node.id,
                    actor_employee_id=employee_id,
                    comment="Người này đã duyệt ở bước trước nên bước này tự qua")

    if duplicate:
        db.flush()
    return remaining, bool(duplicate)


def _previously_approved(db: Session, instance: ApprovalInstance, node) -> set[int]:
    query = db.query(ApprovalTask.assignee_employee_id).filter(
        ApprovalTask.instance_id == instance.id,
        #  G1: người được giữ kết quả lần trước cũng là đã duyệt (rà Agent 5 L8).
        ApprovalTask.status.in_((TASK_APPROVED, TASK_KEPT)),
        ApprovalTask.node_seq < node.seq,
    )
    if node.skip_duplicate == SKIP_ADJACENT:
        #  Chỉ nhìn chặng LIỀN TRƯỚC. `node.seq - 1` là đủ vì chặng đánh số liên
        #  tiếp; chặng đó có thể đã bị bỏ qua hết, khi ấy tập rỗng và không ai
        #  bị bỏ — đúng ý "chỉ bỏ khi vừa ký xong".
        query = query.filter(ApprovalTask.node_seq == node.seq - 1)
    elif node.skip_duplicate != SKIP_ANY_BEFORE:
        return set()
    return {row[0] for row in query.all()}


def _handle_no_approver(db: Session, instance: ApprovalInstance, node, subject: dict) -> bool:
    """I07 — bước không tìm được ai.

    ⚠️ **Không có nhánh "tự động duyệt qua"**, và đó là chủ ý. Lark có tùy chọn
    đó; với văn bản nó tạo ra văn bản CÓ HIỆU LỰC mà không ai chịu trách nhiệm.
    Hai lối còn lại đều để lại một người cụ thể phải bấm.

    ⚠️ **Nhánh "đẩy lên cấp trên" ĐÃ BỎ** (21/08/2026, CR-114). Nó là chỗ duy
    nhất bộ máy TỰ CHỌN một người không có tên trong luồng — chủ đầu tư chốt
    phiếu phải đi đúng luồng đã khai, không ai thay ai. Luồng cũ còn khai giá
    trị đó thì nay rơi thẳng xuống *dừng phiếu*: hiện ra để người ta sửa luồng,
    chứ không lặng lẽ giao cho một người lạ.

    Trả `True` khi đã giao cho người dự phòng; `False` thì người gọi đánh dấu KẸT (G1: chặng nhiều nhánh cần
    gom tên mọi nhánh rỗng vào MỘT lý do).
    """
    #  duoc-CR-713: người dự phòng lại chính là người nghỉ thì coi như không có ai (đơn kẹt, quản trị sửa luồng).
    fallback_is_submitter = (node.fallback_employee_id == instance.started_by_employee_id
                             and strict_self_exclusion(instance.entity))
    if node.on_no_approver == NO_APPROVER_FALLBACK and node.fallback_employee_id and not fallback_is_submitter:
        task = ApprovalTask(
            instance_id=instance.id, node_seq=node.seq, node_name=node.name or "",
            order_no=1, assignee_employee_id=node.fallback_employee_id,
            status=TASK_PENDING, created_by=instance.updated_by or 0,
            updated_by=instance.updated_by or 0, **task_branch_fields(node),
        )
        db.add(task)
        record_audit(db, instance, ACTION_APPROVE, instance.updated_by or 0,
                    node_seq=node.seq, node_name=node.name or "", node_id=node.id,
                    comment="Không tìm được người duyệt — chuyển cho người dự phòng")
        db.flush()
        #  Người dự phòng lại càng phải được báo: họ không hề chờ phiếu này.
        task_notification.notify_new_tasks(db, instance, [task])
        return True
    return False


def _finish(db: Session, instance: ApprovalInstance, reason: str) -> None:
    """Phiếu kẹt — vẫn là phiên MỞ để nó còn hiện trên màn quản trị.

    Đóng luôn thì phiếu lặng lẽ biến mất và không ai biết là đang thiếu người.
    """
    instance.status = INSTANCE_BLOCKED
    instance.finish_reason = reason
    record_audit(db, instance, ACTION_FINISH, instance.updated_by or 0,
                node_seq=instance.current_seq, comment=reason)
    db.flush()


# ── Đi tiếp ─────────────────────────────────────────────────────────────────

def stage_done(db: Session, instance: ApprovalInstance, node) -> bool:
    """Chặng hiện tại đã đủ điều kiện đi tiếp chưa — phần `multi_mode` của I05.

    ⚠️ **Bỏ việc ĐÃ HỦY ra khỏi phép đếm.** Chúng là dấu vết của một lượt duyệt
    trước, không phải người đang giữ việc. Với ba chế độ kia không khác gì, nhưng
    biểu quyết theo tỷ lệ lấy `len(viec)` làm MẪU SỐ nên đếm cả việc hủy là mẫu
    số phình lên sau mỗi lần trả về một bước: chặng 3 người bị trả về rồi mở lại
    có 3 việc hủy + 3 việc mới, tỷ lệ 100% đòi 6 phiếu thuận trong khi nhiều
    nhất chỉ có 3 — cả hội đồng đã bấm Duyệt mà phiếu treo vĩnh viễn ở đó. Tỷ lệ
    50% thì không treo nhưng lặng lẽ đòi 3 người thay vì 2 (25/08/2026).
    """
    if flow_service.stage_mode(instance.flow_snapshot, node.seq) == BRANCH_ALL:
        return _parallel_stage_done(db, instance, node.seq)

    task = [row for row in tasks_of_instance(db, instance.id)
            if row.node_seq == node.seq and row.status != TASK_CANCELLED]
    if not task:
        return True
    return _satisfied(task, node)


def _satisfied(task: list[ApprovalTask], node) -> bool:
    """Nhóm việc (đã bỏ việc hủy) của một bước đã đủ theo `multi_mode` chưa."""
    in_favor = [row for row in task
             if row.status in (TASK_APPROVED, TASK_SKIPPED_DUPLICATE, TASK_KEPT)]
    still_pending = [row for row in task if row.status in (TASK_WAITING, TASK_PENDING)]

    if node.multi_mode == MULTI_ANY:
        return bool(in_favor)
    if node.multi_mode in (MULTI_ALL, MULTI_SEQUENTIAL):
        return not still_pending
    if node.multi_mode == MULTI_QUORUM:
        can = len(task) * max(1, min(node.quorum_percent, 100)) / 100
        return len(in_favor) >= can
    return not still_pending


def branch_done(db: Session, instance: ApprovalInstance, node,
                tasks: list[ApprovalTask] | None = None) -> bool:
    """G1 — một NHÁNH đã đủ theo `multi_mode` của chính nó chưa. Chỉ đếm việc của nhánh (lọc `node_id`).

    ⚠️ Khác `stage_done` của cách cũ: nhánh KHÔNG có việc nào là CHƯA xong (nhánh kẹt), coi là xong là duyệt
    qua một bộ phận không ai ký.
    """
    rows = tasks if tasks is not None else tasks_of_instance(db, instance.id)
    mine = [row for row in rows if row.node_id == node.id and row.status != TASK_CANCELLED]
    return bool(mine) and _satisfied(mine, node)


def _parallel_stage_done(db: Session, instance: ApprovalInstance, seq: int) -> bool:
    """Chặng chạy cùng lúc xong khi mọi nhánh ĐANG CHẠY đều xong.

    Nhánh đang chạy = nhánh đã có việc trong phiên này (rà Agent 5 L3): không tính lại điều kiện bằng bối cảnh
    mới, kẻo chứng từ sửa giữa chừng làm nảy ra hoặc rơi mất một nhánh. Phiên KẸT là còn nhánh chưa có người
    — chặng chưa xong. Đọc việc bằng câu khóa dòng (`_fresh_tasks`) để thấy chữ ký vừa đặt của giao dịch khác.
    """
    if instance.status == INSTANCE_BLOCKED:
        return False
    rows = [row for row in fresh_tasks(db, instance.id) if row.node_seq == seq]
    node_ids = {row.node_id for row in rows if row.node_id}
    for node_id in node_ids:
        node = flow_service.node_by_id(instance.flow_snapshot, node_id)
        if node is not None and not branch_done(db, instance, node, rows):
            return False
    return True


def fresh_tasks(db: Session, instance_id: int) -> list[ApprovalTask]:
    """Việc của phiên, ĐỌC MỚI: MySQL REPEATABLE READ cho câu SELECT thường đọc ảnh chụp đầu giao dịch,
    nên hai người ký hai nhánh cuối cùng lúc đều thấy nhánh kia còn chờ và phiếu treo ở 6/6 (rà Agent 5 L1).
    Câu khóa dòng luôn đọc bản đã commit mới nhất. SQLite không có `FOR UPDATE`.
    `flush` trước: `populate_existing` ghi đè thay đổi chưa đẩy xuống của chính giao dịch này."""
    db.flush()
    query = (db.query(ApprovalTask).filter(ApprovalTask.instance_id == instance_id)
             .order_by(ApprovalTask.node_seq.asc(), ApprovalTask.order_no.asc(), ApprovalTask.id.asc())
             .populate_existing())
    if db.bind is not None and db.bind.dialect.name in ("mysql", "postgresql"):
        query = query.with_for_update()
    return query.all()


def lock_instance(db: Session, instance: ApprovalInstance) -> None:
    """Khóa dòng phiên tới hết giao dịch (rà Agent 5 L1) — lượt ký thứ hai xếp sau lượt thứ nhất, và đọc lại
    phiên (trạng thái có thể vừa đổi bởi lượt trước). SQLite ghi tuần tự sẵn nên bỏ qua."""
    if db.bind is not None and db.bind.dialect.name in ("mysql", "postgresql"):
        db.flush()
        (db.query(ApprovalInstance).filter(ApprovalInstance.id == instance.id)
         .with_for_update().populate_existing().first())


def advance(db: Session, instance: ApprovalInstance, subject: dict) -> None:
    """Sang chặng kế; hết chặng thì phiếu coi như đã duyệt xong."""
    stage = flow_service.stages(instance.flow_snapshot)
    next_no = next((seq for seq in stage if seq > instance.current_seq), None)

    if next_no is None:
        instance.status = INSTANCE_APPROVED
        instance.finished_at = datetime.now()
        record_audit(db, instance, ACTION_FINISH, instance.updated_by or 0,
                    node_seq=instance.current_seq, comment="Đã duyệt hết các bước")
        db.flush()
        #  Báo cho module chứng từ để nó tự đổi trạng thái theo luật của mình.
        entity_hooks.fire(db, instance, "approved")
        return

    open_stage(db, instance, subject, next_no)


def open_next_task_in_step(db: Session, instance: ApprovalInstance, node) -> None:
    """Bước "lần lượt": người vừa duyệt xong thì mở việc cho người kế."""
    if node.multi_mode != MULTI_SEQUENTIAL:
        return
    parallel = flow_service.stage_mode(instance.flow_snapshot, node.seq) == BRANCH_ALL
    waiting = [row for row in tasks_of_instance(db, instance.id)
           if row.node_seq == node.seq and row.status == TASK_WAITING
           #  G1: chặng chạy cùng lúc thì chỉ người kế CỦA NHÁNH NÀY (rà Agent 5 L2).
           and (not parallel or row.node_id == node.id)]
    if waiting:
        waiting[0].status = TASK_PENDING
        db.flush()
        #  Tới lượt ai thì báo người đó — việc của họ vừa từ "chờ" sang "phải làm".
        task_notification.notify_new_tasks(db, instance, [waiting[0]])


def delete_by_entity(db: Session, entity: str, entity_id: int) -> int:
    """Chứng từ bị XÓA thì dọn luôn phiếu duyệt của nó. Trả về số phiếu đã dọn.

    Không dọn thì phiếu duyệt nằm lại trỏ vào một chứng từ không còn tồn tại —
    lỗi dựng lại được 24/08/2026 trên đường đi hoàn toàn hợp lệ: tạo văn bản →
    gửi duyệt → bị **trả về** → bấm **Xóa** (luật cho phép xóa ở trạng thái đó,
    nút có sẵn trên màn hình) → phiếu duyệt vẫn còn. Rác cứ thế tích lại, và mọi
    thống kê đếm theo phiếu duyệt đều đếm cả những phiếu không còn chứng từ.

    Xóa CẢ dấu vết chứ không giữ lại: dấu vết duyệt là để trả lời *"ai duyệt cái
    này"* — cái đó không còn thì dấu vết cũng hết chỗ bám. Chứng từ nào cần giữ
    vết thì luật đã không cho xóa (đã cấp số → bãi bỏ; đã từ chối → khóa lại).

    **Gọi TRƯỚC khi xóa hàng của chứng từ**, trong cùng một giao dịch — gọi sau
    thì lỡ vỡ ở giữa là mất chứng từ mà phiếu vẫn còn, đúng cái ta đang chữa.
    """
    ids = [row[0] for row in db.query(ApprovalInstance.id)
           .filter(ApprovalInstance.entity == entity,
                   ApprovalInstance.entity_id == entity_id).all()]
    if not ids:
        return 0

    db.query(ApprovalAction).filter(
        ApprovalAction.instance_id.in_(ids)).delete(synchronize_session=False)
    db.query(ApprovalTask).filter(
        ApprovalTask.instance_id.in_(ids)).delete(synchronize_session=False)
    db.query(ApprovalInstance).filter(
        ApprovalInstance.id.in_(ids)).delete(synchronize_session=False)
    db.flush()
    return len(ids)

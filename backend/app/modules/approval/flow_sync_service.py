"""SỬA LUỒNG THÌ PHIẾU ĐANG CHẠY BÁM THEO (CR-114).

Mặc định của bộ máy là **phiếu chạy theo bản chụp luồng lúc nó bắt đầu**
(`flow_service.snapshot`, I21). Bản chụp bảo vệ một thứ có thật: người quản trị
chèn/xóa/đổi thứ tự bước giữa chừng thì phiếu đang đứng ở bước bị xóa sẽ mất
đích tới, và năm phiếu đang chạy đổi đường cùng lúc.

Nhưng nó bảo vệ luôn cả thứ **không nên** bảo vệ: **ai duyệt bước này**. Người
dùng đổi người duyệt của một bước trong màn Luồng duyệt rồi mở phiếu ra xem —
phiếu vẫn nằm ở tên người cũ, và không có đường nào sửa. Với họ đó là "sửa
không ăn".

Nên module này mở đúng MỘT khe: khi bước được sửa **người duyệt**, các phiếu
đang chạy theo luồng đó được:

  1. **vá lại bản chụp** ở đúng bước đó (bước CHƯA TỚI cũng theo người mới);
  2. **dựng lại việc đang treo** của chính bước đó — hủy việc của người cũ,
     giao cho người mới, báo cho họ;
  3. **hồi sinh phiếu đang KẸT** ở bước đó, nếu nay đã tìm được người duyệt.

Ba thứ KHÔNG đụng tới, và đó là ranh giới của khe này:

  * **việc đã xử lý xong** (đã duyệt / từ chối / tự qua) — chữ ký đã đặt là
    chuyện đã rồi, vá lại là bản in nói dối;
  * **cấu trúc bước** (thêm/xóa/đổi thứ tự) — vẫn đóng băng theo bản chụp;
  * **phiếu đã kết thúc** — không hồi tố gì hết.
"""
import json
import logging

from sqlalchemy.orm import Session

from . import approver_resolver, flow_service, instance_service, task_notification
from .flow_model import BRANCH_ALL, MULTI_SEQUENTIAL, NODE_CC, ApprovalNode
from .instance_model import (ACTION_REASSIGN, INSTANCE_BLOCKED,
                             INSTANCE_OPEN_STATUSES, INSTANCE_RUNNING,
                             TASK_APPROVED, TASK_CANCELLED, TASK_KEPT,
                             TASK_PENDING, TASK_SKIPPED_DUPLICATE, TASK_WAITING,
                             ApprovalInstance, ApprovalTask)
from .self_approval_policy import strict_self_exclusion

#  Trạng thái của việc CÒN TREO — chỉ những việc này mới dựng lại được.
PENDING_STATUSES = (TASK_WAITING, TASK_PENDING)

#  Việc đã CHỐT XONG ở chặng này: chữ ký đã đặt, hoặc bước tự qua vì trùng
#  người. Người mang một trong hai thì không được giao lại việc của chính chặng
#  đó — xem ghi chú dài trong `_rebuild_tasks`.
DECIDED_STATUSES = (TASK_APPROVED, TASK_SKIPPED_DUPLICATE, TASK_KEPT)

#  Ô CẤU TRÚC không vá theo bước mới — phiếu đang chạy giữ theo bản chụp (G1 mục 6, B17): đổi thứ tự trên màn rồi
#  sửa người duyệt thì bước của phiếu không được dời sang chặng khác; đổi cách chạy giữa chừng thì việc đã mở theo
#  cách cũ bị đếm theo cách mới.
FROZEN_FIELDS = ("seq", "branch_key", "branch_mode", "branch_code")


def _patch_snapshot(instance: ApprovalInstance, node: ApprovalNode) -> bool:
    """Ghi đè bước `node.id` trong bản chụp của phiếu. `False` = phiếu không có bước đó.

    Vá theo **id của bước**, không theo `seq`: một chặng có thể có nhiều nhánh
    song song cùng `seq`, vá theo `seq` là đè nhầm sang nhánh bên cạnh.
    """
    try:
        data = json.loads(instance.flow_snapshot or "{}")
    except json.JSONDecodeError:
        logging.getLogger(__name__).warning(
            "Bản chụp của phiên %s hỏng, không vá được", instance.id)
        return False

    nodes = data.get("nodes") or []
    for i, old in enumerate(nodes):
        if old.get("id") == node.id:
            fresh = {field: getattr(node, field) for field in flow_service.NODE_FIELDS}
            fresh.update({field: old.get(field) for field in FROZEN_FIELDS if field in old})
            nodes[i] = fresh
            instance.flow_snapshot = json.dumps(data, ensure_ascii=False)
            return True
    return False


def _rebuild_tasks(db: Session, instance: ApprovalInstance, node,
                   subject: dict, actor: int) -> int | None:
    """Hủy việc còn treo của bước này rồi giao lại theo người duyệt MỚI.

    Trả về số việc vừa mở. `0` = không tìm được ai — phiếu thành KẸT, chứ tuyệt
    đối không tự đi tiếp: bước không ai duyệt mà vẫn qua là văn bản có hiệu lực
    mà không ai chịu trách nhiệm. `None` = nhánh không cần dựng lại (G1: nhánh
    đã đủ duyệt, hoặc nhánh không chạy ở phiếu này).
    """
    rows = [row for row in instance_service.tasks_of_instance(db, instance.id)
            if row.node_seq == node.seq]
    if flow_service.stage_mode(instance.flow_snapshot, node.seq) == BRANCH_ALL:
        #  G1 (rà Agent 5 L4): chặng chạy cùng lúc thì mọi phép đếm chỉ trong việc của NHÁNH này — người đã ký
        #  nhánh bên cạnh vẫn phải được giao việc của nhánh này nếu họ có tên ở đây.
        rows = [row for row in rows if row.node_id == node.id]
        if not rows and not (instance.status == INSTANCE_BLOCKED and any(
                branch.id == node.id for branch in
                flow_service.branches_of_stage(instance.flow_snapshot, node.seq, subject))):
            return None
        if rows and instance_service.branch_done(db, instance, node, rows):
            return None
    pending = [row for row in rows if row.status in PENDING_STATUSES]
    old = [row.assignee_employee_id for row in pending]

    approvers = approver_resolver.resolve(db, node, subject,
                                            instance.started_by_employee_id)
    approvers = instance_service.exclude_submitter_ids(
        node.approver_kind, instance.started_by_employee_id, approvers,
        strict=strict_self_exclusion(instance.entity))
    #  KHÔNG chạy lại `_tach_nguoi_trung` ở đây: nó ghi thêm việc "tự qua" và
    #  thêm dấu vết, mà bước này vốn đã được xét trùng người lúc mở chặng. Chạy
    #  lại là nhân đôi dòng nhật ký cho cùng một sự việc.

    #  ⚠️ **AI ĐÃ KÝ CHẶNG NÀY RỒI THÌ KHÔNG GIAO LẠI** (ép tải 07/09/2026).
    #  Chặng song song "cả hai phải duyệt" mà A ký xong, B chưa: quản trị đổi
    #  B → C thì bản cũ tính ra danh sách [A, C] và mở việc mới cho CẢ HAI —
    #  A bị đòi ký lần thứ hai cho đúng chặng vừa ký, và chặng đứng im chờ chữ
    #  ký đó. Nghĩa là một lượt sửa luồng nhằm GỠ tắc lại đẻ ra tắc mới, im
    #  lặng. Tệ hơn nếu A đã nghỉ việc: không còn ai ký được nữa.
    #
    #  Cũng chính chỗ này khiến một lượt sửa VÔ HẠI (đổi tên bước, sửa hạn) trên
    #  chặng đã ký một nửa vẫn đá văng việc của B — `old` chỉ có B trong khi
    #  danh sách tính ra là [A, B], hai vế không bằng nhau nên rơi vào nhánh
    #  dựng lại.
    decided = {row.assignee_employee_id for row in rows
               if row.status in DECIDED_STATUSES}
    approvers = [employee_id for employee_id in approvers if employee_id not in decided]

    if old == approvers:
        #  Người duyệt tính ra vẫn y nguyên (vd chỉ sửa hạn xử lý, đổi tên bước)
        #  — đừng đụng vào việc đang treo, người ta có thể đang mở dở hộp thoại.
        return len(pending)

    for row in pending:
        row.status = TASK_CANCELLED
        row.updated_by = actor

    if not approvers:
        db.flush()
        return 0

    sequential = node.multi_mode == MULTI_SEQUENTIAL
    #  Giữ nguyên HẠN của việc cũ: đổi người duyệt không phải là gia hạn cho
    #  phiếu. Không có việc cũ nào (phiếu đang kẹt) thì mới tính hạn mới.
    due = pending[0].due_at if pending else None

    new_tasks = []
    for order_index, employee_id in enumerate(approvers, start=1):
        task = ApprovalTask(
            instance_id=instance.id, node_seq=node.seq, node_name=node.name or "",
            order_no=order_index, assignee_employee_id=employee_id,
            status=TASK_WAITING if (sequential and order_index > 1) else TASK_PENDING,
            due_at=due, created_by=actor, updated_by=actor,
            **instance_service.task_branch_fields(node),
        )
        db.add(task)
        new_tasks.append(task)

    instance_service.record_audit(
        db, instance, ACTION_REASSIGN, actor, node_seq=node.seq,
        node_name=node.name or "", node_id=node.id,
        comment="Luồng duyệt đổi người duyệt của bước này — việc chuyển sang người mới",
    )
    db.flush()
    #  Người mới phải BIẾT là việc vừa rơi vào tay mình.
    task_notification.notify_new_tasks(db, instance, new_tasks)
    return len(new_tasks)


def _empty_branches(db: Session, instance: ApprovalInstance, seq: int, subject: dict) -> list:
    """Nhánh khớp điều kiện của chặng `seq` mà chưa có việc nào còn hiệu lực. Chặng cách cũ: luôn rỗng."""
    if flow_service.stage_mode(instance.flow_snapshot, seq) != BRANCH_ALL:
        return []
    db.flush()
    live = {row.node_id for row in instance_service.tasks_of_instance(db, instance.id)
            if row.node_seq == seq and row.status != TASK_CANCELLED}
    return [branch for branch in flow_service.branches_of_stage(instance.flow_snapshot, seq, subject)
            if branch.node_kind != NODE_CC and branch.id not in live]


def _reload_open(db: Session, instance_id: int) -> ApprovalInstance | None:
    """Đọc lại phiên VÀ KHÓA nó, chỉ trả về khi phiên còn mở.

    SQLite (bộ test) không có `FOR UPDATE` — bỏ khóa, phần lọc trạng thái vẫn
    chạy đúng, và bộ test không có hai giao dịch chạy song song để mà đua.
    """
    query = db.query(ApprovalInstance).filter(
        ApprovalInstance.id == instance_id,
        ApprovalInstance.status.in_(INSTANCE_OPEN_STATUSES))
    if db.bind is not None and db.bind.dialect.name in ("mysql", "postgresql"):
        query = query.with_for_update()
    return query.first()


def sync_after_step_edit(db: Session, node: ApprovalNode, actor: int,
                             entity_context) -> int:
    """Đẩy thay đổi của một bước xuống mọi phiếu ĐANG CHẠY theo luồng đó.

    `boi_canh(entity, entity_id) -> dict` là hàm dựng lại bối cảnh chứng từ để
    tính người duyệt (vd phòng chủ trì của văn bản). Bộ máy duyệt cố ý không
    biết gì về chứng từ nên phải nhận hàm này từ ngoài.

    Trả về số phiếu đã đụng tới.
    """
    instances = (
        db.query(ApprovalInstance)
        .filter(ApprovalInstance.flow_id == node.flow_id,
                ApprovalInstance.status.in_(INSTANCE_OPEN_STATUSES))
        .all()
    )
    if not instances:
        return 0

    count = 0
    for instance in instances:
        #  ⚠️ ĐỌC LẠI CÓ KHÓA trước khi đụng vào phiếu. Danh sách ở trên chụp một
        #  lúc trước đó; giữa hai nhịp, người duyệt có thể vừa ký xong và phiếu
        #  đã đóng. Dựng việc mới cho một phiên đã đóng đẻ ra **việc treo mồ
        #  côi**: hộp việc không bày nó ra (`task_service.my_tasks` lọc phiên
        #  đóng) nhưng `steps_service.has_pending_task` thì có đọc — nghĩa là
        #  người đó giữ quyền ĐỌC tờ chứng từ đó vĩnh viễn, dù phiếu xong lâu rồi.
        #
        #  Dựng lại được bằng bài ép tải 07/09/2026: đổi người duyệt 6 lượt
        #  trong lúc 7 phiếu đang được bấm Duyệt → **7 việc treo trên 7 phiên đã
        #  đóng**. Khóa hàng phiên thì lượt sửa luồng phải xếp sau lượt ký.
        if _reload_open(db, instance.id) is None:
            continue
        if not _patch_snapshot(instance, node):
            continue
        count += 1
        #  Từ đây đọc bước TRONG BẢN CHỤP vừa vá, không đọc bước đang sống: bản chụp giữ chặng cũ của bước (G1 B17)
        #  còn bước sống có thể đã bị kéo sang chặng khác — so `seq` sống là dựng việc nhầm chặng.
        snapshot_node = flow_service.node_by_id(instance.flow_snapshot, node.id)
        #  Chỉ dựng lại việc khi phiếu đang ĐỨNG ở chặng này. Bước chưa tới thì
        #  bản chụp vừa vá là đủ — tới lượt nó sẽ tự tính theo người mới.
        if snapshot_node is None or instance.current_seq != snapshot_node.seq:
            continue
        #  Bước nhận bản sao không chặn luồng nên cũng không có việc để dựng lại.
        if snapshot_node.node_kind == NODE_CC:
            continue

        subject = entity_context(instance.entity, instance.entity_id)
        task_count = _rebuild_tasks(db, instance, snapshot_node, subject, actor)
        if task_count is None:
            continue

        if task_count:
            #  Phiếu đang kẹt mà nay có người duyệt thì cho chạy lại — đó chính
            #  là đường gỡ kẹt bằng cấu hình, khỏi phải sửa tay dưới cơ sở dữ liệu.
            #  G1: chặng chạy cùng lúc chỉ gỡ khi KHÔNG còn nhánh nào trống người.
            if instance.status == INSTANCE_BLOCKED and not _empty_branches(db, instance, snapshot_node.seq,
                                                                            subject):
                instance.status = INSTANCE_RUNNING
                instance.finish_reason = ""
                instance.finished_at = None
        elif instance.status == INSTANCE_RUNNING:
            instance_service._finish(
                db, instance,
                f"Bước \"{snapshot_node.name or snapshot_node.seq}\" sau khi đổi người duyệt "
                f"không còn ai duyệt được")
        instance.updated_by = actor

    db.flush()
    return count

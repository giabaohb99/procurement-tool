"""LUỒNG DUYỆT DẠNG NGANG cho một DANH SÁCH chứng từ (CR-260).

Màn danh sách muốn vẽ trên mỗi dòng một dải chấm "chặng 1 → chặng 2 → …" với
chặng đang chờ sáng lên. Câu hỏi đó hỏi cho HAI MƯƠI dòng cùng lúc, nên nó
không dùng lại được `instance_out(..., with_details=True)` — cái đó dựng cho
MỘT phiếu và gọi `_name_of` từng phát.

⚠️ Cả tệp này tồn tại vì một lý do: **N+1**. Hai mươi dòng × (1 truy vấn phiên
+ 1 truy vấn việc + n truy vấn tên) là hơn sáu mươi lượt vào cơ sở dữ liệu cho
một lần mở trang. Ở đây gom lại còn **ba** truy vấn cho cả trang, bất kể bao
nhiêu dòng. Thêm dữ liệu gì vào đây thì giữ đúng luật đó: không truy vấn nào
được nằm trong vòng lặp.

Đọc từ **bảng việc** (`tab_approval_task`) chứ không từ định nghĩa luồng
(`tab_approval_node`): định nghĩa luồng cho biết luồng ĐỊNH đi qua đâu, còn
bảng việc cho biết phiếu THỰC SỰ đã đi qua đâu và ai đã cầm nó. Hai thứ đó lệch
nhau ngay khi có ủy quyền, chuyển người xử lý, hoặc luồng bị sửa giữa chừng —
và người xem cần thứ THỰC SỰ đã xảy ra.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.employee.model import Employee

from .flow_model import BRANCH_ALL, BRANCH_PICK_ONE, NODE_APPROVAL, NODE_CC
from .instance_model import (INSTANCE_APPROVED, INSTANCE_BLOCKED,
                             INSTANCE_OPEN_STATUSES, INSTANCE_REJECTED,
                             INSTANCE_RETURNED, INSTANCE_RUNNING,
                             INSTANCE_STATUS_LABELS, INSTANCE_WITHDRAWN,
                             TASK_APPROVED, TASK_CANCELLED, TASK_KEPT,
                             TASK_PENDING, TASK_REJECTED, TASK_SKIPPED_DUPLICATE,
                             TASK_WAITING, ApprovalInstance, ApprovalTask)

_OPEN_STATUSES = INSTANCE_OPEN_STATUSES

#  Trạng thái MỘT CHẶNG khi vẽ ra dải chấm. Cố ý KHÁC bộ mã trạng thái việc:
#  một chặng có thể có nhiều việc (nhiều người duyệt cùng bước), nên trạng thái
#  chặng là kết luận rút ra từ cả nhóm chứ không phải chép lại của một việc.
STEP_DONE = "done"          # chặng này đã ký xong
STEP_CURRENT = "current"    # ĐANG chờ người ở chặng này — chấm sáng lên
STEP_TODO = "todo"          # chưa tới lượt
STEP_REJECTED = "rejected"  # phiếu dừng hẳn tại đây
STEP_RETURNED = "returned"  # bị trả về người nộp từ chặng này
STEP_CANCELLED = "cancelled"  # phiếu bị rút nên chặng không còn nghĩa
#  Chặng KHÔNG CHẠY trên một phiếu đã duyệt xong — bước tùy chọn không cần tới,
#  nhánh rẽ không đi vào, hoặc luồng nhảy cóc qua nó. Tách khỏi "đã hủy" vì hai
#  chuyện ngược nhau: "đã hủy" nói phiếu chết, "không chạy" nói phiếu đi đường
#  ngắn hơn và vẫn duyệt xong. Vẽ chung một màu là người xem đọc một phiếu
#  hoàn chỉnh thành phiếu bị rút.
STEP_SKIPPED = "skipped"
#  G1 — nhánh được GIỮ kết quả của lần gửi trước (luồng bật cờ giữ kết quả). Khác "done" để màn chứng từ
#  khóa phần của nhánh mà vẫn nói rõ chữ ký là của lần trước (rà Agent 5 L9).
STEP_KEPT = "kept"

#  Việc đã chốt theo hướng THUẬN ở một chặng / nhánh.
_FAVOR_STATUSES = {TASK_APPROVED, TASK_SKIPPED_DUPLICATE, TASK_KEPT}


def steps_of_entities(db: Session, entity: str, entity_ids: list[int]) -> dict[int, dict]:
    """Luồng duyệt của nhiều chứng từ cùng loại. Khóa = `entity_id`.

    Chứng từ chưa vào bộ máy thì KHÔNG có khóa trong kết quả — chỗ gọi tự hiểu
    là "không có luồng" và không vẽ gì. Trả một bản ghi rỗng thay vì bỏ khóa sẽ
    khiến màn hình vẽ ra một dải chấm trống, đọc như luồng hỏng.
    """
    ids = [i for i in dict.fromkeys(entity_ids) if i]
    if not ids:
        return {}

    #  (1) Phiên duyệt. Một chứng từ có thể có NHIỀU phiên qua thời gian (bị trả
    #  về rồi nộp lại là một phiên mới) — lấy phiên MỚI NHẤT, vì đó là phiên
    #  đang có hiệu lực. Sắp xếp tăng dần rồi ghi đè để bản cuối cùng thắng.
    instances = (
        db.query(ApprovalInstance)
        .filter(ApprovalInstance.entity == entity,
                ApprovalInstance.entity_id.in_(ids))
        .order_by(ApprovalInstance.id.asc())
        .all()
    )
    latest: dict[int, ApprovalInstance] = {}
    for row in instances:
        latest[row.entity_id] = row
    if not latest:
        return {}

    # (2) Toàn bộ việc của những phiên đó, một lượt.
    tasks = (
        db.query(ApprovalTask)
        .filter(ApprovalTask.instance_id.in_([i.id for i in latest.values()]))
        .order_by(ApprovalTask.node_seq.asc(), ApprovalTask.order_no.asc(),
                  ApprovalTask.id.asc())
        .all()
    )
    by_instance: dict[int, list[ApprovalTask]] = {}
    for task in tasks:
        by_instance.setdefault(task.instance_id, []).append(task)

    # (3) Tên nhân sự — MỘT lượt cho cả trang, không phải mỗi việc một lượt.
    names = _names_of(db, {t.assignee_employee_id for t in tasks}
                      | {i.started_by_employee_id for i in latest.values()})

    return {
        entity_id: _instance_steps(instance, by_instance.get(instance.id, []), names)
        for entity_id, instance in latest.items()
    }


def summaries_of_entities(db: Session, entity: str, entity_ids: list[int]) -> dict[int, str]:
    """Chỉ CÂU TÓM TẮT luồng duyệt của từng chứng từ. Khóa = `entity_id`.

    Cho màn danh sách / khối đầu trang chi tiết chỉ cần một dòng chữ cạnh badge
    trạng thái, không vẽ dải chấm. Vẫn đi qua `steps_of_entities` để câu chữ ở
    mọi chỗ là MỘT câu — dựng riêng một câu gọn hơn ở đây là sớm muộn hai màn
    nói khác nhau về cùng một phiếu.
    """
    return {
        entity_id: flow.get("summary") or ""
        for entity_id, flow in steps_of_entities(db, entity, entity_ids).items()
    }


def stages_of_instance(db: Session, instance: ApprovalInstance, *, tasks: list | None = None,
                       names: dict | None = None) -> list[dict]:
    """Các chặng (kèm `branches`) của MỘT phiên — cho `serializer.instance_out(with_details=True)`, để màn chi
    tiết và màn danh sách đọc cùng một khối (G1 mục 8). Nơi gọi đã có danh sách việc và tên thì truyền vào, khỏi đọc lại."""
    if tasks is None:
        tasks = (db.query(ApprovalTask).filter(ApprovalTask.instance_id == instance.id)
                 .order_by(ApprovalTask.node_seq.asc(), ApprovalTask.order_no.asc(), ApprovalTask.id.asc())
                 .all())
    if names is None:
        names = _names_of(db, {t.assignee_employee_id for t in tasks})
    return _instance_steps(instance, tasks, names)["steps"]


def _names_of(db: Session, employee_ids: set[int]) -> dict[int, str]:
    ids = {i for i in employee_ids if i}
    if not ids:
        return {}
    rows = db.query(Employee.id, Employee.full_name).filter(Employee.id.in_(ids)).all()
    return {row.id: row.full_name for row in rows}


def _instance_steps(instance: ApprovalInstance, tasks: list[ApprovalTask],
                    names: dict[int, str]) -> dict:
    grouped: dict[int, list[ApprovalTask]] = {}
    for task in tasks:
        grouped.setdefault(task.node_seq, []).append(task)

    #  ⚠️ Bảng việc CHỈ có chặng đã mở. Bộ máy dựng việc cho chặng `n` đúng lúc
    #  chặng `n-1` ký xong, nên hỏi riêng bảng việc thì luồng hai chặng vừa gửi
    #  đi chỉ ra MỘT chấm — người xem tưởng ký một cái là xong, trong khi còn
    #  giám đốc chưa duyệt.
    #
    #  Tổng số chặng lấy từ BẢN CHỤP luồng nằm trong chính phiếu
    #  (`flow_snapshot`), không phải từ bảng `tab_approval_node` đang sống: phiếu
    #  chạy theo bản chụp của nó, và quản trị sửa luồng giữa chừng thì bảng sống
    #  đã khác. Bản chụp có sẵn trong bản ghi phiên nên không tốn truy vấn nào.
    from . import flow_service

    nodes = [node for node in flow_service.steps(instance.flow_snapshot)
             if getattr(node, "node_kind", NODE_APPROVAL) != NODE_CC]
    planned = _planned_steps(instance, nodes)
    all_seqs = sorted(set(grouped) | set(planned))

    steps = []
    for seq in all_seqs:
        step = _one_step(seq, grouped.get(seq, []), planned.get(seq), instance, names)
        same_stage = [node for node in nodes if node.seq == seq]
        if len(same_stage) > 1 and any(flow_service.branch_mode_of(node) == BRANCH_ALL for node in same_stage):
            _parallel_step(step, same_stage, grouped.get(seq, []), instance, names)
        else:
            _single_branch(step, grouped.get(seq, []))
        steps.append(step)
    current = next((s for s in steps if s["state"] == STEP_CURRENT), None)

    return {
        "instance_id": instance.id,
        "status": instance.status,
        "status_label": INSTANCE_STATUS_LABELS.get(instance.status, ""),
        "current_seq": instance.current_seq,
        "started_by_name": names.get(instance.started_by_employee_id, ""),
        #  Câu rút gọn cho ô hẹp / bản đọc màn hình. Dựng ở BACKEND để mọi màn
        #  đọc cùng một câu — chép luật này sang TypeScript là sớm muộn hai chỗ
        #  nói khác nhau.
        "summary": _summary(instance, steps, current),
        "steps": steps,
    }


def _planned_steps(instance: ApprovalInstance, nodes: list | None = None) -> dict[int, str]:
    """Tên từng chặng theo bản chụp luồng. Khóa = `seq`.

    Bỏ **bước nhận bản sao** (`NODE_CC`): nó không chặn luồng và không sinh việc
    cho ai, nên vẽ nó thành một chấm là bịa ra một chặng phải chờ mà thực tế
    phiếu chạy thẳng qua.

    Nhiều bước cùng `seq` là các NHÁNH song song — chặng chưa mở thì chưa biết
    nhánh nào được chọn, lấy tên nhánh đầu làm nhãn tạm. Sai nhãn ở chặng chưa
    tới còn đỡ hơn giấu hẳn chặng đó đi.

    G1: chặng *chạy mọi nhánh cùng lúc* mang tên "n nhánh cùng lúc" — không có nhánh nào "được chọn".
    """
    from . import flow_service

    if nodes is None:
        nodes = [node for node in flow_service.steps(instance.flow_snapshot)
                 if getattr(node, "node_kind", NODE_APPROVAL) != NODE_CC]
    planned: dict[int, str] = {}
    for node in nodes:
        planned.setdefault(node.seq, node.name or "")
    for seq in planned:
        same_stage = [node for node in nodes if node.seq == seq]
        if len(same_stage) > 1 and any(flow_service.branch_mode_of(node) == BRANCH_ALL for node in same_stage):
            planned[seq] = f"{len(same_stage)} nhánh cùng lúc"
    return planned


def _assignees(group: list[ApprovalTask], names: dict[int, str]) -> list[dict]:
    return [{"employee_id": t.assignee_employee_id,
             "name": names.get(t.assignee_employee_id, ""),
             "status": t.status,
             "decided_at": t.decided_at}
            for t in group]


def _single_branch(step: dict, group: list[ApprovalTask]) -> None:
    """Chặng cách cũ: `branches` một phần tử chép từ chính chặng, các khóa cũ giữ nguyên."""
    node_id = next((t.node_id for t in group if t.node_id), None)
    code = next((t.branch_code for t in group if t.branch_code), "")
    state = step["state"]
    if group and {t.status for t in group if t.status != TASK_CANCELLED} == {TASK_KEPT}:
        state = STEP_KEPT
    step["mode"] = BRANCH_PICK_ONE
    step["branches"] = [{"node_id": node_id, "branch_code": code, "name": step["name"],
                         "state": state, "assignees": step["assignees"]}]
    done = 1 if state in (STEP_DONE, STEP_KEPT) else 0
    step["done_branches"] = done
    step["total_branches"] = 1


def _branch_state(rows: list[ApprovalTask], instance: ApprovalInstance) -> str:
    live = {t.status for t in rows if t.status != TASK_CANCELLED}
    if TASK_REJECTED in live:
        return STEP_REJECTED
    if TASK_PENDING in live:
        return STEP_CURRENT
    if live and live == {TASK_KEPT}:
        return STEP_KEPT
    if live and live <= _FAVOR_STATUSES:
        return STEP_DONE
    if TASK_WAITING in live:
        return STEP_TODO
    if instance.status == INSTANCE_RETURNED:
        #  Chỉ nhánh có người BẤM trả lại mới là *Trả lại* (việc của người bấm bị hủy kèm `decided_at`); nhánh khác chỉ bị
        #  dọn việc theo, nó chưa duyệt chứ không trả lại (Agent 6 góp ý 26/12: Sự cố trả lại mà cả sáu ô hiện Trả lại).
        returned = any(t.status == TASK_CANCELLED and t.decided_at is not None for t in rows)
        return STEP_RETURNED if returned else STEP_TODO
    return STEP_CANCELLED if instance.status not in _OPEN_STATUSES else STEP_TODO


def _parallel_step(step: dict, same_stage: list, group: list[ApprovalTask],
                   instance: ApprovalInstance, names: dict[int, str]) -> None:
    """G1 — chặng chạy cùng lúc: một phần tử `branches` cho mỗi nhánh ĐANG CHẠY (rà Agent 5 L3).

    Chặng chưa mở: mọi nhánh trong bản chụp, trạng thái *chưa tới*. Chặng đã mở: nhánh có việc, cộng nhánh
    kẹt (phiên KẸT ở chặng này và tên nhánh có trong lý do kẹt). Nhánh có điều kiện không khớp thì không hiện.
    """
    from . import flow_service

    opened = bool(group)
    branches = []
    for node in same_stage:
        rows = [t for t in group if t.node_id == node.id]
        if rows:
            state = _branch_state(rows, instance)
        elif not opened:
            state = STEP_TODO if instance.status in _OPEN_STATUSES else STEP_SKIPPED
        elif (instance.status == INSTANCE_BLOCKED and instance.current_seq == node.seq
              and node.name and node.name in (instance.finish_reason or "")):
            state = "blocked"
        else:
            continue
        branches.append({"node_id": node.id, "branch_code": flow_service.branch_code_of(node),
                         "name": node.name or "", "state": state, "assignees": _assignees(rows, names)})

    done = sum(1 for b in branches if b["state"] in (STEP_DONE, STEP_KEPT))
    step["mode"] = BRANCH_ALL
    step["name"] = f"{len(same_stage)} nhánh cùng lúc"
    step["branches"] = branches
    step["done_branches"] = done
    step["total_branches"] = len(branches)
    states = {b["state"] for b in branches}
    if STEP_REJECTED in states:
        step["state"] = STEP_REJECTED
    elif STEP_RETURNED in states:
        step["state"] = STEP_RETURNED
    elif STEP_CURRENT in states or "blocked" in states:
        step["state"] = STEP_CURRENT
    elif branches and done == len(branches):
        step["state"] = STEP_DONE


def _one_step(seq: int, group: list[ApprovalTask], planned_name: str | None,
              instance: ApprovalInstance, names: dict[int, str]) -> dict:
    statuses = {t.status for t in group}

    #  Thứ tự xét CÓ Ý NGHĨA: một chặng bị từ chối vẫn còn những việc khác ở
    #  trạng thái "đã hủy" (bộ máy dọn việc thừa khi phiếu dừng). Xét "đã hủy"
    #  trước thì chặng bị từ chối lại đọc thành chặng bị hủy, và dải chấm mất
    #  đúng thông tin quan trọng nhất — phiếu chết ở đâu.
    if not group:
        #  Chặng chưa mở. Phiếu còn chạy thì nó là việc SẮP tới; phiếu đã dừng
        #  thì nó là chặng KHÔNG BAO GIỜ tới — vẽ nó "đang chờ" là sai hẳn.
        #  Nhưng phiếu DUYỆT XONG mà chặng này không có việc nào thì nó không
        #  chết theo phiếu, nó chỉ không cần chạy: bước tùy chọn, nhánh rẽ không
        #  đi vào, hoặc luồng nhảy cóc. Đó là STEP_SKIPPED.
        if instance.status in _OPEN_STATUSES:
            state = STEP_TODO
        elif instance.status == INSTANCE_APPROVED:
            state = STEP_SKIPPED
        else:
            state = STEP_CANCELLED
    elif TASK_REJECTED in statuses:
        state = STEP_REJECTED
    elif TASK_PENDING in statuses:
        state = STEP_CURRENT
    elif statuses <= _FAVOR_STATUSES:
        state = STEP_DONE
    elif statuses & _FAVOR_STATUSES and (instance.status == INSTANCE_APPROVED or (instance.current_seq or 0) > seq):
        #  Bước nhiều người, một người ký là đủ: việc của những người còn lại bị hủy theo. Phiếu đã đi QUA bước này nên bước
        #  đã xong, không phải bị hủy.
        state = STEP_DONE
    elif TASK_WAITING in statuses:
        state = STEP_TODO
    elif TASK_CANCELLED in statuses:
        #  Việc bị hủy vì phiếu bị TRẢ VỀ hay bị RÚT — hai chuyện khác nhau, và
        #  chỉ trạng thái phiên mới phân biệt được.
        state = STEP_RETURNED if instance.status == INSTANCE_RETURNED else STEP_CANCELLED
    else:
        state = STEP_TODO

    #  PHIÊN CÒN MỞ thì chặng `current_seq` là chặng ĐANG CHỜ — kể cả khi bảng
    #  việc không nói được điều đó. Hai ca có thật, đều từ app đặt xe cũ:
    #
    #  · chặng chưa có dòng việc nào (`STEP_TODO`): bản nạp chỉ dựng việc cho
    #    chặng ĐÃ ký, nên phiếu ký xong chặng 1 rồi nằm chờ Pháp chế ở chặng 3
    #    không có chấm nào sáng (DD000864, 19/09/2026);
    #  · chặng chỉ còn việc đã hủy (`STEP_CANCELLED`): Pháp chế trả về cho sửa,
    #    người nộp sửa rồi gửi lại đúng chặng đó — vòng cũ bị hủy nhưng chặng
    #    thì đang chờ lại, vẽ "đã hủy" là đọc thành phiếu chết (DD000865).
    #
    #  Chỉ đè lên hai trạng thái đó: chặng ĐÃ KÝ hay BỊ TỪ CHỐI là chuyện đã
    #  rồi, `current_seq` không nói ngược lại được.
    if (instance.status in _OPEN_STATUSES and seq == instance.current_seq
            and state in (STEP_TODO, STEP_CANCELLED)):
        state = STEP_CURRENT

    return {
        "seq": seq,
        #  Tên từ VIỆC trước, tên từ bản chụp sau: việc mang tên chặng lúc phiếu
        #  thật sự chạy qua, còn bản chụp chỉ là dự định.
        "name": (group[0].node_name if group else "") or planned_name or "",
        "state": state,
        #  Danh sách người, không phải một người: một chặng khai nhiều người
        #  duyệt là chuyện thường (bất kỳ ai trong nhóm, hoặc đủ số phiếu).
        #  Chặng chưa mở thì RỖNG — chưa ai được giao, và đoán trước tên người
        #  duyệt là nói sai ngay khi có ủy quyền hoặc chuyển người xử lý.
        "assignees": _assignees(group, names),
    }


#  Việc CÒN SỐNG ở một chặng: đang chờ người này, hoặc chờ tới lượt (bước lần
#  lượt). Mọi trạng thái khác đã xong chuyện hoặc đã bị hủy.
_LIVE_TASK_STATUSES = (TASK_PENDING, TASK_WAITING)


def _unique_names(names) -> list[str]:
    """Bỏ tên rỗng và tên trùng, GIỮ NGUYÊN thứ tự gặp.

    Một người có thể giữ hai việc cùng chặng (hai nhánh song song) — kể tên họ
    hai lần thì người đọc tưởng phải chờ hai chữ ký của hai người khác nhau.
    """
    return list(dict.fromkeys(name for name in names if name))


def _summary(instance: ApprovalInstance, steps: list[dict], current: dict | None) -> str:
    total = len(steps)
    if instance.status == INSTANCE_APPROVED:
        return f"Đã duyệt đủ {total}/{total} chặng" if total else "Đã duyệt"
    if instance.status == INSTANCE_REJECTED:
        stopped = next((s for s in steps if s["state"] == STEP_REJECTED), None)
        return f"Dừng ở chặng {stopped['seq']}/{total} · bị từ chối" if stopped else "Bị từ chối"
    if instance.status == INSTANCE_RETURNED:
        return "Đã trả về người nộp để chỉnh sửa"
    if instance.status == INSTANCE_WITHDRAWN:
        return "Người nộp đã rút phiếu"
    if instance.status == INSTANCE_BLOCKED:
        #  Kẹt KHÔNG được đọc thành "đang chờ": không có ai để chờ cả, phải có
        #  người vào khai lại luồng thì phiếu mới nhúc nhích.
        return "Kẹt — chưa tìm được người duyệt"
    if instance.status == INSTANCE_RUNNING and current and current.get("mode") == BRANCH_ALL:
        #  G1: chặng 11 người ở sáu nhánh mà kể hết tên thì câu tóm tắt vô dụng — nói số nhánh đã xong.
        return (f"Đang ở chặng {current['seq']}/{total} · "
                f"{current['done_branches']}/{current['total_branches']} nhánh đã duyệt")
    if instance.status == INSTANCE_RUNNING and current:
        #  ⚠️ Chỉ người CÒN GIỮ việc. `assignees` mang MỌI việc của chặng, kể cả
        #  việc đã hủy khi luồng bị sửa hoặc khi chuyển người xử lý — liệt kê tất
        #  thì câu tóm tắt đọc ra *"Đang ở chặng 1/2 · Dego Admin, Trưởng phòng
        #  Thu mua, Dego Admin"*: ba cái tên cho một chặng một người, trong đó
        #  hai cái đã không còn liên quan và một cái lặp lại (NP006, 07/09/2026).
        #  Người xem đếm tên để biết còn phải chờ mấy chữ ký, nên tên thừa ở đây
        #  là số liệu sai chứ không phải chữ thừa.
        who = ", ".join(
            _unique_names(a["name"] for a in current["assignees"]
                          if a["status"] in _LIVE_TASK_STATUSES))
        position = f"Đang ở chặng {current['seq']}/{total}"
        if who:
            return f"{position} · {who}"
        #  Không biết tên người thì nói TÊN CHẶNG — "Đang ở chặng 3/3" một mình
        #  đúng nhưng vô dụng, người xem vẫn phải mở phiếu ra mới biết đang nằm
        #  ở đâu. Chặng nạp từ app cũ không có ai được giao trong ERP (việc duyệt
        #  vẫn nằm bên app cũ) nên đây là đường thường gặp, không phải ngoại lệ.
        return f"{position} · {current['name']}" if current["name"] else position
    return INSTANCE_STATUS_LABELS.get(instance.status, "")


def pending_assignees(db: Session, entity: str, entity_ids: list[int]) -> dict[int, set[int]]:
    """Ai ĐANG có việc treo trên từng chứng từ. Khóa = `entity_id`.

    Dùng cho luật quyền đọc: người đang được giao ký thì mở được tờ chứng từ dù
    phạm vi dữ liệu của họ không với tới. Xem `leave/approval_bridge._can_read`.
    """
    ids = [i for i in dict.fromkeys(entity_ids) if i]
    if not ids:
        return {}

    rows = (
        db.query(ApprovalInstance.entity_id, ApprovalTask.assignee_employee_id)
        .join(ApprovalTask, ApprovalTask.instance_id == ApprovalInstance.id)
        .filter(ApprovalInstance.entity == entity,
                ApprovalInstance.entity_id.in_(ids),
                ApprovalTask.status == TASK_PENDING)
        .all()
    )
    result: dict[int, set[int]] = {}
    for entity_id, employee_id in rows:
        result.setdefault(entity_id, set()).add(employee_id)
    return result


def has_pending_task(db: Session, entity: str, entity_id: int, employee_id: int) -> bool:
    """Người này có đang được giao ký chứng từ này không?

    ⚠️ Chỉ xét việc **đang treo** (`TASK_PENDING`), không xét việc đã xử lý.
    Ký xong là quyền đọc mở thêm đó đóng lại — người duyệt vẫn xem lại được
    phiếu mình đã ký ở khối "Tôi đã duyệt gần đây", nơi dữ liệu đã lọc sẵn theo
    chính họ. Nới rộng hơn thì mỗi lượt ký lại nới thêm một tờ vào tầm nhìn của
    một người, và phạm vi dữ liệu cứ phình ra theo thời gian mà không ai rà.
    """
    if not employee_id:
        return False
    return db.query(
        db.query(ApprovalTask.id)
        .join(ApprovalInstance, ApprovalInstance.id == ApprovalTask.instance_id)
        .filter(ApprovalInstance.entity == entity,
                ApprovalInstance.entity_id == entity_id,
                #  ⚠️ Phiên phải CÒN MỞ. Việc treo trên một phiên đã đóng là dữ
                #  liệu lệch (sửa luồng đúng lúc người ta vừa ký — xem
                #  `flow_sync_service._reload_open`), và ở đây nó biến thành
                #  quyền ĐỌC chứng từ không bao giờ hết hạn. Hộp việc đã lọc
                #  như vậy từ đầu; chỗ này thì quên.
                ApprovalInstance.status.in_(INSTANCE_OPEN_STATUSES),
                ApprovalTask.assignee_employee_id == employee_id,
                ApprovalTask.status == TASK_PENDING)
        .exists()
    ).scalar()


def filter_pending_for_me(query, model, entity: str, employee_id: int):
    """Ô lọc *Chờ tôi duyệt* cho danh sách chứng từ chạy bằng bộ máy duyệt (G1, plan sản xuất mục 15 điều 14).

    Chồng lên câu truy vấn danh sách đã lọc phạm vi XEM: chỉ giữ chứng từ mà `employee_id` đang giữ một việc
    CÒN TREO trên phiên còn mở — cùng điều kiện với `has_pending_task`, viết thành một câu con để không truy vấn
    từng dòng. Chặng chạy cùng lúc thì người ở bất kỳ nhánh nào còn chờ đều thấy phiếu. Không gắn nhân sự thì rỗng.
    """
    from sqlalchemy import false

    if not employee_id:
        return query.filter(false())
    pending_ids = (
        select(ApprovalInstance.entity_id)
        .join(ApprovalTask, ApprovalTask.instance_id == ApprovalInstance.id)
        .where(ApprovalInstance.entity == entity,
               ApprovalInstance.status.in_(INSTANCE_OPEN_STATUSES),
               ApprovalTask.assignee_employee_id == employee_id,
               ApprovalTask.status == TASK_PENDING)
    )
    return query.filter(model.id.in_(pending_ids))


def my_branch_codes(db: Session, entity: str, entity_id: int, employee_id: int) -> list[str]:
    """Mã nhánh mà `employee_id` đang giữ việc CÒN TREO trên phiên còn mở của chứng từ (G1, hợp đồng API Sản xuất
    mục 4: khung ghi của bộ phận quyết `can_edit` theo danh sách này). Không gắn nhân sự thì rỗng."""
    if not employee_id or not entity_id:
        return []
    rows = (db.query(ApprovalTask.branch_code)
            .join(ApprovalInstance, ApprovalInstance.id == ApprovalTask.instance_id)
            .filter(ApprovalInstance.entity == entity,
                    ApprovalInstance.entity_id == entity_id,
                    ApprovalInstance.status.in_(INSTANCE_OPEN_STATUSES),
                    ApprovalTask.assignee_employee_id == employee_id,
                    ApprovalTask.status == TASK_PENDING)
            .distinct().all())
    return sorted(code for (code,) in rows if code)

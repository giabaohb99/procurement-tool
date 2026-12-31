"""Bước một nhánh có nhiều người, một người ký là đủ: việc của người còn lại bị hủy theo, bước vẫn phải là *đã xong*."""
from types import SimpleNamespace

import pytest

from app.modules.approval import steps_service as steps

APPROVED, CANCELLED = steps.TASK_APPROVED, steps.TASK_CANCELLED
OPEN = next(iter(steps._OPEN_STATUSES))


@pytest.mark.parametrize("statuses, instance_status, current_seq, expected", [
    ([APPROVED, CANCELLED], steps.INSTANCE_APPROVED, 2, steps.STEP_DONE),
    ([APPROVED, CANCELLED], OPEN, 2, steps.STEP_DONE),
    ([APPROVED, CANCELLED], steps.INSTANCE_RETURNED, 2, steps.STEP_DONE),
    ([APPROVED, CANCELLED], steps.INSTANCE_RETURNED, 1, steps.STEP_RETURNED),
    ([CANCELLED, CANCELLED], steps.INSTANCE_RETURNED, 1, steps.STEP_RETURNED),
])
def test_buoc_nhieu_nguoi(statuses, instance_status, current_seq, expected):
    tasks = [SimpleNamespace(status=s, assignee_employee_id=1, decided_at=None, node_name="Pháp lý") for s in statuses]
    instance = SimpleNamespace(status=instance_status, current_seq=current_seq)
    assert steps._one_step(1, tasks, None, instance, {})["state"] == expected

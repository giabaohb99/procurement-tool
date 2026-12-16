"""Patch for `multiply-bench-db.py`: the real local DB has ZERO rows in
`tab_work_task_assignee`/`tab_work_task_label` (checked after restore — not a
script bug, there is simply no PIC/label data entered locally), so multiplying
them produced 0 rows and the work report's "pic" dimension (one of the two
heaviest dimensions named in the load-test task) would be tested empty.

Synthesizes ONE PIC assignee per work_task row (all 100,008 of them, both the
original top-level tasks and their multiplied copies), anchored on a real
employee id (231 — a real id already used across every work list's
membership in the sample data) and cycled the same way every other table in
`multiply-bench-db.py` cycles identity columns: `j = task.id % emp_span`,
employee_id = 231 (j=0) or 231 + j*OFFSET_UNIT (an existing multiplied copy of
employee 231) — bounded to ~19 distinct synthetic PICs, not one-per-row.

Run from inside the `api` container: `python3 /tmp/synthesize-work-task-pic.py`
"""
from __future__ import annotations

import pymysql

OFFSET_UNIT = 10_000_000
ANCHOR_EMPLOYEE_ID = 231
EMP_SPAN = 19  # k_emp (18) + 1, must match multiply-bench-db.py's multiply_employee()

conn = pymysql.connect(
    host="procurement-bench-db", port=3306, user="root", password="bench_root_pw",
    database="procurement", charset="utf8mb4", autocommit=True,
)

with conn.cursor() as cur:
    n = cur.execute(f"""
        INSERT INTO tab_work_task_assignee (task_id, employee_id, kind, created_at, created_by, updated_at, updated_by)
        SELECT w.id,
            (CASE WHEN (w.id % {EMP_SPAN}) = 0 THEN {ANCHOR_EMPLOYEE_ID}
                  ELSE {ANCHOR_EMPLOYEE_ID} + (w.id % {EMP_SPAN}) * {OFFSET_UNIT} END),
            1, w.created_at, w.created_by, w.updated_at, w.updated_by
        FROM tab_work_task w
        WHERE w.parent_id IS NULL AND w.kind = 1
    """)
    print(f"tab_work_task_assignee synthesized: {n}")
    cur.execute("SELECT COUNT(*) FROM tab_work_task_assignee")
    print("final count:", cur.fetchone()[0])

"""Multiply report-feeding tables in the THROWAWAY bench MySQL container (never the real DB).

Run from inside the `api` container (reaches bench DB via Docker network alias
`procurement-bench-db`): `python3 /tmp/multiply-bench-db.py`

Strategy (same spirit as the previous load test's proven method — plain SQL
INSERT...SELECT with id offsets — but using a generated number table instead of
looping once per copy in Python, because some multipliers here are in the tens
of thousands, too many round trips to issue one INSERT per copy):

  - OFFSET_UNIT = 10,000,000 per copy index `n` (1..K). Copy `n` of a row whose
    original id is `id` gets new id = id + n*OFFSET_UNIT. Each table's own `id`
    space is independent (separate AUTO_INCREMENT per table), so reusing the
    same offset unit across tables cannot collide.
  - True parent/child pairs multiplied in the SAME pass share the same `n`, so
    the child's FK recomputes to exactly the parent copy's new id
    (request_id, instance_id, task_id, seal_request_id).
  - `approval_instance.entity_id` is the one cross-table reference that MUST
    resolve to a row that actually exists (the report's visibility filter does
    `entity_id IN (scoped ids of that entity table)` — a dangling id just
    silently drops the row instead of crashing, which would quietly undercount
    the very thing being stress-tested). It cycles through the already-multiplied
    source table's valid copy range via `j = n MOD (K_source + 1)`.
  - "Identity" actor columns explicitly named as heaviest dimensions to test
    (employee/requester/pic/approver/drafter) use the same `j = n MOD (K_emp+1)`
    cycle against the multiplied EMPLOYEE id range, so group_by on these stays
    a realistic bounded cardinality instead of exploding to one group per row.
  - Every other FK/catalog column (company_id, department_id, leave_type_id,
    doc_type_id, seal_type_id, vehicle/driver id, clerk/signer/owner/creator
    ids) is copied verbatim from the source row — preserves whatever variety
    the real sample already has, zero risk of dangling refs.
  - Unique string columns get a `-<letter><n>` suffix. `tab_document.doc_code`/
    `issue_year`/`seq_no` are forced NULL on copies instead (MySQL allows
    multiple NULLs in a UNIQUE key; the report never reads doc_code anyway).
  - Date/datetime/ISO-string-date driver columns shift by `n MOD 36` months
    back, spreading rows over the requested 3-year window.

Idempotent-ish: re-running after a partial failure will DOUBLE-count already
inserted copies (no dedup key check) — on failure, drop+recreate the bench
container and restore the dump again rather than re-running on half-done data.
"""
from __future__ import annotations

import sys

import pymysql

OFFSET_UNIT = 10_000_000

conn = pymysql.connect(
    host="procurement-bench-db", port=3306, user="root", password="bench_root_pw",
    database="procurement", charset="utf8mb4", autocommit=True,
)


def run(sql: str, label: str = "") -> int:
    with conn.cursor() as cur:
        n = cur.execute(sql)
        if label:
            print(f"  [{label}] affected={n}")
        return n


def scalar(sql: str):
    with conn.cursor() as cur:
        cur.execute(sql)
        row = cur.fetchone()
        return row[0] if row else None


def count(table: str) -> int:
    return scalar(f"SELECT COUNT(*) FROM {table}")


def build_seq_table(max_n: int = 100_000) -> None:
    print(f"Building tmp_seq 1..{max_n} ...")
    run("DROP TABLE IF EXISTS tmp_seq")
    run("CREATE TABLE tmp_seq (n INT PRIMARY KEY)")
    #  Regular (not TEMPORARY) table — MySQL forbids referencing the same
    #  TEMPORARY table twice in one query (error 1137), and this one is
    #  self-cross-joined 5x below.
    run("DROP TABLE IF EXISTS tmp_digits")
    run("CREATE TABLE tmp_digits (d INT PRIMARY KEY)")
    run("INSERT INTO tmp_digits (d) VALUES (0),(1),(2),(3),(4),(5),(6),(7),(8),(9)")
    run(f"""
        INSERT INTO tmp_seq (n)
        SELECT a.d + b.d*10 + c.d*100 + d.d*1000 + e.d*10000 + 1 AS n
        FROM tmp_digits a, tmp_digits b, tmp_digits c, tmp_digits d, tmp_digits e
        WHERE a.d + b.d*10 + c.d*100 + d.d*1000 + e.d*10000 + 1 <= {max_n}
    """, "seq-fill")
    actual = count("tmp_seq")
    print(f"  tmp_seq rows = {actual}")
    assert actual == max_n, f"expected {max_n} seq rows, got {actual}"


def k_for(base: int, target: int) -> int:
    """Smallest K (copies) so base*(K+1) >= target."""
    import math
    k = max(0, math.ceil(target / base) - 1)
    return k


# ──────────────────────────────────────────────────────────────────────────
# 1. tab_employee — base copied with code suffix, hire/resign/created shifted,
#    manager_id reset to 0 (avoid referencing a manager id that doesn't exist
#    for that same copy — cheap to just break the hierarchy for synthetic rows).
# ──────────────────────────────────────────────────────────────────────────
def multiply_employee(target: int = 5000) -> int:
    base = count("tab_employee")
    k = k_for(base, target)
    print(f"tab_employee: base={base} -> k={k} (final~{base*(k+1)})")
    cols = """code, full_name, email, phone, company_id, department_id, position, role_name,
        status, is_active, id, created_at, created_by, updated_at, updated_by, hire_date, gender,
        place_of_birth, ethnicity, religion, personal_email, tax_code, major, work_location,
        permanent_address, current_address, bank_account_no, bank_account_name, bank_name,
        bank_branch, id_number, id_issue_place, id_front_image, id_back_image,
        social_insurance_no, health_care_place, health_care_code, marital_status, children_count,
        education_level, employment_type, job_level, date_of_birth, resign_date, id_issue_date,
        id_expiry_date, manager_id, extra_fields, position_id, legacy_id"""
    run(f"""
        INSERT INTO tab_employee ({cols})
        SELECT CONCAT(code,'-E',s.n), full_name, email, phone, company_id, department_id, position,
            role_name, status, is_active, id + s.n*{OFFSET_UNIT},
            DATE_SUB(created_at, INTERVAL (s.n % 36) MONTH), created_by,
            DATE_SUB(updated_at, INTERVAL (s.n % 36) MONTH), updated_by,
            CASE WHEN hire_date IS NULL THEN NULL ELSE DATE_SUB(hire_date, INTERVAL (s.n % 36) MONTH) END,
            gender, place_of_birth, ethnicity, religion, personal_email, tax_code, major,
            work_location, permanent_address, current_address, bank_account_no, bank_account_name,
            bank_name, bank_branch, id_number, id_issue_place, '', '', social_insurance_no,
            health_care_place, health_care_code, marital_status, children_count, education_level,
            employment_type, job_level, date_of_birth,
            CASE WHEN resign_date IS NULL THEN NULL ELSE DATE_SUB(resign_date, INTERVAL (s.n % 36) MONTH) END,
            id_issue_date, id_expiry_date, 0, extra_fields, position_id, ''
        FROM tab_employee e CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND e.id < {OFFSET_UNIT}
    """, "employee-multiply")
    final = count("tab_employee")
    print(f"  tab_employee final={final}")
    return k


# ──────────────────────────────────────────────────────────────────────────
# 2. tab_leave_request + tab_leave_request_line.
#    employee_id uses bounded cycling into the employee pool (heaviest dim).
# ──────────────────────────────────────────────────────────────────────────
def multiply_leave(k_emp: int, target_req: int = 60_000) -> int:
    """Returns K (copies count) used for tab_leave_request — the caller needs
    it to cycle `tab_approval_instance.entity_id` into a valid leave_request id."""
    base = count("tab_leave_request")
    k = k_for(base, target_req)
    emp_span = k_emp + 1
    print(f"tab_leave_request: base={base} -> k={k} (final~{base*(k+1)}), emp cycle span={emp_span}")
    cols = """code, company_id, department_id, employee_id, leave_type_id, from_date, to_date,
        from_session, to_session, unit, total_days, reason, contact_phone, contact_address, status,
        approval_instance_id, document_id, submitted_at, decided_at, decision_note, is_deleted, id,
        created_at, created_by, updated_at, updated_by, from_time, to_time"""
    emp_expr = f"""(CASE WHEN employee_id = 0 THEN 0
        WHEN (s.n % {emp_span}) = 0 THEN employee_id
        ELSE employee_id + (s.n % {emp_span}) * {OFFSET_UNIT} END)"""
    run(f"""
        INSERT INTO tab_leave_request ({cols})
        SELECT CONCAT(code,'-N',s.n), company_id, department_id, {emp_expr}, leave_type_id,
            DATE_SUB(from_date, INTERVAL (s.n % 36) MONTH), DATE_SUB(to_date, INTERVAL (s.n % 36) MONTH),
            from_session, to_session, unit, total_days, reason, contact_phone, contact_address, status,
            0, 0,
            CASE WHEN submitted_at IS NULL THEN NULL ELSE DATE_SUB(submitted_at, INTERVAL (s.n % 36) MONTH) END,
            CASE WHEN decided_at IS NULL THEN NULL ELSE DATE_SUB(decided_at, INTERVAL (s.n % 36) MONTH) END,
            decision_note, is_deleted, id + s.n*{OFFSET_UNIT},
            DATE_SUB(created_at, INTERVAL (s.n % 36) MONTH), created_by,
            DATE_SUB(updated_at, INTERVAL (s.n % 36) MONTH), updated_by, from_time, to_time
        FROM tab_leave_request r CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND r.id < {OFFSET_UNIT}
    """, "leave_request-multiply")
    #  Base lines — one copy per original line, same n as its parent request.
    run(f"""
        INSERT INTO tab_leave_request_line
            (id, request_id, leave_type_id, days, sort_order, created_at, created_by, updated_at, updated_by)
        SELECT l.id + s.n*{OFFSET_UNIT}, l.request_id + s.n*{OFFSET_UNIT}, l.leave_type_id, l.days,
            l.sort_order, DATE_SUB(l.created_at, INTERVAL (s.n % 36) MONTH), l.created_by,
            DATE_SUB(l.updated_at, INTERVAL (s.n % 36) MONTH), l.updated_by
        FROM tab_leave_request_line l CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND l.id < {OFFSET_UNIT}
    """, "leave_request_line-base")
    #  Extra second line on ~1/3 of copies (different leave_type) to reach the ~1.3x line:request ratio.
    run(f"""
        INSERT INTO tab_leave_request_line
            (id, request_id, leave_type_id, days, sort_order, created_at, created_by, updated_at, updated_by)
        SELECT l.id + s.n*{OFFSET_UNIT} + 5000000, l.request_id + s.n*{OFFSET_UNIT},
            ((l.leave_type_id % 7) + 1), 1, l.sort_order + 1,
            DATE_SUB(l.created_at, INTERVAL (s.n % 36) MONTH), l.created_by,
            DATE_SUB(l.updated_at, INTERVAL (s.n % 36) MONTH), l.updated_by
        FROM tab_leave_request_line l CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND l.id < {OFFSET_UNIT} AND (s.n % 3) = 0
    """, "leave_request_line-extra")
    print(f"  tab_leave_request final={count('tab_leave_request')}, "
          f"tab_leave_request_line final={count('tab_leave_request_line')}")
    return k


# ──────────────────────────────────────────────────────────────────────────
# 3. tab_leave_balance — unique(employee_id, year, leave_type_id). Uses a
#    2-factor split of `n`: j (employee cycle, bounded) and cycle (year shift),
#    so (employee_id_new, year_new) is always distinct per original row.
# ──────────────────────────────────────────────────────────────────────────
def multiply_leave_balance(k_emp: int, target: int = 15_000) -> None:
    base = count("tab_leave_balance")
    k = k_for(base, target)
    emp_span = k_emp + 1
    print(f"tab_leave_balance: base={base} -> k={k} (final~{base*(k+1)}), emp_span={emp_span}")
    cols = """employee_id, year, leave_type_id, company_id, allocated_days, seniority_days,
        carried_days, adjusted_days, used_days, pending_days, note, id, created_at, created_by,
        updated_at, updated_by, carried_out_days, carried_expired_days"""
    j_expr = f"(s.n % {emp_span})"
    cycle_expr = f"(s.n DIV {emp_span})"
    emp_expr = f"""(CASE WHEN employee_id = 0 THEN 0 WHEN {j_expr} = 0 THEN employee_id
        ELSE employee_id + {j_expr} * {OFFSET_UNIT} END)"""
    run(f"""
        INSERT INTO tab_leave_balance ({cols})
        SELECT {emp_expr}, (year - {cycle_expr}), leave_type_id, company_id, allocated_days,
            seniority_days, carried_days, adjusted_days, used_days, pending_days, note,
            id + s.n*{OFFSET_UNIT}, created_at, created_by, updated_at, updated_by,
            carried_out_days, carried_expired_days
        FROM tab_leave_balance b CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND b.id < {OFFSET_UNIT}
    """, "leave_balance-multiply")
    print(f"  tab_leave_balance final={count('tab_leave_balance')}")


# ──────────────────────────────────────────────────────────────────────────
# 4. tab_vehicle_booking — start_time/end_time/dispatched_at/approved_at/
#    actual_*_time are VARCHAR(20) ISO strings ('YYYY-MM-DDTHH:MM'), shifted
#    via STR_TO_DATE/DATE_FORMAT round-trip. requester_id bounded-cycled
#    (heaviest dim "requester"); assigned_vehicle_id/assigned_driver_id left
#    verbatim (small catalogs, unaffected).
# ──────────────────────────────────────────────────────────────────────────
def _iso_shift(col: str, n_expr: str = "s.n") -> str:
    """Shift an ISO-ish 'YYYY-MM-DDTHH:MM[:SS]' string column back by up to 36
    months. Real data has BOTH 16-char (no seconds) and 19-char (with
    seconds) values for the same column — `STR_TO_DATE` with a fixed format
    throws 'Truncated incorrect datetime value' on the other length, so pick
    the format by length and always format the result back WITHOUT seconds
    (good enough for a report date filter, and keeps every row the same
    shape as the common case)."""
    return (f"CASE WHEN {col} = '' OR {col} IS NULL THEN {col} ELSE "
            f"DATE_FORMAT(DATE_SUB(STR_TO_DATE({col}, "
            f"IF(CHAR_LENGTH({col}) > 16, '%Y-%m-%dT%H:%i:%s', '%Y-%m-%dT%H:%i')), "
            f"INTERVAL ({n_expr} % 36) MONTH), '%Y-%m-%dT%H:%i') END")


def multiply_vehicle_booking(k_emp: int, target: int = 50_000) -> int:
    base = count("tab_vehicle_booking")
    k = k_for(base, target)
    emp_span = k_emp + 1
    print(f"tab_vehicle_booking: base={base} -> k={k} (final~{base*(k+1)})")
    cols = """code, purpose, start_location, end_location, start_time, end_time, passenger_count,
        attendees, contact_phone, is_round_trip, requester, requester_id, department_id, company_id,
        first_approver_id, status, note, assigned_vehicle_id, assigned_driver_id, dispatched_by,
        dispatched_at, driver_status, is_deleted, id, created_at, created_by, updated_at, updated_by,
        request_type, stops, goods_name, goods_size, sender_name, sender_phone, receiver_name,
        receiver_phone, special_instructions, actual_start_time, actual_end_time, distance_km, cost,
        is_self_drive, license_number, license_class, requester_email, requester_phone,
        requester_role, approved_at, approved_by, legacy_id"""
    req_expr = f"""(CASE WHEN requester_id = 0 THEN 0
        WHEN (s.n % {emp_span}) = 0 THEN requester_id
        ELSE requester_id + (s.n % {emp_span}) * {OFFSET_UNIT} END)"""
    run(f"""
        INSERT INTO tab_vehicle_booking ({cols})
        SELECT CONCAT(code,'-K',s.n), purpose, start_location, end_location,
            {_iso_shift('start_time')}, {_iso_shift('end_time')}, passenger_count, attendees,
            contact_phone, is_round_trip, requester, {req_expr}, department_id, company_id,
            first_approver_id, status, note, assigned_vehicle_id, assigned_driver_id, dispatched_by,
            {_iso_shift('dispatched_at')}, driver_status, is_deleted, id + s.n*{OFFSET_UNIT},
            DATE_SUB(created_at, INTERVAL (s.n % 36) MONTH), created_by,
            DATE_SUB(updated_at, INTERVAL (s.n % 36) MONTH), updated_by, request_type, stops,
            goods_name, goods_size, sender_name, sender_phone, receiver_name, receiver_phone,
            special_instructions, {_iso_shift('actual_start_time')}, {_iso_shift('actual_end_time')},
            distance_km, cost, is_self_drive, license_number, license_class, requester_email,
            requester_phone, requester_role, {_iso_shift('approved_at')}, approved_by, ''
        FROM tab_vehicle_booking v CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND v.id < {OFFSET_UNIT}
    """, "vehicle_booking-multiply")
    print(f"  tab_vehicle_booking final={count('tab_vehicle_booking')}")
    return k


# ──────────────────────────────────────────────────────────────────────────
# 5. tab_seal_request + tab_seal_request_company.
#    requester_id + completed_by (clerk) bounded-cycled; approved_at/
#    completed_at are VARCHAR(20) 'YYYY-MM-DD HH:MM' (space, no seconds).
# ──────────────────────────────────────────────────────────────────────────
def _iso_shift_space(col: str) -> str:
    return (f"CASE WHEN {col} = '' OR {col} IS NULL THEN {col} ELSE "
            f"DATE_FORMAT(DATE_SUB(STR_TO_DATE({col}, '%Y-%m-%d %H:%i'), "
            f"INTERVAL (s.n % 36) MONTH), '%Y-%m-%d %H:%i') END")


def multiply_seal_request(k_emp: int, target: int = 30_000) -> int:
    base = count("tab_seal_request")
    k = k_for(base, target)
    emp_span = k_emp + 1
    print(f"tab_seal_request: base={base} -> k={k} (final~{base*(k+1)})")
    cols = """code, title, purpose, seal_type_id, department_id, company_id, requester, requester_id,
        first_approver_id, status, note, is_deleted, id, created_at, created_by, updated_at,
        updated_by, copies, requester_email, requester_phone, requester_role, approved_at,
        completed_at, completed_by, approved_by, legacy_id"""
    req_expr = f"""(CASE WHEN requester_id = 0 THEN 0
        WHEN (s.n % {emp_span}) = 0 THEN requester_id
        ELSE requester_id + (s.n % {emp_span}) * {OFFSET_UNIT} END)"""
    clerk_expr = f"""(CASE WHEN completed_by = 0 THEN 0
        WHEN (s.n % {emp_span}) = 0 THEN completed_by
        ELSE completed_by + (s.n % {emp_span}) * {OFFSET_UNIT} END)"""
    run(f"""
        INSERT INTO tab_seal_request ({cols})
        SELECT CONCAT(code,'-D',s.n), title, purpose, seal_type_id, department_id, company_id,
            requester, {req_expr}, first_approver_id, status, note, is_deleted, id + s.n*{OFFSET_UNIT},
            DATE_SUB(created_at, INTERVAL (s.n % 36) MONTH), created_by,
            DATE_SUB(updated_at, INTERVAL (s.n % 36) MONTH), updated_by, copies, requester_email,
            requester_phone, requester_role, {_iso_shift_space('approved_at')},
            {_iso_shift_space('completed_at')}, {clerk_expr}, approved_by, ''
        FROM tab_seal_request r CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND r.id < {OFFSET_UNIT}
    """, "seal_request-multiply")
    run(f"""
        INSERT INTO tab_seal_request_company (id, seal_request_id, company_id, created_at, created_by, updated_at, updated_by)
        SELECT c.id + s.n*{OFFSET_UNIT} + 7000000, c.seal_request_id + s.n*{OFFSET_UNIT}, c.company_id,
            c.created_at, c.created_by, c.updated_at, c.updated_by
        FROM tab_seal_request_company c CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND c.id < {OFFSET_UNIT}
    """, "seal_request_company-multiply")
    print(f"  tab_seal_request final={count('tab_seal_request')}, "
          f"tab_seal_request_company final={count('tab_seal_request_company')}")
    return k


# ──────────────────────────────────────────────────────────────────────────
# 6. tab_document — doc_code/issue_year/seq_no forced NULL on copies (dodges
#    all 3 UNIQUE constraints; report never reads doc_code). drafter bounded-
#    cycled (heaviest dim "drafter"); owner/signer verbatim.
# ──────────────────────────────────────────────────────────────────────────
def multiply_document(k_emp: int, target: int = 50_000) -> int:
    base = count("tab_document")
    k = k_for(base, target)
    emp_span = k_emp + 1
    print(f"tab_document: base={base} -> k={k} (final~{base*(k+1)})")
    cols = """origin, doc_code, issue_number, seq_no, issue_year, legacy_code, doc_type_id,
        company_id, department_id, owner_employee_id, drafter_employee_id, signer_employee_id,
        title, summary, keywords, secrecy_level, urgency, status, effective_date, expire_date,
        current_version_id, document_request_id, source_document_id, clone_status,
        clone_source_version_id, apply_mode, cloned_at, cloned_by, clone_note, legal_issuer,
        legal_url, book_id, book_seq_no, book_year, is_active, id, created_at, created_by,
        updated_at, updated_by, numbering_rule_id, issued_at, next_review_date,
        clone_assignee_employee_id, clone_due_date, clone_handled_at, recipient_summary, copies,
        register_note, needs_review, needs_review_note, storage_location, attachment_view_until,
        metadata, issue_mailbox_id, content_mode"""
    drafter_expr = f"""(CASE WHEN drafter_employee_id IS NULL THEN NULL
        WHEN (s.n % {emp_span}) = 0 THEN drafter_employee_id
        ELSE drafter_employee_id + (s.n % {emp_span}) * {OFFSET_UNIT} END)"""
    run(f"""
        INSERT INTO tab_document ({cols})
        SELECT origin, NULL, CONCAT(issue_number,'-T',s.n), NULL, NULL, legacy_code, doc_type_id,
            company_id, department_id, owner_employee_id, {drafter_expr}, signer_employee_id,
            title, summary, keywords, secrecy_level, urgency, status,
            CASE WHEN effective_date IS NULL THEN NULL ELSE DATE_SUB(effective_date, INTERVAL (s.n % 36) MONTH) END,
            CASE WHEN expire_date IS NULL THEN NULL ELSE DATE_SUB(expire_date, INTERVAL (s.n % 36) MONTH) END,
            NULL, NULL, NULL, 0, NULL, apply_mode, NULL, 0, '', legal_issuer, legal_url, NULL, NULL,
            NULL, is_active, id + s.n*{OFFSET_UNIT}, DATE_SUB(created_at, INTERVAL (s.n % 36) MONTH),
            created_by, DATE_SUB(updated_at, INTERVAL (s.n % 36) MONTH), updated_by, 0,
            CASE WHEN issued_at IS NULL THEN NULL ELSE DATE_SUB(issued_at, INTERVAL (s.n % 36) MONTH) END,
            next_review_date, NULL, NULL, NULL, recipient_summary, copies, register_note,
            needs_review, needs_review_note, storage_location, attachment_view_until, metadata,
            NULL, content_mode
        FROM tab_document d CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND d.id < {OFFSET_UNIT} AND d.origin = 1
    """, "document-multiply")
    print(f"  tab_document final={count('tab_document')}")
    return k


# ──────────────────────────────────────────────────────────────────────────
# 7. tab_approval_instance + tab_approval_task.
#    entity_id cycles into the already-multiplied source entity table's valid
#    range so the report's `entity_id IN (scoped ids)` filter actually matches.
#
#    ⚠️ `status` is FORCED to one of the 4 terminal values {2,3,4,5}
#    (approved/rejected/returned/withdrawn) on every copy, NEVER copied
#    verbatim from the source row. Reason: `running_slot` is a VIRTUAL
#    column = entity_id when status IN (1,6) (RUNNING/BLOCKED), else NULL,
#    and UNIQUE(entity, running_slot). The entity/entity_id formulas below
#    depend only on `s.n` (not on which original row is being copied), so
#    at a fixed `n` every original instance row maps to the SAME
#    (entity, entity_id) pair. The one real sample row with status=1
#    (RUNNING) would then produce a non-NULL running_slot that collides
#    with another `n` producing the same (entity, entity_id, running-status)
#    combination — a real duplicate-key failure, caught by hand before
#    running this at scale, not a hypothetical.
# ──────────────────────────────────────────────────────────────────────────
def multiply_approval(k_emp: int, k_vb: int, k_seal: int, k_doc: int, k_leave: int,
                      target_inst: int = 100_000, target_task: int = 300_000) -> None:
    base_inst = count("tab_approval_instance")
    base_task = count("tab_approval_task")
    k = max(k_for(base_inst, target_inst), k_for(base_task, target_task))
    print(f"tab_approval_instance/task: base_inst={base_inst} base_task={base_task} -> k={k} "
          f"(final inst~{base_inst*(k+1)}, final task~{base_task*(k+1)})")

    #  Representative original entity_id per source type (sampled from current data).
    sample = {
        "vehicle_booking": (scalar("SELECT id FROM tab_vehicle_booking WHERE id < 10000000 ORDER BY id LIMIT 1") or 1, k_vb),
        "seal_request": (scalar("SELECT id FROM tab_seal_request WHERE id < 10000000 ORDER BY id LIMIT 1") or 1, k_seal),
        "document": (scalar("SELECT id FROM tab_document WHERE id < 10000000 AND origin=1 ORDER BY id LIMIT 1") or 1, k_doc),
        "leave_request": (scalar("SELECT id FROM tab_leave_request WHERE id < 10000000 ORDER BY id LIMIT 1") or 1, k_leave),
    }
    print(f"  entity samples: {sample}")
    #  type_idx = n % 4 picks the entity type; j = (n DIV 4) MOD (K_source+1) picks which
    #  copy generation of that source table to borrow id from (0 = original row).
    type_case = "CASE s.n % 4 "
    entity_case = "CASE s.n % 4 "
    for i, (ent, (base_id, k_src)) in enumerate(sample.items()):
        span = k_src + 1
        type_case += f"WHEN {i} THEN '{ent}' "
        j_expr = f"((s.n DIV 4) % {span})"
        entity_case += (f"WHEN {i} THEN (CASE WHEN {j_expr} = 0 THEN {base_id} "
                        f"ELSE {base_id} + {j_expr}*{OFFSET_UNIT} END) ")
    type_case += "END"
    entity_case += "END"

    cols = """entity, entity_id, entity_code, entity_title, flow_id, flow_version, flow_snapshot,
        status, current_seq, started_by_employee_id, started_at, finished_at, finish_reason, id,
        created_at, created_by, updated_at, updated_by"""
    run(f"""
        INSERT INTO tab_approval_instance ({cols})
        SELECT {type_case}, {entity_case}, CONCAT(entity_code,'-A',s.n), entity_title, flow_id,
            flow_version, flow_snapshot, ((s.n % 4) + 2), current_seq, started_by_employee_id,
            CASE WHEN started_at IS NULL THEN NULL ELSE DATE_SUB(started_at, INTERVAL (s.n % 36) MONTH) END,
            CASE WHEN finished_at IS NULL THEN NULL ELSE DATE_SUB(finished_at, INTERVAL (s.n % 36) MONTH) END,
            finish_reason, id + s.n*{OFFSET_UNIT},
            DATE_SUB(created_at, INTERVAL (s.n % 36) MONTH), created_by,
            DATE_SUB(updated_at, INTERVAL (s.n % 36) MONTH), updated_by
        FROM tab_approval_instance i CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND i.id < {OFFSET_UNIT}
    """, "approval_instance-multiply")

    emp_span = k_emp + 1
    assignee_expr = f"""(CASE WHEN assignee_employee_id = 0 THEN 0
        WHEN (s.n % {emp_span}) = 0 THEN assignee_employee_id
        ELSE assignee_employee_id + (s.n % {emp_span}) * {OFFSET_UNIT} END)"""
    run(f"""
        INSERT INTO tab_approval_task (instance_id, node_seq, node_name, order_no,
            assignee_employee_id, status, due_at, decided_at, reminded_at, escalated_at, id,
            created_at, created_by, updated_at, updated_by)
        SELECT t.instance_id + s.n*{OFFSET_UNIT}, t.node_seq, t.node_name, t.order_no,
            {assignee_expr}, t.status,
            CASE WHEN t.due_at IS NULL THEN NULL ELSE DATE_SUB(t.due_at, INTERVAL (s.n % 36) MONTH) END,
            CASE WHEN t.decided_at IS NULL THEN NULL ELSE DATE_SUB(t.decided_at, INTERVAL (s.n % 36) MONTH) END,
            NULL, NULL, t.id + s.n*{OFFSET_UNIT},
            DATE_SUB(t.created_at, INTERVAL (s.n % 36) MONTH), t.created_by,
            DATE_SUB(t.updated_at, INTERVAL (s.n % 36) MONTH), t.updated_by
        FROM tab_approval_task t CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND t.id < {OFFSET_UNIT}
    """, "approval_task-multiply")
    print(f"  tab_approval_instance final={count('tab_approval_instance')}, "
          f"tab_approval_task final={count('tab_approval_task')}")


# ──────────────────────────────────────────────────────────────────────────
# 8. tab_work_task (parent tasks only, matching report scope) + assignee/label.
#    pic employee_id bounded-cycled; creator verbatim.
# ──────────────────────────────────────────────────────────────────────────
def multiply_work(k_emp: int, target_task: int = 100_000) -> int:
    base = scalar("SELECT COUNT(*) FROM tab_work_task WHERE parent_id IS NULL AND kind=1")
    k = k_for(base, target_task)
    print(f"tab_work_task: base(parent,kind=TASK)={base} -> k={k} (final~{base*(k+1)})")
    cols = """company_id, list_id, section_id, parent_id, title, description, status, start_date,
        due_date, sort_order, creator_employee_id, completed_at, completed_by, deleted_at, id,
        created_at, created_by, updated_at, updated_by, kind"""
    run(f"""
        INSERT INTO tab_work_task ({cols})
        SELECT company_id, list_id, NULL, NULL, title, description, status, start_date, due_date,
            sort_order, creator_employee_id,
            CASE WHEN completed_at IS NULL THEN NULL ELSE DATE_SUB(completed_at, INTERVAL (s.n % 36) MONTH) END,
            completed_by, NULL, id + s.n*{OFFSET_UNIT},
            DATE_SUB(created_at, INTERVAL (s.n % 36) MONTH), created_by,
            DATE_SUB(updated_at, INTERVAL (s.n % 36) MONTH), updated_by, kind
        FROM tab_work_task w CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND w.id < {OFFSET_UNIT} AND w.parent_id IS NULL AND w.kind = 1
    """, "work_task-multiply")

    emp_span = k_emp + 1
    pic_expr = f"""(CASE WHEN employee_id = 0 THEN 0
        WHEN (s.n % {emp_span}) = 0 THEN employee_id
        ELSE employee_id + (s.n % {emp_span}) * {OFFSET_UNIT} END)"""
    #  Only base rows whose task is itself a top-level TASK (others have no
    #  corresponding multiplied parent to attach to).
    run(f"""
        INSERT INTO tab_work_task_assignee (task_id, employee_id, kind, id, created_at, created_by, updated_at, updated_by)
        SELECT a.task_id + s.n*{OFFSET_UNIT}, {pic_expr}, a.kind, a.id + s.n*{OFFSET_UNIT},
            a.created_at, a.created_by, a.updated_at, a.updated_by
        FROM tab_work_task_assignee a
        JOIN tab_work_task w ON w.id = a.task_id AND w.parent_id IS NULL AND w.kind = 1
        CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND a.task_id < {OFFSET_UNIT}
    """, "work_task_assignee-multiply")
    run(f"""
        INSERT INTO tab_work_task_label (task_id, field_id, option_id, id, created_at, created_by,
            updated_at, updated_by, value_text, value_number, value_date, value_employee_id)
        SELECT l.task_id + s.n*{OFFSET_UNIT}, l.field_id, l.option_id, l.id + s.n*{OFFSET_UNIT},
            l.created_at, l.created_by, l.updated_at, l.updated_by, l.value_text, l.value_number,
            l.value_date, l.value_employee_id
        FROM tab_work_task_label l
        JOIN tab_work_task w ON w.id = l.task_id AND w.parent_id IS NULL AND w.kind = 1
        CROSS JOIN tmp_seq s
        WHERE s.n <= {k} AND l.task_id < {OFFSET_UNIT}
    """, "work_task_label-multiply")
    print(f"  tab_work_task final={count('tab_work_task')}, "
          f"tab_work_task_assignee final={count('tab_work_task_assignee')}, "
          f"tab_work_task_label final={count('tab_work_task_label')}")

    #  Admin (employee_id=2) membership into every work list, in BENCH only —
    #  real list_id values are untouched by multiplication so no new lists to add.
    run("""
        INSERT INTO tab_work_list_member (company_id, list_id, employee_id, department_id, role,
            created_at, created_by, updated_at, updated_by)
        SELECT wl.company_id, wl.id, 2, NULL, 1, NOW(), 2, NOW(), 2
        FROM tab_work_list wl
        WHERE NOT EXISTS (SELECT 1 FROM tab_work_list_member m WHERE m.list_id = wl.id AND m.employee_id = 2)
    """, "admin-membership-bench-only")
    return k


def main() -> None:
    build_seq_table(100_000)
    k_emp = multiply_employee(5000)
    k_leave = multiply_leave(k_emp, 60_000)
    multiply_leave_balance(k_emp, 15_000)
    k_vb = multiply_vehicle_booking(k_emp, 50_000)
    k_seal = multiply_seal_request(k_emp, 30_000)
    k_doc = multiply_document(k_emp, 50_000)
    multiply_approval(k_emp, k_vb, k_seal, k_doc, k_leave, 100_000, 300_000)
    multiply_work(k_emp, 100_000)
    run("DROP TABLE IF EXISTS tmp_seq")
    run("DROP TABLE IF EXISTS tmp_digits")
    print("DONE")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 — top-level script, print and propagate exit code
        print(f"FAILED: {exc!r}", file=sys.stderr)
        raise

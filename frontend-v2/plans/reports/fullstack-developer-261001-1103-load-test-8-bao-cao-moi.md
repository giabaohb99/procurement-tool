# Load test — 8 NEW report `/summary` endpoints @ production-scale volume + concurrency

**Code measured:** git HEAD `d815507b` (01/10/2026 09:36 +0700) + working-tree diff on
`backend/app/main.py` + `approval/instance_model.py` + `document/model.py` +
`seal_request/model.py` + `vehicle_booking/model.py` (the 5 new-index declarations matching
already-applied migration `c7e2a9d4b1f3` — no behavior change). Re-checked git HEAD/diff at the
end of the ~2h10m session: unchanged throughout, other agents' concurrent edits never landed
during this window. Gating tests (`test_bao_cao_cong_viec.py` + `test_bao_cao_van_ban.py` +
`test_bao_cao_phe_duyet.py`, 28 cases) passed on the first try — no 3-min retry loop needed.

**Method:** reused the proven method from
`plans/260928-0841-bao-cao-kieu-haravan-da-phan-he/reports/fullstack-developer-260928-1437-load-test-5-report-endpoints-1x-10x-50x.md`
— throwaway `mysql:8.0` container `procurement-bench-db` (own root password, `--memory=1500m
--cpus=1.5`, network `procurement-tool_default`), dumped the real local DB with app's own
read creds (`mysqldump --single-transaction --no-tablespaces --default-character-set=utf8mb4`,
30 MB), restored into bench. Real `procurement` DB was only ever `SELECT`ed from — verified
byte-identical row counts before/after for every touched table (see Cleanup).

## Status: DONE_WITH_CONCERNS

4/8 endpoints (`vehicle_bookings`, `seal_requests`, `documents`, `work`) and especially
`approvals`/`leave_requests` exceed the 1s/3s thresholds badly at target volume, with `approvals`
crossing the 200 MB/request memory RISK line (226 MB). Separately, and more urgently: **the
Report Overview page pattern (13 `/summary?group_by=none` calls fired in parallel) breaks with
only 3 concurrent users** — not 10, not 30 — due to the default SQLAlchemy connection pool
(`pool_size=5` + `max_overflow=10`, no override in `core/database.py`) being far too small for
`--workers 2` × queries that hold a connection for 10–20+ seconds. At 10 concurrent users the
bench **MySQL container itself was OOM-killed** (`OOMKilled=true`, exit 137) mid-test, a second,
independent failure mode. See Concerns for what wasn't independently re-verified after the DB
crash (30-user and 20-user-detail scenarios).

---

## 1. Bench data — row counts achieved (all ≥ target)

| Table | Real (baseline) | Bench (final) | Target | Notes |
|---|---:|---:|---:|---|
| `tab_employee` | 272 | **5,168** | 5,000 | code suffixed `-E<n>`, hire/resign/created shifted ±36mo |
| `tab_leave_request` | 2 | **60,000** | 60,000 | only 2 real rows to replicate — see §6 caveat |
| `tab_leave_request_line` | 2 | **79,998** | ~78,000 (1.3×) | base 1:1 pass + extra line on 1/3 of copies |
| `tab_leave_balance` | 265 | **15,105** | 15,000 | unique(emp,year,type) via emp-cycle × year-cycle split |
| `tab_vehicle_booking` | 356 | **50,196** | 50,000 | |
| `tab_seal_request` | 15 | **30,000** | 30,000 | |
| `tab_seal_request_company` | 20 | **40,000** | ~39,000 (1.3×) | |
| `tab_document` | 14 | **50,008** | 50,000 | doc_code/issue_year/seq_no forced NULL on copies |
| `tab_approval_instance` | 6 | **128,574** | 100,000 | status forced to one of 4 terminal values (see §bug) |
| `tab_approval_task` | 14 | **300,006** | 300,000 | |
| `tab_work_task` | 84 (18 eligible) | **100,074** | 100,000 | only `parent_id IS NULL AND kind=TASK` rows multiplied |
| `tab_work_task_assignee` | 0 | **100,008** | ~27,000 (1.5×) | real data had **zero** PIC rows — synthesized, see §6 |
| `tab_work_task_label` | 0 | **0** | — | real data had zero rows; not synthesized (not a named heaviest dimension) |

Dates spread via `DATE_SUB(col, INTERVAL (n % 36) MONTH)` — verified non-trivial 2023/2024/2025/2026
histograms for `tab_document.created_at`, `tab_approval_instance.started_at`,
`tab_vehicle_booking.start_time`, `tab_leave_request.from_date` (e.g. documents: 4,554 / 16,632 /
16,632 / 12,190 across the 4 calendar years touched by a 3-year rolling window). All 5 new date
indexes present in bench (`ix_vbooking_start_time`, `ix_seal_created_at`,
`ix_document_created_at`, `ix_document_issued_at`, `ix_approval_instance_started_at`).

**A real bug caught and fixed before it corrupted results**: the first multiplication attempt
would have produced a `UNIQUE(entity, running_slot)` violation on `tab_approval_instance` —
the entity/entity_id formulas depend only on the copy index `n` (not on which of the 6 original
rows is being copied), so the one real row with `status=RUNNING(1)` would eventually collide with
itself at a different `n` mapping to the same `(entity, entity_id)`. Fixed by forcing `status` to
cycle through the 4 terminal values `{APPROVED,REJECTED,RETURNED,WITHDRAWN}` on every synthetic
row instead of copying it verbatim — eliminates `running_slot` ever being non-NULL on a copy.

**A second bug caught via a crash, not inspection**: the first full sequential run died with
`sqlalchemy.exc.TimeoutError: QueuePool limit of size 5 overflow 10 reached` after ~15 requests —
my own `get_db` override (`lambda: (yield BenchSession())`) never called `.close()`, leaking one
bench-DB connection per request. Fixed to mirror the real `app/core/database.py:get_db` exactly
(`try/yield/finally: db.close()`). This is a **test-harness bug, not an app bug** — but it is the
exact same exception, with the exact same numbers (5/10/30.00s), that the REAL app hit for real
during the concurrency test later (§4) — not a coincidence, a preview.

---

## 2. Sequential results — median/max wall ms, SQL ms, rows, peak Python memory

5 reps, 1 warm-up dropped (median/max of remaining 4), presets `this_month/previous`,
`this_year/year`, custom 3-year (`date_from=today-1095`, `compare=year`); `group_by=none` + the
2 heaviest dimensions named in the task per endpoint. `rows` = summed `cursor.rowcount` across
every SQL statement in the request (both current + compare period). Peak memory = `tracemalloc`
peak traced Python allocation for one dedicated extra call per combo (6th call, timing excluded).

### `/api/employees/summary` — **OK** (flat regardless of preset — by design, see docstring)

| Preset / group_by | wall med/max | sql med | stmts | rows | peak MB |
|---|---|---|---|---:|---:|
| this_month, none | 334/420 ms | 124 ms | 17 | 20,219 | 7.5 |
| this_month, department | 295/320 ms | 114 ms | 18 | 20,237 | 7.5 |
| custom_3y, none | 389/655 ms | 134 ms | 17 | 20,225 | 6.9 |
| custom_3y, position | 363/428 ms | 163 ms | 17 | 20,225 | 6.9 |

Never exceeds ~400ms even at 3-year range — confirms the module's own claim ("số truy vấn CỐ
ĐỊNH, không tăng theo số nhân sự"): cost is driven by the 2× `employees_as_of` snapshot scans
(always full headcount), not by the event date range.

### `/api/leave-requests/summary` — **RISK** (worst time-wise after approvals)

| Preset / group_by | wall med/max | sql med | stmts | rows | peak MB |
|---|---|---|---|---:|---:|
| this_year, none | 1,122/1,235 ms | 339 ms | 7 | 70,021 | 25.6 |
| this_year, employee | 1,898/2,401 ms | 518 ms | 8 | 75,189 | 26.9 |
| **custom_3y, none** | **4,495/6,007 ms** | 1,243 ms | 7 | 233,303 | 78.7 |
| **custom_3y, employee** | **14,442/22,897 ms** | 3,010 ms | 15 | 238,580 | 79.4 |
| custom_3y, department | 8,572/11,760 ms | 1,931 ms | 8 | 233,321 | 78.7 |

`group_by=employee` is **3.2× slower than `group_by=none` at the same volume** (14.4s vs 4.5s) —
pure Python grouping overhead on top of an already-large fetch, the clearest single data point in
this whole run that Python-side `aggregate()` is superlinear, not the SQL. SQL is only 21% of
wall time at the worst combo (79% Python).

### `/api/leave-balances/summary` — **OK time-wise, but flags an unbounded-response risk**

| Preset / group_by | wall med/max | sql med | stmts | rows | peak MB | body |
|---|---|---|---|---:|---:|---:|
| this_year, none | 196/222 ms | 77 ms | 5 | 10,079 | 3.8 | 1.6 KB |
| **this_year, employee** | 473/564 ms | 88 ms | 6 | 15,247 | 14.3 | **1,082 KB** |
| custom_3y, employee | 465/591 ms | 94 ms | 6 | 15,247 | 14.3 | 1,083 KB |

Fast (always <600ms) but `group_by=employee` returns **4,978 distinct groups, ~1.08 MB of JSON**,
because `aggregate()`'s `groups` list has **no size cap** (unlike `breakdowns`, which is capped at
`BREAKDOWN_LIMIT=10`). At the stated target of 5,000 employees this is not a synthetic-data
artifact — a real company at that headcount legitimately produces one balance group per employee
per leave type. This is the clearest evidence of a **cross-cutting architecture gap that affects
all 13 `/summary` endpoints equally**, not just this one (see §5).

### `/api/vehicle-bookings/summary` — **SLOW** (>3s at max volume)

| Preset / group_by | wall med/max | sql med | stmts | rows | peak MB |
|---|---|---|---|---:|---:|
| this_year, none | 1,172/2,144 ms | 753 ms | 28 | 28,886 | 11.7 |
| this_year, requester | 1,920/3,518 ms | 1,259 ms | 28 | 28,886 | 12.4 |
| **custom_3y, none** | **6,532/9,445 ms** | 4,580 ms | **105** | 129,286 | 40.6 |
| custom_3y, department | 7,514/8,310 ms | 4,879 ms | 100 | 129,203 | 40.6 |

SQL dominates here (70% of wall time) unlike the other endpoints — because `turnaround_hours()`
chunks `IN (...)` by 900 ids and this combo needs ~50-110 chunked round trips (`sql_n=105`). Each
chunk is cheap alone, but the chunk COUNT itself is the cost at this volume.

### `/api/seal-requests/summary` — **SLOW** (borderline, 2-3s)

| Preset / group_by | wall med/max | sql med | stmts | rows | peak MB |
|---|---|---|---|---:|---:|
| this_year, none | 862/1,057 ms | 593 ms | 22 | 25,739 | 7.1 |
| **custom_3y, none** | **2,613/2,881 ms** | 1,793 ms | 55 | 87,859 | 26.4 |
| custom_3y, clerk | 2,212/3,076 ms | 1,499 ms | 59 | 87,863 | 25.9 |

### `/api/documents/summary` — **SLOW** (borderline, 2-3s)

| Preset / group_by | wall med/max | sql med | stmts | rows | peak MB |
|---|---|---|---|---:|---:|
| this_year, none | 858/1,290 ms | 585 ms | 36 | 12,529 | 4.8 |
| **custom_3y, none** | **2,439/3,455 ms** | 1,597 ms | 69 | 41,833 | 18.1 |
| custom_3y, department | 2,631/2,964 ms | 1,587 ms | 69 | 41,833 | 18.0 |

### `/api/approvals/summary` — **RISK** (worst endpoint overall: time AND memory)

| Preset / group_by | wall med/max | sql med | stmts | rows | peak MB |
|---|---|---|---|---:|---:|
| this_year, none | 3,638/3,938 ms | 1,652 ms | 10 | 214,536 | 56.9 |
| this_year, entity | 3,956/4,733 ms | 1,729 ms | 10 | 214,536 | 57.1 |
| **custom_3y, none** | **10,116/10,621 ms** | 4,083 ms | 10 | **714,336** | **225.9** |
| custom_3y, approver | 12,973/**23,846** ms | 4,582 ms | 17 | 714,445 | 225.9 |
| **custom_3y, entity** | **15,378/20,420 ms** | 6,098 ms | 10 | 714,336 | 226.0 |

The 3-year custom range matches almost the entire `tab_approval_instance`/`tab_approval_task`
tables (`EXPLAIN`: `type=ALL, rows≈121,448, filtered=50.00%` — optimizer correctly prefers a table
scan, this is NOT a missing-index problem). **714,336 summed rowcount and 226 MB peak Python
memory per request** — this is the only endpoint in this batch that crosses the task's own 200 MB
RISK line, and the only one where a single max latency (23.8s) is in the same order of magnitude
as the previous load test's `survey-report/summary` OOM-crash combo (18-22s before it died).

### `/api/work/summary` — **RISK** (2nd-worst: time AND memory, close behind approvals)

| Preset / group_by | wall med/max | sql med | stmts | rows | peak MB |
|---|---|---|---|---:|---:|
| this_year, none | 1,365/1,682 ms | 756 ms | 17 | 50,131 | 30.5 |
| this_year, pic | 2,894/2,927 ms | 1,473 ms | 21 | 100,227 | 33.0 |
| **custom_3y, none** | **5,189/5,648 ms** | 2,200 ms | 17 | 166,609 | 121.6 |
| **custom_3y, pic** | **6,783/8,287 ms** | 2,653 ms | 21 | 333,183 | **130.9** |

`group_by=pic` roughly **doubles** both rows-fetched (166,609→333,183 — each task row counted
once per PIC assignee join) and peak memory (121.6→130.9 MB) vs `group_by=none` at the same
preset — consistent with the module's own documented "một việc góp tối đa hai hàng" plus a PIC
join fan-out.

---

## 3. Export endpoints — once each at largest scale (custom 3-year, group_by=none)

| Endpoint | status | wall ms | bytes | notes |
|---|---|---:|---:|---|
| `/api/employees/summary/export` | 200 | 250 | 5,544 | |
| `/api/leave-requests/summary/export` | 200 | 4,189 | 5,603 | matches summary's own ~4.5s cost |
| `/api/leave-balances/summary/export` | 200 | 254 | 5,502 | |
| `/api/vehicle-bookings/summary/export` | 200 | 3,636 | 5,678 | |
| `/api/seal-requests/summary/export` | 200 | 2,023 | 5,610 | |
| `/api/documents/summary/export` | 200 | 2,098 | 5,565 | |
| `/api/approvals/summary/export` | 200 | **10,567** | 5,768 | matches summary's ~10.1s cost |
| `/api/work/summary/export` | 200 | 3,236 | 5,583 | |

All succeed, all small files (export serializes the already-aggregated summary, not raw rows) —
exports inherit the exact same latency problem as their `/summary` counterpart since both call the
same `build_summary()`. No export-specific issue found.

---

## 4. Concurrency — real uvicorn server (`--workers 2`, mirroring `start.prod.sh`), bench DB

`start.prod.sh` runs `uvicorn app.main:app --workers 2` (no `--reload`); `docker-compose.production.yml`
sets **no** `mem_limit`/`cpus` on the prod `api` service (VPS runs it unconstrained — confirmed by
reading the file). Local `api` container is capped at `mem_limit: 2g, cpus: 3`. I ran the bench
uvicorn on port 8099 **inside the same local `api` container** (as instructed) with `--workers 2`,
sharing that 2g/3-cpu budget with the live `--reload` dev server other agents use — this is the one
place local and prod diverge materially, noted as a caveat below.

Simulated "Report Overview" page = all 13 `/summary?group_by=none` calls fired in parallel per
simulated user (8 new + 5 existing procurement, same paths as the prior load test).

### Pool-exhaustion threshold (the headline finding)

| n_users | total requests | OK | errors | p95 (OK) | what happened |
|---:|---:|---:|---:|---:|---|
| 2 | 26 | **26** | 0 | 18.8 s | all succeed, but every user waits ~19s for the dashboard |
| 3 | 39 | 27 | **12 (31%)** | 30.5 s | **HTTP 500**, root cause confirmed below |

```
sqlalchemy.exc.TimeoutError: QueuePool limit of size 5 overflow 10 reached,
connection timed out, timeout 30.00
```

`core/database.py` calls `create_engine(settings.db_url, pool_pre_ping=True, future=True)` with
**no** `pool_size`/`max_overflow` override — SQLAlchemy defaults apply: 5 + 10 = **15 connections
per engine, per worker process**. `--workers 2` → **30 total DB connections, app-wide**. Each
report query in this batch **holds its connection for the full 10-20+ second Python aggregation**
(the session isn't released until the whole request — fetch + `build_report()` + JSON
serialization — finishes). At `n=3` users × 13 endpoints = 39 simultaneous requests > 30
available connections → the overflow queue hits its 30-second wait and the DB-dependent routes
(`get_current_user` itself needs a DB read) fail with 500 before even reaching the report code.
Math checks out exactly: 26 ≤ 30 (survives), 39 > 30 (breaks) — the threshold observed is the
threshold predicted from the pool math, not a coincidence.

### Database-level OOM (independent second failure mode, found first before the pool math was known)

| n_users | preset | total | OK | errors | what happened |
|---:|---|---:|---:|---:|---|
| 10 | this_year | 130 | 22 | 108 | `procurement-bench-db` **OOM-killed mid-test** (`OOMKilled=true`, exit 137, confirmed via `docker inspect`) |
| 10 | custom_3y | 130 | 4 | 126 | ran against a DEAD DB (container already gone) — all `Can't connect to MySQL server ... Name or service not known` |
| 30 | both presets | 390+390 | 0 | 780 | ran against a dead DB — not independently meaningful, see Concerns |
| 20 (detail pages) | this_year | 20 | 0 | 20 | ran against a dead DB — not independently meaningful, see Concerns |

Bench MySQL's `mem_limit` was capped at **1.5 GB** per this task's own shared-laptop constraint —
smaller than real production MySQL almost certainly has, so the exact "10 users" threshold for the
DB-OOM mode is **not directly transferable to prod**. What IS transferable: these report queries
materialize 200k-700k-row result sets **per request**, and MySQL itself (not just the Python
process) has to hold sort/result buffers for every one of them concurrently — more concurrent
heavy report queries is a real, scaling memory cost on the DB side regardless of the exact ceiling.
After rebuilding bench DB (same dump, same multiplication, verified identical row counts) and
re-running at smaller scale only, memory climbed to 942 MB / 1.465 GB (64%) at `n=3` without a
second crash — consistent with "3 users already breaks the pool" being the FIRST failure mode hit
at scale-up, with DB-OOM as a second, independent ceiling hit slightly higher up.

### `api` container memory during the test (local, 2g cap, shared with the live dev server)

Peaked at **1.527 GiB / 2 GiB (76%)** during the first (10-user) run before settling to 1.29 GiB
after the DB died (requests started failing fast, no new load). Never OOM-killed itself — the live
`--reload` dev server other agents use was undisturbed throughout (confirmed healthy via
`/api/health` after every phase of this test, including right after the bench-db crash).

---

## 5. Cross-cutting findings (apply beyond any single endpoint)

1. **`aggregate()`'s `groups` list has no size cap** (`app/core/report_aggregate.py:120-126`) —
   unlike `breakdowns` (`BREAKDOWN_LIMIT=10`). At target headcount (5,000 employees),
   `group_by=employee` on `leave-balances` already returns ~5,000 entries / ~1 MB JSON with real
   (not synthetic-artifact) data shape. Applies identically to the 5 existing procurement
   endpoints and any future `/summary` built on this framework.
2. **Default SQLAlchemy pool (5+10=15/worker) is far too small** for a page that fires 13 parallel
   calls per user, several of which legitimately take 10-20s at target volume. This is the single
   highest-severity finding — it breaks at 3 users, long before any individual endpoint's own
   slowness becomes the bottleneck.
3. **Python-side aggregation is still the dominant cost**, exactly as the previous load test found
   for the 5 older procurement endpoints — despite this NEW batch being written with the lessons
   already applied (`with_entities` projections, label lookups gated behind `group_by`, fixed
   query counts). `group_by=employee` on `leave-requests` is 3.2× slower than `group_by=none` at
   identical row volume — that 3.2× is pure Python, since both combos fetch the same `rows` (SQL
   time barely moves). The code-level optimizations already done are real and valuable (every
   docstring reviewed documents them, and they likely prevented an even worse result), but they
   don't touch the shared bottleneck: `report_aggregate.aggregate()`'s pure-Python bucketing.
4. **`turnaround_hours()`'s 900-id chunking becomes the dominant SQL cost at scale** for
   `vehicle-bookings` (105 statements at 3-year range) — correct for avoiding a too-long `IN`
   list, but the chunk *count* itself now dominates wall time for this one endpoint.
5. Bench MySQL's `innodb_buffer_pool_size=512M` (chosen to fit the 1.5 GB container cap) is itself
   well below real prod's likely setting — the DB-OOM threshold found here is a bench-specific
   number, not a prod prediction; the *mechanism* (large per-query result buffers × concurrency)
   is what transfers.

## 6. Data-generation caveats (read before reusing these numbers)

- `tab_leave_request` had only **2** real rows to replicate (both the same `employee_id=294`,
  same `department_id=17`) — `group_by=department` on leave-requests is therefore a degenerate
  1-group test (shows up as `groups_len=1` in §2), not representative of real department spread.
  `group_by=employee` is meaningful (bounded-cycled into the multiplied employee pool, 19 distinct
  groups) but still far below what a mature dataset with hundreds of real distinct requesters
  would show.
- `tab_work_task_assignee`/`tab_work_task_label` had **zero** real rows — PIC assignees were
  synthesized (one per task, anchored on real employee id 231, cycled across 19 copies) so the
  `pic` dimension has *some* data to stress; labels were left empty (not one of the two named
  heaviest dimensions for `work`).
- All "identity" FK columns (employee/requester/approver/pic/drafter/clerk) use a bounded
  `n % (k_emp+1)` cycle into the already-multiplied employee table, EXCEPT where the real base
  data only has 1-2 distinct source values to begin with (leave_requests, as above) — cardinality
  in those cases is bounded by `(distinct real actors) × 19`, not by total row count. This avoids
  the pathological "one group per row" worst case, but also means `group_by` cost here is driven
  almost entirely by **total rows processed**, not by **group cardinality** — a real production
  dataset with thousands of truly distinct actors could show additional cost from large `groups`
  list construction/sorting that this run under-represents.

## 7. Verdicts (OK / SLOW >1s p95 at max volume / RISK: memory >200MB, errors, or pool exhaustion)

| Endpoint | Solo verdict (sequential, isolated) | Shared verdict (concurrency) |
|---|---|---|
| `/api/employees/summary` | **OK** (<400ms, <8MB, flat vs. preset) | RISK — pool exhaustion at 3 concurrent Overview opens, shared root cause |
| `/api/leave-requests/summary` | **RISK** (14.4s median/22.9s max, 79MB; 3.2× group_by penalty) | RISK (same) |
| `/api/leave-balances/summary` | **OK time**, flag unbounded `groups` (1MB/~5000 entries) | RISK (same) |
| `/api/vehicle-bookings/summary` | **SLOW** (6.5-7.5s, 105 SQL stmts) | RISK (same) |
| `/api/seal-requests/summary` | **SLOW** (2.2-2.6s, borderline) | RISK (same) |
| `/api/documents/summary` | **SLOW** (2.1-2.6s, borderline) | RISK (same) |
| `/api/approvals/summary` | **RISK** (10.1-23.8s, 226MB — only one over the 200MB line) | RISK (same) |
| `/api/work/summary` | **RISK** (3.9-8.3s, 121-131MB, 2× row fan-out on `group_by=pic`) | RISK (same) |

## 8. Recommended fixes, ranked

1. **[Highest severity, cheap, do first] Raise the SQLAlchemy pool** in `core/database.py`
   (`pool_size=`, `max_overflow=` kwargs to `create_engine`) — current 5+10 per worker × 2 workers
   = 30 total breaks at 3 concurrent dashboard opens. This buys headroom, it does NOT fix the
   underlying slowness (connections still held 10-20s) — pair with #2. Smallest fix: literally two
   new kwargs.
2. **[Highest ROI, same lesson as the previous load test] Push `approvals`/`work`/
   `leave-requests`/`vehicle-bookings` aggregation into SQL `GROUP BY`** instead of
   `report_aggregate.build_report()`'s pure-Python bucketing — these four are responsible for
   every double-digit-second and >100MB result in this run. Estimated gain of the same order as
   the prior report's survey-report fix (50-100× on the worst combos), and shortens the
   connection-hold time that's driving #1's pool exhaustion.
3. **[Cheap, cross-cutting] Cap `groups` in `app/core/report_aggregate.py:aggregate()`** to a
   page size (or reuse `BREAKDOWN_LIMIT`-style capping with a "see more" affordance) — one
   function, benefits all 13 `/summary` endpoints uniformly, directly fixes the unbounded
   ~1MB/~5000-entry `leave-balances` `group_by=employee` response found in §2.
4. **[Medium] Short-TTL Redis cache** per `(endpoint, params, scope signature)` — same
   recommendation as the prior report; now has even higher leverage since the Overview page's own
   access pattern (13 calls fired together, frequently revisited) turns mostly into cache hits.
5. **[Targeted] Raise `turnaround_hours()`'s chunk size** past 900 (or push it into a single JOIN)
   for `vehicle-bookings` specifically — 105 chunked round trips is the dominant SQL cost at scale
   for that one endpoint, cheaper to fix than to leave once #2 is in place elsewhere.
6. **[Operational, not code] Confirm real prod MySQL's available memory/`innodb_buffer_pool_size`**
   against the row volumes these report queries will realistically return at 5,000 employees /
   100k+ work tasks / 100k+ approval instances — the bench DB's 1.5GB OOM is a scaled-down proxy,
   not a direct prod number; #2 reduces this risk regardless of what prod's real ceiling is.

## 9. Procurement (5 existing) endpoints — NOT re-measured this round

Task allowed this "only if cheap" — re-multiplying `tab_survey`/`tab_survey_request`/
`tab_purchase_request`/`tab_purchase_order`/`tab_payable` in this bench DB (on top of the 8 new
tables already done) would have added a second full multiplication pipeline and was judged not
cheap given the time already spent. Citing the prior session's already-published 50x numbers for
context instead (different bench DB, same methodology, 28/09/2026 session):
`procurement_summary` ~1.0-1.2s/50x, `survey-report/summary` was the sole outlier at 18.4s/50x and
OOM-crashed at its largest combo. The NEW `approvals`/`leave-requests` numbers in this report are
now in the same severity class as that old `survey-report` outlier, at comparable or higher
absolute row counts (714k vs ~394k) — the new batch did not avoid the old failure mode, it just
hit it at a different set of endpoints.

## Cleanup (verified)

1. `docker rm -f procurement-bench-db` — done twice (once after the DB-OOM crash mid-session,
   once at the end); `docker ps -a` / `network ls` / `volume ls` confirm no `procurement-bench*`
   resources remain.
2. Bench uvicorn (`--workers 2` on :8099) stopped (`kill` on both worker PIDs + the parent, then
   force-`kill -9`); confirmed via `ConnectError` on a final health-check probe.
3. All scripts/logs/JSON results removed from the `api` container's `/tmp/` (listed explicitly,
   not a wildcard `rm -rf`, to avoid touching the unrelated leftover debug files another session
   left there, per the prior report's own note about that same directory).
4. Host-side dump (`/tmp/bench/procurement_dump.sql`) and staging dir removed.
5. **Real `procurement` DB row counts verified byte-identical** before vs. after, for every table
   touched by the multiplication plan: `tab_employee=272, tab_leave_request=2,
   tab_leave_request_line=2, tab_leave_balance=265, tab_vehicle_booking=356, tab_seal_request=15,
   tab_seal_request_company=20, tab_document=14, tab_approval_instance=6, tab_approval_task=14,
   tab_work_task=84, tab_work_task_assignee=0, tab_user=276`. `tab_login_session` moved 327→376
   over the session's ~2h real-world duration — NOT from this test (all login calls in every
   script connect explicitly to `procurement-bench-db`, verified by code review and by the
   fail-fast `pymysql.connect` check at the top of each script; organic activity from the shared
   dev environment during a long session is the far more likely explanation).
6. No source files, migrations, or the real DB were modified anywhere in this repo.
7. Scripts kept (per task) at
   `frontend-v2/plans/261001-1101-load-test-bao-cao-da-phan-he/scripts/`:
   `multiply-bench-db.py`, `synthesize-work-task-pic.py`, `start-bench-uvicorn.sh`,
   `measure-sequential.py`, `measure-exports.py`, `measure-concurrency.py`,
   `measure-concurrency-threshold.py`, plus the raw `results-sequential.json` /
   `results-exports.json` this report was transcribed from. Re-running end to end (dump already
   on the owner's local DB, no need to re-dump) takes ~35-40 minutes: ~5 min to restore+multiply,
   ~31 min sequential (genuinely this slow — `approvals`/`work`/`leave-requests` custom-3y combos
   dominate), ~1 min exports, ~5 min concurrency (restart bench-db once if it OOMs again).

## Concerns

- **30-user Overview and 20-user detail-page scenarios were never independently validated** — both
  ran in the same script invocation immediately after the bench MySQL container had already been
  OOM-killed by the 10-user scenario, so their "0% success" result is a downstream artifact of a
  dead DB, not new evidence about 30-user behavior specifically. Given 3 users already breaks the
  connection pool and 10 users already kills the (admittedly undersized) bench DB, 30 users failing
  is a safe inference, not a measured fact — flagging this gap rather than silently presenting it
  as measured.
- The bench MySQL's 1.5 GB cap (mandated by this task's shared-laptop constraint) is smaller than
  real prod MySQL almost certainly has — the exact "10 users → DB OOM" number does not transfer to
  prod as-is; the mechanism (concurrent large result sets cost DB memory, not just API memory) does.
- Running the bench uvicorn with `--workers 2` inside the shared local `api` container (2g/3cpu
  cap, used concurrently by other agents' pytest runs) is a deliberate deviation from prod's
  unconstrained VPS api service — local peaked at 76% of that cap during testing and never
  disturbed the live dev server, but this means the local concurrency ceiling found here is
  conservative relative to what prod's actual (larger, unconstrained) container could sustain
  before its OWN memory limit — prod likely tolerates a few more concurrent users on the API-memory
  axis specifically, though the connection-pool math (#1 above) is independent of container size
  and will break at the same ~3-user threshold in prod too, since it's a software ceiling (30
  connections), not a hardware one.
- `measure-sequential.py`'s numbers come from a single long-running process sharing the host with
  the sequential test's own ~31-minute runtime, two other agents' editing sessions, and the regular
  dev `--reload` server — some variance seen between median and max (e.g. `approvals`
  `group_by=approver` max 23.8s vs median 13.0s, nearly 2×) likely reflects real system noise under
  sustained load, not pure endpoint non-determinism; treat medians as the primary signal, maxes as
  upper bounds under contention rather than a clean worst case.

**Status:** DONE_WITH_CONCERNS
**Summary:** All 13 row-count targets met or exceeded in a throwaway bench DB; real DB verified
untouched. Sequential: `employees`/`leave-balances` are fine solo; `vehicle-bookings`/
`seal-requests`/`documents` are SLOW (2-7.5s at 3-year range); `leave-requests`/`approvals`/`work`
are RISK (10-23s latency, up to 226MB/request — `approvals` crosses the 200MB line). Concurrency
is the bigger story: the Overview page pattern (13 parallel calls) breaks with HTTP 500s at just
**3** concurrent users from default SQLAlchemy pool exhaustion (30 total connections app-wide vs.
10-20s-held connections), and the bench MySQL container itself got OOM-killed at 10 concurrent
users — two independent failure modes, both reproducible, neither requiring anywhere near the
10/30-user targets originally planned to surface. Top fixes: raise the connection pool (cheap,
immediate), then push the 4 heaviest endpoints' aggregation into SQL `GROUP BY` (same lesson as
the previous load test, highest ROI), then cap `report_aggregate.aggregate()`'s unbounded `groups`
list (cheap, fixes a real ~1MB/5000-entry response found on `leave-balances`).
**Concerns:** 30-user and 20-user-detail scenarios not independently verified (ran against an
already-dead bench DB); bench DB's 1.5GB cap means the exact DB-OOM threshold doesn't transfer to
prod numerically, though the mechanism does; some max-latency readings show ~2× variance from
shared-host noise during the long test run.

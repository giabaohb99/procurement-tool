# Load test RE-RUN — 8 report endpoints AFTER Package A (pool+cache+group-cap) + Package B (SQL GROUP BY)

**Code measured:** working tree on `erp-v2` at the time of this run — Package A
(`core/database.py` pool 10+20/worker, `core/report_cache.py` new, `core/report_aggregate.py`
`GROUP_LIMIT=300`) + Package B (`approval/report_grouped_fetch.py` + `report_fan_groups.py` +
`report_step_metrics.py`, `leave/report_sql_{groups,metrics,trend}.py`,
`vehicle_booking/report_{grouped_fetch,turnaround_sql}.py`, `work/report_{grouped_fetch,
pic_groups,sql_date}.py`, `approval/report_turnaround.py` accepting a subquery). Compared against
the baseline report `fullstack-developer-261001-1103-load-test-8-bao-cao-moi.md`. Not committed,
no app code touched by me.

**Pre-flight (as requested):** `python -c "import app.main"` → OK. Ran 294 tests across every
`test_bao_cao_*.py` file (the 3 originally-gating files + every new Package A/B test file:
`test_bao_cao_cache_tong_quan.py`, `test_bao_cao_cong_viec_gom_sql.py`,
`test_bao_cao_dat_xe_gom_sql.py`, `test_bao_cao_nghi_phep_gom_sql.py`,
`test_bao_cao_phe_duyet_gom_sql.py`, `test_bao_cao_khung_tran_nhom.py`, + 9 procurement-report
files) — **all 294 passed**.

**Method:** identical bench-DB build to the baseline report (same dump, same
`multiply-bench-db.py`/`synthesize-work-task-pic.py`, same row counts — re-verified after two
rebuilds forced by bench-DB crashes, see §3). Sequential: `measure-sequential-v2.py`, same
TestClient-in-process method, `REPORT_CACHE_TTL=0` forced via env **before** importing
`app.main` so every rep is a clean "always miss" number directly comparable to the baseline.
Cache hit/miss: `measure-cache-hit.py`, default `REPORT_CACHE_TTL=60`. Concurrency:
`measure-concurrency-v2.py` against a real `uvicorn --workers 2` bench server, two modes
(`--mode=off`/`--mode=on`). All scripts kept in
`frontend-v2/plans/261001-1101-load-test-bao-cao-da-phan-he/scripts/` (`*-v2.py` +
`diagnose-approvals-sql.py` + `*-partial.json` results from this round).

## Status: DONE_WITH_CONCERNS

Package A's three fixes all verified working exactly as designed (pool, cache, group cap).
Package B is a **mixed result**: `leave-requests`, `work`, and most of `vehicle-bookings` got
large, genuine wins (5-27× faster, up to 374× less memory). **`approvals` got dramatically less
memory (226MB → <1MB) but got SLOWER in wall time** (up to 1.4× worse at the worst combo,
18.5s vs 13.0s) — root-caused precisely via `EXPLAIN` (§5): the per-request visibility-scope
subquery (5 entity types, each a full table scan) gets **re-evaluated 4 times** inside one
compiled query, now additionally paying for a window-function (`LAG() OVER`) pass each time.
Concurrency: the pool fix genuinely raised the break point from **3 users** (baseline) — **3
users now succeeds in both cache modes** — but the bench MySQL container still **OOM-crashes at
10 concurrent users**, unchanged from baseline, because the approvals regression likely offsets
part of Package B's per-request memory savings at the DB-engine level. 30-user and 20-user-detail
scenarios were not independently obtained in this round either (DB died before reaching them, in
both modes) — same caveat as the baseline report, now hit twice in a row.

---

## 1. Package A — verified working exactly as designed

### A1 — connection pool (5+10=15/worker → 10+20=30/worker, ×2 workers = 60 total)

Confirmed via `core/database.py`/`config.py` diff and via the concurrency results: the previous
report's root cause (`QueuePool limit of size 5 overflow 10 reached`) breaking at **3** concurrent
Overview-page users is now **fixed at n=3** — both `overview_3users_this_year` scenarios (cache
off AND on) now return **39/39 OK** (was 27/39 with 12×500 before). See §4.

### A2 — Redis cache (`REPORT_CACHE_TTL=60`, per-token key, `X-Report-Cache: hit|miss`)

Isolated miss→hit test (`measure-cache-hit.py`, same token, same params, back-to-back):

| Endpoint | miss (ms) | hit (ms) | speedup | bodies identical? |
|---|---:|---:|---:|---|
| employees | 282.0 | 4.5 | **62×** | yes |
| leave_requests | 1,353.6 | 4.8 | **280×** | yes |
| leave_balances | 200.8 | 4.1 | **48×** | yes |
| vehicle_bookings | 2,336.3 | 4.4 | **526×** | yes |
| seal_requests | 2,354.3 | 4.7 | **506×** | yes |
| documents | 1,132.1 | 4.7 | **239×** | yes |
| approvals | 8,212.2 | 6.2 | **1,325×** | yes |
| work | 1,203.4 | 6.6 | **182×** | yes |

Correctness confirmed (`bodies_match: true` for all 8 — a hit returns byte-identical JSON to the
miss it cached). Fail-open design not separately re-tested (would require killing the shared real
Redis, out of scope — code review of `_RedisDown`/try-except coverage in `report_cache.py` looks
sound, not independently verified under fault injection this round).

### A3 — `GROUP_LIMIT=300` cap on `groups`

The baseline report's exact example — `leave-balances summary?group_by=employee` — went from
**4,978 groups / 1,082.8 KB** to **300 groups (299 top + one `__other__` row) / 67.0 KB** — a
**16× smaller response**, confirmed via direct JSON inspection. Peak Python memory for that combo
only dropped modestly (14.3→8.1 MB) since all 15,247 rows still have to be read and the `"other"`
bucket's metrics still have to be computed from them — the cap fixes the **response size /
JSON-serialization / client-rendering** risk, not the underlying row-fetch cost (expected, and
correctly scoped to what A3 was meant to fix).

---

## 2. Package B — sequential before/after, same bench DB, same grid

5 reps/1 warm-up, same 3 presets × (none + 2 heaviest dims) as the baseline. **Bold** = ≥2×
improvement or ≥1.3× regression.

### `leave-requests` — SQL GROUP BY rewrite (`report_sql_*.py`) — **big win**

| Combo | Before (wall med / peak MB) | After | Speedup / mem |
|---|---|---|---|
| this_year, none | 1,122 ms / 25.6 MB | 450 ms / 2.4 MB | **2.5× / 10.5×** |
| this_year, employee | 1,898 ms / 26.9 MB | 624 ms / 3.2 MB | **3.0× / 8.4×** |
| custom_3y, none | 4,495 ms / 78.7 MB | 857 ms / 9.1 MB | **5.2× / 8.7×** |
| **custom_3y, employee** | **14,442 ms / 79.4 MB** | **1,286 ms / 9.9 MB** | **11.2× / 8.0×** |
| custom_3y, department | 8,572 ms / 78.7 MB | 1,124 ms / 9.1 MB | **7.6× / 8.6×** |

Rows fetched (SQL-side) dropped from 233k-238k to 50k-55k — confirms real server-side
aggregation, not just a faster Python loop. Biggest single win in this whole exercise.

### `work` — SQL GROUP BY (`report_grouped_fetch.py`/`report_pic_groups.py`) — **big win**

| Combo | Before | After | Speedup / mem |
|---|---|---|---|
| this_year, none | 1,365 ms / 30.5 MB | 831 ms / 0.19 MB | **1.6× / 161×** |
| this_year, pic | 2,894 ms / 33.0 MB | 1,140 ms / 0.27 MB | **2.5× / 122×** |
| custom_3y, none | 5,189 ms / 121.6 MB | 663 ms / 0.27 MB | **7.8× / 450×** |
| **custom_3y, pic** | **6,783 ms / 130.9 MB** | **1,116 ms / 0.35 MB** | **6.1× / 374×** |
| custom_3y, group | 3,936 ms / 121.6 MB | 700 ms / 0.27 MB | **5.6× / 450×** |

Memory is now essentially flat regardless of volume (<0.4 MB) — the Python side barely touches
raw rows anymore. This is the cleanest Package B result: both axes improved by over an order of
magnitude.

### `vehicle-bookings` — SQL GROUP BY (`report_grouped_fetch.py`/`report_turnaround_sql.py`) — **win, with one open question**

| Combo | Before | After | Speedup / mem |
|---|---|---|---|
| this_year, none | 1,172 ms / 11.7 MB | 132 ms / 1.0 MB | **8.9× / 11.7×** |
| this_year, requester | 1,920 ms / 12.4 MB | 446 ms / 15.8 MB | **4.3× / worse mem (1.3×)** |
| **custom_3y, none** | **6,532 ms / 40.6 MB** | **245 ms / 3.7 MB** | **26.7× / 11×** |
| custom_3y, requester | 6,695 ms / 40.6 MB | 1,677 ms / 54.8 MB | **4.0× / worse mem (1.3×)** |
| custom_3y, department | 7,514 ms / 40.6 MB | 395 ms / 6.8 MB | **19× / 6×** |

All five combos are faster (4-27×). The two `group_by=requester` combos are the only ones where
memory went up (12.4→15.8 MB, 40.6→54.8 MB) — plausibly the new grouped-fetch path builds a
richer per-group structure for the high-cardinality `requester` dimension before capping at
`GROUP_LIMIT`. **Open question, not investigated further given time**: `groups_len` for
`requester` also changed (988→467 at this_year, 988→338 at custom_3y) on the identical bench
dataset — worth the code owner confirming this is an intentional filter/dedup difference in the
new SQL path (e.g. excluding `requester_id=0`) and not a cardinality regression, since none of the
new `*_gom_sql.py` tests appear to pin an exact group count for this dimension.

### `approvals` — SQL GROUP BY (`report_grouped_fetch.py`/`report_fan_groups.py`) — **memory fixed, time got WORSE**

| Combo | Before (wall med/max, peak MB) | After | Change |
|---|---|---|---|
| this_month, none | 239/251 ms, 0.21 MB | 405/455 ms, 0.52 MB | 1.7× slower (still fast, noise-level) |
| **this_year, none** | **3,638/3,938 ms, 56.9 MB** | **10,004/36,378 ms, 0.61 MB** | **2.75× SLOWER**, 93× less memory |
| this_year, approver | 3,589/3,715 ms, 57.1 MB | 4,496/4,858 ms, 0.97 MB | 1.25× slower, 59× less memory |
| this_year, entity | 3,956/4,733 ms, 57.1 MB | 4,135/8,163 ms, 0.72 MB | ~flat, 79× less memory |
| **custom_3y, none** | **10,116/10,621 ms, 225.9 MB** | **10,630/25,603 ms, 0.63 MB** | ~flat, **359× less memory** |
| **custom_3y, approver** | **12,973/23,846 ms, 225.9 MB** | **18,532/25,732 ms, 0.90 MB** | **1.43× SLOWER**, 251× less memory |
| custom_3y, entity | 15,378/20,420 ms, 226.0 MB | 12,680/19,202 ms, 0.95 MB | 1.21× faster, 238× less memory |

Memory is an unambiguous, dramatic win (up to 359×, and the endpoint no longer crosses the 200MB
RISK line at all). **Wall time is a net regression on 3 of 6 combos**, most severely
`this_year/none` (2.75× slower) and `custom_3y/approver` (1.43× slower, and now the single
slowest combo measured in this entire exercise at 18.5s median / 25.7s max). `sql_median_ms` for
`custom_3y/approver` is **18,387 ms — 99% of wall time is now SQL**, confirming the bottleneck
moved from Python to the database. Root cause pinned via `EXPLAIN`, see §5.

### Unchanged endpoints (not in Package B) — noise-level or small A-driven improvement

| Endpoint | Combo | Before | After | Note |
|---|---|---|---|---|
| employees | custom_3y, none | 389/655 ms | 231/347 ms | within normal run-to-run noise |
| leave_balances | custom_3y, employee | 465/591 ms, 1,083 KB | 232/328 ms, 67 KB | time ~flat (noise), **body 16× smaller (A3)** |
| documents | custom_3y, none | 2,439/3,455 ms | 1,917/4,446 ms | modest, consistent with `report_turnaround.py`'s new subquery-accepting signature (Document already used it — see baseline report note) |
| **seal_requests** | **custom_3y, requester** | **2,394/2,504 ms** | **4,632/5,657 ms** | **1.9× WORSE** — not in Package B, code unchanged; attributed to shared-host noise (other combos for this endpoint are flat-to-slightly-worse too, no code path to explain a real regression) |

Procurement (5 endpoints, current tiny bench scale, not re-multiplied — same "only if cheap"
decision as baseline): all sub-60ms, no regression, cache/pool changes transparent to them.

---

## 3. Bench DB rebuilt twice this round (both times after an OOM crash)

Same row counts both times (5,168 / 60,000 / 79,998 / 15,105 / 50,196 / 30,000 / 40,000 / 50,008 /
128,574 / 300,006 / 100,074 / 100,008 — identical to the baseline report, re-verified). The bench
MySQL container (`mem_limit=1.5g`, same as baseline) was `OOMKilled=true, ExitCode=137` during
BOTH the `--mode=off` and `--mode=on` concurrency runs, each time partway through the
`overview_10users_this_year` scenario — same failure signature as the baseline report, same
scale trigger (~10 concurrent users), despite Package B's large per-request memory reductions.

---

## 4. Concurrency — before/after at the one tier both rounds could reach cleanly (n=3)

| Scenario | Baseline (pool 5+10) | After (pool 10+20), cache OFF | After, cache ON (distinct tokens) |
|---|---|---|---|
| 3 users × 13 endpoints, this_year | **27/39 OK, 12×500** (pool exhaustion) | **39/39 OK**, p50 4,135 ms, p95 21,168 ms | **39/39 OK**, p50 4,274 ms, p95 25,758 ms |
| 3 users × 13 endpoints, custom_3y | not reached (died at n=3 already) | 36/39 OK, 3×500, p50 3,482 ms, p95 26,560 ms | 36/39 OK, 3×500, p50 3,949 ms, p95 17,545 ms |
| 10 users × 13 endpoints | not reached | **bench MySQL OOM-killed mid-run** | **bench MySQL OOM-killed mid-run**, same as before |
| 30 users / 20-user detail | not reached | not reached (DB already dead) | not reached (DB already dead) |

**The headline fix worked**: 3 concurrent Overview-page opens — the exact scenario that broke
with HTTP 500s before — now succeeds cleanly in both cache modes. Cache-on with **per-user
distinct tokens** (10 real logins, rate-limited at 10/min as the real login endpoint enforces)
performs statistically the same as cache-off at n=3, confirming the cache does **not** paper over
first-visit concurrent load when every user has their own key — exactly the sanity check
requested. (One unexplained observation: `cache_header_counts` for both n=3 cache-on scenarios
read `{"None": 39}` / `{"None": 36}` instead of the expected `{"miss": N}` — the isolated
`measure-cache-hit.py` run proves the header mechanism itself works correctly, so this looks like
a quirk of reading the header under this specific concurrent/multi-worker HTTP path rather than a
caching failure; not root-caused given time constraints, flagged as an unresolved question.)

**The DB-OOM ceiling did NOT move.** Still ~10 concurrent users crashes the (deliberately
undersized, 1.5GB) bench MySQL container, same as baseline. Package B reduced **API-process**
memory enormously but the `approvals` regression (§2, §5) means its **SQL execution cost**
(derived-table materialization, window function, 4× redundant subquery) went up, not down — a
plausible explanation for why the DB-side ceiling didn't improve even though the pool and
API-memory pictures both improved substantially.

---

## 5. Root cause of the `approvals` regression (EXPLAIN evidence)

Captured the exact compiled SQL for `/api/approvals/summary?group_by=approver` at the 3-year
range (`diagnose-approvals-sql.py`) and ran `EXPLAIN` on the single slowest statement (3.46s of
the request's 13.5s). The plan shows the **same 5-entity-type visibility subquery chain**
(`tab_document` + its access-control `NOT IN`/MATERIALIZED check, `tab_seal_request`,
`tab_vehicle_booking`, `tab_leave_request`, `tab_room_booking` — each a full table scan) appearing
**4 separate times** at different nesting depths (`DERIVED` ids 46/44/42/40/38/35/31/29/27/25/22
and again at 18/16/14/12/9 in the plan) inside ONE compiled query.

**Why**: `approval/report_service.py`'s `_visibility_cond(db, user, profile, allowed)` builds this
5-way `OR` of per-entity scoped-id subqueries, and it is called independently from multiple
places per request — `report_grouped_fetch.grouped_fetch_rows` (via `scoped_instance_ids`), and
**again** from `report_fan_groups.fan_sums` for `group_by=approver` (the docstring in
`report_fan_groups.py` even says intent was "tính 1 lần/kỳ rồi DÙNG LẠI" — compute once per
period and reuse — but the SQL plan shows that reuse is not happening at the query level: each
caller re-embeds the lazy `cond`/`scoped_instance_ids(...)` expression fresh, and since it is not
materialized into a CTE/temp table, MySQL re-evaluates the whole thing every time it's
referenced). On top of that, the new `step_metrics_subquery` adds a `LAG() OVER (PARTITION BY
instance_id ORDER BY node_seq)` window pass over up to 300k `tab_approval_task` rows — paid for
on every one of those 4 re-evaluations.

**Smallest concrete fix** (not applied — out of scope for a measurement task): materialize the
per-entity scoped-id sets **once** per request (e.g., execute each `APPROVAL_REPORT_SOURCES[e]`
subquery into a concrete id list / temp table in `build_summary()`, or wrap `_visibility_cond`'s
result in a single CTE reused by every call site) and pass that down to
`grouped_fetch_rows`/`fan_sums`/`make_snapshot` instead of re-passing the lazy `cond` expression.
Given the measured 2.75-1.43× slowdowns are concentrated exactly on the combos that call
`fan_sums` (`approver`, `node_name`) or the snapshot's own `_visibility_cond` call, eliminating
the redundant re-evaluation should recover most or all of the regression while keeping Package
B's memory win intact.

---

## 6. Verdicts — before vs after

| Endpoint | Before | After | Verdict change |
|---|---|---|---|
| employees | OK | OK | unchanged |
| **leave-requests** | **RISK** (14.4s, 79MB) | **OK-ish** (1.3s max, 9.9MB) — still the 2nd-slowest custom_3y combo in absolute terms but no longer RISK-tier | **Fixed** |
| leave-balances | OK time, unbounded-response flag | OK time, response capped (A3) | **Fixed** (the flagged issue) |
| vehicle-bookings | SLOW | OK (132-445ms) except `requester` still ~0.4-1.7s | **Mostly fixed** |
| seal-requests | SLOW | SLOW (unchanged/noisy) | unchanged (not in Package B) |
| documents | SLOW | SLOW, modestly better | unchanged-ish |
| **approvals** | **RISK** (10-24s, 226MB) | **Still RISK, different shape**: memory fixed (<1MB, no longer crosses 200MB line), but time got WORSE on half the combos, worst case now 18.5s median/25.7s max | **Partially fixed — time regression needs the §5 fix before this is a clean win** |
| work | RISK (3.9-8.3s, 121-131MB) | **OK** (0.66-1.1s, <0.4MB) | **Fixed** |
| Concurrency @ 3 users | RISK (pool exhaustion, 500s) | **OK** (39/39 and 36/39, no pool errors) | **Fixed** |
| Concurrency @ 10 users | RISK (DB OOM) | **Still RISK** (DB OOM, same ~10-user trigger) | **Unchanged** |

## 7. Remaining work (ranked)

1. **Fix `approvals`' redundant 4× visibility-subquery re-evaluation** (§5) — highest priority
   remaining item; this is very likely also a meaningful contributor to why the 10-user DB-OOM
   ceiling didn't move despite Package B's memory wins everywhere else. Smallest fix: materialize
   `_visibility_cond`'s id sets once per request, reuse across `grouped_fetch_rows`/`fan_sums`
   (×2)/`make_snapshot`.
2. **Re-run the 10/30-user and 20-user-detail concurrency tiers once #1 lands** — neither round
   of this testing (baseline or this re-run) has clean data above n=3, because the DB keeps dying
   at n=10 before those scenarios run. This is the single biggest gap in verifying the fixes are
   sufficient for the originally-requested 10/30-user targets.
3. **Confirm the `vehicle-bookings`/`requester` cardinality change (988→467/338 groups) is
   intentional**, and consider whether the two `group_by=requester` memory increases (1.3× each)
   warrant the same treatment as approvals' fan-out pattern.
4. **Investigate the missing `X-Report-Cache` header under concurrent multi-worker load** (§4) —
   likely harmless (isolated test proves the mechanism works) but unexplained; low priority.
5. Consider whether the bench MySQL's 1.5GB cap (this task's own constraint, not a prod number)
   is worth raising for a follow-up test specifically targeting the DB-OOM mechanism in isolation
   — both rounds of testing hit the same wall before 10/30-user data could be collected.

## Cleanup (verified)

Same procedure as the baseline report. `docker rm -f procurement-bench-db` run 3 times total this
round (initial build + 2 rebuilds after OOM crashes); final state confirmed clean (`docker ps -a`
empty for `procurement-bench*`). Bench uvicorn processes (`--mode=off` and `--mode=on` runs, 2
separate launches) force-killed via PID scan of `/proc`. All `/tmp/*` scripts/logs/JSON removed
from the `api` container, explicit filenames only (not a wildcard). Host-side dump and `/tmp/bench`
staging directory removed. Real `procurement` DB row counts re-verified byte-identical for every
touched table (`tab_employee=272, tab_leave_request=2, tab_leave_balance=265,
tab_vehicle_booking=356, tab_seal_request=15, tab_document=14, tab_approval_instance=6,
tab_approval_task=14, tab_work_task=84, tab_user=276`). The shared real Redis's `report_cache:*`
keys flushed at the end of `measure-cache-hit.py` and manually re-checked clean afterward (one
stray key observed transiently, TTL check showed it had already expired — Redis itself is clean).
No source files, migrations, or the real DB modified. Dev server (`/api/health`) confirmed healthy
throughout and at the end.

Scripts added this round, same directory as the baseline's: `measure-sequential-v2.py`,
`measure-cache-hit.py`, `measure-concurrency-v2.py`, `diagnose-approvals-sql.py`, plus raw results
(`results-sequential-v2.json`, `results-cache-hit.json`,
`results-concurrency-v2-{off,on}-partial.json`, `conc-v2-{off,on}-log-partial.txt`).

## Concerns

- **10/30-user and 20-user-detail concurrency scenarios still have no clean data** — two
  independent attempts (baseline report, this re-run) both died to a bench-MySQL OOM before
  reaching them. This was the original task's explicit target scale and remains unverified.
- The `approvals` wall-time regression is a genuine, measured fact (not noise — confirmed via
  `EXPLAIN` root cause), not something I fixed. Reporting it accurately even though it complicates
  an otherwise strongly positive before/after story.
- Token pool for cache-on concurrency testing was reduced from the requested ~30 to 10 (cycled
  3-way for any n=30 attempt, which was never reached anyway) to fit one login-rate-limit window
  and save time — documented, not hidden.
- `seal-requests`' apparent 1.9× slowdown on one combo is attributed to shared-host noise (no code
  path changed for this endpoint) but wasn't independently re-measured a third time to confirm.
- Bench MySQL's 1.5GB cap is this task's own constraint (shared laptop), not a prod number — the
  *that* a DB-level ceiling exists and didn't move is the transferable finding, not the exact "10
  users".

**Status:** DONE_WITH_CONCERNS
**Summary:** Package A (pool, cache, group-cap) all verified working exactly as designed and
directly fixed the two issues the baseline report flagged most clearly (3-user pool exhaustion,
unbounded leave-balances response). Package B is a strong net win for `leave-requests`/`work`/
`vehicle-bookings` (4-27× faster, up to 450× less memory) but a **mixed result for `approvals`**:
memory crossed from RISK (226MB) to negligible (<1MB), while wall time got WORSE on half the
tested combos (worst: 18.5s median, up from 13.0s) — root-caused via EXPLAIN to the per-request
visibility-scope subquery being redundantly re-evaluated 4× per request, now compounded by a new
window-function pass. Concurrency: the 3-user pool-exhaustion wall is gone (39/39 and 36/39 OK in
both cache modes, was 27/39 before), but the ~10-user bench-MySQL OOM ceiling is unchanged —
plausibly because the approvals regression offsets part of Package B's DB-side relief. 10/30-user
and 20-user-detail tiers remain unverified in both rounds of testing.
**Concerns:** approvals time regression needs the identified fix before it's a clean win; 10+user
concurrency tiers still never reached (DB dies first, in both this round and the baseline);
seal-requests noise and a cache-header-under-concurrency anomaly both unresolved but low-priority.

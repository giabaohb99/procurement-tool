"""Re-run of `measure-sequential.py` AFTER Package A (pool 10+20/worker, Redis
cache, GROUP_LIMIT=300) + Package B (SQL GROUP BY for approvals/work/
leave-requests/vehicle-bookings) — same 8 endpoints, same presets/group_by,
same bench DB scale, for a clean before/after comparison.

`REPORT_CACHE_TTL=0` forced via env var BEFORE importing `app.main` (Settings
is a module-level singleton read from env at import time) — gives "always
miss" numbers comparable 1:1 to the original report's §2. A separate script
(`measure-cache-hit.py`) measures hit vs miss with cache enabled.

Adds the 5 existing procurement `/summary` endpoints (current bench DB — NOT
multiplied this round, same decision as before: "only if cheap", and their
own report code wasn't touched by Package A/B so re-measuring at tiny volume
mainly confirms no regression from the shared pool/cache changes).

Run from inside the `api` container: `python3 /tmp/measure-sequential-v2.py [--quick]`
Writes /tmp/results-sequential-v2.json.
"""
from __future__ import annotations

import json
import os
import statistics
import sys
import time
import tracemalloc

os.environ["REPORT_CACHE_TTL"] = "0"  # MUST be set before importing app.main/app.core.config

import pymysql
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

pymysql.connect(host="procurement-bench-db", port=3306, user="root",
                 password="bench_root_pw", database="procurement").close()

BENCH_URL = "mysql+pymysql://root:bench_root_pw@procurement-bench-db:3306/procurement?charset=utf8mb4"
bench_engine = create_engine(BENCH_URL, pool_pre_ping=True, future=True)
BenchSession = sessionmaker(bind=bench_engine, autoflush=False, autocommit=False)

import app.main as app_main  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.database import get_db  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

assert settings.REPORT_CACHE_TTL == 0, "REPORT_CACHE_TTL env override did not take effect"


def _get_bench_db():
    db = BenchSession()
    try:
        yield db
    finally:
        db.close()


app_main.app.dependency_overrides[get_db] = _get_bench_db
client = TestClient(app_main.app)

_sql_stats = {"count": 0, "ms": 0.0, "rows": 0}


@event.listens_for(bench_engine, "before_cursor_execute")
def _before(conn, cursor, statement, parameters, context, executemany):
    context._t0 = time.perf_counter()


@event.listens_for(bench_engine, "after_cursor_execute")
def _after(conn, cursor, statement, parameters, context, executemany):
    _sql_stats["count"] += 1
    _sql_stats["ms"] += (time.perf_counter() - context._t0) * 1000
    try:
        _sql_stats["rows"] += max(cursor.rowcount, 0)
    except Exception:
        pass


def reset_sql_stats():
    _sql_stats["count"] = 0
    _sql_stats["ms"] = 0.0
    _sql_stats["rows"] = 0


def login(username: str, password: str) -> str:
    r = client.post("/api/auth/login", json={"username": username, "password": password})
    r.raise_for_status()
    return r.json()["data"]["access_token"]


TOKEN = login("admin", "admin")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

PRESETS = [
    ("this_month_previous", {"preset": "this_month", "compare": "previous"}),
    ("this_year_year", {"preset": "this_year", "compare": "year"}),
    ("custom_3y_year", None),
]

#  Same 8 endpoints/dimensions as the original report, PLUS the 5 procurement
#  endpoints at current (unmultiplied) bench scale.
ENDPOINTS = [
    ("employees", "/api/employees/summary", ["none", "department", "position"]),
    ("leave_requests", "/api/leave-requests/summary", ["none", "employee", "department"]),
    ("leave_balances", "/api/leave-balances/summary", ["none", "employee", "leave_type"]),
    ("vehicle_bookings", "/api/vehicle-bookings/summary", ["none", "requester", "department"]),
    ("seal_requests", "/api/seal-requests/summary", ["none", "requester", "clerk"]),
    ("documents", "/api/documents/summary", ["none", "drafter", "department"]),
    ("approvals", "/api/approvals/summary", ["none", "approver", "entity"]),
    ("work", "/api/work/summary", ["none", "pic", "group"]),
    ("proc_procurement", "/api/reports/procurement/summary", ["none", "department"]),
    ("proc_pr_lines", "/api/reports/pr-lines/summary", ["none", "line_status"]),
    ("proc_purchase_progress", "/api/purchase-progress/summary", ["none", "progress_status"]),
    ("proc_survey_progress", "/api/survey-progress/summary", ["none", "progress"]),
    ("proc_survey_report", "/api/survey-report/summary", ["none", "line_approve"]),
]


def call_once(path: str, params: dict) -> dict:
    reset_sql_stats()
    t0 = time.perf_counter()
    r = client.get(path, params=params, headers=HEADERS)
    wall_ms = (time.perf_counter() - t0) * 1000
    ok = r.status_code == 200
    body_len = len(r.content) if ok else 0
    groups_len = None
    if ok:
        try:
            data = r.json()["data"]
            groups_len = len(data.get("groups") or []) if data.get("groups") is not None else None
        except Exception:
            groups_len = None
    return {"status": r.status_code, "ok": ok, "wall_ms": wall_ms, "sql_ms": _sql_stats["ms"],
            "sql_count": _sql_stats["count"], "rows": _sql_stats["rows"], "body_bytes": body_len,
            "groups_len": groups_len, "cache_header": r.headers.get("x-report-cache")}


def call_with_memory(path: str, params: dict) -> dict:
    reset_sql_stats()
    tracemalloc.start()
    t0 = time.perf_counter()
    r = client.get(path, params=params, headers=HEADERS)
    wall_ms = (time.perf_counter() - t0) * 1000
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"status": r.status_code, "ok": r.status_code == 200, "wall_ms": wall_ms,
            "peak_py_mb": peak / 1024 / 1024}


def measure_combo(path: str, params: dict, reps: int = 5) -> dict:
    results = [call_once(path, params) for _ in range(reps)]
    kept = results[1:]
    ok_kept = [x for x in kept if x["ok"]]
    mem = call_with_memory(path, params)
    out = {"params": params, "reps_ok": len(ok_kept), "reps_total": len(kept),
          "errors": [x["status"] for x in kept if not x["ok"]]}
    if ok_kept:
        wall = [x["wall_ms"] for x in ok_kept]
        sqlms = [x["sql_ms"] for x in ok_kept]
        out.update({
            "wall_median_ms": round(statistics.median(wall), 1),
            "wall_max_ms": round(max(wall), 1),
            "sql_median_ms": round(statistics.median(sqlms), 1),
            "sql_count": ok_kept[-1]["sql_count"],
            "rows": ok_kept[-1]["rows"],
            "body_bytes": ok_kept[-1]["body_bytes"],
            "groups_len": ok_kept[-1]["groups_len"],
            "cache_headers_seen": sorted({x["cache_header"] for x in ok_kept}),
        })
    out["peak_py_mb"] = round(mem["peak_py_mb"], 2) if mem["ok"] else None
    if not mem["ok"]:
        out["mem_call_status"] = mem["status"]
    return out


def main() -> None:
    import datetime
    quick = "--quick" in sys.argv
    today = datetime.date.today()
    d_from = (today - datetime.timedelta(days=1095)).isoformat()
    d_to = today.isoformat()
    PRESETS[2] = ("custom_3y_year",
                  {"preset": "custom", "date_from": d_from, "date_to": d_to, "compare": "year"})

    results: dict = {}
    t_start = time.perf_counter()
    for key, path, dims in ENDPOINTS:
        results[key] = {}
        preset_list = PRESETS[:1] if quick else PRESETS
        dim_list = dims[:1] if quick else dims
        for preset_name, base_params in preset_list:
            for dim in dim_list:
                params = dict(base_params)
                if dim != "none":
                    params["group_by"] = dim
                combo_key = f"{preset_name}|group_by={dim}"
                print(f"[{key}] {combo_key} ...", flush=True)
                t0 = time.perf_counter()
                res = measure_combo(path, params, reps=5)
                dt = time.perf_counter() - t0
                print(f"  -> {res.get('wall_median_ms')} ms median, "
                      f"{res.get('rows')} rows, {res.get('sql_count')} stmts, "
                      f"{res.get('peak_py_mb')} MB peak, groups={res.get('groups_len')}, "
                      f"cache={res.get('cache_headers_seen')}, errors={res.get('errors')} "
                      f"(combo took {dt:.1f}s)", flush=True)
                results[key][combo_key] = res
        with open("/tmp/results-sequential-v2.json", "w") as f:
            json.dump({"results": results, "total_seconds": time.perf_counter() - t_start},
                      f, indent=2, default=str)
    total_s = time.perf_counter() - t_start
    print(f"TOTAL sequential time: {total_s:.1f}s", flush=True)
    with open("/tmp/results-sequential-v2.json", "w") as f:
        json.dump({"results": results, "total_seconds": total_s}, f, indent=2, default=str)
    print("Wrote /tmp/results-sequential-v2.json")


if __name__ == "__main__":
    main()

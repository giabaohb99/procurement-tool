"""Sequential load test for the 8 NEW report `/summary` endpoints against the
bench DB, via `fastapi.testclient.TestClient` in a standalone process (same
method as the previous load test — see
`plans/260928-0841-bao-cao-kieu-haravan-da-phan-he/reports/
fullstack-developer-260928-1437-load-test-5-report-endpoints-1x-10x-50x.md`).

Run from inside the `api` container: `python3 /tmp/measure-sequential.py [--quick]`
`--quick` runs ONE combo per endpoint (calibration) instead of the full matrix.

Writes JSON results to /tmp/results-sequential.json (copy out via `docker cp`).
"""
from __future__ import annotations

import json
import os
import statistics
import sys
import time
import tracemalloc

import pymysql
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

# ── bench DB wiring (read via plain pymysql check first — fail fast if bench is down) ──
pymysql.connect(host="procurement-bench-db", port=3306, user="root",
                 password="bench_root_pw", database="procurement").close()

BENCH_URL = "mysql+pymysql://root:bench_root_pw@procurement-bench-db:3306/procurement?charset=utf8mb4"
bench_engine = create_engine(BENCH_URL, pool_pre_ping=True, future=True)
BenchSession = sessionmaker(bind=bench_engine, autoflush=False, autocommit=False)

import app.main as app_main  # noqa: E402 — must come after bench engine wiring intent documented
from app.core.database import get_db  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

def _get_bench_db():
    """Mirrors the real `app.core.database.get_db` exactly (open/yield/close in
    `finally`) — an earlier version of this script forgot the `close()`, which
    leaked one bench-DB connection per request and exhausted the default
    SQLAlchemy pool (size 5 + overflow 10 = 15) after ~15 requests. Real
    finding, not hypothetical: that crash is reproduced verbatim and reported
    as a connection-pool risk under concurrency."""
    db = BenchSession()
    try:
        yield db
    finally:
        db.close()


app_main.app.dependency_overrides[get_db] = _get_bench_db
client = TestClient(app_main.app)

# ── per-request SQL instrumentation (single-threaded TestClient calls, so a
#    module-level counter reset before each call is safe — same technique as
#    the proven method) ──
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

TODAY_MINUS_1095 = None  # filled in main() using datetime to avoid import-order noise

PRESETS = [
    ("this_month_previous", {"preset": "this_month", "compare": "previous"}),
    ("this_year_year", {"preset": "this_year", "compare": "year"}),
    ("custom_3y_year", None),  # filled in main() — needs date_from/date_to computed at runtime
]

#  (path, [group_by variants to test incl. "none"], extra static query params)
ENDPOINTS = [
    ("employees", "/api/employees/summary", ["none", "department", "position"]),
    ("leave_requests", "/api/leave-requests/summary", ["none", "employee", "department"]),
    ("leave_balances", "/api/leave-balances/summary", ["none", "employee", "leave_type"]),
    ("vehicle_bookings", "/api/vehicle-bookings/summary", ["none", "requester", "department"]),
    ("seal_requests", "/api/seal-requests/summary", ["none", "requester", "clerk"]),
    ("documents", "/api/documents/summary", ["none", "drafter", "department"]),
    ("approvals", "/api/approvals/summary", ["none", "approver", "entity"]),
    ("work", "/api/work/summary", ["none", "pic", "group"]),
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
            "groups_len": groups_len}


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
    kept = results[1:]  # drop first as warm-up
    ok_kept = [x for x in kept if x["ok"]]
    mem = call_with_memory(path, params)
    out = {
        "params": params,
        "reps_ok": len(ok_kept), "reps_total": len(kept),
        "errors": [x["status"] for x in kept if not x["ok"]],
    }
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
    custom_only = "--custom-only" in sys.argv
    for key, path, dims in ENDPOINTS:
        results[key] = {}
        if quick:
            preset_list = PRESETS[:1]
        elif custom_only:
            preset_list = PRESETS[2:3]
        else:
            preset_list = PRESETS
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
                      f"{res.get('peak_py_mb')} MB peak, errors={res.get('errors')} "
                      f"(combo took {dt:.1f}s)", flush=True)
                results[key][combo_key] = res
        #  Flush after every endpoint — protects against losing everything if a
        #  later endpoint crashes (already happened once: pool exhaustion).
        tmp_out = "/tmp/results-sequential-custom.json" if custom_only else "/tmp/results-sequential.json"
        with open(tmp_out, "w") as f:
            json.dump({"results": results, "total_seconds": time.perf_counter() - t_start},
                      f, indent=2, default=str)
    total_s = time.perf_counter() - t_start
    print(f"TOTAL sequential time: {total_s:.1f}s", flush=True)

    out_path = "/tmp/results-sequential-custom.json" if custom_only else "/tmp/results-sequential.json"
    with open(out_path, "w") as f:
        json.dump({"results": results, "total_seconds": total_s}, f, indent=2, default=str)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()

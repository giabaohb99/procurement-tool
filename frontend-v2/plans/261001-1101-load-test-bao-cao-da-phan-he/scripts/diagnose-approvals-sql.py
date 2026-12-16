"""One-off diagnostic: capture the exact SQL text + EXPLAIN for the slowest
statement behind `/api/approvals/summary?group_by=approver` at the 3-year
custom range (18.5s median in the v2 sequential run) — to document root
cause for the coordinator, not to fix it.

Run from inside the `api` container: `python3 /tmp/diagnose-approvals-sql.py`
"""
from __future__ import annotations

import os
import time

os.environ["REPORT_CACHE_TTL"] = "0"

import pymysql
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

pymysql.connect(host="procurement-bench-db", port=3306, user="root",
                 password="bench_root_pw", database="procurement").close()

BENCH_URL = "mysql+pymysql://root:bench_root_pw@procurement-bench-db:3306/procurement?charset=utf8mb4"
bench_engine = create_engine(BENCH_URL, pool_pre_ping=True, future=True)
BenchSession = sessionmaker(bind=bench_engine, autoflush=False, autocommit=False)

import app.main as app_main  # noqa: E402
from app.core.database import get_db  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

timings = []


@event.listens_for(bench_engine, "before_cursor_execute")
def _before(conn, cursor, statement, parameters, context, executemany):
    context._t0 = time.perf_counter()
    context._stmt = statement
    context._params = parameters


@event.listens_for(bench_engine, "after_cursor_execute")
def _after(conn, cursor, statement, parameters, context, executemany):
    timings.append((time.perf_counter() - context._t0, statement, parameters))


def _get_bench_db():
    db = BenchSession()
    try:
        yield db
    finally:
        db.close()


app_main.app.dependency_overrides[get_db] = _get_bench_db
client = TestClient(app_main.app)
r = client.post("/api/auth/login", json={"username": "admin", "password": "admin"})
token = r.json()["data"]["access_token"]

params = {"preset": "custom", "date_from": "2023-10-02", "date_to": "2026-10-01",
         "compare": "year", "group_by": "approver"}
t0 = time.perf_counter()
resp = client.get("/api/approvals/summary", params=params, headers={"Authorization": f"Bearer {token}"})
print("status", resp.status_code, "wall_ms", round((time.perf_counter() - t0) * 1000, 1))

timings.sort(key=lambda x: -x[0])
print(f"\n{len(timings)} statements, top 3 by time:")
for dur, stmt, p in timings[:3]:
    print(f"\n=== {dur*1000:.0f} ms ===")
    print(stmt[:3000])
    print("params sample:", str(p)[:300])

# EXPLAIN the single slowest one
slowest_stmt = timings[0][1]
slowest_params = timings[0][2]
with bench_engine.connect() as conn:
    try:
        compiled = slowest_stmt
        res = conn.exec_driver_sql("EXPLAIN " + compiled, slowest_params)
        print("\n=== EXPLAIN of slowest statement ===")
        for row in res:
            print(row)
    except Exception as exc:
        print("EXPLAIN failed:", exc)

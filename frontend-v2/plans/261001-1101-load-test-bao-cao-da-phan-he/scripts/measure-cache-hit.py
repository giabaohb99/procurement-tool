"""Measures cache MISS vs HIT for the same (path, params, token) — default
`REPORT_CACHE_TTL=60` (NOT overridden, unlike `measure-sequential-v2.py`).
Picks the heaviest combo (custom 3-year range, heaviest group_by) per
endpoint, calls it twice back-to-back: first = cold miss, second = warm hit.
Records wall ms + the `X-Report-Cache` response header for both.

Run from inside the `api` container: `python3 /tmp/measure-cache-hit.py`
Flushes its own `report_cache:*` Redis keys at the end — this is the SHARED
real Redis instance (no isolated bench Redis), so cleanup matters.
Writes /tmp/results-cache-hit.json.
"""
from __future__ import annotations

import json
import time

import pymysql
from sqlalchemy import create_engine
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

assert settings.REPORT_CACHE_TTL > 0, "expected default REPORT_CACHE_TTL (cache ON) for this script"


def _get_bench_db():
    db = BenchSession()
    try:
        yield db
    finally:
        db.close()


app_main.app.dependency_overrides[get_db] = _get_bench_db
client = TestClient(app_main.app)

r = client.post("/api/auth/login", json={"username": "admin", "password": "admin"})
r.raise_for_status()
TOKEN = r.json()["data"]["access_token"]
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

import datetime
today = datetime.date.today()
CUSTOM_3Y = {"preset": "custom", "date_from": (today - datetime.timedelta(days=1095)).isoformat(),
            "date_to": today.isoformat(), "compare": "year"}

#  (key, path, heaviest group_by) — same heaviest dims as the original report.
COMBOS = [
    ("employees", "/api/employees/summary", "department"),
    ("leave_requests", "/api/leave-requests/summary", "employee"),
    ("leave_balances", "/api/leave-balances/summary", "employee"),
    ("vehicle_bookings", "/api/vehicle-bookings/summary", "requester"),
    ("seal_requests", "/api/seal-requests/summary", "requester"),
    ("documents", "/api/documents/summary", "drafter"),
    ("approvals", "/api/approvals/summary", "approver"),
    ("work", "/api/work/summary", "pic"),
]

results = {}
for key, path, dim in COMBOS:
    params = {**CUSTOM_3Y, "group_by": dim}
    t0 = time.perf_counter()
    r1 = client.get(path, params=params, headers=HEADERS)
    miss_ms = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter()
    r2 = client.get(path, params=params, headers=HEADERS)
    hit_ms = (time.perf_counter() - t0) * 1000
    results[key] = {
        "miss_ms": round(miss_ms, 1), "miss_status": r1.status_code,
        "miss_cache_header": r1.headers.get("x-report-cache"),
        "hit_ms": round(hit_ms, 1), "hit_status": r2.status_code,
        "hit_cache_header": r2.headers.get("x-report-cache"),
        "speedup_x": round(miss_ms / hit_ms, 1) if hit_ms > 0 else None,
        "bodies_match": r1.content == r2.content,
    }
    print(key, results[key], flush=True)

with open("/tmp/results-cache-hit.json", "w") as f:
    json.dump(results, f, indent=2, default=str)
print("Wrote /tmp/results-cache-hit.json")

# ── cleanup: flush this script's own report_cache:* keys from the SHARED real Redis ──
import redis  # noqa: E402
rc = redis.from_url(settings.REDIS_URL, decode_responses=True)
n = 0
for k in rc.scan_iter("report_cache:*"):
    rc.delete(k)
    n += 1
print(f"Flushed {n} report_cache:* keys from Redis")

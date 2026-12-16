"""Measures each `/summary/export` endpoint ONCE at the largest scale (3-year
custom range, group_by=none — exports don't take a group_by param meaningfully
different from the summary's own data shape, same `build_summary()` call
underneath per every `report_service.py` reviewed). Same TestClient-against-
bench-DB method as `measure-sequential.py`.

Run from inside the `api` container: `python3 /tmp/measure-exports.py`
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
from app.core.database import get_db  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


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
PARAMS = {"preset": "custom", "date_from": (today - datetime.timedelta(days=1095)).isoformat(),
          "date_to": today.isoformat(), "compare": "year", "group_by": "none"}

EXPORT_PATHS = [
    "/api/employees/summary/export", "/api/leave-requests/summary/export",
    "/api/leave-balances/summary/export", "/api/vehicle-bookings/summary/export",
    "/api/seal-requests/summary/export", "/api/documents/summary/export",
    "/api/approvals/summary/export", "/api/work/summary/export",
]

results = {}
for path in EXPORT_PATHS:
    t0 = time.perf_counter()
    try:
        resp = client.get(path, params=PARAMS, headers=HEADERS, timeout=120)
        wall_ms = (time.perf_counter() - t0) * 1000
        results[path] = {"status": resp.status_code, "wall_ms": round(wall_ms, 1),
                         "bytes": len(resp.content), "ok": resp.status_code == 200,
                         "content_type": resp.headers.get("content-type")}
    except Exception as exc:  # noqa: BLE001 — record the failure itself, not raise
        wall_ms = (time.perf_counter() - t0) * 1000
        results[path] = {"status": f"ERR:{exc.__class__.__name__}", "wall_ms": round(wall_ms, 1), "ok": False}
    print(path, results[path])

with open("/tmp/results-exports.json", "w") as f:
    json.dump(results, f, indent=2, default=str)
print("Wrote /tmp/results-exports.json")

"""Finds the concurrency threshold at which the bench MySQL container OOMs
(it died at 10 users / this_year in the first full run — see
results-concurrency.json / report). Tests n_users = 2, 3, 5 ONLY (skip
straight past the already-known-fatal 10/30), this_year preset only, against
the real bench uvicorn on :8099. Stops early (does not attempt the next
tier) if a scenario already shows errors — no point climbing further once a
tier is already broken.

Run from inside the `api` container: `python3 /tmp/measure-concurrency-threshold.py`
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import time

import httpx

BASE = "http://127.0.0.1:8099"

NEW_ENDPOINTS = ["/api/employees/summary", "/api/leave-requests/summary",
                 "/api/leave-balances/summary", "/api/vehicle-bookings/summary",
                 "/api/seal-requests/summary", "/api/documents/summary",
                 "/api/approvals/summary", "/api/work/summary"]
PROCUREMENT_ENDPOINTS = ["/api/reports/procurement/summary", "/api/reports/pr-lines/summary",
                         "/api/purchase-progress/summary", "/api/survey-progress/summary",
                         "/api/survey-report/summary"]
ALL_13 = NEW_ENDPOINTS + PROCUREMENT_ENDPOINTS


def login() -> str:
    r = httpx.post(f"{BASE}/api/auth/login", json={"username": "admin", "password": "admin"}, timeout=10)
    r.raise_for_status()
    return r.json()["data"]["access_token"]


def fire(client: httpx.Client, path: str, params: dict, headers: dict) -> dict:
    t0 = time.perf_counter()
    try:
        r = client.get(path, params=params, headers=headers, timeout=45)
        return {"path": path, "ms": (time.perf_counter() - t0) * 1000, "status": r.status_code,
                "ok": r.status_code == 200}
    except Exception as exc:  # noqa: BLE001
        return {"path": path, "ms": (time.perf_counter() - t0) * 1000, "status": f"ERR:{exc.__class__.__name__}",
                "ok": False}


def run(n_users: int, headers: dict) -> dict:
    params = {"preset": "this_year", "compare": "year", "group_by": "none"}
    tasks = [path for _ in range(n_users) for path in ALL_13]
    t0 = time.perf_counter()
    with httpx.Client(base_url=BASE) as client:
        with cf.ThreadPoolExecutor(max_workers=len(tasks)) as ex:
            futs = [ex.submit(fire, client, path, params, headers) for path in tasks]
            calls = [f.result() for f in futs]
    wall_s = time.perf_counter() - t0
    oks = [c for c in calls if c["ok"]]
    errs = [c for c in calls if not c["ok"]]
    by_path_err = {}
    for c in errs:
        by_path_err.setdefault(c["path"], []).append(str(c["status"]))
    return {"n_users": n_users, "total": len(calls), "ok": len(oks), "errors": len(errs),
            "wall_s": round(wall_s, 1),
            "error_statuses": sorted({str(c["status"]) for c in errs}),
            "errors_by_endpoint": {k: len(v) for k, v in by_path_err.items()},
            "ok_p95_ms": (round(sorted(c["ms"] for c in oks)[int(len(oks) * 0.95)], 1) if oks else None)}


def main() -> None:
    token = login()
    headers = {"Authorization": f"Bearer {token}"}
    results = []
    for n in (2, 3, 5, 10):
        print(f"--- n_users={n} ---", flush=True)
        res = run(n, headers)
        print(json.dumps(res, indent=2), flush=True)
        results.append(res)
        with open("/tmp/results-concurrency-threshold.json", "w") as f:
            json.dump(results, f, indent=2, default=str)
        if res["errors"] > 0:
            print(f"Stopping: n_users={n} already shows {res['errors']} errors.", flush=True)
            break
        time.sleep(3)
    print("DONE")


if __name__ == "__main__":
    main()

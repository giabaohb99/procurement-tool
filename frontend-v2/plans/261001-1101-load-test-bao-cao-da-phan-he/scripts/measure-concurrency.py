"""Concurrency load test against the REAL bench uvicorn server (started by
`start-bench-uvicorn.sh`, port 8099, `--workers 2` mirroring prod's
`start.prod.sh`), not TestClient. Simulates the Report Overview page (fires
all 13 `/summary?group_by=none` calls in parallel per simulated user) at 10
and 30 concurrent users, plus 20 users hitting detail pages with group_by.

Run from inside the `api` container: `python3 /tmp/measure-concurrency.py`
Writes /tmp/results-concurrency.json.
"""
from __future__ import annotations

import concurrent.futures as cf
import glob
import json
import statistics
import time

import httpx

BASE = "http://127.0.0.1:8099"


def wait_ready(timeout_s: float = 30) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            r = httpx.get(f"{BASE}/api/health", timeout=3)
            if r.status_code == 200:
                return
        except Exception:
            pass
        time.sleep(0.5)
    raise RuntimeError("bench uvicorn on :8099 never became ready")


def login() -> str:
    r = httpx.post(f"{BASE}/api/auth/login", json={"username": "admin", "password": "admin"}, timeout=10)
    r.raise_for_status()
    return r.json()["data"]["access_token"]


#  All 8 new + 5 existing procurement `/summary` endpoints — the Overview
#  page's real call set.
NEW_ENDPOINTS = ["/api/employees/summary", "/api/leave-requests/summary",
                 "/api/leave-balances/summary", "/api/vehicle-bookings/summary",
                 "/api/seal-requests/summary", "/api/documents/summary",
                 "/api/approvals/summary", "/api/work/summary"]
PROCUREMENT_ENDPOINTS = ["/api/reports/procurement/summary", "/api/reports/pr-lines/summary",
                         "/api/purchase-progress/summary", "/api/survey-progress/summary",
                         "/api/survey-report/summary"]
ALL_13 = NEW_ENDPOINTS + PROCUREMENT_ENDPOINTS

#  (path, heaviest group_by) for the "20 users on detail pages" scenario.
DETAIL_COMBOS = [
    ("/api/employees/summary", "department"),
    ("/api/leave-requests/summary", "employee"),
    ("/api/leave-balances/summary", "employee"),
    ("/api/vehicle-bookings/summary", "requester"),
    ("/api/seal-requests/summary", "requester"),
    ("/api/documents/summary", "drafter"),
    ("/api/approvals/summary", "approver"),
    ("/api/work/summary", "pic"),
]


def uvicorn_worker_rss_mb() -> list[float]:
    """Sum VmRSS (MB) per uvicorn WORKER process (port 8099) — reads /proc
    directly since `psutil`/`ps` are not installed in this minimal image."""
    out = []
    for cmdline_path in glob.glob("/proc/[0-9]*/cmdline"):
        try:
            with open(cmdline_path, "rb") as f:
                cmd = f.read().replace(b"\x00", b" ").decode(errors="ignore")
            if "uvicorn" not in cmd or "app.main:app" not in cmd:
                continue
            pid = cmdline_path.split("/")[2]
            with open(f"/proc/{pid}/status") as f:
                for line in f:
                    if line.startswith("VmRSS:"):
                        kb = int(line.split()[1])
                        out.append(kb / 1024)
                        break
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
    return out


def fire(client: httpx.Client, path: str, params: dict, headers: dict) -> dict:
    t0 = time.perf_counter()
    try:
        r = client.get(path, params=params, headers=headers, timeout=60)
        return {"ms": (time.perf_counter() - t0) * 1000, "status": r.status_code, "ok": r.status_code == 200}
    except httpx.TimeoutException:
        return {"ms": (time.perf_counter() - t0) * 1000, "status": "TIMEOUT", "ok": False}
    except Exception as exc:  # noqa: BLE001 — record any transport error as a failure, not a crash
        return {"ms": (time.perf_counter() - t0) * 1000, "status": f"ERR:{exc.__class__.__name__}", "ok": False}


def summarize(label: str, calls: list[dict], rss_before: list[float], rss_after: list[float]) -> dict:
    oks = [c for c in calls if c["ok"]]
    errs = [c for c in calls if not c["ok"]]
    ms = sorted(c["ms"] for c in oks)

    def pct(p):
        if not ms:
            return None
        idx = min(len(ms) - 1, int(len(ms) * p))
        return round(ms[idx], 1)

    return {
        "label": label, "total_calls": len(calls), "ok": len(oks), "errors": len(errs),
        "error_statuses": sorted({str(c["status"]) for c in errs}),
        "p50_ms": pct(0.50), "p95_ms": pct(0.95), "max_ms": round(ms[-1], 1) if ms else None,
        "rss_before_mb": round(sum(rss_before), 1) if rss_before else None,
        "rss_after_mb": round(sum(rss_after), 1) if rss_after else None,
    }


def run_overview(n_users: int, preset_params: dict, headers: dict) -> dict:
    tasks = [(path, {**preset_params, "group_by": "none"}) for _ in range(n_users) for path in ALL_13]
    rss_before = uvicorn_worker_rss_mb()
    t0 = time.perf_counter()
    with httpx.Client(base_url=BASE) as client:
        with cf.ThreadPoolExecutor(max_workers=min(len(tasks), 200)) as ex:
            futs = [ex.submit(fire, client, path, params, headers) for path, params in tasks]
            calls = [f.result() for f in futs]
    wall_s = time.perf_counter() - t0
    rss_after = uvicorn_worker_rss_mb()
    label = f"overview n_users={n_users} preset={preset_params.get('preset', preset_params)}"
    out = summarize(label, calls, rss_before, rss_after)
    out["wall_seconds_total_batch"] = round(wall_s, 1)
    #  Per-endpoint breakdown — which of the 13 dominates the tail.
    per_endpoint = {}
    for (path, _), c in zip(tasks, calls):
        per_endpoint.setdefault(path, []).append(c["ms"] if c["ok"] else None)
    out["per_endpoint_p95_ms"] = {
        p: (round(sorted(v)[int(len(v) * 0.95)], 1) if (v := [x for x in vals if x is not None]) else None)
        for p, vals in per_endpoint.items()
    }
    print(json.dumps(out, indent=2))
    return out


def run_detail(n_users: int, preset_params: dict, headers: dict) -> dict:
    tasks = [DETAIL_COMBOS[i % len(DETAIL_COMBOS)] for i in range(n_users)]
    rss_before = uvicorn_worker_rss_mb()
    with httpx.Client(base_url=BASE) as client:
        with cf.ThreadPoolExecutor(max_workers=n_users) as ex:
            futs = [ex.submit(fire, client, path, {**preset_params, "group_by": gb}, headers)
                    for path, gb in tasks]
            calls = [f.result() for f in futs]
    rss_after = uvicorn_worker_rss_mb()
    out = summarize(f"detail n_users={n_users}", calls, rss_before, rss_after)
    print(json.dumps(out, indent=2))
    return out


def main() -> None:
    wait_ready()
    token = login()
    headers = {"Authorization": f"Bearer {token}"}
    results = {}

    print("=== baseline worker RSS ===")
    print(uvicorn_worker_rss_mb())

    for n in (10, 30):
        for preset_name, params in (
            ("this_year", {"preset": "this_year", "compare": "year"}),
            ("custom_3y", {"preset": "custom", "date_from": "2023-10-02", "date_to": "2026-10-01",
                           "compare": "year"}),
        ):
            key = f"overview_{n}users_{preset_name}"
            print(f"--- {key} ---")
            results[key] = run_overview(n, params, headers)
            with open("/tmp/results-concurrency.json", "w") as f:
                json.dump(results, f, indent=2, default=str)
            time.sleep(2)  # let worker RSS settle/GC between scenarios

    print("--- detail_20users_this_year ---")
    results["detail_20users_this_year"] = run_detail(
        20, {"preset": "this_year", "compare": "year"}, headers)

    with open("/tmp/results-concurrency.json", "w") as f:
        json.dump(results, f, indent=2, default=str)
    print("Wrote /tmp/results-concurrency.json")


if __name__ == "__main__":
    main()

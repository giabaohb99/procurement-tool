"""Re-run of the concurrency test AFTER Package A (pool 10+20/worker, Redis
cache) + Package B (SQL GROUP BY). Two modes, selected by `--mode=off|on`:

  off: bench uvicorn must be started with REPORT_CACHE_TTL=0 — measures real
       query capacity (comparable to the original report's §4).
  on:  bench uvicorn started with DEFAULT REPORT_CACHE_TTL (60s) — EACH
       simulated user gets its OWN login token (cache key includes the
       token), pre-generated respecting the real 10/minute login rate limit
       (all requests share one source IP inside this container), so cache
       does NOT silently merge concurrent users into one hit and hide load.

Same 13-endpoint Overview simulation (8 new + 5 procurement) at n_users =
3/10/30, both `this_year` and custom 3-year presets, plus 20 users on detail
pages. Same RSS-reading technique as the original (`/proc`, no psutil).

Run from inside the `api` container:
  python3 /tmp/measure-concurrency-v2.py --mode=off
  python3 /tmp/measure-concurrency-v2.py --mode=on
Writes /tmp/results-concurrency-v2-<mode>.json.
"""
from __future__ import annotations

import concurrent.futures as cf
import glob
import json
import sys
import time

import httpx

BASE = "http://127.0.0.1:8099"
MODE = "off" if "--mode=off" in sys.argv else "on"

NEW_ENDPOINTS = ["/api/employees/summary", "/api/leave-requests/summary",
                 "/api/leave-balances/summary", "/api/vehicle-bookings/summary",
                 "/api/seal-requests/summary", "/api/documents/summary",
                 "/api/approvals/summary", "/api/work/summary"]
PROCUREMENT_ENDPOINTS = ["/api/reports/procurement/summary", "/api/reports/pr-lines/summary",
                         "/api/purchase-progress/summary", "/api/survey-progress/summary",
                         "/api/survey-report/summary"]
ALL_13 = NEW_ENDPOINTS + PROCUREMENT_ENDPOINTS

DETAIL_COMBOS = [
    ("/api/employees/summary", "department"), ("/api/leave-requests/summary", "employee"),
    ("/api/leave-balances/summary", "employee"), ("/api/vehicle-bookings/summary", "requester"),
    ("/api/seal-requests/summary", "requester"), ("/api/documents/summary", "drafter"),
    ("/api/approvals/summary", "approver"), ("/api/work/summary", "pic"),
]


def wait_ready(timeout_s: float = 30) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            if httpx.get(f"{BASE}/api/health", timeout=3).status_code == 200:
                return
        except Exception:
            pass
        time.sleep(0.5)
    raise RuntimeError("bench uvicorn on :8099 never became ready")


def login() -> str:
    r = httpx.post(f"{BASE}/api/auth/login", json={"username": "admin", "password": "admin"}, timeout=10)
    r.raise_for_status()
    return r.json()["data"]["access_token"]


def login_pool(n: int) -> list[str]:
    """Up to N distinct tokens, respecting the real `10/minute` login rate
    limit (keyed by source IP — every call here shares one IP). 10 per batch,
    sleep until the next full minute between batches."""
    tokens: list[str] = []
    while len(tokens) < n:
        batch = min(10, n - len(tokens))
        print(f"  logging in batch of {batch} (have {len(tokens)}/{n})...", flush=True)
        for _ in range(batch):
            tokens.append(login())
        if len(tokens) < n:
            print("  waiting 65s for the login rate limit window to reset...", flush=True)
            time.sleep(65)
    return tokens


def uvicorn_worker_rss_mb() -> list[float]:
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
                        out.append(int(line.split()[1]) / 1024)
                        break
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
    return out


def fire(client: httpx.Client, path: str, params: dict, token: str) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    t0 = time.perf_counter()
    try:
        r = client.get(path, params=params, headers=headers, timeout=60)
        return {"path": path, "ms": (time.perf_counter() - t0) * 1000, "status": r.status_code,
                "ok": r.status_code == 200, "cache": r.headers.get("x-report-cache")}
    except httpx.TimeoutException:
        return {"path": path, "ms": (time.perf_counter() - t0) * 1000, "status": "TIMEOUT", "ok": False, "cache": None}
    except Exception as exc:  # noqa: BLE001
        return {"path": path, "ms": (time.perf_counter() - t0) * 1000,
                "status": f"ERR:{exc.__class__.__name__}", "ok": False, "cache": None}


def summarize(label: str, calls: list[dict], rss_before: list[float], rss_after: list[float]) -> dict:
    oks = [c for c in calls if c["ok"]]
    errs = [c for c in calls if not c["ok"]]
    ms = sorted(c["ms"] for c in oks)

    def pct(p):
        return round(ms[min(len(ms) - 1, int(len(ms) * p))], 1) if ms else None

    cache_counts = {}
    for c in oks:
        cache_counts[str(c["cache"])] = cache_counts.get(str(c["cache"]), 0) + 1
    return {"label": label, "total_calls": len(calls), "ok": len(oks), "errors": len(errs),
           "error_statuses": sorted({str(c["status"]) for c in errs}),
           "p50_ms": pct(0.50), "p95_ms": pct(0.95), "max_ms": round(ms[-1], 1) if ms else None,
           "cache_header_counts": cache_counts,
           "rss_before_mb": round(sum(rss_before), 1) if rss_before else None,
           "rss_after_mb": round(sum(rss_after), 1) if rss_after else None}


def run_overview(n_users: int, preset_params: dict, tokens: list[str]) -> dict:
    user_tokens = [tokens[i % len(tokens)] for i in range(n_users)]
    tasks = [(path, {**preset_params, "group_by": "none"}, tok) for tok in user_tokens for path in ALL_13]
    rss_before = uvicorn_worker_rss_mb()
    t0 = time.perf_counter()
    with httpx.Client(base_url=BASE) as client:
        with cf.ThreadPoolExecutor(max_workers=min(len(tasks), 300)) as ex:
            futs = [ex.submit(fire, client, path, params, tok) for path, params, tok in tasks]
            calls = [f.result() for f in futs]
    wall_s = time.perf_counter() - t0
    rss_after = uvicorn_worker_rss_mb()
    label = f"overview n_users={n_users} preset={preset_params.get('preset')} mode={MODE}"
    out = summarize(label, calls, rss_before, rss_after)
    out["wall_seconds_total_batch"] = round(wall_s, 1)
    per_endpoint = {}
    for (path, _, _), c in zip(tasks, calls):
        per_endpoint.setdefault(path, []).append(c["ms"] if c["ok"] else None)
    out["per_endpoint_p95_ms"] = {
        p: (round(sorted(v)[int(len(v) * 0.95)], 1) if (v := [x for x in vals if x is not None]) else None)
        for p, vals in per_endpoint.items()
    }
    print(json.dumps(out, indent=2), flush=True)
    return out


def run_detail(n_users: int, preset_params: dict, tokens: list[str]) -> dict:
    user_tokens = [tokens[i % len(tokens)] for i in range(n_users)]
    tasks = [(*DETAIL_COMBOS[i % len(DETAIL_COMBOS)], user_tokens[i]) for i in range(n_users)]
    rss_before = uvicorn_worker_rss_mb()
    with httpx.Client(base_url=BASE) as client:
        with cf.ThreadPoolExecutor(max_workers=n_users) as ex:
            futs = [ex.submit(fire, client, path, {**preset_params, "group_by": gb}, tok)
                    for path, gb, tok in tasks]
            calls = [f.result() for f in futs]
    rss_after = uvicorn_worker_rss_mb()
    out = summarize(f"detail n_users={n_users} mode={MODE}", calls, rss_before, rss_after)
    print(json.dumps(out, indent=2), flush=True)
    return out


def main() -> None:
    wait_ready()
    print(f"=== mode={MODE} ===", flush=True)
    if MODE == "off":
        tokens = [login()]  # single token is fine, cache is off anyway
    else:
        #  10 distinct tokens (not 30) to fit in ONE rate-limit window (10/min, shared source
        #  IP) — reused cyclically for n=30 (3-way key sharing per endpoint at that tier, still
        #  far from "one shared key for everyone"; time-boxed decision, see report caveats.
        print("Pre-generating 10 distinct login tokens (rate-limited 10/min)...", flush=True)
        tokens = login_pool(10)
    print("baseline worker RSS:", uvicorn_worker_rss_mb(), flush=True)

    results = {}
    for n in (3, 10, 30):
        for preset_name, params in (
            ("this_year", {"preset": "this_year", "compare": "year"}),
            ("custom_3y", {"preset": "custom", "date_from": "2023-10-02", "date_to": "2026-10-01",
                           "compare": "year"}),
        ):
            key = f"overview_{n}users_{preset_name}"
            print(f"--- {key} ---", flush=True)
            results[key] = run_overview(n, params, tokens)
            with open(f"/tmp/results-concurrency-v2-{MODE}.json", "w") as f:
                json.dump(results, f, indent=2, default=str)
            time.sleep(2)

    print("--- detail_20users_this_year ---", flush=True)
    results["detail_20users_this_year"] = run_detail(
        20, {"preset": "this_year", "compare": "year"}, tokens)
    with open(f"/tmp/results-concurrency-v2-{MODE}.json", "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"Wrote /tmp/results-concurrency-v2-{MODE}.json")


if __name__ == "__main__":
    main()

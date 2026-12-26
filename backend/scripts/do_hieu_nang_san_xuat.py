"""Đo hiệu năng các đường gọi Yêu cầu và Đơn hàng sản xuất trên bộ dữ liệu lớn (phiếu kiểm mục 9).

Chạy trong ảnh api, ``DB_*`` trỏ vào container MySQL riêng ``sx_lon`` đã nạp bằng ``sinh_du_lieu_lon_san_xuat.py``.
Cùng ba chốt an toàn như kịch bản sinh (``SX_LON_CHO_PHEP=1``, máy cục bộ, tên bắt đầu ``sx_lon``).

Cách đo (phiếu kiểm 9.2, 9.3):

- Gọi đường API ngay trong tiến trình bằng ``TestClient`` của FastAPI, không qua mạng: số đo là thời gian máy chủ.
- Người gọi: thay ``get_current_user`` bằng người dùng có email ``--email`` (bỏ trống thì lấy người dùng có id nhỏ nhất,
  thường là quản trị của dữ liệu khởi tạo), không qua màn đăng nhập.
- Mỗi dòng: gọi khởi động 2 lần, rồi 20 lần đổi tham số trong cùng nhóm; lấy lần chậm thứ hai (lần 19 trên 20).
- Đếm câu SQL bằng sự kiện ``before_cursor_execute`` của engine ứng dụng; trừ số câu nền đo bằng một đường rỗng.
- Danh sách: so số câu giữa trang 20 và trang 200 dòng, phải bằng nhau.
- Lưu popup (plan điều 53): H15a ba lượt 3 lần nhập (ghi sổ ngay), H15b một lượt 20 lần (chỉ lưu, chờ ghi sổ), H15c ghi
  sổ từng lần chờ qua đường làm lại; tự báo *đường lỗi* khi lần nhập không khớp sổ hoặc số phiếu kho khác số lần nhập.

Đường nào trả 404 hoặc 405 (chưa có ở commit đo) thì ghi *chưa có đường*, không tính là trượt.

    SX_LON_CHO_PHEP=1 DB_HOST=sx-lon-db DB_NAME=sx_lon python scripts/do_hieu_nang_san_xuat.py --ra /tmp/do.md
"""
from __future__ import annotations

import argparse
import os
import statistics
import subprocess
import sys
import time
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sinh_du_lieu_lon_san_xuat import check_guard  # noqa: E402  (cùng thư mục scripts)

WARMUP = 2
RUNS = 20


class Counter:
    def __init__(self):
        self.n = 0
        self.sql: list[str] = []

    def __call__(self, conn, cursor, statement, params, context, executemany):
        self.n += 1
        if len(self.sql) < 200:
            self.sql.append(statement)


def pick(db, sql: str, **params):
    from sqlalchemy import text
    row = db.execute(text(sql), params).first()
    return row[0] if row else None


def find_fixtures(db) -> dict:
    """Chứng từ cụ thể cho từng dòng đo, chọn theo cỡ (yêu cầu 5 dòng, đơn 50 dòng, dòng 200 lần nhập...)."""
    f = {
        "req5": pick(db, "SELECT request_id FROM tab_production_request_line GROUP BY request_id HAVING COUNT(*) = 4 LIMIT 1")
        or pick(db, "SELECT request_id FROM tab_production_request_line GROUP BY request_id HAVING COUNT(*) BETWEEN 3 AND 5 LIMIT 1"),
        "req50": pick(db, "SELECT request_id FROM tab_production_request_line GROUP BY request_id ORDER BY COUNT(*) DESC LIMIT 1"),
        "req_many_orders": pick(db, """SELECT rl.request_id FROM tab_production_order_line_request k
            JOIN tab_production_request_line rl ON rl.id = k.request_line_id
            JOIN tab_production_order_line ol ON ol.id = k.order_line_id
            GROUP BY rl.request_id ORDER BY COUNT(DISTINCT ol.order_id) DESC LIMIT 1"""),
        "ord3": pick(db, "SELECT order_id FROM tab_production_order_line GROUP BY order_id HAVING COUNT(*) = 3 LIMIT 1"),
        "ord50": pick(db, "SELECT order_id FROM tab_production_order_line GROUP BY order_id ORDER BY COUNT(*) DESC LIMIT 1"),
        "ord_many_rcpt": pick(db, "SELECT order_id FROM tab_production_receipt GROUP BY order_id ORDER BY COUNT(*) DESC LIMIT 1"),
        "line50": pick(db, """SELECT order_line_id FROM tab_production_receipt GROUP BY order_line_id
            HAVING COUNT(*) BETWEEN 40 AND 60 LIMIT 1""")
        or pick(db, "SELECT order_line_id FROM tab_production_receipt GROUP BY order_line_id ORDER BY COUNT(*) DESC LIMIT 1"),
        "company": pick(db, "SELECT company_id FROM tab_production_order GROUP BY company_id ORDER BY COUNT(*) DESC LIMIT 1"),
        "processor": pick(db, "SELECT processor_id FROM tab_production_order GROUP BY processor_id ORDER BY COUNT(*) DESC LIMIT 1"),
        "processor_small": pick(db, "SELECT processor_id FROM tab_production_order GROUP BY processor_id ORDER BY COUNT(*) LIMIT 1"),
        "approved_order": pick(db, "SELECT id FROM tab_production_order WHERE approval_state = 3 ORDER BY id DESC LIMIT 1"),
        "open_line": pick(db, """SELECT ol.id FROM tab_production_order_line ol JOIN tab_production_order o ON o.id = ol.order_id
            WHERE o.status NOT IN (170, 180) AND o.approval_state = 3 ORDER BY ol.id DESC LIMIT 1"""),
        "proc_wh": None,
    }
    if f["line50"]:
        f["line50_order"] = pick(db, "SELECT order_id FROM tab_production_order_line WHERE id = :i", i=f["line50"])
    if f["open_line"]:
        f["open_line_order"] = pick(db, "SELECT order_id FROM tab_production_order_line WHERE id = :i", i=f["open_line"])
        f["proc_wh"] = pick(db, """SELECT w.id FROM tab_warehouse w JOIN tab_production_order o ON o.processor_id = w.supplier_id
            WHERE o.id = :o AND w.warehouse_type = 2 LIMIT 1""", o=f["open_line_order"])
    #  Xuất có trần 10.000 dòng (plan điều 48): đếm trước rồi lùi khoảng ngày tới khi dưới 9.500 dòng, để H17/H18 đo
    #  đường xuất thật thay vì nhận 400 (Agent 3 góp ý 26/12).
    f["days_orders"] = export_window(db, """SELECT COUNT(*) FROM tab_production_order_line l
        JOIN tab_production_order o ON o.id = l.order_id WHERE o.company_id = :c AND o.order_date >= :d""", f["company"])
    f["days_receipts"] = export_window(db, """SELECT COUNT(*) FROM tab_production_receipt r
        JOIN tab_production_order o ON o.id = r.order_id WHERE o.company_id = :c AND r.doc_date >= :d""", f["company"])
    return f


def export_window(db, sql: str, company, limit: int = 9_500) -> int:
    """Số ngày lớn nhất (lùi từ 730, chia đôi) mà câu đếm cho ra không quá ``limit`` dòng."""
    days = 730
    while days > 1 and (pick(db, sql, c=company, d=date.today() - timedelta(days=days)) or 0) > limit:
        days //= 2
    return days


def cases(f: dict) -> list[dict]:
    """Bảng H01–H18 của phiếu kiểm 9.4. ``params`` là danh sách 20 bộ tham số xoay vòng trong nhóm."""
    c, p = f["company"], f["processor"]
    pages = [1, 50, 500, 2, 10, 100, 250, 5, 20, 400]
    today = date.today()
    ranges = [(today - timedelta(days=d), today) for d in (30, 90, 180, 365, 730)]
    lst_req = [{"page": pg, "page_size": 20, "company_id": c, "status": st}
               for pg in pages for st in ("30", "50")]
    lst_ord = [{"page": pg, "page_size": 20, **flt} for pg in pages
               for flt in ({"processor_id": p, "status": "80"}, {"warning": "late", "company_id": c})]
    progress = [{"page": pg, "page_size": 20, "company_id": c, "processor_id": p, "date_field": "doc_date",
                 "date_from": r[0].isoformat(), "date_to": r[1].isoformat(), "sort": "doc_date", "order": "desc"}
                for pg in pages for r in ranges[:2]]
    return [
        {"code": "H01", "path": "/api/production-requests", "params": lst_req, "ms": 300, "q": 6, "list": True},
        {"code": "H02", "path": "/api/production-orders", "params": lst_ord, "ms": 300, "q": 6, "list": True},
        {"code": "H03", "path": "/api/production-orders/waiting-lines",
         "params": [{"page": pg, "page_size": 20, "company_id": c} for pg in pages * 2], "ms": 300, "q": 6, "list": True},
        {"code": "H04", "path": "/api/production-requests/{id}", "ids": [f["req5"], f["req50"]], "ms": 200, "q": 8},
        {"code": "H05", "path": "/api/production-orders/{id}", "ids": [f["ord3"], f["ord50"]], "ms": 200, "q": 8},
        # Bộ sinh chưa tạo phiên duyệt (bảng nhánh của G1 chưa có); cần một đơn duyệt thật qua API trước khi đo.
        {"code": "H06", "path": "/api/approvals/of/production_order/{id}", "ids": [f["approved_order"]], "ms": 200, "q": 4,
         "need": "stages"},
        {"code": "H07", "path": "/api/production-orders/{id}/receipts", "ids": [f["ord_many_rcpt"]], "ms": 200, "q": 4},
        {"code": "H08", "path": "/api/production-orders/{id}/materials", "ids": [f["ord50"]], "ms": 200, "q": 4},
        {"code": "H09", "path": "/api/production-orders/{id}/payables", "ids": [f["ord50"]], "ms": 200, "q": 4},
        {"code": "H13a", "path": "/api/production-requests/{id}/orders", "ids": [f["req_many_orders"]], "ms": 200, "q": 4},
        {"code": "H13b", "path": "/api/production-requests/{id}/receipts", "ids": [f["req_many_orders"]], "ms": 200, "q": 4},
        {"code": "H14", "path": "/api/production-orders/{id}/lines/{line}",
         "ids": [(f.get("line50_order"), f["line50"])], "ms": 200, "q": 5},   # điều kiện 4.4 sửa 26/12: 5 câu
        {"code": "H16", "path": "/api/production-progress", "params": progress, "ms": 400, "q": 6, "list": True},
        #  Xuất có trần 10.000 dòng (khuôn check_row_limit, plan điều 48): lọc hẹp để ra gần 10.000 dòng, quá trần thì 400.
        {"code": "H17", "path": "/api/production-orders/export",
         "params": [{"company_id": c, "date_from": (today - timedelta(days=f["days_orders"])).isoformat(),
                     "date_to": today.isoformat()}], "ms": 15000, "q": None, "runs": 2},
        {"code": "H18", "path": "/api/production-progress/export",
         "params": [{"company_id": c, "date_field": "doc_date",
                     "date_from": (today - timedelta(days=f["days_receipts"])).isoformat(),
                     "date_to": today.isoformat()}], "ms": 15000, "q": None, "runs": 2},
    ]


def timed(client, engine, method: str, path: str, **kw):
    from sqlalchemy import event
    cnt = Counter()
    event.listen(engine, "before_cursor_execute", cnt)
    try:
        t0 = time.perf_counter()
        r = getattr(client, method)(path, **kw)
        ms = (time.perf_counter() - t0) * 1000
    finally:
        event.remove(engine, "before_cursor_execute", cnt)
    return r, ms, cnt


def second_slowest(values: list[float]) -> float:
    s = sorted(values)
    return s[-2] if len(s) >= 2 else s[-1]


def run_case(client, engine, case: dict, base_q: int) -> dict:
    out = {"code": case["code"], "path": case["path"], "ms_limit": case["ms"], "q_limit": case["q"]}
    calls = []
    if "params" in case:
        calls = [(case["path"], prm) for prm in case["params"]]
    else:
        ids = [i for i in case["ids"] if i and (not isinstance(i, tuple) or all(i))]
        if not ids:
            out["result"] = "không có chứng từ mẫu trong dữ liệu"
            return out
        for i in ids:
            path = case["path"].format(id=i[0], line=i[1]) if isinstance(i, tuple) else case["path"].format(id=i)
            calls.append((path, {}))
    runs = case.get("runs", RUNS)
    r, _, _ = timed(client, engine, "get", calls[0][0], params=calls[0][1])
    if r.status_code in (404, 405):
        out["result"] = "chưa có đường"
        return out
    if r.status_code >= 400:
        out["result"] = f"lỗi {r.status_code}: {r.text[:200]}"
        return out
    if case.get("need") and not ((r.json() or {}).get("data") or {}).get(case["need"]):
        out["result"] = f"chưa có dữ liệu mẫu (thiếu {case['need']})"
        return out
    for k in range(WARMUP - 1):
        timed(client, engine, "get", calls[k % len(calls)][0], params=calls[k % len(calls)][1])
    times, queries = [], []
    for k in range(runs):
        path, prm = calls[k % len(calls)]
        r, ms, cnt = timed(client, engine, "get", path, params=prm)
        times.append(ms)
        queries.append(cnt.n - base_q)
    out["ms"] = round(second_slowest(times), 1)
    out["ms_median"] = round(statistics.median(times), 1)
    out["q"] = max(queries)
    ok = out["ms"] <= case["ms"] and (case["q"] is None or out["q"] <= case["q"])
    if case.get("list"):
        p200 = dict(calls[0][1], page_size=200)
        _, _, c20 = timed(client, engine, "get", calls[0][0], params=dict(calls[0][1], page_size=20))
        _, _, c200 = timed(client, engine, "get", calls[0][0], params=p200)
        out["q_20_vs_200"] = f"{c20.n - base_q} / {c200.n - base_q}"
        ok = ok and c20.n == c200.n
    out["result"] = "Đạt" if ok else "Trượt"
    return out


def _new_receipts(f: dict, n: int, tag: str) -> list[dict]:
    stamp = time.strftime("%H%M%S")
    return [{"kind": 1, "doc_date": date.today().isoformat(), "qty": "10", "lot_no": f"DEMO-{tag}-{stamp}-{k}",
             "to_warehouse_id": f["proc_wh"], "invoice_no": "", "lab_request_code": "", "note": "DEMO đo"}
            for k in range(n)]


def _wrong_path(receipts: list[dict], want_state: int) -> str:
    """Tự báo đo nhầm đường (bài học lượt đo 1: mã DEMO thiếu đơn vị tồn nên ghi sổ dừng sớm mà vẫn trả 200)."""
    bad = [r for r in receipts if r.get("state") != want_state]
    if bad:
        return f"đường lỗi: {len(bad)}/{len(receipts)} lần nhập state {bad[0].get('state')} {bad[0].get('sync_error', '')[:80]}"
    if want_state == 2:
        codes = {r.get("stock_doc_code") for r in receipts if r.get("stock_doc_code")}
        if len(codes) != len(receipts):
            return f"đường lỗi: {len(receipts)} lần nhập mà chỉ {len(codes)} phiếu kho"
    return ""


def run_h15(client, engine, f: dict, base_q: int) -> list[dict]:
    """Plan điều 53 (phiếu kiểm 0.25): H15a lưu 3 lần nhập (ghi sổ ngay, 800 ms); H15b lưu 20 lần (chỉ lưu ở chờ ghi sổ,
    500 ms); H15c ghi sổ từng lần qua đường làm lại (250 ms mỗi lần). Ghi dữ liệu vào sx_lon (bộ thử, dọn sau).
    Mỗi dòng tự kiểm đúng đường: H15a và H15c mỗi lần nhập phải khớp sổ và có phiếu kho riêng; H15b phải ở chờ ghi sổ."""
    path_a = "POST /api/production-orders/{id}/lines/{line_id}/receipts"
    rows = {code: {"code": code, "path": path, "ms_limit": lim, "q_limit": ql} for code, path, lim, ql in (
        ("H15a", path_a + " (3 lần)", 800, "không tăng theo số lần đã có"),
        ("H15b", path_a + " (20 lần)", 500, "không tăng theo bình phương"),
        ("H15c", "POST /api/production-orders/{id}/receipts/{rid}/retry", 250, "không tăng theo số lần đã có"))}
    if not (f.get("open_line") and f.get("proc_wh")):
        for r in rows.values():
            r["result"] = "không có dòng đơn mở trong dữ liệu"
        return list(rows.values())
    order_id, line_id = f["open_line_order"], f["open_line"]
    save = f"/api/production-orders/{order_id}/lines/{line_id}/receipts"
    body = {"qty_ordered": None, "qty_sample": None, "update": [], "cancel": []}

    # H15a: ba lượt liên tiếp, mỗi lượt 3 lần nhập mới (dòng dày thêm sau mỗi lượt).
    a, problem = [], ""
    for k in range(3):
        r, ms, cnt = timed(client, engine, "post", save, json={**body, "create": _new_receipts(f, 3, f"H15a{k}")})
        if r.status_code >= 400:
            problem = f"lỗi {r.status_code}: {r.text[:200]}"
            break
        problem = _wrong_path(r.json()["data"]["receipts"], 2)
        if problem:
            break
        a.append((round(ms, 1), cnt.n - base_q))
    ra = rows["H15a"]
    if problem:
        ra["result"] = problem
    else:
        ra["ms"], ra["q"] = second_slowest([x[0] for x in a]), a[-1][1]
        ra["detail"] = ", ".join(f"lượt {i + 1}: {ms} ms, {q} câu" for i, (ms, q) in enumerate(a))
        ra["result"] = "Đạt" if ra["ms"] <= 800 and a[-1][1] <= a[0][1] + 2 else "Trượt"

    # H15b: một lượt 20 lần nhập, máy chủ chỉ lưu (chờ ghi sổ).
    rb, rc = rows["H15b"], rows["H15c"]
    r, ms, cnt = timed(client, engine, "post", save, json={**body, "create": _new_receipts(f, 20, "H15b")})
    if r.status_code >= 400:
        rb["result"] = rc["result"] = f"lỗi {r.status_code}: {r.text[:200]}"
        return list(rows.values())
    data = r.json()["data"]
    pending = data.get("pending_ids") or [x["id"] for x in data["receipts"] if x.get("state") == 1]
    if not pending:
        rb["result"] = rc["result"] = "máy chủ chưa có điều 53 (lượt 20 lần vẫn ghi sổ ngay)"
        return list(rows.values())
    problem = _wrong_path(data["receipts"], 1)
    rb["ms"], rb["q"], rb["detail"] = round(ms, 1), cnt.n - base_q, f"{len(pending)} lần chờ ghi sổ"
    rb["result"] = problem or ("Đạt" if ms <= 500 and len(pending) == 20 else "Trượt")

    # H15c: ghi sổ lần lượt từng lần chờ, đúng thứ tự máy trả.
    c, done = [], []
    for rid in pending:
        r, ms, cnt = timed(client, engine, "post", f"/api/production-orders/{order_id}/receipts/{rid}/retry")
        if r.status_code >= 400:
            rc["result"] = f"lỗi {r.status_code} ở lần {rid}: {r.text[:200]}"
            return list(rows.values())
        done.append(r.json()["data"])
        c.append((ms, cnt.n - base_q))
    problem = _wrong_path(done, 2)
    qs = [q for _, q in c]
    rc["ms"], rc["ms_median"], rc["q"] = round(second_slowest([m for m, _ in c]), 1), round(statistics.median([m for m, _ in c]), 1), max(qs)
    rc["detail"] = f"{len(c)} lần; câu lần đầu {qs[0]}, lần cuối {qs[-1]}"
    rc["result"] = problem or ("Đạt" if rc["ms"] <= 250 and qs[-1] <= qs[0] + 2 else "Trượt")
    return list(rows.values())


def table_counts(db) -> str:
    from sqlalchemy import text
    names = ["tab_production_request", "tab_production_request_line", "tab_production_order",
             "tab_production_order_line", "tab_production_order_line_request", "tab_production_receipt",
             "tab_production_status_log", "tab_production_order_dept_info", "tab_stock_doc", "tab_stock_doc_line"]
    return "\n".join(f"| `{n}` | {db.execute(text(f'SELECT COUNT(*) FROM {n}')).scalar()} |" for n in names)


def git_commit(given: str) -> str:
    if given:
        return given
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              timeout=5).stdout.strip() or "không đọc được"
    except Exception:
        return "không đọc được"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--email", default="", help="email người gọi (tab_user.email); trống thì lấy id nhỏ nhất")
    ap.add_argument("--chi", default="", help="chỉ đo các mã, cách nhau dấu phẩy, ví dụ H01,H05")
    ap.add_argument("--bo-h15", action="store_true", help="bỏ dòng H15 (dòng duy nhất có ghi dữ liệu)")
    ap.add_argument("--ra", default="", help="ghi bảng kết quả Markdown vào tệp này")
    ap.add_argument("--commit", default="", help="mã commit đo (trong container không có .git thì ghi tay)")
    args = ap.parse_args()

    check_guard()
    os.environ.setdefault("REPORT_CACHE_TTL", "0")   # tắt bộ nhớ đệm báo cáo (phiếu kiểm 9.2 bước 5)
    from fastapi.testclient import TestClient
    from sqlalchemy import select

    from app.core.auth import get_current_user
    from app.core.config import settings
    from app.core.database import SessionLocal, engine
    from app.main import app
    from app.modules.user.model import User

    if not settings.DB_NAME.startswith("sx_lon"):
        print("DỪNG: ứng dụng không trỏ vào sx_lon")
        return 2
    db = SessionLocal()
    q = select(User).where(User.email == args.email) if args.email else select(User).order_by(User.id).limit(1)
    user = db.execute(q).scalar_one_or_none()
    if user is None:
        print("DỪNG: không tìm thấy người dùng trong sx_lon")
        return 2
    app.dependency_overrides[get_current_user] = lambda: db.get(User, user.id)
    client = TestClient(app)
    #  Số câu nền của người đã đăng nhập (đọc tài khoản, ảnh đại diện, ghi nhật ký yêu cầu): đo bằng một đường đã xác
    #  thực mà không đọc bảng nghiệp vụ, lấy lần gọi thứ ba (hai lần đầu còn nạp bộ nhớ đệm). /api/health không xác thực
    #  nên ra 0 câu, làm số báo ra gồm cả câu nền (Agent 3 góp ý 26/12).
    for _ in range(2):
        timed(client, engine, "get", "/api/production-orders/meta/statuses")
    _, _, base = timed(client, engine, "get", "/api/production-orders/meta/statuses")
    base_q = base.n
    f = find_fixtures(db)
    want = {x.strip() for x in args.chi.split(",") if x.strip()}
    results = []
    for case in cases(f):
        if want and case["code"].rstrip("ab") not in want and case["code"] not in want:
            continue
        print(f"  {case['code']} {case['path']} ...", flush=True)
        results.append(run_case(client, engine, case, base_q))
        print(f"    {results[-1].get('result')} {results[-1].get('ms', '')} ms, {results[-1].get('q', '')} câu")
    if not args.bo_h15 and (not want or want & {"H15", "H15a", "H15b", "H15c"}):
        results.extend(run_h15(client, engine, f, base_q))
    results.sort(key=lambda r: r["code"])

    lines = [f"Mã commit: {git_commit(args.commit)}  ", f"Ngày đo: {date.today():%d/%m/%Y}  ",
             f"Người gọi: id {user.id}; số câu nền đã trừ: {base_q}  ",
             f"Giới hạn bộ nhớ container: {os.environ.get('SX_LON_RAM', 'ghi tay')}", "",
             "| Mã | Đường gọi | Ngưỡng ms | Ngưỡng câu | Lần chậm thứ hai (ms) | Trung vị (ms) | Số câu (trừ nền) | Trang 20 / 200 | Kết quả |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r['code']} | `{r['path']}` | {r['ms_limit']} | {r['q_limit'] or ''} | {r.get('ms', '')} | "
                     f"{r.get('ms_median', '')} | {r.get('q', '')} | {r.get('q_20_vs_200', r.get('detail', ''))} | {r['result']} |")
    lines += ["", "Số dòng thật của từng bảng lúc đo:", "", "| Bảng | Số dòng |", "|---|---|", table_counts(db)]
    report = "\n".join(lines)
    print(report)
    if args.ra:
        with open(args.ra, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(report + "\n")
    db.close()
    return 0 if all(r["result"] == "Đạt" or r["result"].startswith("chưa") for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())

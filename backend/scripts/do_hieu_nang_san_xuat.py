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
- Lưu popup (H15): 5, 10, 20 lần nhập mới; số câu của 20 không quá 2,2 lần số câu của 10.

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


def run_h15(client, engine, f: dict, base_q: int) -> dict:
    """Lưu popup với 5, 10, 20 lần nhập mới vào một dòng đơn còn mở. Ghi dữ liệu vào sx_lon (bộ thử, dọn sau)."""
    out = {"code": "H15", "path": "POST /api/production-orders/{id}/lines/{line_id}/receipts", "ms_limit": 800,
           "q_limit": "không tăng theo bình phương"}
    if not (f.get("open_line") and f.get("proc_wh")):
        out["result"] = "không có dòng đơn mở trong dữ liệu"
        return out
    path = f"/api/production-orders/{f['open_line_order']}/lines/{f['open_line']}/receipts"
    res = {}
    for n in (5, 10, 20):
        body = {"qty_ordered": None, "qty_sample": None, "update": [], "cancel": [],
                "create": [{"kind": 1, "doc_date": date.today().isoformat(), "qty": "10", "lot_no": f"DEMO-H15-{n}-{k}",
                            "to_warehouse_id": f["proc_wh"], "invoice_no": "", "lab_request_code": "", "note": "DEMO đo"}
                           for k in range(n)]}
        r, ms, cnt = timed(client, engine, "post", path, json=body)
        if r.status_code in (404, 405):
            out["result"] = "chưa có đường"
            return out
        if r.status_code >= 400:
            out["result"] = f"lỗi {r.status_code}: {r.text[:200]}"
            return out
        res[n] = (round(ms, 1), cnt.n - base_q)
    out["detail"] = ", ".join(f"{n} lần: {v[0]} ms, {v[1]} câu" for n, v in res.items())
    out["ms"], out["q"] = res[20]
    ok = res[20][0] <= 800 and res[20][1] <= 2.2 * res[10][1]
    out["result"] = "Đạt" if ok else "Trượt"
    return out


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
    if not args.bo_h15 and (not want or "H15" in want):
        results.append(run_h15(client, engine, f, base_q))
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

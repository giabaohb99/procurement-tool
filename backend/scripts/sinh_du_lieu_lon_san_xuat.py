"""Sinh bộ dữ liệu thử lớn cho Yêu cầu sản xuất và Đơn hàng sản xuất (phiếu kiểm mục 10).

Chỉ chạy trên máy thử, vào cơ sở dữ liệu tên bắt đầu bằng ``sx_lon`` ở một container MySQL riêng.
Không bao giờ chạy trên dev hay prod. Ba chốt an toàn, thiếu một là dừng, không ghi gì:

1. Biến môi trường ``SX_LON_CHO_PHEP=1``.
2. ``DB_HOST`` là máy cục bộ (``localhost``, ``127.0.0.1``, ``host.docker.internal``, ``sx-lon-db``).
3. ``DB_NAME`` bắt đầu bằng ``sx_lon``.

Kịch bản đọc cấu trúc bảng thật bằng phản chiếu (reflect), nên chạy được trên đúng migration của commit đo:
cột có trong thiết kế dữ liệu 0.2 mà bảng thật không có thì bỏ qua và in cảnh báo; cột bắt buộc của bảng thật
mà kịch bản không biết thì điền giá trị trung tính theo kiểu (chữ rỗng, số 0, ngày gốc). Chạy ``--chi-kiem``
để xem đối chiếu cột trước, không ghi gì.

Các số cộng sẵn (``qty_*``, ``received_pct``, ``is_open``, ``blocked_mask``) được kịch bản tự tính từ các lần
nhập nó sinh ra. Sau khi nạp, chạy lệnh tính lại toàn bộ của G4 rồi chạy ``--doi-chieu``: số của G4 phải trùng
số kịch bản đã tính (điều kiện 4.6).

Cách chạy (trong ảnh api, ``DB_*`` trỏ vào container riêng):

    SX_LON_CHO_PHEP=1 DB_HOST=sx-lon-db DB_NAME=sx_lon python scripts/sinh_du_lieu_lon_san_xuat.py --chi-kiem
    SX_LON_CHO_PHEP=1 DB_HOST=sx-lon-db DB_NAME=sx_lon python scripts/sinh_du_lieu_lon_san_xuat.py
    SX_LON_CHO_PHEP=1 DB_HOST=sx-lon-db DB_NAME=sx_lon python scripts/sinh_du_lieu_lon_san_xuat.py --doi-chieu

Chạy thử nhỏ: ``--yeu-cau 500 --don 1000 --lan-nhap 10000``.
"""
from __future__ import annotations

import argparse
import os
import random
import sys
import time
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import (JSON, BigInteger, Boolean, Date, DateTime, Integer, MetaData, Numeric, SmallInteger,
                        String, Text, create_engine, func, inspect, select, text, update)

ALLOWED_HOSTS = {"localhost", "127.0.0.1", "host.docker.internal", "sx-lon-db"}

T_REQ = "tab_production_request"
T_REQ_LINE = "tab_production_request_line"
T_ORD = "tab_production_order"
T_ORD_LINE = "tab_production_order_line"
T_LINK = "tab_production_order_line_request"
T_RCPT = "tab_production_receipt"
T_LOG = "tab_production_status_log"
T_DEPT = "tab_production_dept"
T_DEPT_INFO = "tab_production_order_dept_info"
NEW_TABLES = [T_REQ, T_REQ_LINE, T_ORD, T_ORD_LINE, T_LINK, T_RCPT, T_LOG, T_DEPT, T_DEPT_INFO]
BASE_TABLES = ["tab_company", "tab_supplier", "tab_product", "tab_unit", "tab_product_brand", "tab_department",
               "tab_employee", "tab_user", "tab_warehouse", "tab_stock_doc", "tab_stock_doc_line"]

# 18 trạng thái đơn (thiết kế dữ liệu 4.3). Trạng thái máy tự đặt và trạng thái đổi tay.
ORDER_STATUSES = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180]
AUTO_STATUSES = {10, 20, 30, 40, 80, 170}
CANCELLED = 180
CLOSED = 170
# Trạng thái đơn đã có hàng về hoặc đang làm: được sinh lần nhập.
RECEIPT_STATUSES = {50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180}
BLOCK_BITS = {160: 1, 20: 2, 100: 4}   # blocked_mask của yêu cầu: Tạm ngưng, Bổ sung Pháp lý, Chờ phương án

# Trạng thái yêu cầu và tỉ lệ (phiếu kiểm 10.1: nhiều nhất là Đã duyệt và Hoàn thành).
REQ_STATUS_WEIGHTS = [(10, 3), (20, 3), (30, 25), (40, 20), (50, 40), (60, 4), (70, 5)]
# Loại lần nhập: 1 nhập TP, 2 mẫu, 3 dư, 4 nhận về kho, 5 trả hàng.
RCPT_KIND_WEIGHTS = [(1, 50), (2, 5), (3, 5), (4, 35), (5, 5)]
# Phiếu kho theo loại lần nhập (thiết kế dữ liệu mục 7): loại phiếu 1 nhập, 3 chuyển.
RCPT_DOC_TYPE = {1: 1, 2: 1, 3: 1, 4: 3, 5: 3}
SRC_PRODUCTION_ORDER = 8   # mã nguồn mới của phiếu kho (thiết kế dữ liệu 11, điểm 2)

TODAY = date.today()
START = TODAY - timedelta(days=3 * 365)
NOW = datetime.now().replace(microsecond=0)


def stop(msg: str) -> None:
    print(f"DỪNG: {msg}")
    sys.exit(2)


def check_guard() -> None:
    if os.environ.get("SX_LON_CHO_PHEP") != "1":
        stop("thiếu SX_LON_CHO_PHEP=1")
    host = os.environ.get("DB_HOST", "")
    name = os.environ.get("DB_NAME", "")
    if host not in ALLOWED_HOSTS:
        stop(f"DB_HOST '{host}' không phải máy cục bộ được phép {sorted(ALLOWED_HOSTS)}")
    if not name.startswith("sx_lon"):
        stop(f"DB_NAME '{name}' không bắt đầu bằng sx_lon")


def build_url() -> str:
    from app.core.config import settings   # đọc DB_* như ứng dụng, không tự ghép mật khẩu ra màn hình
    if not settings.DB_NAME.startswith("sx_lon") or settings.DB_HOST not in ALLOWED_HOSTS:
        stop("cấu hình ứng dụng không trỏ vào sx_lon cục bộ")
    return settings.db_url


def weighted(rng: random.Random, pairs):
    values, weights = zip(*pairs)
    return rng.choices(values, weights=weights, k=1)[0]


def rand_date(rng: random.Random, start: date = START, end: date = TODAY) -> date:
    return start + timedelta(days=rng.randint(0, max(0, (end - start).days)))


class Loader:
    """Chèn hàng loạt theo lô; điền cột bắt buộc chưa biết theo kiểu; ghi lại cột thiết kế không có ở bảng thật."""

    def __init__(self, engine, batch: int, dry: bool):
        self.engine = engine
        self.batch = batch
        self.dry = dry
        self.md = MetaData()
        names = set(inspect(engine).get_table_names())
        missing = [t for t in NEW_TABLES + BASE_TABLES if t not in names]
        if missing:
            stop(f"chưa có bảng {missing}; chạy alembic upgrade head của commit đo trước")
        self.md.reflect(engine, only=NEW_TABLES + BASE_TABLES)
        self.next_id: dict[str, int] = {}
        self.first_id: dict[str, int | None] = {}
        self.unknown_keys: dict[str, set[str]] = defaultdict(set)
        self.filled_cols: dict[str, set[str]] = defaultdict(set)
        self.counts: dict[str, int] = defaultdict(int)
        self.uniques = {t: self._unique_cols(self.md.tables[t]) for t in self.md.tables}
        with engine.connect() as c:
            for t in self.md.tables:
                self.next_id[t] = (c.execute(select(func.max(self.md.tables[t].c.id))).scalar() or 0) + 1

    @staticmethod
    def _unique_cols(table) -> set[str]:
        out = {c.name for c in table.columns if c.unique}
        for ix in table.indexes:
            if ix.unique and len(ix.columns) == 1:
                out.add(list(ix.columns)[0].name)
        for con in table.constraints:
            cols = getattr(con, "columns", None)
            if con.__class__.__name__ == "UniqueConstraint" and cols is not None and len(cols) == 1:
                out.add(list(cols)[0].name)
        return out

    def take_ids(self, table: str, n: int) -> range:
        start = self.next_id[table]
        self.next_id[table] = start + n
        return range(start, start + n)

    def _first(self, table: str):
        if table not in self.first_id:
            t = self.md.tables.get(table)
            if t is None:
                meta = MetaData()
                meta.reflect(self.engine, only=[table])
                t = meta.tables[table]
            with self.engine.connect() as c:
                self.first_id[table] = c.execute(select(func.min(t.c.id))).scalar()
        return self.first_id[table]

    def _neutral(self, table: str, col, rid: int):
        if col.foreign_keys:
            target = list(col.foreign_keys)[0].column.table.name
            value = self._first(target)
            if value is None:
                stop(f"{table}.{col.name} bắt buộc trỏ {target} nhưng {target} rỗng; nạp dữ liệu khởi tạo chuẩn trước")
            return value
        typ = col.type
        if isinstance(typ, (String, Text)):
            if col.name in self.uniques[table]:
                length = getattr(typ, "length", None) or 30
                return f"DEMO-{rid}"[:length]
            return ""
        if isinstance(typ, Boolean):
            return col.name == "is_active"
        if isinstance(typ, (SmallInteger, Integer, BigInteger, Numeric)):
            return 0
        if isinstance(typ, DateTime):
            return NOW
        if isinstance(typ, Date):
            return TODAY
        if isinstance(typ, JSON):
            return {}
        return None

    def prepare(self, table: str, row: dict) -> dict:
        t = self.md.tables[table]
        out = {}
        for key, value in row.items():
            if key in t.c:
                out[key] = value
            else:
                self.unknown_keys[table].add(key)
        for col in t.columns:
            if col.name in out or col.nullable or col.server_default is not None or col.computed is not None:
                continue
            if col.primary_key and col.autoincrement:
                continue
            if col.name in ("created_at", "updated_at"):
                out[col.name] = NOW
                continue
            out[col.name] = self._neutral(table, col, row.get("id", 0))
            self.filled_cols[table].add(col.name)
        return out

    def insert(self, table: str, rows: list[dict]) -> None:
        if not rows:
            return
        prepared = [self.prepare(table, r) for r in rows]
        self.counts[table] += len(prepared)
        if self.dry:
            return
        t = self.md.tables[table]
        with self.engine.begin() as c:
            for i in range(0, len(prepared), self.batch):
                c.execute(t.insert(), prepared[i:i + self.batch])

    def report_columns(self) -> None:
        print("\n== Đối chiếu cột thiết kế 0.2 với bảng thật ==")
        for table in NEW_TABLES + BASE_TABLES:
            if table in NEW_TABLES and self.unknown_keys.get(table):
                print(f"  {table}: KHÔNG CÓ ở bảng thật, đã bỏ qua: {sorted(self.unknown_keys[table])}")
            if self.filled_cols.get(table):
                print(f"  {table}: cột bắt buộc kịch bản không biết, đã điền trung tính: {sorted(self.filled_cols[table])}")
        print("== Hết đối chiếu ==")


# ---------------------------------------------------------------- dữ liệu nền


def ensure_base(ld: Loader, rng: random.Random, args) -> dict:
    """Ba công ty, 30 nơi gia công, 2.000 thành phẩm, 20 phòng, 200 nhân sự, kho: tên DEMO."""
    base: dict = {}
    base["companies"] = list(ld.take_ids("tab_company", args.cong_ty))
    ld.insert("tab_company", [{"id": i, "code": f"DEMO-SX-CT{n + 1}", "name": f"Công ty DEMO SX {n + 1}"}
                              for n, i in enumerate(base["companies"])])
    base["processors"] = list(ld.take_ids("tab_supplier", args.noi_gia_cong))
    ld.insert("tab_supplier", [{"id": i, "code": f"DEMO-SX-NGC{n + 1:02d}", "name": f"Nơi gia công DEMO {n + 1:02d}",
                                "is_processor": True} for n, i in enumerate(base["processors"])])
    base["brands"] = list(ld.take_ids("tab_product_brand", 5))
    ld.insert("tab_product_brand", [{"id": i, "code": f"DEMO-SX-TH{n + 1}", "name": f"Thương hiệu DEMO {n + 1}"}
                                    for n, i in enumerate(base["brands"])])
    unit_id = ld._first("tab_unit")
    if unit_id is None:
        stop("tab_unit rỗng; nạp dữ liệu khởi tạo chuẩn trước")
    base["unit_id"] = unit_id
    base["products"] = list(ld.take_ids("tab_product", args.san_pham))
    base["product_code"] = {i: f"DEMO-SX-SP-{n + 1:04d}" for n, i in enumerate(base["products"])}
    base["pack_size"] = {i: rng.choice([10, 12, 20, 24, 50, 100]) for i in base["products"]}
    ld.insert("tab_product", [{"id": i, "code": base["product_code"][i], "name": f"Thành phẩm DEMO {n + 1:04d}",
                               "item_role": 4, "stock_unit_id": unit_id, "brand_id": rng.choice(base["brands"]),
                               "is_active": True} for n, i in enumerate(base["products"])])
    base["departments"] = list(ld.take_ids("tab_department", 20))
    ld.insert("tab_department", [{"id": i, "code": f"DEMO-SX-P{n + 1:02d}", "name": f"Phòng DEMO {n + 1:02d}",
                                  "company_id": base["companies"][n % len(base["companies"])]}
                                 for n, i in enumerate(base["departments"])])
    base["employees"] = list(ld.take_ids("tab_employee", 200))
    base["emp_dept"] = {e: base["departments"][n % 20] for n, e in enumerate(base["employees"])}
    ld.insert("tab_employee", [{"id": e, "code": f"DEMO-SX-NV{n + 1:03d}", "employee_code": f"DEMO-SX-NV{n + 1:03d}",
                                "full_name": f"Nhân sự DEMO {n + 1:03d}", "name": f"Nhân sự DEMO {n + 1:03d}",
                                "department_id": base["emp_dept"][e], "dept_id": base["emp_dept"][e],
                                "company_id": base["companies"][n % len(base["companies"])]}
                               for n, e in enumerate(base["employees"])])
    proc_wh = list(ld.take_ids("tab_warehouse", len(base["processors"])))
    base["proc_wh"] = dict(zip(base["processors"], proc_wh))
    ld.insert("tab_warehouse", [{"id": w, "code": f"DEMO-SX-KNGC{n + 1:02d}", "name": f"Kho nơi gia công DEMO {n + 1:02d}",
                                 "warehouse_type": 2, "supplier_id": p, "uses_stock_ledger": True, "is_active": True}
                                for n, (p, w) in enumerate(base["proc_wh"].items())])
    comp_wh = list(ld.take_ids("tab_warehouse", len(base["companies"])))
    base["comp_wh"] = dict(zip(base["companies"], comp_wh))
    ld.insert("tab_warehouse", [{"id": w, "code": f"DEMO-SX-KCT{n + 1}", "name": f"Kho công ty DEMO {n + 1}",
                                 "warehouse_type": 1, "company_id": c, "uses_stock_ledger": True, "is_active": True}
                                for n, (c, w) in enumerate(base["comp_wh"].items())])
    with ld.engine.connect() as c:
        t = ld.md.tables[T_DEPT]
        base["depts"] = [r[0] for r in c.execute(select(t.c.id).order_by(t.c.id))]
    if not base["depts"] and not ld.dry:
        stop("tab_production_dept rỗng; chạy hàm nạp bảy bộ phận lúc khởi động của ứng dụng trước")
    return base


def pick_processor(rng: random.Random, base: dict) -> int:
    """Một nơi gia công chiếm 30 phần trăm số đơn, để thử index khi dữ liệu lệch."""
    if rng.random() < 0.30:
        return base["processors"][0]
    return rng.choice(base["processors"][1:])


def lines_count(rng: random.Random) -> int:
    return 50 if rng.random() < 0.01 else rng.randint(1, 4)


# ---------------------------------------------------------------- yêu cầu


def gen_requests(ld: Loader, rng: random.Random, base: dict, args) -> dict:
    t0 = time.time()
    req_ids = list(ld.take_ids(T_REQ, args.yeu_cau))
    reqs, lines = [], []
    req_lines: dict[int, list[int]] = {}
    line_info: dict[int, dict] = {}
    for rid in req_ids:
        status = weighted(rng, REQ_STATUS_WEIGHTS)
        emp = rng.choice(base["employees"])
        rdate = rand_date(rng)
        reqs.append({"id": rid, "code": f"YCSX{rid:05d}", "company_id": rng.choice(base["companies"]),
                     "brand_id": rng.choice(base["brands"]), "request_date": rdate, "requester_id": emp,
                     "department_id": base["emp_dept"][emp], "status": status, "blocked_mask": 0,
                     "received_pct": Decimal("0"), "note": "", "decision_reason": "",
                     "approved_at": datetime.combine(rdate, datetime.min.time()) if status in (30, 40, 50) else None,
                     "created_at": datetime.combine(rdate, datetime.min.time()), "is_deleted": False})
        n = lines_count(rng)
        ids = list(ld.take_ids(T_REQ_LINE, n))
        req_lines[rid] = ids
        for no, lid in enumerate(ids, 1):
            pid = rng.choice(base["products"])
            pack = base["pack_size"][pid]
            cartons = rng.randint(5, 500)
            qty = Decimal(cartons * pack)
            line_info[lid] = {"req": rid, "product": pid, "qty": qty, "status": status}
            lines.append({"id": lid, "request_id": rid, "line_no": no, "product_id": pid,
                          "product_code": base["product_code"][pid], "unit_id": base["unit_id"], "pack_size": pack,
                          "qty_carton": Decimal(cartons), "qty": qty, "need_date": rdate + timedelta(days=rng.randint(10, 60)),
                          "wish_processor_id": pick_processor(rng, base) if rng.random() < 0.8 else None,
                          "request_kind": rng.choice(["Mới", "Xử lý"]), "bdm_btp_code": "", "label_plan_ref": "",
                          "semi_plan_ref": "", "other_material_note": "", "customer_material_note": "",
                          "label_approval": rng.randint(0, 1), "packaging_survey": rng.randint(0, 1),
                          "min_sale_price": None, "note": "", "qty_ordered": Decimal("0"), "qty_produced": Decimal("0"),
                          "qty_received": Decimal("0"), "is_open": False})
        if len(reqs) >= args.lo:
            ld.insert(T_REQ, reqs)
            ld.insert(T_REQ_LINE, lines)
            reqs, lines = [], []
    ld.insert(T_REQ, reqs)
    ld.insert(T_REQ_LINE, lines)
    print(f"  yêu cầu {len(req_ids)}, dòng {len(line_info)}: {time.time() - t0:.0f} giây")
    return {"req_lines": req_lines, "line_info": line_info,
            "linkable": [lid for lid, li in line_info.items() if li["status"] in (40, 50)]}


# ---------------------------------------------------------------- đơn, dòng đơn, lần nhập, phiếu kho


def order_status_plan(rng: random.Random, n: int) -> list[int]:
    """Mỗi trạng thái ít nhất 500 đơn (hoặc phần đều nếu chạy nhỏ); phần còn lại nghiêng về Hoàn thành."""
    floor = min(500, n // (len(ORDER_STATUSES) * 2))
    plan = [s for s in ORDER_STATUSES for _ in range(floor)]
    weights = [(s, 35 if s == CLOSED else 15 if s == 80 else 3) for s in ORDER_STATUSES]
    plan += [weighted(rng, weights) for _ in range(n - len(plan))]
    rng.shuffle(plan)
    return plan


def receipt_counts(rng: random.Random, eligible: list[int], target: int) -> dict[int, int]:
    """1 phần trăm dòng có 200 lần nhập; các dòng còn lại chia phần còn lại của tổng."""
    if not eligible:
        return {}
    hot_n = max(1, len(eligible) // 100)
    hot = set(rng.sample(eligible, hot_n))
    rest = len(eligible) - hot_n
    remain = max(rest, target - hot_n * 200)
    avg = remain / rest if rest else 0
    top = max(1, round(2 * avg - 1))   # randint(1, top) có trung bình gần bằng avg
    return {lid: 200 if lid in hot else rng.randint(1, top) for lid in eligible}


def gen_orders(ld: Loader, rng: random.Random, base: dict, req: dict, args) -> dict:
    t0 = time.time()
    order_ids = list(ld.take_ids(T_ORD, args.don))
    statuses = order_status_plan(rng, len(order_ids))
    linkable = req["linkable"]
    line_info = req["line_info"]
    # Kế hoạch dòng đơn cho từng đơn (chưa chèn), để tính số lần nhập trước.
    plan = []
    for oid, status in zip(order_ids, statuses):
        n = lines_count(rng)
        from_req = bool(linkable) and rng.random() < 0.9
        plan.append((oid, status, n, from_req))
    total_lines = sum(p[2] for p in plan)
    line_ids = iter(ld.take_ids(T_ORD_LINE, total_lines))
    eligible_lines, order_lines = [], {}
    for oid, status, n, from_req in plan:
        ids = [next(line_ids) for _ in range(n)]
        order_lines[oid] = ids
        if status in RECEIPT_STATUSES:
            eligible_lines.extend(ids)
    rc = receipt_counts(rng, eligible_lines, args.lan_nhap)
    print(f"  kế hoạch: {len(order_ids)} đơn, {total_lines} dòng, {sum(rc.values())} lần nhập dự kiến")

    req_sum = defaultdict(lambda: [Decimal("0"), Decimal("0"), Decimal("0")])   # ordered, produced, received
    req_blocked = defaultdict(int)
    buf = defaultdict(list)
    prev_orders: list[int] = []
    rcpt_total = doc_total = 0
    for oid, status, n, from_req in plan:
        company = rng.choice(base["companies"])
        processor = pick_processor(rng, base)
        odate = rand_date(rng)
        # 5 phần trăm số đơn đặt tay; chỉ 12 trên 18 trạng thái là trạng thái tay nên tỉ lệ trong nhóm đó là 7,5
        mode = 2 if status not in AUTO_STATUSES and rng.random() < 0.075 else 1
        approval_state = rng.choice([1, 2, 3, 4, 5]) if status == 10 else 3
        sent = None if status in (10, 20) else odate + timedelta(days=rng.randint(0, 8))
        split_from = rng.choice(prev_orders[-1000:]) if prev_orders and rng.random() < 0.02 else None
        owner = rng.choice(base["employees"])
        tot = [Decimal("0"), Decimal("0"), Decimal("0")]
        last_rcpt = None
        for no, olid in enumerate(order_lines[oid], 1):
            link_rl = rng.choice(linkable) if from_req else None
            pid = line_info[link_rl]["product"] if link_rl else rng.choice(base["products"])
            pack = base["pack_size"][pid]
            qty_ordered = Decimal(rng.randint(5, 500) * pack)
            sums = {"p": Decimal("0"), "i": Decimal("0"), "r": Decimal("0"), "ret": Decimal("0")}
            for k in range(rc.get(olid, 0)):
                rid = ld.take_ids(T_RCPT, 1)[0]
                kind = weighted(rng, RCPT_KIND_WEIGHTS)
                qty = Decimal(rng.randint(1, 200) * 10)
                if kind == 5:
                    #  Trả hàng không vượt số đã nhận về ròng của dòng; chưa nhận gì thì đổi thành nhận về.
                    if sums["r"] <= 0:
                        kind = 4
                    else:
                        qty = min(qty, sums["r"])
                cancelled = rng.random() < 0.03
                errored = not cancelled and rng.random() < 0.02
                state = 3 if cancelled else 4 if errored else 2
                posted = Decimal("0") if state != 2 else qty
                ddate = min(TODAY, (sent or odate) + timedelta(days=rng.randint(1, 120)))
                invoice = f"DEMO-HD{rid}" if kind in (1, 2, 3) and rng.random() < 0.7 else ""
                doc_id = None
                if state == 2 and not args.khong_phieu_kho:
                    doc_id = ld.take_ids("tab_stock_doc", 1)[0]
                    from_wh = base["comp_wh"][company] if kind == 5 else base["proc_wh"][processor]
                    to_wh = (base["comp_wh"][company] if kind == 4 else base["proc_wh"][processor] if kind == 5 else None)
                    buf["tab_stock_doc"].append({
                        "id": doc_id, "code": f"DEMO-SXPK{doc_id}", "doc_type": RCPT_DOC_TYPE[kind],
                        "transfer_kind": 0, "status": 2, "doc_date": ddate, "posted_at": NOW, "company_id": company,
                        "warehouse_id": from_wh, "to_warehouse_id": to_wh, "partner_id": processor,
                        "source_type": SRC_PRODUCTION_ORDER, "source_id": oid, "source_code": f"DHSX{oid:05d}",
                        "invoice_no": invoice, "is_auto": True, "doc_no": f"DEMO-SXPK{doc_id}", "po_sync_mode": 0,
                        "note": "", "print_note": ""})
                    buf["tab_stock_doc_line"].append({
                        "id": ld.take_ids("tab_stock_doc_line", 1)[0], "doc_id": doc_id, "line_no": 1,
                        "product_id": pid, "product_code": base["product_code"][pid], "condition": 1, "owner_type": 1,
                        "owner_id": 0, "qty": posted, "unit_id": base["unit_id"], "source_line_id": rid,
                        "entry_factor": Decimal("1"), "note": ""})
                    doc_total += 1
                buf[T_RCPT].append({
                    "id": rid, "order_id": oid, "order_line_id": olid, "receipt_no": k + 1, "kind": kind,
                    "doc_date": ddate, "qty": qty, "lot_no": f"DEMO-L{rid % 5000:04d}", "invoice_no": invoice,
                    "invoice_date": ddate if invoice else None, "lab_request_code": "", "lab_result": rng.choice([0, 1, 2]),
                    "lab_resolved": False, "vehicle_no": "", "driver_name": "", "note": "", "is_cancelled": cancelled,
                    "state": state, "posted_qty": posted, "stock_doc_id": doc_id,
                    "sync_error": "DEMO: kỳ kho đã chốt" if errored else ""})
                rcpt_total += 1
                if posted:
                    if kind in (1, 2, 3):
                        sums["p"] += posted
                        if invoice:
                            sums["i"] += posted
                    elif kind == 4:
                        sums["r"] += posted
                    else:
                        sums["r"] -= posted
                        sums["ret"] += posted
                    last_rcpt = max(last_rcpt or ddate, ddate)
            buf[T_ORD_LINE].append({
                "id": olid, "order_id": oid, "line_no": no, "product_id": pid, "product_code": base["product_code"][pid],
                "brand_id": rng.choice(base["brands"]), "unit_id": base["unit_id"], "pack_size": pack,
                "qty_ordered": qty_ordered, "qty_sample": Decimal(rng.choice([0, 0, 10, 20])), "unit_price": None,
                "qty_produced": sums["p"], "qty_invoiced": sums["i"], "qty_received": sums["r"],
                "qty_returned": sums["ret"], "note": ""})
            if link_rl:
                buf[T_LINK].append({"id": ld.take_ids(T_LINK, 1)[0], "order_line_id": olid,
                                    "request_line_id": link_rl, "qty": qty_ordered})
                s = req_sum[link_rl]
                if status != CANCELLED:
                    s[0] += qty_ordered
                    s[1] += sums["p"]
                s[2] += sums["r"]   # plan điều 20: đơn hủy vẫn tính số đã nhận về
                if status in BLOCK_BITS:
                    req_blocked[line_info[link_rl]["req"]] |= BLOCK_BITS[status]
            tot[0] += qty_ordered
            tot[1] += sums["p"]
            tot[2] += sums["r"]
            for d in base["depts"]:
                if rng.random() < args.ti_le_bo_phan:
                    buf[T_DEPT_INFO].append({
                        "id": ld.take_ids(T_DEPT_INFO, 1)[0], "order_line_id": olid, "dept_id": d,
                        "state": rng.randint(1, 4), "ready_date_internal": odate + timedelta(days=rng.randint(1, 20)),
                        "ready_date_tax": None, "data": {"ghi_chu": "DEMO", "ma_bdm": f"DEMO-BDM{olid % 997}"},
                        "locked_at": NOW if approval_state == 3 else None})
        buf[T_ORD].append({
            "id": oid, "code": f"DHSX{oid:05d}", "company_id": company, "processor_id": processor, "order_date": odate,
            "owner_id": owner, "approval_state": approval_state, "approval_done": 7 if approval_state == 3 else rng.randint(0, 6),
            "approval_total": 7, "approved_at": NOW if approval_state == 3 else None, "status": status,
            "status_mode": mode, "status_reason": "DEMO đặt tay" if mode == 2 else "",
            "status_set_by": owner if mode == 2 else None, "status_set_at": NOW if mode == 2 else None,
            "sent_date": sent, "send_delay_days": (sent - odate).days if sent else None,
            "material_ready_date": sent + timedelta(days=3) if sent and status >= 40 else None,
            "expected_date": sent + timedelta(days=20) if sent and status >= 40 else None,
            "last_receipt_date": last_rcpt, "closed_at": NOW if status == CLOSED else None, "close_reason": "",
            "plan_change_note": "", "processor_note": "", "note": "", "split_from_id": split_from,
            "line_count": n, "qty_ordered_total": tot[0], "qty_produced_total": tot[1], "qty_received_total": tot[2],
            "amount_payable": Decimal("0"), "amount_paid": Decimal("0"),
            "created_at": datetime.combine(odate, datetime.min.time()), "is_deleted": False})
        frm = 10
        for step in range(4):
            to = status if step == 3 else rng.choice(ORDER_STATUSES[:9])
            buf[T_LOG].append({"id": ld.take_ids(T_LOG, 1)[0], "order_id": oid, "from_status": frm, "to_status": to,
                               "mode": 2 if to not in AUTO_STATUSES else 1, "reason": "", "actor_id": None})
            frm = to
        prev_orders.append(oid)
        if len(buf[T_ORD]) >= args.lo // 5:
            flush(ld, buf)
    flush(ld, buf)
    print(f"  đơn {len(order_ids)}, dòng {total_lines}, lần nhập {rcpt_total}, phiếu kho {doc_total}: "
          f"{time.time() - t0:.0f} giây")
    return {"req_sum": req_sum, "req_blocked": req_blocked}


def flush(ld: Loader, buf: dict) -> None:
    for table in (T_ORD, T_ORD_LINE, T_LINK, "tab_stock_doc", "tab_stock_doc_line", T_RCPT, T_LOG, T_DEPT_INFO):
        ld.insert(table, buf[table])
        buf[table] = []


# ---------------------------------------------------------------- số cộng sẵn của yêu cầu


def update_request_sums(ld: Loader, req: dict, ords: dict, args) -> None:
    t0 = time.time()
    line_info, req_sum = req["line_info"], ords["req_sum"]
    t_line, t_req = ld.md.tables[T_REQ_LINE], ld.md.tables[T_REQ]
    #  Phần trăm đã nhận của yêu cầu: trung bình phần trăm từng dòng, mỗi dòng chặn trong 0..100 (A1 chốt 26/12).
    line_rows, req_pcts = [], defaultdict(list)
    for lid, li in line_info.items():
        s = req_sum.get(lid, [Decimal("0")] * 3)
        is_open = li["status"] in (30, 40) and s[0] < li["qty"]
        line_rows.append({"b_id": lid, "b_o": s[0], "b_p": s[1], "b_r": s[2], "b_open": is_open})
        req_pcts[li["req"]].append(max(Decimal("0"), min(Decimal("100"), s[2] * 100 / li["qty"])) if li["qty"] else Decimal("0"))
    req_rows = [{"b_id": rid, "b_pct": (sum(p) / len(p)).quantize(Decimal("0.01")),
                 "b_mask": ords["req_blocked"].get(rid, 0)} for rid, p in req_pcts.items()]
    if ld.dry:
        return
    from sqlalchemy import bindparam
    cols = t_line.c
    stmt = update(t_line).where(cols.id == bindparam("b_id"))
    values = {}
    for name, key in (("qty_ordered", "b_o"), ("qty_produced", "b_p"), ("qty_received", "b_r"), ("is_open", "b_open")):
        if name in cols:
            values[name] = bindparam(key)
    stmt_r = update(t_req).where(t_req.c.id == bindparam("b_id"))
    values_r = {n: bindparam(k) for n, k in (("received_pct", "b_pct"), ("blocked_mask", "b_mask")) if n in t_req.c}
    with ld.engine.begin() as c:
        for i in range(0, len(line_rows), args.lo):
            c.execute(stmt.values(**values), line_rows[i:i + args.lo])
        for i in range(0, len(req_rows), args.lo):
            c.execute(stmt_r.values(**values_r), req_rows[i:i + args.lo])
    print(f"  số cộng sẵn của {len(line_rows)} dòng yêu cầu: {time.time() - t0:.0f} giây")


# ---------------------------------------------------------------- đối chiếu sau lệnh tính lại của G4


RECHECK_SQL = {
    "dòng đơn lệch qty_produced": """
        SELECT COUNT(*) FROM tab_production_order_line ol
        LEFT JOIN (SELECT order_line_id, SUM(posted_qty) s FROM tab_production_receipt
                   WHERE kind IN (1,2,3) GROUP BY order_line_id) r ON r.order_line_id = ol.id
        WHERE ol.qty_produced <> COALESCE(r.s, 0)""",
    "dòng đơn lệch qty_received": """
        SELECT COUNT(*) FROM tab_production_order_line ol
        LEFT JOIN (SELECT order_line_id, SUM(CASE WHEN kind=4 THEN posted_qty WHEN kind=5 THEN -posted_qty ELSE 0 END) s
                   FROM tab_production_receipt GROUP BY order_line_id) r ON r.order_line_id = ol.id
        WHERE ol.qty_received <> COALESCE(r.s, 0)""",
    "đầu đơn lệch tổng đặt": """
        SELECT COUNT(*) FROM tab_production_order o
        JOIN (SELECT order_id, SUM(qty_ordered) s, COUNT(*) n FROM tab_production_order_line GROUP BY order_id) l
          ON l.order_id = o.id
        WHERE o.qty_ordered_total <> l.s OR o.line_count <> l.n""",
    "dòng yêu cầu lệch qty_ordered (bỏ đơn hủy)": """
        SELECT COUNT(*) FROM tab_production_request_line rl
        LEFT JOIN (SELECT k.request_line_id, SUM(k.qty) s FROM tab_production_order_line_request k
                   JOIN tab_production_order_line ol ON ol.id = k.order_line_id
                   JOIN tab_production_order o ON o.id = ol.order_id
                   WHERE o.status <> 180 GROUP BY k.request_line_id) x ON x.request_line_id = rl.id
        WHERE rl.qty_ordered <> COALESCE(x.s, 0)""",
    "dòng yêu cầu lệch qty_received (kể cả đơn hủy, plan điều 20)": """
        SELECT COUNT(*) FROM tab_production_request_line rl
        LEFT JOIN (SELECT k.request_line_id, SUM(ol.qty_received) s FROM tab_production_order_line_request k
                   JOIN tab_production_order_line ol ON ol.id = k.order_line_id GROUP BY k.request_line_id) x
          ON x.request_line_id = rl.id
        WHERE rl.qty_received <> COALESCE(x.s, 0)""",
    "lần nhập khớp sổ mà posted_qty khác số phiếu kho còn hiệu lực": """
        SELECT COUNT(*) FROM tab_production_receipt r
        LEFT JOIN (SELECT l.source_line_id, SUM(l.qty) s
                   FROM tab_stock_doc_line l JOIN tab_stock_doc d ON d.id = l.doc_id
                   WHERE d.source_type = 8 AND d.status = 2 AND d.reverses_doc_id IS NULL GROUP BY l.source_line_id) k ON k.source_line_id = r.id
        WHERE r.state = 2 AND r.posted_qty <> COALESCE(k.s, 0)""",
}


def recheck(engine) -> int:
    bad = 0
    print("== Đối chiếu số cộng sẵn với số tính lại từ gốc ==")
    with engine.connect() as c:
        for label, sql in RECHECK_SQL.items():
            try:
                n = c.execute(text(sql)).scalar()
            except Exception as exc:   # cột đổi tên ở migration thật: báo để sửa câu, không dừng các câu khác
                print(f"  {label}: LỖI CÂU ({exc.__class__.__name__}: {str(exc)[:160]})")
                bad += 1
                continue
            print(f"  {label}: {n}")
            bad += 1 if n else 0
    print("== Đạt ==" if not bad else f"== {bad} mục lệch hoặc lỗi ==")
    return bad


def print_counts(engine) -> None:
    with engine.connect() as c:
        for t in NEW_TABLES + ["tab_stock_doc", "tab_stock_doc_line"]:
            print(f"  {t}: {c.execute(text(f'SELECT COUNT(*) FROM {t}')).scalar()}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--yeu-cau", type=int, default=50_000)
    ap.add_argument("--don", type=int, default=100_000)
    ap.add_argument("--lan-nhap", type=int, default=1_000_000, help="tổng lần nhập mong muốn (gần đúng)")
    ap.add_argument("--cong-ty", type=int, default=3)
    ap.add_argument("--noi-gia-cong", type=int, default=30)
    ap.add_argument("--san-pham", type=int, default=2_000)
    ap.add_argument("--ti-le-bo-phan", type=float, default=1.0, help="tỉ lệ dòng đơn có phần bộ phận ghi (0 tới 1)")
    ap.add_argument("--khong-phieu-kho", action="store_true", help="không tạo phiếu kho gắn lần nhập")
    ap.add_argument("--hat-giong", type=int, default=26122026)
    ap.add_argument("--lo", type=int, default=5_000)
    ap.add_argument("--chi-kiem", action="store_true", help="chỉ đối chiếu cột, không ghi")
    ap.add_argument("--doi-chieu", action="store_true", help="chỉ chạy đối chiếu số cộng sẵn")
    args = ap.parse_args()

    check_guard()
    engine = create_engine(build_url(), pool_pre_ping=True)
    if args.doi_chieu:
        return 1 if recheck(engine) else 0
    rng = random.Random(args.hat_giong)
    ld = Loader(engine, args.lo, dry=args.chi_kiem)
    t0 = time.time()
    if args.chi_kiem:
        args.yeu_cau, args.don, args.lan_nhap, args.san_pham = 20, 40, 200, 20
    print(f"Nạp vào {os.environ.get('DB_NAME')} (hạt giống {args.hat_giong})")
    base = ensure_base(ld, rng, args)
    if args.chi_kiem and not base["depts"]:
        base["depts"] = [1]
    req = gen_requests(ld, rng, base, args)
    ords = gen_orders(ld, rng, base, req, args)
    update_request_sums(ld, req, ords, args)
    ld.report_columns()
    if args.chi_kiem:
        print("Chỉ kiểm: không ghi gì. Số dòng sẽ chèn ở cỡ thử:", dict(ld.counts))
        return 0
    print(f"Xong sau {time.time() - t0:.0f} giây. Số dòng:")
    print_counts(engine)
    print("Bước tiếp: chạy lệnh tính lại toàn bộ của G4, ghi thời gian, rồi chạy lại kịch bản với --doi-chieu.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

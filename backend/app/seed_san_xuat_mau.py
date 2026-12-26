"""DỮ LIỆU THỬ NHIỀU CA cho Yêu cầu và Đơn hàng sản xuất trên dev (A1 giao Agent 3, 26/12/2026). CHỈ LOCAL / DEV.

Chạy SAU `python -m app.seed_san_xuat_dev` (tài khoản SX_*, luồng duyệt, mã SXDEMO01..05 của Agent 5):

    docker exec <container api> python -m app.seed_san_xuat_mau

Luật:
- Mọi chứng từ đi qua ĐÚNG hàm nghiệp vụ mà API dùng (lưu, gửi duyệt, duyệt từng bộ phận, đặt ngày, ghi lần nhập, đóng, hủy,
  đơn giá...), người thao tác là tài khoản SX_* theo vai — nên số cộng sẵn, trạng thái, phiên duyệt, phiếu kho đều thật.
  Không chèn thẳng bảng chứng từ.
- Mỗi ca mang thẻ `[SXMAU:<mã ca>]` trong ghi chú và chữ DEMO. Chạy lại: ca đã có thẻ thì BỎ QUA cả ca, không nhân đôi.
- Hạ tầng thiếu thì bổ sung bản DEMO (chỉ khi thiếu): nơi gia công DEMO, kho vật lý DEMO bật sổ cho nơi gia công và cho
  công ty (qua `warehouse_admin.create_site`). Dev đã có thì dùng lại.
- Từ chối khi `APP_ENV` là prod. Tên chung, không tên khách, không giá thật, không tên người thật.

Cuối cùng in BẢNG TRA (số chứng từ, ca minh họa, tài khoản nên mở) và ghi vào
`doc/erp/san-xuat/plans/261225-yeu-cau-va-don-hang-san-xuat/du-lieu-mau-dev.md` khi chạy với `--ghi-bang <đường dẫn>`.
"""
from __future__ import annotations

import sys
from datetime import timedelta
from functools import partial
from decimal import Decimal

from app.core.config import settings

BLOCKED_ENVS = ("prod", "production")
COMPANY_ID = 1
TAG = "[SXMAU:{}]"
D = Decimal

#  Tài khoản theo vai (seed của Agent 5). Mật khẩu bằng mã đăng nhập.
WHO_FOR_DEPT = {"PHAP_LY": "SX_PL", "NVL": "SX_NL", "VTBB": "SX_VT", "GIA_VON": "SX_GV", "SU_CO": "SX_SC",
                "QLDL": "SX_DL", "QLSX": "SX_QL"}
PARALLEL = ("NVL", "VTBB", "GIA_VON", "SU_CO", "QLDL", "QLSX")


class Seeder:
    def __init__(self, db):
        self.db = db
        from app.core.vn_time import vn_today

        self.today = vn_today()
        self.rows: list[tuple[str, str, str, str]] = []   # (số chứng từ, ca, tài khoản nên mở, ghi chú)
        self.problems: list[str] = []

    # ── người dùng, thẻ, tìm lại ────────────────────────────────────────────────────────────────────────────────
    def user(self, code: str):
        from app.modules.user.model import User

        user = self.db.query(User).filter(User.email == f"{code.lower()}@dego.test").first()
        if user is None:
            raise SystemExit(f"Thiếu tài khoản {code}: chạy python -m app.seed_san_xuat_dev trước")
        return user

    def emp(self, code: str) -> int:
        return int(self.user(code).employee_id or 0)

    @staticmethod
    def note(key: str, text: str) -> str:
        return f"DEMO {text} {TAG.format(key)}"[:500]

    def find_request(self, key: str):
        from app.modules.production.model import ProductionRequest

        return (self.db.query(ProductionRequest).filter(ProductionRequest.note.like(f"%{TAG.format(key)}%"))
                .order_by(ProductionRequest.id).first())

    def find_order(self, key: str):
        from app.modules.production.model import ProductionOrder

        return (self.db.query(ProductionOrder).filter(ProductionOrder.note.like(f"%{TAG.format(key)}%"))
                .order_by(ProductionOrder.id).first())

    def once(self, find, key: str, case: str, who_open: str, build):
        """Dựng một ca nếu chưa có chứng từ mang thẻ của ca. Ca hỏng giữa chừng: đổi thẻ các chứng từ dở sang
        `[SXMAU-LOI:<mã ca>]` để lần chạy sau dựng lại trọn ca, không coi bản dở là xong."""
        doc = find(key)
        if doc is None:
            try:
                doc = build()
            except Exception as exc:   # noqa: BLE001 — một ca hỏng không chặn các ca khác; ghi lại để xem
                self.db.rollback()
                self.problems.append(f"Ca {key} ({case}): {exc}" + self._retag_broken(key))
                return None
        self.add_row(doc.code, case, who_open)
        return doc

    def _retag_broken(self, key: str) -> str:
        from app.modules.production.model import ProductionOrder, ProductionRequest

        tag, broken = TAG.format(key), f"[SXMAU-LOI:{key}]"
        codes = []
        for model in (ProductionRequest, ProductionOrder):
            for doc in self.db.query(model).filter(model.note.like(f"%{tag}%")).all():
                doc.note = doc.note.replace(tag, broken)
                codes.append(doc.code)
        self.db.commit()
        return f" (chứng từ dở đã đổi thẻ: {', '.join(codes)})" if codes else ""

    def add_row(self, code: str, case: str, who: str, extra: str = "") -> None:
        self.rows.append((code or "", case, who, extra))

    # ── hạ tầng ──────────────────────────────────────────────────────────────────────────────────────────────
    def infra(self) -> None:
        from app.modules.product.model import Product, ProductBrand

        db = self.db
        self.products = {p.code: p for p in db.query(Product).filter(Product.code.like("SXDEMO%")).all()}
        if len(self.products) < 5:
            raise SystemExit("Thiếu mã SXDEMO01..05: chạy python -m app.seed_san_xuat_dev trước")
        no_unit = sorted(c for c, p in self.products.items() if not p.stock_unit_id)
        if no_unit:
            self.problems.append(f"Mã {', '.join(no_unit)} chưa có đơn vị tồn kho: lần nhập sẽ ghi sổ lỗi, ca đóng đơn"
                                 " không dựng được. Chọn đơn vị ở màn Mã chưa có đơn vị rồi chạy lại")
        brand = db.query(ProductBrand).filter(ProductBrand.is_active.is_(True)).order_by(ProductBrand.id).first()
        if brand is None:
            raise SystemExit("Chưa có thương hiệu nào")
        self.brand_id = brand.id
        self.processors = self._processors(9)
        self.company_site = self._company_site()
        #  Bốn nơi gia công đầu dùng cho các ca nhập kho: phải có kho vật lý bật sổ.
        for supplier in self.processors[:4]:
            self._processor_site(supplier)
        #  Nơi gia công cuối KHÔNG có kho bật sổ (nếu đúng vậy) để có một lần nhập ghi sổ lỗi.
        self.no_wh_processor = next((s for s in reversed(self.processors) if self._usable_of(s) is None), None)

    def _processors(self, n: int) -> list:
        from app.modules.supplier.model import Supplier

        db = self.db
        rows = (db.query(Supplier).filter(Supplier.is_processor.is_(True), Supplier.is_active.is_(True))
                .order_by(Supplier.id).limit(n).all())
        i = 0
        while len(rows) < n:
            i += 1
            code = f"SXDEMO-NGC{i:02d}"
            if db.query(Supplier.id).filter(Supplier.code == code).first() is not None:
                existing = db.query(Supplier).filter(Supplier.code == code).first()
                existing.is_processor, existing.is_active = True, True
                if existing not in rows:
                    rows.append(existing)
                continue
            supplier = Supplier(code=code, name=f"Nơi gia công DEMO {i:02d}", is_processor=True, is_active=True, vat=8)
            db.add(supplier)
            db.flush()
            rows.append(supplier)
        db.commit()
        return rows[:n]

    def _usable_of(self, supplier):
        from app.core.stock_codes import SubWarehouseKind, WarehouseLevel, WarehouseType
        from app.modules.catalog.model import Warehouse

        site_ids = [w.id for w in self.db.query(Warehouse.id).filter(
            Warehouse.level == int(WarehouseLevel.SITE), Warehouse.warehouse_type == int(WarehouseType.PROCESSOR),
            Warehouse.supplier_id == supplier.id, Warehouse.is_active.is_(True))]
        if not site_ids:
            return None
        return (self.db.query(Warehouse).filter(Warehouse.parent_id.in_(site_ids),
                                                Warehouse.sub_kind == int(SubWarehouseKind.USABLE),
                                                Warehouse.uses_stock_ledger.is_(True)).first())

    def _processor_site(self, supplier) -> None:
        from app.core.stock_codes import WarehouseType
        from app.modules.stock import warehouse_admin

        if self._usable_of(supplier) is not None:
            return
        code = f"SXDEMOK{supplier.id}"[:20]
        warehouse_admin.create_site(self.db, {"code": code, "name": f"Kho DEMO tại {supplier.name}"[:100],
                                              "warehouse_type": int(WarehouseType.PROCESSOR), "company_id": COMPANY_ID,
                                              "supplier_id": supplier.id}, 1)
        self.db.commit()

    def _company_site(self):
        from app.core.stock_codes import SubWarehouseKind, WarehouseLevel, WarehouseType
        from app.modules.catalog.model import Warehouse
        from app.modules.stock import warehouse_admin

        db = self.db
        sites = [w.id for w in db.query(Warehouse.id).filter(
            Warehouse.level == int(WarehouseLevel.SITE), Warehouse.warehouse_type == int(WarehouseType.COMPANY),
            Warehouse.company_id == COMPANY_ID, Warehouse.is_active.is_(True))]
        usable = (db.query(Warehouse).filter(Warehouse.parent_id.in_(sites or [0]),
                                             Warehouse.sub_kind == int(SubWarehouseKind.USABLE),
                                             Warehouse.uses_stock_ledger.is_(True)).first())
        if usable is None:
            warehouse_admin.create_site(db, {"code": "SXDEMOKCTY", "name": "Kho DEMO công ty (Sản xuất)",
                                             "warehouse_type": int(WarehouseType.COMPANY), "company_id": COMPANY_ID}, 1)
            db.commit()
        return True

    # ── yêu cầu ─────────────────────────────────────────────────────────────────────────────────────────────
    def request(self, key: str, who: str, lines: list[tuple], text: str, *, submit: bool = True, brand: bool = True,
                days_ago: int = 10):
        """lines: [(mã SXDEMO, số thùng, quy cách, nơi gia công đề xuất (chỉ số trong self.processors) hoặc None)]."""
        from app.modules.production import request_service
        from app.modules.production.schema import RequestIn, RequestLineIn

        req_lines = [RequestLineIn(product_id=self.products[code].id, qty_carton=D(str(cartons)), pack_size=pack,
                                   need_date=self.today + timedelta(days=30 + i * 5),
                                   wish_processor_id=self.processors[proc].id if proc is not None else None,
                                   request_kind="Mới")
                     for i, (code, cartons, pack, proc) in enumerate(lines)]
        data = RequestIn(company_id=COMPANY_ID, brand_id=self.brand_id if brand else None,
                         request_date=self.today - timedelta(days=days_ago), note=self.note(key, text), submit=False,
                         lines=req_lines)
        req, _ = request_service.save_request(self.db, None, data, self.user(who))
        if submit:
            request_service.submit_request(self.db, req, self.user(who))
        self.db.refresh(req)
        return req

    def _req_instance(self, req):
        from app.modules.approval.instance_service import running_instance

        return running_instance(self.db, "production_request", req.id)

    def approve_request(self, req) -> bool:
        from app.modules.approval import action_service
        from app.modules.production.request_approval_bridge import entity_context

        instance = self._req_instance(req)
        if instance is None or instance.status != 1:
            self.problems.append(f"Yêu cầu {req.code}: không có phiên duyệt đang chạy để duyệt (phòng chưa có trưởng?)")
            return False
        head = self.user("SX_TPKD")
        action_service.approve(self.db, instance, int(head.employee_id), head.id, entity_context(req), "DEMO duyệt")
        self.db.refresh(req)
        return True

    def return_request(self, req, reason: str, reject: bool = False) -> None:
        from app.modules.approval import action_service
        from app.modules.production.request_approval_bridge import entity_context

        instance = self._req_instance(req)
        head = self.user("SX_TPKD")
        if reject:
            action_service.reject(self.db, instance, int(head.employee_id), head.id, reason)
        else:
            action_service.send_back(self.db, instance, int(head.employee_id), head.id, reason, entity_context(req), None)
        self.db.refresh(req)

    def req_lines(self, req) -> list:
        from app.modules.production.model import ProductionRequestLine

        return (self.db.query(ProductionRequestLine).filter(ProductionRequestLine.request_id == req.id)
                .order_by(ProductionRequestLine.line_no).all())

    # ── đơn ─────────────────────────────────────────────────────────────────────────────────────────────────
    def order(self, key: str, proc: int, lines: list[tuple], text: str, *, days_ago: int = 0, who: str = "SX_CV"):
        """lines: [(dòng yêu cầu hoặc None, mã SXDEMO, số đặt, số mẫu, quy cách hoặc None)]."""
        from app.modules.production import order_service
        from app.modules.production.schema import OrderIn, OrderLineIn

        data = OrderIn(company_id=COMPANY_ID, processor_id=self.processors[proc].id,
                       order_date=self.today - timedelta(days=days_ago), note=self.note(key, text),
                       lines=[OrderLineIn(request_line_id=rl.id if rl is not None else None,
                                          product_id=self.products[code].id, qty_ordered=D(str(qty)),
                                          qty_sample=D(str(sample)), pack_size=pack)
                              for rl, code, qty, sample, pack in lines])
        order, warnings, _reset = order_service.save_order(self.db, None, data, self.user(who))
        self.db.refresh(order)
        return order, warnings

    def submit(self, order, who: str = "SX_CV") -> None:
        from app.modules.production import order_service

        order_service.submit_order(self.db, order, self.user(who))
        self.db.refresh(order)

    def lines(self, order) -> list:
        from app.modules.production.model import ProductionOrderLine

        return (self.db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id)
                .order_by(ProductionOrderLine.line_no).all())

    def _dept(self, code: str):
        from app.modules.production.dept_service import dept_or_404

        return dept_or_404(self.db, code)

    def dept_rows(self, order, code: str, state: int | None = None) -> list[dict]:
        from app.core.production_codes import DeptCommonState, DeptMaterialState

        ok = int(DeptMaterialState.IN_STOCK) if code == "NVL" else int(DeptCommonState.OK)
        values = {
            "PHAP_LY": {"label_maker": "Đơn vị sản xuất DEMO", "composition_company": "Công ty DEMO"},
            "NVL": {"formula": "CT-DEMO-01", "semi_color": "Màu DEMO", "comp_internal_own": "70%",
                    "comp_internal_processor": "30%", "comp_tax_own": "100%"},
            "VTBB": {"pkg_bottle": "Chai DEMO", "pkg_cap": "Nắp DEMO", "pkg_label": "Nhãn DEMO v1",
                     "pkg_ndt": "NDT DEMO", "pkg_carton": "Thùng DEMO 5 lớp"},
            "GIA_VON": {"note": "Giá vốn đã xem (DEMO)"},
            "SU_CO": {"related_incident": "Không có (DEMO)"},
            "QLDL": {"price_policy_code": "CS-DEMO-01"},
            "QLSX": {"note": "Đã xếp lịch (DEMO)"},
        }[code]
        rows = []
        for ln in self.lines(order):
            row = {"order_line_id": ln.id, "state": ok if state is None else state, "values": values}
            if code in ("NVL", "VTBB"):
                row["ready_date_internal"] = (self.today + timedelta(days=7)).isoformat()
                row["ready_date_tax"] = (self.today + timedelta(days=9)).isoformat()
            rows.append(row)
        return rows

    def approve_depts(self, order, codes) -> None:
        from app.modules.production import dept_service

        for code in codes:
            self.db.refresh(order)
            dept_service.approve(self.db, order, self._dept(code), self.dept_rows(order, code), "DEMO duyệt",
                                 self.user(WHO_FOR_DEPT[code]))
        self.db.refresh(order)

    def save_dept(self, order, code: str, state: int) -> None:
        from app.modules.production import dept_service

        dept_service.save_rows(self.db, order, self._dept(code), self.dept_rows(order, code, state),
                               self.user(WHO_FOR_DEPT[code]))
        self.db.commit()
        self.db.refresh(order)

    def send_back_dept(self, order, code: str, reason: str, reject: bool = False) -> None:
        from app.modules.production import dept_service

        fn = dept_service.reject if reject else dept_service.send_back
        fn(self.db, order, self._dept(code), reason, self.user(WHO_FOR_DEPT[code]))
        self.db.refresh(order)

    def full_approve(self, order) -> None:
        self.submit(order)
        self.approve_depts(order, ("PHAP_LY",) + PARALLEL)

    def dates(self, order, sent: int | None = None, expected: int | None = None) -> None:
        """Ngày gửi / dự kiến lùi hoặc tiến so với hôm nay (số ngày)."""
        from app.modules.production import order_service
        from app.modules.production.schema import OrderDatesIn

        data = OrderDatesIn(sent_date=self.today - timedelta(days=sent) if sent is not None else None,
                            expected_date=self.today + timedelta(days=expected) if expected is not None else None)
        order_service.patch_dates(self.db, order, data, self.user("SX_CV"))
        self.db.refresh(order)

    def receipts(self, order, line, create: list[dict] = (), update: list[dict] = (), cancel: list[int] = ()) -> dict:
        from app.modules.production import receipt_service
        from app.modules.production.schema import ReceiptBatchIn, ReceiptFields, ReceiptUpdateIn

        data = ReceiptBatchIn(create=[ReceiptFields(**item) for item in create],
                              update=[ReceiptUpdateIn(**item) for item in update], cancel=list(cancel))
        out = receipt_service.save_batch(self.db, order, line, data, self.user("SX_CV"))
        self.db.refresh(order)
        return out

    def rcpt(self, kind: int, qty, days_ago: int = 1, **kw) -> dict:
        return {"kind": kind, "doc_date": self.today - timedelta(days=days_ago), "qty": D(str(qty)), **kw}

    def manual(self, order, status: int, reason: str) -> None:
        from app.modules.production import order_service

        order_service.set_status(self.db, order, status, f"DEMO: {reason}", self.user("SX_QL"), can_cancel=True)
        self.db.refresh(order)

    # ── chạy các ca ─────────────────────────────────────────────────────────────────────────────────────────
    def run(self) -> None:
        self.infra()
        self.requests_cases()
        self.order_cases()
        self.receipt_cases()
        self.payable_cases()


def _skip(seeder: Seeder, key: str, kind: str = "order"):
    found = seeder.find_order(key) if kind == "order" else seeder.find_request(key)
    return found


# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
# Các ca. Mỗi ca kiểm thẻ trước: đã có thì chỉ ghi lại dòng bảng tra.
# ─────────────────────────────────────────────────────────────────────────────────────────────────────────────

def requests_cases(self: Seeder) -> None:
    once = partial(self.once, self.find_request)

    #  Đủ trạng thái yêu cầu.
    once("YC01", "Yêu cầu nháp thiếu ô (chưa có thương hiệu, quy cách 0)", "SX_KD",
         lambda: self.request("YC01", "SX_KD", [("SXDEMO01", 20, 0, None)], "nháp thiếu ô", submit=False, brand=False))
    once("YC02", "Yêu cầu chờ Trưởng phòng duyệt", "SX_TPKD (hộp Chờ tôi duyệt)",
         lambda: self.request("YC02", "SX_KD", [("SXDEMO02", 30, 24, 0), ("SXDEMO03", 10, 20, None)], "chờ duyệt"))

    def returned():
        req = self.request("YC03", "SX_KD", [("SXDEMO01", 15, 100, 1)], "bị trả lại")
        self.return_request(req, "DEMO: thiếu ngày cần hàng của dòng 1, bổ sung rồi gửi lại")
        return req
    once("YC03", "Yêu cầu bị trả lại, có lý do", "SX_KD", returned)

    def rejected():
        req = self.request("YC04", "SX_KD", [("SXDEMO04", 5, 48, None)], "bị từ chối")
        self.return_request(req, "DEMO: mã này đang ngưng sản xuất", reject=True)
        return req
    once("YC04", "Yêu cầu bị từ chối (về trạng thái trả lại, nhật ký ghi từ chối)", "SX_KD", rejected)

    def approved(key, text, lines, skip_second=False):
        def build():
            req = self.request(key, "SX_KD", lines, text)
            self.approve_request(req)
            if skip_second:
                from app.modules.production import order_service

                order_service.skip_request_line(self.db, self.req_lines(req)[1],
                                                "DEMO: khách bỏ phần còn lại của mã này", self.user("SX_CV"))
                self.db.refresh(req)
            return req
        return build
    once("YC05", "Yêu cầu đã duyệt, chờ lên đơn (ba dòng)", "SX_CV (thẻ Chờ lên đơn)",
         approved("YC05", "đã duyệt chờ lên đơn", [("SXDEMO01", 40, 100, 0), ("SXDEMO02", 20, 24, 1),
                                                   ("SXDEMO05", 12, 60, None)]))
    once("YC06", "Yêu cầu đã duyệt, một dòng đã bỏ phần còn lại kèm lý do", "SX_CV",
         approved("YC06", "có phần đã bỏ", [("SXDEMO03", 25, 20, 2), ("SXDEMO04", 8, 48, 2)], skip_second=True))

    def cancelled():
        from app.modules.production import request_service

        req = self.request("YC07", "SX_KD", [("SXDEMO05", 6, 60, None)], "đã hủy", submit=False)
        request_service.cancel_request(self.db, req, "DEMO: khách đổi kế hoạch", self.user("SX_KD"))
        self.db.refresh(req)
        return req
    once("YC07", "Yêu cầu đã hủy", "SX_KD", cancelled)
    once("YC08", "Yêu cầu của phòng Kinh doanh B (nháp)", "SX_KD2",
         lambda: self.request("YC08", "SX_KD2", [("SXDEMO02", 10, 24, None)], "phòng B nháp", submit=False))
    once("YC09", "Yêu cầu của phòng B đã gửi (phòng B chưa có trưởng phòng: phiên duyệt kẹt, xem màn quản trị duyệt)",
         "SX_KD2", lambda: self.request("YC09", "SX_KD2", [("SXDEMO03", 10, 20, None)], "phòng B đã gửi"))
    #  Yêu cầu làm nguồn cho các đơn (lên đơn ở order_cases).
    for key, text, lines in (
            ("YC10", "nguồn nhiều đơn, một dòng lên hai đơn",
             [("SXDEMO01", 60, 100, 0), ("SXDEMO02", 40, 24, 0), ("SXDEMO03", 30, 20, 1)]),
            ("YC11", "nguồn đơn duyệt nhiều nhánh", [("SXDEMO04", 30, 48, 1), ("SXDEMO05", 20, 60, 1)]),
            ("YC12", "nguồn đơn có hàng về", [("SXDEMO01", 50, 100, 2), ("SXDEMO03", 50, 20, 2)]),
            ("YC13", "nguồn đơn đã đóng, yêu cầu hoàn thành", [("SXDEMO02", 10, 24, 3)]),
            ("YC14", "nguồn đơn có dòng vướng (Tạm ngưng, Bổ sung Pháp lý)",
             [("SXDEMO04", 20, 48, 3), ("SXDEMO05", 20, 60, 3)]),
            ("YC15", "nguồn các đơn trạng thái tay", [(f"SXDEMO0{i % 5 + 1}", 100, 20, 4) for i in range(6)]),
            ("YC16", "nguồn các đơn trạng thái tay (tiếp)", [(f"SXDEMO0{i % 5 + 1}", 100, 20, 5) for i in range(6)]),
            ("YC17", "nguồn đơn cảnh báo, đổi nơi gia công", [("SXDEMO01", 30, 100, 6), ("SXDEMO02", 30, 24, 6),
                                                            ("SXDEMO03", 30, 20, 6)])):
        once(key, f"Yêu cầu đã duyệt, {text}", "SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu)", approved(key, text, lines))


def order_cases(self: Seeder) -> None:
    from app.core.production_codes import PRODUCTION_ORDER_STATUS_LABELS, DeptCommonState, ProductionOrderStatus as S

    once = partial(self.once, self.find_order)

    def rl(req_key: str, i: int):
        req = self.find_request(req_key)
        if req is None:
            raise RuntimeError(f"thiếu yêu cầu nguồn {req_key}")
        return self.req_lines(req)[i]

    # Duyệt nhiều nhánh.
    once("DH01", "Đơn nháp, chưa gửi duyệt", "SX_CV",
         lambda: self.order("DH01", 1, [(rl("YC11", 0), "SXDEMO04", 1000, 0, None)], "nháp")[0])

    def approving(key, codes, text):
        def build():
            order = self.order(key, 1, [(rl("YC11", 1), "SXDEMO05", 300, 0, None)], text)[0]
            self.submit(order)
            self.approve_depts(order, codes)
            return order
        return build
    once("DH02", "Đơn đang duyệt 1/7 (Pháp lý đã duyệt, sáu bộ phận đang chờ)", "SX_NL / SX_VT ... (Chờ tôi duyệt)",
         approving("DH02", ("PHAP_LY",), "đang duyệt 1/7"))
    once("DH03", "Đơn đang duyệt 4/7 (Pháp lý, NVL, VTBB, Giá vốn đã duyệt; Sự cố, QLDL, QLSX chờ)", "SX_SC",
         approving("DH03", ("PHAP_LY", "NVL", "VTBB", "GIA_VON"), "đang duyệt 4/7"))

    def full_not_sent():
        order = self.order("DH04", 2, [(rl("YC10", 0), "SXDEMO01", 3000, 20, None),
                                       (rl("YC10", 1), "SXDEMO02", 960, 0, None)], "đủ 7/7, đủ bảy khối, chưa gửi")[0]
        self.full_approve(order)
        return order
    once("DH04", "Đơn đủ duyệt 7/7, đủ bảy khối bộ phận đã ghi, chưa gửi nơi gia công (Chưa gửi đơn)", "SX_CV (nút In)",
         full_not_sent)

    def returned():
        order = self.order("DH05", 1, [(rl("YC10", 2), "SXDEMO03", 200, 0, None)], "bị trả lại")[0]
        self.submit(order)
        self.approve_depts(order, ("PHAP_LY", "NVL"))
        self.send_back_dept(order, "GIA_VON", "DEMO: giá vốn chưa khớp chính sách, sửa số đặt")
        return order
    once("DH05", "Đơn bị trả lại (Giá vốn trả lại; Pháp lý, NVL đã duyệt giữ kết quả)", "SX_CV", returned)

    def rejected():
        order = self.order("DH06", 3, [(None, "SXDEMO04", 100, 0, 48)], "bị từ chối, không từ yêu cầu")[0]
        self.submit(order)
        self.approve_depts(order, ("PHAP_LY",))
        self.send_back_dept(order, "QLSX", "DEMO: không xếp được lịch tháng này", reject=True)
        return order
    once("DH06", "Đơn bị từ chối; đơn KHÔNG từ yêu cầu", "SX_CV", rejected)

    def resubmit_keep():
        order = self.order("DH07", 1, [(rl("YC11", 0), "SXDEMO04", 400, 0, None)], "gửi lại giữ nhánh đã duyệt")[0]
        self.submit(order)
        self.approve_depts(order, ("PHAP_LY", "NVL", "VTBB"))
        self.send_back_dept(order, "SU_CO", "DEMO: bổ sung số mẫu Lab")
        self.submit(order)   # gửi lại: Pháp lý, NVL, VTBB giữ kết quả
        return order
    once("DH07", "Đơn gửi lại sau trả lại, giữ nhánh đã duyệt (Pháp lý, NVL, VTBB hiện Giữ kết quả lần trước)", "SX_CV",
         resubmit_keep)

    def restart():
        from app.modules.production import order_service
        from app.modules.production.schema import OrderIn, OrderLineIn

        order = self.order("DH08", 6, [(rl("YC17", 0), "SXDEMO01", 1500, 0, None)], "đổi nơi gia công, duyệt lại")[0]
        self.submit(order)
        self.approve_depts(order, ("PHAP_LY", "NVL"))
        self.send_back_dept(order, "VTBB", "DEMO: nơi gia công này không làm được thùng 5 lớp")
        line = self.lines(order)[0]
        data = OrderIn(company_id=COMPANY_ID, processor_id=self.processors[7].id, order_date=order.order_date,
                       note=order.note, lines=[OrderLineIn(id=line.id, request_line_id=rl("YC17", 0).id,
                                                           product_id=line.product_id, qty_ordered=line.qty_ordered)])
        order_service.save_order(self.db, order, data, self.user("SX_CV"))
        self.submit(order)   # đổi nơi gia công: duyệt lại từ đầu
        return order
    once("DH08", "Đơn đổi nơi gia công sau trả lại nên duyệt lại từ đầu cả bảy bộ phận", "SX_PL", restart)

    # Trạng thái máy tự đặt.
    def legal():
        order = self.order("DH09", 3, [(rl("YC14", 0), "SXDEMO04", 960, 0, None)], "bổ sung pháp lý")[0]
        self.submit(order)
        self.save_dept(order, "PHAP_LY", int(DeptCommonState.NOT_ENOUGH))
        return order
    once("DH09", "Đơn Bổ sung Pháp lý (Pháp lý ghi Chưa đủ TT duyệt); dòng yêu cầu YC14 vướng", "SX_PL", legal)

    def sent(key, text, proc, req_key, idx, code, qty, expected=None, days=3):
        def build():
            order = self.order(key, proc, [(rl(req_key, idx), code, qty, 0, None)], text, days_ago=days)[0]
            self.full_approve(order)
            self.dates(order, sent=days - 1, expected=expected)
            return order
        return build
    once("DH10", "Đơn Chưa có lịch SX (đã gửi nơi gia công, chưa có ngày dự kiến)", "SX_CV",
         sent("DH10", "chưa có lịch", 2, "YC10", 0, "SXDEMO01", 2000))
    once("DH11", "Đơn Đã có lịch SX (có ngày dự kiến có hàng)", "SX_CV",
         sent("DH11", "đã có lịch", 2, "YC17", 1, "SXDEMO02", 720, expected=20))

    def warn(key, days, text):
        def build():
            order = self.order(key, 6, [(rl("YC17", 2), "SXDEMO03", 100, 0, None)], text, days_ago=days)[0]
            self.full_approve(order)
            return order
        return build
    once("DH12", "Đơn cảnh báo Lưu ý: đủ duyệt, ngày đơn lùi 4 ngày, chưa gửi", "SX_CV", warn("DH12", 4, "lưu ý"))
    once("DH13", "Đơn cảnh báo Trễ đơn: đủ duyệt, ngày đơn lùi 6 ngày, chưa gửi", "SX_CV", warn("DH13", 6, "trễ đơn"))

    def over():
        order, warnings = self.order("DH14", 5, [(rl("YC12", 0), "SXDEMO01", 6000, 0, None)],
                                     "đặt vượt số yêu cầu, khác nơi gia công đề xuất")
        self.full_approve(order)
        return order
    once("DH14", "Đơn đặt vượt số yêu cầu (6.000 trên 5.000) và nơi gia công khác nơi Kinh doanh đề xuất", "SX_CV", over)

    def split():
        from app.modules.production import order_service

        order = self.order("DH15", 4, [(rl("YC15", 0), "SXDEMO01", 500, 0, None),
                                       (rl("YC15", 1), "SXDEMO02", 500, 0, None),
                                       (rl("YC15", 2), "SXDEMO03", 500, 0, None)], "đơn nhiều dòng, đã tách")[0]
        order_service.split_order(self.db, order, [self.lines(order)[2].id], None, self.user("SX_CV"))
        return order
    parent = once("DH15", "Đơn nhiều dòng đã tách một dòng sang đơn mới", "SX_CV", split)
    if parent is not None:
        from app.modules.production.model import ProductionOrder

        for child in self.db.query(ProductionOrder).filter(ProductionOrder.split_from_id == parent.id).all():
            self.add_row(child.code, "Đơn tách ra từ đơn nhiều dòng (một dòng chuyển sang đơn mới)", "SX_CV")

    # Mười hai trạng thái đặt tay (đơn đủ duyệt, đã gửi).
    manual = ((S.WAIT_MATERIAL, "chờ nguyên liệu về kho nơi gia công"), (S.WIP, "đang sản xuất dở"),
              (S.READY_STOCK, "hàng đã sẵn ở kho nơi gia công"), (S.WAIT_TEST, "đã lấy hàng, chờ kết quả test"),
              (S.WAIT_PLAN, "chờ phương án xử lý lô"), (S.WAIT_INVOICE, "chờ nơi gia công xuất hóa đơn"),
              (S.READY_DELIVERY, "đủ điều kiện giao"), (S.LABEL_CHECK, "kiểm tra nhãn mới"),
              (S.LABEL_SIGN, "chờ ký biên bản nhãn"), (S.LEFTOVER_AT_PROCESSOR, "còn thành phẩm lẻ ở nơi gia công"),
              (S.PAUSED, "tạm ngưng theo yêu cầu của Kinh doanh"))
    for i, (status, why) in enumerate(manual):
        req_key, idx = ("YC15", 3 + i) if i < 3 else ("YC16", i - 3) if i < 9 else ("YC14", 1 if i == 10 else 0)
        key = f"DHT{int(status)}"

        def build(status=status, why=why, req_key=req_key, idx=idx, key=key):
            lines_of_req = self.req_lines(self.find_request(req_key))
            line = lines_of_req[min(idx, len(lines_of_req) - 1)]
            code = next(c for c, p in self.products.items() if p.id == line.product_id)
            order = self.order(key, 4 if req_key != "YC14" else 3, [(line, code, 100, 0, None)], f"trạng thái tay: {why}",
                               days_ago=3)[0]
            self.full_approve(order)
            self.dates(order, sent=2, expected=10)
            self.manual(order, int(status), why)
            return order
        once(key, f"Đơn đặt tay {PRODUCTION_ORDER_STATUS_LABELS[status]}: {why}" + (" (dòng yêu cầu YC14 vướng)" if status == S.PAUSED else ""),
             "SX_QL", build)


def receipt_cases(self: Seeder) -> None:
    from app.core.production_codes import ProductionOrderStatus as S

    once = partial(self.once, self.find_order)

    def rl(req_key, i):
        return self.req_lines(self.find_request(req_key))[i]

    def receiving():
        order = self.order("DH20", 0, [(rl("YC12", 0), "SXDEMO01", 5000, 20, None),
                                       (rl("YC12", 1), "SXDEMO03", 1000, 0, None)], "đang nhận hàng, đủ năm loại lần nhập", days_ago=14)[0]
        self.full_approve(order)
        self.dates(order, sent=12, expected=-2)
        first, second = self.lines(order)
        self.receipts(order, first, create=[
            self.rcpt(1, 3000, 6, lot_no="LDEMO01", mfg_date=self.today - timedelta(days=8), invoice_no="HD-DEMO-01",
                      invoice_date=self.today - timedelta(days=5), lab_request_code="LAB-DEMO-01",
                      lab_sent_date=self.today - timedelta(days=6), lab_result=1),
            self.rcpt(2, 20, 6, note="mẫu gửi Lab"),
            self.rcpt(3, 54, 5, note="nhập dư sau sản xuất"),
            self.rcpt(1, 1500, 3, lot_no="LDEMO02", mfg_date=self.today - timedelta(days=4),
                      lab_sent_date=self.today - timedelta(days=3), lab_result=2, note="Lab không đạt"),
        ])
        self.receipts(order, first, create=[self.rcpt(4, 2000, 2, vehicle_no="51C-DEMO", driver_name="Tài xế DEMO")])
        self.receipts(order, first, create=[self.rcpt(5, 100, 1, note="trả lại nơi gia công 100 do móp")])
        self.receipts(order, second, create=[self.rcpt(1, 400, 2), self.rcpt(1, 300, 1)])
        rows = self._receipt_ids(second)
        self.receipts(order, second, update=[{"id": rows[0], "qty": D("450")}], cancel=[rows[1]])
        return order
    once("DH20", "Đơn Đang nhận hàng: đủ năm loại lần nhập, một dòng nhiều lần nhập, lần nhập đã sửa số, lần nhập đã bỏ, "
         "Lab đạt và không đạt, có và chưa có hóa đơn, ba số đã làm / có hóa đơn / đã nhận về lệch nhau", "SX_CV (popup dòng)",
         receiving)

    def closed_full():
        order = self.order("DH21", 0, [(rl("YC13", 0), "SXDEMO02", 240, 0, None)], "đóng nhận đủ", days_ago=18)[0]
        self.full_approve(order)
        self.dates(order, sent=15, expected=-5)
        line = self.lines(order)[0]
        self.receipts(order, line, create=[self.rcpt(1, 240, 6, invoice_no="HD-DEMO-21")])
        self.receipts(order, line, create=[self.rcpt(4, 240, 4)])
        from app.modules.production import order_service

        order_service.close_order(self.db, order, "DEMO: đã nhận đủ", self.user("SX_CV"))
        self.db.refresh(order)
        return order
    once("DH21", "Đơn đã đóng, nhận đủ (Hoàn thành); yêu cầu YC13 hoàn thành", "SX_KD (yêu cầu YC13)", closed_full)

    def closed_short():
        order = self.order("DH22", 0, [(rl("YC12", 1), "SXDEMO03", 1000, 0, None)], "đóng nhận thiếu", days_ago=18)[0]
        self.full_approve(order)
        self.dates(order, sent=15, expected=-5)
        line = self.lines(order)[0]
        self.receipts(order, line, create=[self.rcpt(1, 800, 6)])
        self.receipts(order, line, create=[self.rcpt(4, 800, 4)])
        from app.modules.production import order_service

        order_service.close_order(self.db, order, "DEMO: nơi gia công thiếu nguyên liệu, đóng phần còn lại",
                                  self.user("SX_CV"))
        self.db.refresh(order)
        return order
    once("DH22", "Đơn đã đóng, nhận thiếu (phần thiếu về lại Chờ lên đơn)", "SX_CV", closed_short)

    def cancel_with_goods():
        order = self.order("DH23", 1, [(rl("YC10", 1), "SXDEMO02", 480, 0, None)], "hủy khi đã có hàng về", days_ago=12)[0]
        self.full_approve(order)
        self.dates(order, sent=10, expected=-1)
        line = self.lines(order)[0]
        self.receipts(order, line, create=[self.rcpt(1, 240, 3)])
        self.manual(order, int(S.CANCELLED), "khách hủy, phần đã làm giữ lại")
        return order
    once("DH23", "Đơn hủy khi đã có hàng về (số đã nhập vẫn tính vào tiến độ)", "SX_QL", cancel_with_goods)

    def cancel_reopen():
        from app.modules.production import order_service

        order = self.order("DH24", 2, [(rl("YC10", 2), "SXDEMO03", 300, 0, None)], "hủy rồi mở lại")[0]
        self.full_approve(order)
        self.manual(order, int(S.CANCELLED), "hủy nhầm")
        order_service.back_to_auto(self.db, order, self.user("SX_QL"), True)
        self.db.refresh(order)
        return order
    once("DH24", "Đơn đã hủy rồi mở lại (trả về tự động)", "SX_QL", cancel_reopen)

    if self.no_wh_processor is not None:
        proc_index = self.processors.index(self.no_wh_processor)

        def failed():
            order = self.order("DH25", proc_index, [(None, "SXDEMO05", 120, 0, 60)],
                               "ghi sổ lỗi: nơi gia công chưa có kho bật sổ", days_ago=5)[0]
            self.full_approve(order)
            self.dates(order, sent=3)
            self.receipts(order, self.lines(order)[0], create=[self.rcpt(1, 120, 1)])
            return order
        once("DH25", "Lần nhập ghi sổ lỗi (nơi gia công chưa có kho bật sổ): thấy nút Làm lại", "SX_CV (popup dòng)",
             failed)
    else:
        self.problems.append("Ca DH25 (ghi sổ lỗi): mọi nơi gia công đều có kho bật sổ, bỏ qua")


def payable_cases(self: Seeder) -> None:
    from app.modules.production import payable_service

    once = partial(self.once, self.find_order)

    def rl(req_key, i):
        return self.req_lines(self.find_request(req_key))[i]

    def priced_before():
        order = self.order("DH30", 0, [(rl("YC12", 0), "SXDEMO01", 1000, 10, None)], "có đơn giá gia công trước khi nhập",
                           who="SX_CV2", days_ago=10)[0]
        line = self.lines(order)[0]
        payable_service.set_price(self.db, order, line, D("1000"), self.user("SX_CV2"))
        self.full_approve(order)
        self.dates(order, sent=8)
        self.receipts(order, line, create=[self.rcpt(1, 600, 3, invoice_no="HD-DEMO-30"), self.rcpt(2, 10, 3),
                                           self.rcpt(3, 30, 2)])
        return order
    once("DH30", "Công nợ: đơn giá ghi trước, khoản phải trả cho nhập thành phẩm, nhập mẫu, nhập dư", "SX_CV2 (thẻ Công nợ)",
         priced_before)

    def priced_after():
        order = self.order("DH31", 0, [(rl("YC12", 1), "SXDEMO03", 500, 0, None)], "đơn giá ghi sau khi đã có lần nhập",
                           who="SX_CV2", days_ago=10)[0]
        self.full_approve(order)
        self.dates(order, sent=8)
        line = self.lines(order)[0]
        self.receipts(order, line, create=[self.rcpt(1, 500, 2)])
        payable_service.set_price(self.db, order, self.lines(order)[0], D("2500"), self.user("SX_CV2"))
        self.db.refresh(order)
        self._payment_request(order)
        return order
    once("DH31", "Công nợ: đơn giá ghi SAU khi đã có lần nhập (khoản tính lại); có yêu cầu thanh toán nguồn Gia công",
         "SX_CV2 (thẻ Công nợ)", priced_after)
    from app.modules.payment_request.model import PaymentRequest

    for req in self.db.query(PaymentRequest).filter(PaymentRequest.note.like(f"%{TAG.format('TT31')}%")).all():
        self.add_row(req.code, "Yêu cầu thanh toán nguồn Gia công của đơn DH31 (nháp)", "SX_CV2 / Tài chính")


def _payment_request(self: Seeder, order) -> None:
    from app.modules.payment_request import service as pr_service
    from app.modules.payment_request.schema import LineIn, PRequestCreate
    from app.modules.production import payable_service

    data = payable_service.prefill(self.db, order)
    if not data["payable_ids"]:
        self.problems.append(f"Đơn {order.code}: chưa có khoản phải trả để lập yêu cầu thanh toán")
        return
    from app.modules.payable.model import Payable

    payables = self.db.query(Payable).filter(Payable.id.in_(data["payable_ids"])).all()
    body = PRequestCreate(request_date=self.today.isoformat(), note=self.note("TT31", "yêu cầu thanh toán gia công"),
                          supplier_code=data["supplier_code"], company_id=data["company_id"], source_type="production",
                          lines=[LineIn(payable_id=p.id, po_code=p.po_code or "", amount=float(p.total or 0))
                                 for p in payables])
    pr_service.create_requests(self.db, body, self.user("SX_CV2").id)
    self.db.commit()


def _receipt_ids(self: Seeder, line) -> list[int]:
    from app.modules.production.model import ProductionReceipt

    return [r.id for r in self.db.query(ProductionReceipt).filter(ProductionReceipt.order_line_id == line.id)
            .order_by(ProductionReceipt.receipt_no).all()]


Seeder.requests_cases = requests_cases
Seeder.order_cases = order_cases
Seeder.receipt_cases = receipt_cases
Seeder.payable_cases = payable_cases
Seeder._payment_request = _payment_request
Seeder._receipt_ids = _receipt_ids


def table_markdown(seeder: Seeder) -> str:
    out = ["| Số chứng từ | Ca minh họa | Tài khoản nên mở |", "|---|---|---|"]
    for code, case, who, extra in seeder.rows:
        out.append(f"| {code} | {case}{(' — ' + extra) if extra else ''} | {who} |")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    if (settings.APP_ENV or "").lower() in BLOCKED_ENVS:
        print("DỪNG: không chạy dữ liệu thử trên prod")
        return 2
    import app.core.all_models  # noqa: F401 — nạp đủ mô hình trước khi truy vấn (quan hệ chéo giữa các mô-đun)
    from app.core.database import SessionLocal

    db = SessionLocal()
    try:
        seeder = Seeder(db)
        seeder.run()
        table = table_markdown(seeder)
    finally:
        db.close()
    print(table)
    if seeder.problems:
        print("\nCa chưa dựng được:")
        for p in seeder.problems:
            print(f"- {p}")
    if "--ghi-bang" in argv:
        path = argv[argv.index("--ghi-bang") + 1]
        with open(path, "w", encoding="utf-8") as f:
            f.write(table + "\n")
    return 1 if seeder.problems else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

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
        self.notes: list[str] = []        # điều cần biết nhưng không phải ca hỏng (thiếu tài khoản tùy chọn...)
        self.codes: dict[str, str] = {}   # mã ca -> số chứng từ, để bảng tra ghi số thay cho mã ca

    # ── người dùng, thẻ, tìm lại ────────────────────────────────────────────────────────────────────────────────
    def user(self, code: str):
        from app.modules.user.model import User

        user = self.db.query(User).filter(User.email == f"{code.lower()}@dego.test").first()
        if user is None:
            raise SystemExit(f"Thiếu tài khoản {code}: chạy python -m app.seed_san_xuat_dev trước")
        return user

    def has_user(self, code: str) -> bool:
        from app.modules.user.model import User

        return self.db.query(User.id).filter(User.email == f"{code.lower()}@dego.test").first() is not None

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
        self.codes[key] = doc.code
        self.add_row(doc.code, case, who_open)
        return doc

    def _retag_broken(self, key: str) -> str:
        from app.modules.production.model import ProductionOrder, ProductionRequest

        tag, broken = TAG.format(key), f"[SXMAU-LOI:{key}]"
        codes = []
        from app.modules.payment_request.model import PaymentRequest

        for model in (ProductionRequest, ProductionOrder, PaymentRequest):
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
        second = (db.query(ProductBrand).filter(ProductBrand.is_active.is_(True), ProductBrand.id != brand.id)
                  .order_by(ProductBrand.id).first())
        if second is None:
            second = ProductBrand(code="SXDEMO-TH2", name="Thương hiệu DEMO 2", is_active=True)
            db.add(second)
            db.commit()
        self.brand2_id = second.id
        self._fix_demo_vat()
        self.processors = self._processors(9)
        self.company_site = self._company_site()
        #  Bốn nơi gia công đầu dùng cho các ca nhập kho: phải có kho vật lý bật sổ.
        for supplier in self.processors[:4]:
            self._processor_site(supplier)
        #  Nơi gia công cuối KHÔNG có kho bật sổ (nếu đúng vậy) để có một lần nhập ghi sổ lỗi.
        self.no_wh_processor = next((s for s in reversed(self.processors) if self._usable_of(s) is None), None)
        #  Ca công nợ T36: hai nơi gia công DEMO riêng, thuế suất 0% và 8% (cột `vat` của nhà cung cấp, plan điều 49).
        self.vat0, self.vat8 = self._vat_processor("SXDEMO-NGCT0", 0), self._vat_processor("SXDEMO-NGCT8", 0.08)

    def _fix_demo_vat(self) -> None:
        """Bản cũ của seed ghi `vat` = 8 (phần trăm) cho nơi gia công DEMO, làm SupplierOut lỗi và danh sách nhà cung cấp
        trả 500. Chữa về tỉ lệ (8 -> 0.08); chỉ đụng nhà cung cấp mã SXDEMO."""
        from app.modules.supplier.model import Supplier

        bad = (self.db.query(Supplier).filter(Supplier.code.like("SXDEMO%"), Supplier.vat >= 1).all())
        for supplier in bad:
            supplier.vat = float(supplier.vat) / 100
        if bad:
            self.db.commit()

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
            supplier = Supplier(code=code, name=f"Nơi gia công DEMO {i:02d}", is_processor=True, is_active=True,
                                vat=0.08)
            db.add(supplier)
            db.flush()
            rows.append(supplier)
        db.commit()
        return rows[:n]

    def _vat_processor(self, code: str, vat: float):
        """`vat` của nhà cung cấp là TỈ LỆ (0.08 = 8%), schema SupplierOut đòi nhỏ hơn 1."""
        from app.modules.supplier.model import Supplier

        supplier = self.db.query(Supplier).filter(Supplier.code == code).first()
        if supplier is None:
            supplier = Supplier(code=code, name=f"Nơi gia công DEMO thuế {round(vat * 100)}%", is_processor=True,
                                is_active=True, vat=vat)
            self.db.add(supplier)
            self.db.commit()
        self._processor_site(supplier)
        return supplier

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
        #  Kho con mang mã kho cha cộng một ký tự (1, L, H, G): mã cha kết thúc bằng X để kho con của id 1 (SXDEMOK1X1)
        #  không trùng kho cha của id 11 (SXDEMOK11X).
        code = f"SXDEMOK{supplier.id}X"[:20]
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
                days_ago: int = 10, brand_id: int | None = None, company_id: int = COMPANY_ID):
        """lines: [(mã SXDEMO, số thùng, quy cách, nơi gia công đề xuất (chỉ số trong self.processors) hoặc None)]."""
        from app.modules.production import request_service
        from app.modules.production.schema import RequestIn, RequestLineIn

        req_lines = [RequestLineIn(product_id=self.products[code].id, qty_carton=D(str(cartons)), pack_size=pack,
                                   need_date=self.today + timedelta(days=30 + i * 5),
                                   wish_processor_id=self.processors[proc].id if proc is not None else None,
                                   request_kind=2 if i == 1 else 1)   # dòng thứ hai là Xử lý (plan điều 59)
                     for i, (code, cartons, pack, proc) in enumerate(lines)]
        data = RequestIn(company_id=company_id, brand_id=(brand_id or self.brand_id) if brand else None,
                         request_date=self.today - timedelta(days=days_ago), note=self.note(key, text), submit=False,
                         lines=req_lines)
        req, _ = request_service.save_request(self.db, None, data, self.user(who))
        #  L08: máy đặt ngày lập là hôm nay. CHỈ CHO DỮ LIỆU THỬ: đặt thẳng ngày lập lùi như trước để có ca lọc theo ngày,
        #  ngày lập khớp ngày đơn lập từ yêu cầu.
        want = self.today - timedelta(days=days_ago)
        if req.request_date != want:
            req.request_date = want
            self.db.commit()
        if submit:
            request_service.submit_request(self.db, req, self.user(who))
        self.db.refresh(req)
        return req

    def _req_instance(self, req):
        from app.modules.approval.instance_service import running_instance

        return running_instance(self.db, "production_request", req.id)

    def approve_request(self, req, head_code: str = "SX_TPKD") -> bool:
        from app.modules.approval import action_service
        from app.modules.production.request_approval_bridge import entity_context

        instance = self._req_instance(req)
        if instance is None or instance.status != 1:
            self.problems.append(f"Yêu cầu {req.code}: không có phiên duyệt đang chạy để duyệt (phòng chưa có trưởng?)")
            return False
        head = self.user(head_code)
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
    def order(self, key: str, proc: int, lines: list[tuple], text: str, *, days_ago: int = 0, who: str = "SX_CV",
              company_id: int = COMPANY_ID):
        """lines: [(dòng yêu cầu hoặc None, mã SXDEMO, số đặt, số mẫu, quy cách hoặc None)]."""
        from app.modules.production import order_service
        from app.modules.production.schema import OrderIn, OrderLineIn

        supplier = self.processors[proc] if isinstance(proc, int) else proc
        data = OrderIn(company_id=company_id, processor_id=supplier.id,
                       order_date=self.today - timedelta(days=days_ago), note=self.note(key, text),
                       lines=[OrderLineIn(request_line_id=rl.id if rl is not None else None,
                                          product_id=self.products[code].id, qty_ordered=D(str(qty)),
                                          qty_sample=D(str(sample)), pack_size=pack)
                              for rl, code, qty, sample, pack in lines])
        order, warnings, _reset = order_service.save_order(self.db, None, data, self.user(who))
        #  L24: máy đặt ngày đơn là hôm nay. CHỈ CHO DỮ LIỆU THỬ (A1 đồng ý 29/12): đặt thẳng ngày đơn lùi để có ca ngày gửi,
        #  trễ gửi, lọc theo ngày.
        want = self.today - timedelta(days=days_ago)
        if order.order_date != want:
            order.order_date = want
            self.db.commit()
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
        #  Plan điều 53: lượt hơn 3 lần nhập chỉ lưu ở chờ ghi sổ; ghi sổ lần lượt như màn gọi Làm lại, đúng thứ tự máy trả.
        from app.modules.production.model import ProductionOrder, ProductionReceipt

        for rid in out.get("pending_ids", []):
            self.db.expire_all()
            done = receipt_service.retry(self.db, self.db.get(ProductionOrder, order.id),
                                         self.db.get(ProductionReceipt, rid), self.user("SX_CV"))
            out.setdefault("warnings", []).extend(done.get("warnings") or [])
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
        self.round2_cases()
        self.round3_cases()
        self.round4_cases()
        self.align_times()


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
    once("YC09", "Yêu cầu của phòng B đã gửi (bản nạp trước khi có SX_TPKD2 thì phiên duyệt kẹt, xem màn quản trị duyệt)",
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
            ("YC16", "nguồn các đơn trạng thái tay (tiếp); đang vướng Chờ phương án qua DHT100", [(f"SXDEMO0{i % 5 + 1}", 100, 20, 5) for i in range(6)]),
            ("YC17", "nguồn đơn cảnh báo, đổi nơi gia công", [("SXDEMO01", 30, 100, 6), ("SXDEMO02", 30, 24, 6),
                                                            ("SXDEMO03", 30, 20, 6)])):
        once(key, f"Yêu cầu đã duyệt, {text}", "SX_KD (thẻ Đơn liên kết, Nhập kho của yêu cầu)", approved(key, text, lines))

    def approved_b():
        req = self.request("YC18", "SX_KD2", [("SXDEMO05", 10, 60, None)], "phòng B đã duyệt")
        if not self.approve_request(req, "SX_TPKD2"):
            raise RuntimeError("phòng B chưa có phiên duyệt cho Trưởng phòng B")
        return req
    once("YC18", "Yêu cầu của phòng B đã được Trưởng phòng B duyệt (Kinh doanh A không thấy)", "SX_KD2 / SX_TPKD2",
         approved_b)
    once("YC19", "Yêu cầu của phòng B chờ Trưởng phòng B duyệt (không hiện ở hộp của Trưởng phòng A)",
         "SX_TPKD2 (hộp Chờ tôi duyệt)",
         lambda: self.request("YC19", "SX_KD2", [("SXDEMO04", 5, 48, None)], "phòng B chờ trưởng phòng B"))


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
    once("DH14", "Đơn đặt vượt lúc lập (6.000 trên dòng 5.000) và nơi gia công khác nơi Kinh doanh đề xuất; dòng nguồn nay có đơn "
         "khác đè lên, ca gọn xem DH69", "SX_CV", over)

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
    once("DH22", "Đơn đã đóng, nhận thiếu; dòng nguồn dùng chung nhiều đơn nên chờ lên đơn vẫn 0, ca gọn xem DH68", "SX_CV", closed_short)

    def cancel_with_goods():
        order = self.order("DH23", 1, [(rl("YC10", 1), "SXDEMO02", 480, 0, None)], "hủy khi đã có hàng về", days_ago=12)[0]
        self.full_approve(order)
        self.dates(order, sent=10, expected=-1)
        line = self.lines(order)[0]
        self.receipts(order, line, create=[self.rcpt(1, 240, 3)])
        self.manual(order, int(S.CANCELLED), "khách hủy, phần đã làm giữ lại")
        return order
    once("DH23", "Đơn hủy khi đã nhập thành phẩm 240 (chưa nhận về); ca đã nhận về rồi hủy xem DH67", "SX_QL", cancel_with_goods)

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
        self.notes.append("Ca DH25 (ghi sổ lỗi) chưa dựng: mọi nơi gia công đều có kho bật sổ")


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


def round2_cases(self: Seeder) -> None:
    """Đợt 2 (Agent 4 đối chiếu phiếu kiểm 0.25, 26/12): mỗi ca một nguồn yêu cầu RIÊNG để số trên yêu cầu không bị đơn
    khác đè lên; đánh mã ca mới nên dev đã nạp đợt 1 chỉ thêm, không đụng ca cũ."""
    from app.core.production_codes import DeptCommonState, ProductionOrderStatus as S
    from app.modules.production import order_service, payable_service

    once_req = partial(self.once, self.find_request)
    once = partial(self.once, self.find_order)

    def req(key, lines, text, **kw):
        found = self.find_request(key)   # ca hỏng giữa chừng dựng lại thì dùng lại yêu cầu nguồn, không lập thêm
        if found is None:
            found = self.request(key, kw.pop("who", "SX_KD"), lines, text, **kw)
            if not self.approve_request(found):
                raise RuntimeError(f"yêu cầu {key} chưa duyệt được")
        self.codes[key] = found.code
        return found

    def rl(key, i=0):
        found = self.find_request(key)
        if found is None:
            raise RuntimeError(f"thiếu yêu cầu nguồn {key}")
        return self.req_lines(found)[i]

    def sent(key, proc, lines, text, days_ago=6, sent_ago=5, who="SX_CV"):
        order = self.order(key, proc, lines, text, days_ago=days_ago, who=who)[0]
        self.full_approve(order)
        self.dates(order, sent=sent_ago)
        return order

    def take(order, line, made, home=0, days=3, **kw):
        """Nhập thành phẩm rồi nhận về kho công ty (hai lượt lưu như người dùng: nhận về cần hàng đã vào sổ)."""
        self.receipts(order, line, create=[self.rcpt(1, made, days, **kw)])
        if home:
            self.receipts(order, line, create=[self.rcpt(4, home, max(days - 1, 0))])

    def close(order, reason):
        order_service.close_order(self.db, order, f"DEMO: {reason}", self.user("SX_CV"))
        self.db.refresh(order)

    # M1-04: phần trăm tiến độ của yêu cầu, dòng nhận vượt tính 100, dòng bỏ hết không tính.
    def progress_a():
        req("YC20", [("SXDEMO01", 50, 100, 0), ("SXDEMO03", 200, 20, 0)], "tiến độ: dòng nhận vượt và dòng nhận ít")
        order = sent("DH40", 0, [(rl("YC20", 0), "SXDEMO01", 6000, 0, None), (rl("YC20", 1), "SXDEMO03", 1000, 0, None)],
                     "tiến độ: A đặt 6.000 trên 5.000, B đặt 1.000 trên 4.000")
        first, second = self.lines(order)
        take(order, first, 6000, 6000)
        take(order, second, 1000, 1000)
        return order
    once("DH40", "Tiến độ yêu cầu YC20: dòng A cần 5.000 nhận về 6.000, dòng B cần 4.000 nhận về 1.000", "SX_KD",
         progress_a)

    def progress_b():
        r = req("YC21", [("SXDEMO01", 50, 100, 0), ("SXDEMO05", 10, 60, 0)], "tiến độ: đơn đóng rồi bỏ phần còn lại")
        order = sent("DH41", 0, [(rl("YC21", 0), "SXDEMO01", 3000, 0, None)], "tiến độ: nhận đủ 3.000 rồi đóng")
        take(order, self.lines(order)[0], 3000, 3000)
        close(order, "đã nhận đủ")
        cv = self.user("SX_CV")
        order_service.skip_request_line(self.db, self.req_lines(r)[0], "DEMO: khách không lấy 2.000 còn lại", cv)
        order_service.skip_request_line(self.db, self.req_lines(r)[1], "DEMO: khách bỏ cả mã này", cv)
        return order
    once("DH41", "Tiến độ yêu cầu YC21: dòng 5.000 có đơn 3.000 nhận đủ đã đóng, bỏ 2.000 còn lại; dòng thứ hai bỏ hết",
         "SX_KD", progress_b)

    # M2-17, T39: dòng còn đơn đang mở để bấm Bỏ phần còn lại; dựng hai bản (một bản để thử Quản lý hoàn lại).
    for n, (rk, ka, kb) in enumerate((("YC22", "DH42", "DH43"), ("YC23", "DH44", "DH45")), start=1):
        def skip_case(rk=rk, ka=ka, kb=kb, n=n):
            req(rk, [("SXDEMO01", 30, 100, 1), ("SXDEMO03", 250, 20, 1)], f"bỏ phần còn lại bản {n}")
            closed = self.find_order(ka)
            if closed is None:
                closed = sent(ka, 1, [(rl(rk, 0), "SXDEMO01", 3000, 0, None)], f"dòng A nhận đủ đã đóng, bản {n}")
                take(closed, self.lines(closed)[0], 3000, 3000)
                close(closed, "nhận đủ")
            self.codes[ka] = closed.code
            order = sent(kb, 1, [(rl(rk, 1), "SXDEMO03", 4000, 0, None)], f"dòng B đơn 4.000 đang mở, bản {n}")
            take(order, self.lines(order)[0], 4000, 4000)
            return order
        once(kb, f"Bỏ phần còn lại (bản {n}): yêu cầu {rk} dòng A 3.000 đã đóng đủ ({ka}); dòng B 5.000 có đơn này "
                 "4.000 đã nhận về đủ, chưa đóng", "SX_CV (Bỏ phần còn lại), SX_QL (hoàn lại)", skip_case)

    # T05: một dòng, hai đơn sống có lần nhập, một đơn hủy khi chưa nhận.
    def three_orders():
        req("YC24", [("SXDEMO01", 50, 100, 2)], "một dòng ba đơn")
        a = sent("DH46", 2, [(rl("YC24"), "SXDEMO01", 3000, 0, None)], "đơn 3.000 của dòng ba đơn")
        self.codes["DH46"] = a.code
        take(a, self.lines(a)[0], 1000, 800)
        if self.find_order("DH47") is not None:
            raise RuntimeError("DH47 còn từ lượt hỏng trước: đổi thẻ rồi chạy lại")
        b = sent("DH47", 2, [(rl("YC24"), "SXDEMO01", 2000, 0, None)], "đơn 2.000 của dòng ba đơn")
        self.codes["DH47"] = b.code
        take(b, self.lines(b)[0], 500, 500)
        c = self.order("DH48", 2, [(rl("YC24"), "SXDEMO01", 1000, 0, None)], "đơn 1.000 hủy khi chưa nhận", days_ago=3)[0]
        self.full_approve(c)
        self.manual(c, int(S.CANCELLED), "khách giảm số")
        self.codes["DH48"] = c.code
        return a
    once("DH46", "Một dòng yêu cầu YC24 (5.000) ba đơn: đơn này 3.000 nhập 1.000 nhận về 800; DH47 2.000 nhập 500 nhận "
         "về 500; DH48 1.000 đủ duyệt rồi Quản lý hủy", "SX_KD (thẻ Đơn liên kết)", three_orders)
    for key, case in (("DH47", "Đơn 2.000 của yêu cầu YC24 (nhập 500, nhận về 500)"),
                      ("DH48", "Đơn 1.000 của yêu cầu YC24, Quản lý hủy khi chưa nhận")):
        found = self.find_order(key)
        if found is not None:
            self.codes[key] = found.code
            self.add_row(found.code, case, "SX_QL")

    # T04 ý 3: mọi đơn của yêu cầu hủy khi chưa nhận thì yêu cầu về Đã duyệt chờ lên đơn.
    def all_cancelled():
        req("YC25", [("SXDEMO01", 10, 100, 2)], "đơn duy nhất bị hủy")
        order = self.order("DH49", 2, [(rl("YC25"), "SXDEMO01", 1000, 0, None)], "hủy khi chưa nhận", days_ago=2)[0]
        self.full_approve(order)
        self.manual(order, int(S.CANCELLED), "nơi gia công từ chối nhận đơn")
        return order
    once("DH49", "Đơn duy nhất của yêu cầu YC25 bị hủy khi chưa nhận: yêu cầu về Đã duyệt, chờ lên đơn", "SX_KD / SX_CV",
         all_cancelled)

    # T16: đơn hai dòng, Pháp lý đã duyệt, NVL và VTBB đã ghi phần của cả hai dòng; một bản đã tách.
    def dept_rows_two(key, split):
        def build():
            order = self.order(key, 1, [(None, "SXDEMO02", 480, 0, 24), (None, "SXDEMO04", 480, 0, 48)],
                               "hai dòng, bộ phận đã ghi phần từng dòng")[0]
            self.submit(order)
            self.approve_depts(order, ("PHAP_LY",))
            self.save_dept(order, "NVL", int(DeptCommonState.OK))
            self.save_dept(order, "VTBB", int(DeptCommonState.OK))
            if split:
                order_service.split_order(self.db, order, [self.lines(order)[1].id], None, self.user("SX_CV"))
                self.db.refresh(order)
            return order
        return build
    once("DH50", "Đơn hai dòng đang duyệt: Pháp lý đã duyệt, NVL và VTBB đã ghi phần của cả hai dòng (chưa duyệt)",
         "SX_NL / SX_VT", dept_rows_two("DH50", False))
    split_parent = once("DH51", "Như trên nhưng dòng thứ hai đã tách sang đơn mới", "SX_CV", dept_rows_two("DH51", True))
    if split_parent is not None:
        from app.modules.production.model import ProductionOrder

        for child in self.db.query(ProductionOrder).filter(ProductionOrder.split_from_id == split_parent.id).all():
            self.add_row(child.code, "Đơn tách ra từ DH51 (dòng B, xem phần bộ phận của dòng này sau khi tách)", "SX_CV")

    # T17, M5-05: đơn duyệt 6/7, chỉ còn QLSX.
    def six_of_seven():
        order = self.order("DH52", 1, [(None, "SXDEMO05", 600, 0, 60)], "duyệt sáu trên bảy")[0]
        self.submit(order)
        self.approve_depts(order, ("PHAP_LY", "NVL", "VTBB", "GIA_VON", "SU_CO", "QLDL"))
        return order
    once("DH52", "Đơn đang duyệt 6/7, chỉ còn Quản lý sản xuất", "SX_QL (Chờ tôi duyệt)", six_of_seven)

    # T18: đơn đặt tay đã có hàng nhận về (nút Đóng hiện).
    def manual_with_goods():
        order = sent("DH53", 3, [(None, "SXDEMO01", 100, 0, 100)], "đặt tay, đã có hàng nhận về", days_ago=5, sent_ago=4)
        self.manual(order, int(S.WIP), "đang sản xuất dở")
        take(order, self.lines(order)[0], 100, 100)
        return order
    once("DH53", "Đơn đặt tay Thành phẩm dở dang mà đã nhập 100, nhận về 100 (có nút Đóng)", "SX_CV / SX_QL",
         manual_with_goods)

    # T21, F2-06, F2-11: biên cảnh báo, đơn gửi trễ ở hai nơi, đơn Hủy và Hoàn thành không báo.
    def late_unsent(key, days):
        def build():
            order = self.order(key, 2, [(None, "SXDEMO03", 200, 0, 20)], f"đủ duyệt chưa gửi, ngày đơn lùi {days} ngày",
                               days_ago=days)[0]
            self.full_approve(order)
            return order
        return build
    once("DH54", "Cảnh báo biên: đủ duyệt chưa gửi, ngày đơn lùi 3 ngày (không báo)", "SX_CV", late_unsent("DH54", 3))
    once("DH55", "Cảnh báo biên: đủ duyệt chưa gửi, ngày đơn lùi 5 ngày (Lưu ý)", "SX_CV", late_unsent("DH55", 5))
    once("DH56", "Đơn đã gửi trễ 5 ngày (ngày gửi sau ngày đơn 5 ngày), nơi gia công thứ hai", "SX_CV",
         lambda: sent("DH56", 1, [(None, "SXDEMO02", 240, 0, 24)], "gửi trễ 5 ngày", days_ago=10, sent_ago=5))
    once("DH57", "Đơn đã gửi trễ 7 ngày, nơi gia công thứ ba", "SX_CV",
         lambda: sent("DH57", 2, [(None, "SXDEMO02", 240, 0, 24)], "gửi trễ 7 ngày", days_ago=12, sent_ago=5))

    def cancelled_late():
        order = self.order("DH58", 2, [(None, "SXDEMO04", 96, 0, 48)], "hủy khi chưa gửi, ngày đơn lùi 8 ngày",
                           days_ago=8)[0]
        self.full_approve(order)
        self.manual(order, int(S.CANCELLED), "khách hủy trước khi gửi")
        return order
    once("DH58", "Đơn Đã hủy chưa gửi, ngày đơn lùi 8 ngày: không báo trễ", "SX_QL", cancelled_late)

    def done_late():
        order = sent("DH59", 3, [(None, "SXDEMO01", 500, 0, 100)], "gửi trễ 7 ngày rồi hoàn thành", days_ago=20,
                     sent_ago=13)
        take(order, self.lines(order)[0], 500, 500, days=8)
        close(order, "nhận đủ")
        return order
    once("DH59", "Đơn Hoàn thành, ngày gửi trễ 7 ngày: không báo trễ", "SX_CV", done_late)

    # T27: hai đơn để bấm Đóng.
    def to_close(key, made, text):
        def build():
            order = sent(key, 0, [(None, "SXDEMO03", 1000, 20, 20)], text)
            take(order, self.lines(order)[0], made, made)
            return order
        return build
    once("DH60", "Đơn để bấm Đóng: đã nhận về đủ 1.000, chưa nhận mẫu 20", "SX_CV",
         to_close("DH60", 1000, "nhận về đủ, chưa nhận mẫu"))
    once("DH61", "Đơn để bấm Đóng khi nhận thiếu: đã nhận về 600 trên 1.000", "SX_CV",
         to_close("DH61", 600, "nhận về thiếu"))

    # T36, M7-08, M7-15: công nợ đúng số ca, hai nơi gia công thuế 0% và 8%.
    def payable_case(key, supplier, shared_invoice):
        def build():
            order = self.order(key, supplier, [(None, "SXDEMO01", 3000, 20, 100)],
                               f"công nợ, thuế {supplier.vat or 0}%", days_ago=12, who="SX_CV2")[0]
            line = self.lines(order)[0]
            payable_service.set_price(self.db, order, line, D("1000"), self.user("SX_CV2"))
            self.full_approve(order)
            self.dates(order, sent=11)
            inv = f"HD-DEMO-{key}"
            made = ([self.rcpt(1, 2000, 8, invoice_no=inv), self.rcpt(1, 1000, 7, invoice_no=inv)] if shared_invoice
                    else [self.rcpt(1, 3000, 8, invoice_no=inv)])
            self.receipts(order, line, create=made + [self.rcpt(2, 20, 7), self.rcpt(3, 60, 7)])
            home = 3000
            if shared_invoice:
                #  Bỏ lần nhập TRƯỚC khi nhận về: nhận về hết rồi thì Kho chặn hủy phiếu nhập (hàng đã chuyển đi).
                self.db.refresh(order)
                self._payment_request(order, tag=key, submit=True)
                second = self._receipt_ids(line)[1]
                out = self.receipts(order, line, cancel=[second])
                warned = [w for w in (out or {}).get("warnings", []) if w.get("code") == "payable_has_payment"]
                if not warned:
                    self.problems.append(f"Ca {key}: bỏ lần nhập đã đề nghị thanh toán mà không có cảnh báo giữ số")
                home = 2000
            self.receipts(order, line, create=[self.rcpt(4, home, 6)])
            self.receipts(order, line, create=[self.rcpt(5, 100, 5, note="trả lại 100 do móp")])
            return order
        return build
    _drop_stale_dh63(self)
    once("DH62", "Công nợ, nơi gia công thuế 0%: giá 1.000; nhập TP 3.000, mẫu 20, dư 60 (đã SX 3.080 trên 3.020), "
         "nhận về 3.000, trả hàng 100 (nhận về và trả hàng không sinh khoản)", "SX_CV2 (thẻ Công nợ)",
         payable_case("DH62", self.vat0, False))
    once("DH63", "Công nợ, nơi gia công thuế 8%: giá 1.000; hai lần nhập TP 2.000 và 1.000 chung một số hóa đơn, nằm "
         "trong một yêu cầu thanh toán đã gửi duyệt; mẫu 20, dư 60; bỏ lần nhập 1.000 đã đề nghị nên khoản giữ số và có "
         "cảnh báo; nhận về 2.000, trả hàng 100", "SX_CV2 (thẻ Công nợ)",
         payable_case("DH63", self.vat8, True))

    # T38 a, b: hai đơn hai dòng bị trả lại sau khi Pháp lý, NVL, VTBB đã duyệt.
    for key, why in (("DH64", "a"), ("DH65", "b")):
        def returned_two(key=key, why=why):
            order = self.order(key, 1, [(None, "SXDEMO02", 240, 0, 24), (None, "SXDEMO05", 120, 0, 60)],
                               f"hai dòng bị trả lại ({why})")[0]
            self.submit(order)
            self.approve_depts(order, ("PHAP_LY", "NVL", "VTBB"))
            self.send_back_dept(order, "GIA_VON", f"DEMO: giá vốn dòng 2 chưa khớp ({why})")
            return order
        once(key, f"Đơn hai dòng bị Giá vốn trả lại; Pháp lý, NVL, VTBB đã duyệt (ca T38 {why})", "SX_CV", returned_two)

    # T33, M11-06: một dòng nhận về hết, một dòng còn hàng ở kho nơi gia công.
    def leftover():
        order = sent("DH66", 0, [(None, "SXDEMO01", 500, 0, 100), (None, "SXDEMO03", 500, 0, 20)],
                     "một dòng nhận về hết, một dòng còn ở nơi gia công")
        first, second = self.lines(order)
        take(order, first, 500, 500)
        take(order, second, 500, 200)
        return order
    once("DH66", "Đơn hai dòng: dòng 1 đã nhận về hết (còn ở nơi gia công 0), dòng 2 còn 300 ở nơi gia công",
         "SX_CV (Danh sách hàng cần nhận)", leftover)

    # T40 (B1): đơn hủy khi đã nhận về một phần, dòng yêu cầu riêng nên thấy phần quay lại chờ lên đơn.
    def cancel_received():
        req("YC27", [("SXDEMO01", 50, 100, 0)], "nguồn đơn hủy khi đã nhận về")
        order = sent("DH67", 0, [(rl("YC27"), "SXDEMO01", 5000, 0, None)], "hủy khi đã nhận về 3.000")
        take(order, self.lines(order)[0], 3000, 3000)
        self.manual(order, int(S.CANCELLED), "khách dừng, phần đã nhận về giữ lại")
        return order
    once("DH67", "Đơn 5.000 hủy khi đã nhận về 3.000: yêu cầu YC27 còn chờ lên đơn 2.000", "SX_QL / SX_KD",
         cancel_received)

    # B2: đóng thiếu với dòng yêu cầu riêng; thêm bản mở lại.
    def closed_short(key, rk, reopen):
        def build():
            req(rk, [("SXDEMO03", 50, 20, 0)], "nguồn đơn đóng thiếu")
            order = sent(key, 0, [(rl(rk), "SXDEMO03", 1000, 0, None)], "đóng khi nhận về 800")
            take(order, self.lines(order)[0], 800, 800)
            close(order, "nơi gia công thiếu nguyên liệu")
            if reopen:
                order_service.reopen_order(self.db, order, self.user("SX_QL"))
                self.db.refresh(order)
            return order
        return build
    once("DH68", "Đơn đóng thiếu (nhận về 800 trên 1.000): yêu cầu YC28 còn chờ lên đơn 200", "SX_CV / SX_KD",
         closed_short("DH68", "YC28", False))
    once("DH70", "Đơn đóng thiếu rồi Quản lý mở lại: 200 lại tính là đã lên đơn", "SX_QL", closed_short("DH70", "YC30", True))

    # B3: đặt vượt và khác nơi Kinh doanh đề xuất, nguồn riêng.
    def over_own():
        req("YC29", [("SXDEMO01", 50, 100, 0)], "nguồn đơn đặt vượt")
        return self.order("DH69", 3, [(rl("YC29"), "SXDEMO01", 6000, 0, None)],
                          "đặt 6.000 trên 5.000, khác nơi đề xuất")[0]
    once("DH69", "Đơn đặt 6.000 trên dòng yêu cầu YC29 cần 5.000, nơi gia công khác nơi Kinh doanh đề xuất", "SX_CV",
         over_own)

    # F*: ngày rải sang tháng trước và năm trước, thương hiệu thứ hai.
    once_req("YC31", "Yêu cầu đã duyệt, ngày lập lùi 45 ngày, thương hiệu thứ hai (lọc ngày, lọc thương hiệu)", "SX_KD",
             lambda: req("YC31", [("SXDEMO02", 10, 24, None)], "ngày lùi 45 ngày", days_ago=45, brand_id=self.brand2_id))
    once_req("YC32", "Yêu cầu đã duyệt, ngày lập năm trước (lọc ngày ngoài khoảng)", "SX_KD",
             lambda: req("YC32", [("SXDEMO04", 5, 48, None)], "ngày năm trước", days_ago=400))
    once("DH71", "Đơn nháp ngày lùi 45 ngày (lọc theo ngày đơn)", "SX_CV",
         lambda: self.order("DH71", 1, [(rl("YC31"), "SXDEMO02", 240, 0, None)], "ngày lùi 45 ngày", days_ago=45)[0])

    from app.modules.payment_request.model import PaymentRequest

    for r in self.db.query(PaymentRequest).filter(PaymentRequest.note.like(f"%{TAG.format('DH63')}%")).all():
        self.add_row(r.code, "Yêu cầu thanh toán nguồn Gia công đã gửi duyệt, hai lần nhập chung hóa đơn của đơn DH63",
                     "SX_CV2 / Tài chính")


def round3_cases(self: Seeder) -> None:
    """Đợt 3: người Kinh doanh thứ hai cùng phòng A (Q02, Q24) và chứng từ của công ty 2 (Q16, Q28, Q29). Cần tài khoản
    SX_KD3, SX_KDC, SX_CVC, SX_QLC của gói dựng dev; thiếu thì ghi vào danh sách ca chưa dựng, không dừng."""
    from app.modules.employee.model import Employee

    once_req = partial(self.once, self.find_request)
    once = partial(self.once, self.find_order)
    missing = [c for c in ("SX_KD3", "SX_KDC", "SX_CVC", "SX_QLC") if not self.has_user(c)]
    if missing:
        self.notes.append(f"Đợt 3 (công ty 2, SX_KD3) chưa dựng: thiếu tài khoản {', '.join(missing)}; chạy "
                          "python -m app.seed_san_xuat_dev bản mới rồi chạy lại seed này")
        return
    once_req("YC40", "Yêu cầu nháp của SX_KD: SX_KD3 cùng phòng A thấy mà không sửa được", "SX_KD3",
             lambda: self.request("YC40", "SX_KD", [("SXDEMO02", 5, 24, None)], "nháp của SX_KD", submit=False))
    once_req("YC41", "Yêu cầu SX_KD3 đã gửi: SX_KD cùng phòng thấy, Trưởng phòng A duyệt", "SX_KD / SX_TPKD",
             lambda: self.request("YC41", "SX_KD3", [("SXDEMO03", 10, 20, None)], "SX_KD3 đã gửi"))

    company2 = self.db.query(Employee.company_id).filter(Employee.id == self.emp("SX_CVC")).scalar()
    if not company2 or company2 == COMPANY_ID:
        self.notes.append("Đợt 3: dev chỉ có một công ty, bỏ các ca công ty 2")
        return
    once_req("YC42", "Yêu cầu của công ty 2 (SX_KDC đã gửi): người công ty 1 không thấy; phòng KD công ty 2 chưa có "
             "trưởng phòng nên phiên duyệt kẹt", "SX_KDC / SX_CVC",
             lambda: self.request("YC42", "SX_KDC", [("SXDEMO01", 10, 100, None)], "công ty 2 đã gửi",
                                  company_id=company2))
    once("DH80", "Đơn nháp của công ty 2 (SX_CVC lập): SX_CV công ty 1 không thấy", "SX_CVC / SX_QLC",
         lambda: self.order("DH80", 1, [(None, "SXDEMO02", 240, 0, 24)], "công ty 2 nháp", who="SX_CVC",
                            company_id=company2)[0])

    def company2_sent():
        order = self.order("DH81", 1, [(None, "SXDEMO04", 96, 0, 48)], "công ty 2 đã gửi duyệt", who="SX_CVC",
                           company_id=company2)[0]
        self.submit(order, who="SX_CVC")
        return order
    once("DH81", "Đơn của công ty 2 đã gửi duyệt (không nhập kho: công ty 2 chưa có kho bật sổ)", "SX_CVC / SX_QLC",
         company2_sent)



def round4_cases(self: Seeder) -> None:
    """Đợt 4 (bản mẫu 2.6, danh-sach-bam-dev-ban-mau-2-6.md mục 4; A1 giao Agent 3 29/12): một dòng yêu cầu lên hai đơn ở hai
    nơi gia công; ngày dự kiến muộn, sớm, đúng hẹn so với ngày sẵn kho; công nợ ba phần; ngày đủ của hai khối khác ngày nơi
    gia công báo; đơn gom dòng của hai yêu cầu và một dòng ngoài yêu cầu. Ca duyệt nhãn, khảo sát, dự trù trên dòng đơn làm
    khi máy chủ có bốn ô (Agent 5)."""
    from app.modules.production import dept_service, order_service, payable_service
    from app.modules.production.schema import OrderDatesIn

    once = partial(self.once, self.find_order)

    def req(key, lines, text, **kw):
        found = self.find_request(key)
        if found is None:
            found = self.request(key, kw.pop("who", "SX_KD"), lines, text, **kw)
            if not self.approve_request(found):
                raise RuntimeError(f"yêu cầu {key} chưa duyệt được")
        self.codes[key] = found.code
        return found

    def rl(key, i=0):
        return self.req_lines(self.find_request(key))[i]

    # 1. Một dòng yêu cầu 5.000 lên hai đơn ở hai nơi gia công: đơn có ngày dự kiến, đơn chưa có.
    def two_processors_first():
        req("YC50", [("SXDEMO02", 100, 50, 0)], "một dòng lên hai đơn ở hai nơi gia công")
        order = self.order("DH90", 0, [(rl("YC50"), "SXDEMO02", 2000, 0, None)], "phần 2.000 ở nơi gia công 1", days_ago=10)[0]
        self.full_approve(order)
        self.dates(order, sent=5, expected=12)
        return order
    once("DH90", "Dòng YC50 lên hai đơn ở hai nơi gia công: đơn này có ngày dự kiến, đã duyệt nhãn (yêu cầu ghi 1/2 đơn có "
         "ngày, đã duyệt 1/2 đơn)", "SX_KD / SX_CV",
         two_processors_first)

    def two_processors_second():
        order = self.order("DH91", 1, [(rl("YC50"), "SXDEMO02", 3000, 0, None)], "phần 3.000 ở nơi gia công 2", days_ago=10)[0]
        self.full_approve(order)
        self.dates(order, sent=3)
        return order
    once("DH91", "Dòng YC50, đơn thứ hai ở nơi gia công khác, chưa có ngày dự kiến, chưa duyệt nhãn", "SX_KD / SX_CV",
         two_processors_second)

    # 2. Ba đơn so với ngày yêu cầu sẵn kho (dòng i của yêu cầu cần hàng hôm nay + 30 + 5i).
    def timing(key, i, shift, text):
        def build():
            req("YC51", [("SXDEMO01", 20, 100, 0), ("SXDEMO03", 20, 20, 0), ("SXDEMO04", 20, 48, 0)],
                "ba dòng, ba đơn muộn, sớm, đúng hẹn")
            line = rl("YC51", i)
            code = ("SXDEMO01", "SXDEMO03", "SXDEMO04")[i]
            order = self.order(key, 0, [(line, code, float(line.qty), 0, None)], text, days_ago=10)[0]
            self.full_approve(order)
            need = (line.need_date - self.today).days
            self.dates(order, sent=2, expected=need + shift)
            return order
        return build
    once("DH92", "Ngày dự kiến MUỘN 4 ngày so với ngày yêu cầu sẵn kho", "SX_KD / SX_CV",
         timing("DH92", 0, 4, "dự kiến muộn 4 ngày"))
    once("DH93", "Ngày dự kiến SỚM 5 ngày so với ngày yêu cầu sẵn kho", "SX_KD / SX_CV",
         timing("DH93", 1, -5, "dự kiến sớm 5 ngày"))
    once("DH94", "Ngày dự kiến ĐÚNG ngày yêu cầu sẵn kho", "SX_KD / SX_CV", timing("DH94", 2, 0, "dự kiến đúng hẹn"))

    # 3. Công nợ ba phần: một yêu cầu thanh toán đã chi, một chờ duyệt, phần còn lại chưa đề nghị.
    def three_parts():
        req("YC52", [("SXDEMO01", 30, 100, 0)], "nguồn đơn công nợ ba phần")
        order = self.order("DH95", 0, [(rl("YC52"), "SXDEMO01", 3000, 0, None)], "công nợ ba phần", who="SX_CV2",
                           days_ago=10)[0]
        line = self.lines(order)[0]
        payable_service.set_price(self.db, order, line, D("1000"), self.user("SX_CV2"))
        self.full_approve(order)
        self.dates(order, sent=6)
        self.receipts(order, self.lines(order)[0],
                      create=[self.rcpt(1, 1000, 4, invoice_no="HD-DEMO-95A"), self.rcpt(1, 1000, 3, invoice_no="HD-DEMO-95B"),
                              self.rcpt(1, 1000, 2, invoice_no="HD-DEMO-95C")])
        self.db.refresh(order)
        self._pay_one(order, "HD-DEMO-95A", "TT95A", ("submitted", "approved", "paid"))
        self._pay_one(order, "HD-DEMO-95B", "TT95B", ("submitted",))
        return order
    once("DH95", "Công nợ ba phần: HD-DEMO-95A đã chi, HD-DEMO-95B đang chờ duyệt, HD-DEMO-95C chưa đề nghị",
         "SX_CV2 (thẻ Công nợ)", three_parts)

    # 4. Ngày đủ hai khối khác ngày nơi gia công báo; sửa ngày đủ Vật tư bao bì sau khi khối đã duyệt (L16).
    def ready_dates():
        req("YC53", [("SXDEMO03", 10, 20, 0)], "nguồn đơn ngày đủ hai khối")
        order = self.order("DH96", 0, [(rl("YC53"), "SXDEMO03", 200, 0, None)], "ngày đủ hai khối khác ngày NCC báo",
                           days_ago=10)[0]
        self.full_approve(order)
        line = self.lines(order)[0]
        dept_service.save_ready_dates(self.db, order, self._dept("VTBB"),
                                      [{"order_line_id": line.id,
                                        "ready_date_internal": (self.today + timedelta(days=10)).isoformat(),
                                        "ready_date_tax": (self.today + timedelta(days=11)).isoformat()}],
                                      self.user("SX_VT"))
        self.db.refresh(order)
        order_service.patch_dates(self.db, order, OrderDatesIn(sent_date=self.today - timedelta(days=4),
                                                               material_ready_date=self.today + timedelta(days=14)),
                                  self.user("SX_CV"))
        self.db.refresh(order)
        return order
    once("DH96", "Ngày đủ NVL theo hai khối (muộn nhất: hôm nay + 10, Vật tư bao bì sửa sau khi duyệt) khác ngày nơi "
         "gia công báo đủ NVL (hôm nay + 14)", "SX_CV / SX_VT", ready_dates)

    # 6. Một đơn gom dòng của hai yêu cầu và một dòng ngoài yêu cầu.
    def merged():
        req("YC54", [("SXDEMO04", 10, 48, 0)], "nguồn gom thứ nhất")
        req("YC55", [("SXDEMO02", 10, 24, 0)], "nguồn gom thứ hai")
        return self.order("DH97", 0, [(rl("YC54"), "SXDEMO04", 480, 0, None), (rl("YC55"), "SXDEMO02", 240, 0, None),
                                      (None, "SXDEMO05", 120, 0, 24)], "gom hai yêu cầu và một dòng ngoài yêu cầu")[0]
    once("DH97", "Đơn gom dòng của YC54, YC55 và một dòng ngoài yêu cầu", "SX_CV", merged)
    #  Ca 1 phần hai và ca 5 (bốn ô trên dòng đơn, hợp đồng 0.9 của Agent 5): ghi qua đúng đường riêng `line_checks.set_checks`.
    #  Chạy lại thì không đổi gì (ô đã đúng giá trị). Đơn chưa dựng được ở trên thì bỏ qua.
    self._checks("DH90", {"label_approval": 1})                       # 1/2 đơn đã duyệt nhãn (DH91 chưa)
    self._checks("DH97", {"label_approval": 1, "packaging_survey": 1, "label_plan_ref": "DTN-DEMO-97",
                          "semi_plan_ref": "DTB-DEMO-97"})
    self.add_row(self.codes.get("DH97", "DH97"), "Bốn ô trên dòng 1 của DH97: đã duyệt nhãn, đã khảo sát, mã dự trù nhãn "
                 "DTN-DEMO-97, mã dự trù BTP DTB-DEMO-97; dòng 2, 3 chưa ghi", "SX_CV / SX_VT / SX_KD")
    from app.modules.payment_request.model import PaymentRequest

    for tag, text in (("TT95A", "đã chi"), ("TT95B", "chờ duyệt")):
        for r in self.db.query(PaymentRequest).filter(PaymentRequest.note.like(f"%{TAG.format(tag)}%")).all():
            self.add_row(r.code, f"Yêu cầu thanh toán gia công của đơn DH95, {text}", "SX_CV2 / Tài chính")


def _checks(self: Seeder, key: str, values: dict) -> None:
    """Ghi bốn ô nhãn của dòng đầu đơn mang thẻ `key` bằng Chuyên viên (quyền ghi đơn)."""
    from app.modules.production import line_checks

    order = self.find_order(key)
    if order is None:
        return
    line = self.lines(order)[0]
    if all(getattr(line, name) == value for name, value in values.items()):
        return
    try:
        line_checks.set_checks(self.db, order, line, values, self.user("SX_CV"), writer=True)
    except Exception as exc:   # noqa: BLE001 — ghi lại để xem, không chặn các ca khác
        self.db.rollback()
        self.problems.append(f"Bốn ô nhãn của {order.code}: {exc}")


#  Giờ lập của chứng từ mẫu theo giờ làm việc Việt Nam (UTC+7), lưu UTC như cột `created_at`.
REQUEST_CLOCK = (8, 15)
ORDER_CLOCK = (9, 15)


def _utc_at(day, clock: tuple[int, int]):
    from datetime import datetime, time

    return datetime.combine(day, time(*clock)) - timedelta(hours=7)


def align_times(self: Seeder) -> None:
    """A1 29/12: giờ lập (`created_at`) của chứng từ mẫu khớp ngày lập (`request_date`, `order_date`), không phải giờ chạy seed;
    việc làm ngay lúc lập (gửi duyệt, duyệt từng bước, lịch sử, nhật ký trạng thái) dời về cùng ngày, nối tiếp nhau mỗi bước
    một phút, đúng thứ tự cũ. Việc làm sau (ghi ngày gửi, lần nhập, đơn giá...) giữ giờ chạy, vốn đã sau ngày lập.

    CHỈ đụng chứng từ mang thẻ `[SXMAU:...]`; chạy lại ra đúng kết quả cũ (thứ tự giữ nguyên nên số phút không đổi), và sửa luôn
    chứng từ mẫu nạp ở bản trước."""
    from app.modules.approval.instance_model import ApprovalAction, ApprovalInstance, ApprovalTask
    from app.modules.audit.model import AuditLog
    from app.modules.production.model import ProductionOrder, ProductionRequest, ProductionStatusLog

    db = self.db
    like = "%[SXMAU:%"
    docs = [("production_request", r, r.request_date, REQUEST_CLOCK)
            for r in db.query(ProductionRequest).filter(ProductionRequest.note.like(like))]
    docs += [("production_order", o, o.order_date, ORDER_CLOCK)
             for o in db.query(ProductionOrder).filter(ProductionOrder.note.like(like))]
    for entity, doc, day, clock in docs:
        if day is None:
            continue
        base = _utc_at(day, clock)
        #  Ô giờ của các việc thuộc chứng từ: (giờ đang ghi, khóa phụ để giữ thứ tự, đối tượng, tên cột).
        slots: list[tuple] = []
        approval_times = []
        instances = db.query(ApprovalInstance).filter(ApprovalInstance.entity == entity,
                                                      ApprovalInstance.entity_id == doc.id).all()
        inst_ids = [i.id for i in instances]
        for inst in instances:
            for col in ("created_at", "started_at", "finished_at"):
                slots.append((getattr(inst, col), 0, inst, col))
                approval_times.append(getattr(inst, col))
        for task in db.query(ApprovalTask).filter(ApprovalTask.instance_id.in_(inst_ids or [0])):
            for col in ("created_at", "decided_at"):
                slots.append((getattr(task, col), 1, task, col))
                approval_times.append(getattr(task, col))
        for action in db.query(ApprovalAction).filter(ApprovalAction.instance_id.in_(inst_ids or [0])):
            slots.append((action.created_at, 2, action, "created_at"))
            approval_times.append(action.created_at)
        slots.append((doc.approved_at, 3, doc, "approved_at"))
        approval_times.append(doc.approved_at)
        audits = db.query(AuditLog).filter(AuditLog.entity == entity, AuditLog.entity_id == doc.id).all()
        slots += [(a.created_at, 4, a, "created_at") for a in audits]
        if entity == "production_order":
            slots += [(log.created_at, 5, log, "created_at")
                      for log in db.query(ProductionStatusLog).filter(ProductionStatusLog.order_id == doc.id)]
        times = [slot[0] for slot in slots if slot[0] is not None]
        if times and min(times) < base:
            #  Chứng từ lập HÔM NAY mà seed chạy trước giờ lập dự định (sáng sớm, rà Agent 5): đã có việc trước 09:15. Giờ chạy
            #  vốn cùng ngày lập và đúng thứ tự, nên chỉ giữ giờ lập không sau việc đầu tiên, không dời gì.
            doc.created_at = min(doc.created_at or min(times), min(times))
            continue
        doc.created_at = base
        known = [t for t in approval_times if t is not None]
        creates = [a.created_at for a in audits if a.action == "create" and a.created_at is not None]
        cutoff = max(known) if known else (min(creates) if creates else None)
        if cutoff is None:
            continue
        early = sorted((s for s in slots if s[0] is not None and s[0] <= cutoff),
                       key=lambda s: (s[0], s[1], getattr(s[2], "id", 0) or 0, s[3]))
        for i, (_value, _rank, obj, col) in enumerate(early, start=1):
            setattr(obj, col, base + timedelta(minutes=i))
    db.commit()


def _pay_one(self: Seeder, order, invoice_no: str, tag: str, steps: tuple[str, ...]) -> None:
    """Một yêu cầu thanh toán cho đúng khoản của một số hóa đơn, rồi đi qua các bước `steps` (gửi, duyệt, chi)."""
    from app.modules.payable.model import Payable
    from app.modules.payment_request import service as pr_service
    from app.modules.payment_request.schema import LineIn, PRequestCreate
    from app.modules.production import payable_service

    data = payable_service.prefill(self.db, order)
    payable = (self.db.query(Payable).filter(Payable.id.in_(data["payable_ids"] or [0]),
                                             Payable.invoice_no == invoice_no).first())
    if payable is None:
        raise RuntimeError(f"đơn {order.code}: không có khoản chưa đề nghị của hóa đơn {invoice_no}")
    body = PRequestCreate(request_date=self.today.isoformat(), note=self.note(tag, "yêu cầu thanh toán gia công"),
                          supplier_code=data["supplier_code"], company_id=data["company_id"], source_type="production",
                          lines=[LineIn(payable_id=payable.id, po_code=payable.po_code or "", invoice_no=invoice_no,
                                        amount=float(payable.total or 0))])
    created = pr_service.create_requests(self.db, body, self.user("SX_CV2").id)
    self.db.commit()
    for step in steps:
        for item in created:
            pr_service.set_status(self.db, item.id, step, self.user("SX_CV2").id)
        self.db.commit()


def _drop_stale_dh63(self: Seeder) -> None:
    """Ca DH63 nạp bằng bản trước 8545df924 (dev lượt bảy): bỏ lần nhập đã đề nghị thanh toán thì khoản bị xóa. Nhận ra
    bằng lần nhập thành phẩm đã bỏ mà không còn khoản phải trả; gặp thì đổi thẻ sang SXMAU-LOI để lần này dựng lại ca."""
    from app.modules.payable.model import Payable
    from app.modules.production.model import ProductionReceipt

    order = self.find_order("DH63")
    if order is None:
        return
    gone = [r.id for r in self.db.query(ProductionReceipt).filter(
        ProductionReceipt.order_id == order.id, ProductionReceipt.kind == 1, ProductionReceipt.is_cancelled.is_(True))
        if not self.db.query(Payable.id).filter(Payable.ref_id == r.id, Payable.source_type == "production").first()]
    if gone:
        self.notes.append("Ca DH63 bản cũ (khoản bị xóa khi bỏ lần nhập) đã đổi thẻ SXMAU-LOI và dựng lại"
                          + self._retag_broken("DH63"))

def _payment_request(self: Seeder, order, tag: str = "TT31", submit: bool = False) -> None:
    from app.modules.payment_request import service as pr_service
    from app.modules.payment_request.schema import LineIn, PRequestCreate
    from app.modules.production import payable_service

    data = payable_service.prefill(self.db, order)
    if not data["payable_ids"]:
        self.problems.append(f"Đơn {order.code}: chưa có khoản phải trả để lập yêu cầu thanh toán")
        return
    from app.modules.payable.model import Payable

    payables = self.db.query(Payable).filter(Payable.id.in_(data["payable_ids"])).all()
    if submit:   # gửi duyệt đòi mỗi dòng có số hóa đơn: chỉ đề nghị các khoản đã có hóa đơn
        payables = [p for p in payables if p.invoice_no]
    body = PRequestCreate(request_date=self.today.isoformat(), note=self.note(tag, "yêu cầu thanh toán gia công"),
                          supplier_code=data["supplier_code"], company_id=data["company_id"], source_type="production",
                          lines=[LineIn(payable_id=p.id, po_code=p.po_code or "", amount=float(p.total or 0))
                                 for p in payables])
    created = pr_service.create_requests(self.db, body, self.user("SX_CV2").id)
    self.db.commit()
    if submit:
        for req in created:
            pr_service.set_status(self.db, req.id, "submitted", self.user("SX_CV2").id)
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
Seeder.round2_cases = round2_cases
Seeder.round3_cases = round3_cases
Seeder.round4_cases = round4_cases
Seeder._pay_one = _pay_one
Seeder._checks = _checks
Seeder.align_times = align_times
Seeder._receipt_ids = _receipt_ids


def table_markdown(seeder: Seeder) -> str:
    import re

    def code_of(key: str) -> str:
        if key not in seeder.codes:   # ca dựng ở lượt trước: tìm lại theo thẻ
            doc = seeder.find_request(key) if key.startswith("YC") else seeder.find_order(key)
            seeder.codes[key] = doc.code if doc is not None else key
        return seeder.codes[key]

    def codes(text: str) -> str:
        return re.sub(r"\b(?:YC|DHT|DH)\d+\b", lambda m: code_of(m.group(0)), text)

    out = ["| Số chứng từ | Ca minh họa | Tài khoản nên mở |", "|---|---|---|"]
    for code, case, who, extra in seeder.rows:
        out.append(f"| {code} | {codes(case)}{(' — ' + codes(extra)) if extra else ''} | {codes(who)} |")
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
    for note in seeder.notes:
        print(f"Ghi chú: {note}")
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

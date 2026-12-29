"""DỮ LIỆU THỬ NHIỀU CA cho màn Lô hàng đợt 1 (A1 giao Agent 5, 29/12/2026). CHỈ LOCAL / DEV.

Bảng ca D1 tới D12 ở `doc/erp/kho/plans/261229-man-lo-hang-dot-1/phieu-kiem.md` mục 3. Chạy SAU seed tài khoản Kho
(`python -m app.seed_tai_khoan_kho`, có sẵn trong `python -m app.seed` khi bật tài khoản demo):

    docker exec <container api> python -m app.seed_lo_hang_mau [--ghi-bang <đường dẫn .md>]

Luật:
- Hàng vào, ra, chuyển ngăn đi qua ĐÚNG hàm nghiệp vụ của API: lập phiếu `doc_service.create_doc`, xác nhận
  `posting_service.post_stock_doc`; lô sinh từ ô số lô trên dòng phiếu (`lot_no`, nơi làm ra theo nhà cung cấp trên phiếu), đánh
  dấu không dùng được bằng đúng hàm của `PATCH /lots/{id}`. Không chèn thẳng bảng tồn, sổ, lô.
- Mọi thứ của bộ này mang mã LHDEMO (mã hàng, nhà cung cấp, kho vật lý) và lô bắt đầu bằng `LHD-` (trừ hai lô D12 phải đúng
  `L-0512`, `L0512`); phiếu ghi chú `DEMO ... [LHMAU:<mã ca>]`. Chạy lại: phiếu đã có thẻ thì BỎ QUA, không nhân đôi.
  Không đụng dữ liệu DEMO cũ của Kho (DEGO...) và Sản xuất (SXDEMO...).
- Hai kho vật lý DEMO: LHDEMOA (KHO_TK được giao, có ngăn Chờ hủy và Giữ hộ) và LHDEMOB (KHO_TK không được giao), để kiểm phạm vi.
- Hạn dùng, ngày sản xuất tính theo NGÀY CHẠY: ca sắp hết hạn, đã hết hạn luôn đúng. Riêng các ngày đó chỉ đặt lúc tạo lô; chạy
  lại hôm khác thì lô cũ giữ ngày cũ (xem bảng tra *số ngày còn* ngay lúc chạy).
- Từ chối khi `APP_ENV` là prod. Tên chung, không tên khách, không giá thật, không tên người thật.

Cuối cùng đọc lại bằng chính dịch vụ của màn (`lot_list_service`) theo KHO_QL và KHO_TK, in BẢNG TRA (số lô, tồn, kho, bốn ô
số) và ghi ra tệp khi có `--ghi-bang <đường dẫn>`.
"""
from __future__ import annotations

import sys
from datetime import timedelta
from decimal import Decimal

from app.core.config import settings

BLOCKED_ENVS = ("prod", "production")
TAG = "[LHMAU:{}]"
D = Decimal

PRODUCTS = [
    ("LHDEMO01", "Serum DEMO lô hàng"),           # D1, D3, D4, D5, D6, D10, D12 (cả hai lô)
    ("LHDEMO02", "Kem DEMO mười hai lô"),         # D2
    ("LHDEMO03", "Máy DEMO có seri"),             # D7
    ("LHDEMO04", "Nước DEMO nhiều phiếu"),        # D8, D9
    ("LHDEMO05", "Tinh dầu DEMO trùng số lô"),    # D11, D12 (chỉ L-0512)
]
SUPPLIERS = [("LHDEMO-NCC1", "Nơi làm ra DEMO 1"), ("LHDEMO-NCC2", "Nơi làm ra DEMO 2")]
#  Ca của phiếu kiểm mỗi lô minh họa (cột Ca của bảng tra).
CASE_OF = {"LHD-HAI-KHO": "D1", "LHD-HET-HAN": "D3", "LHD-SAP-HET": "D3", "LHD-KHONG-HAN": "D3", "LHD-KHONG-DUNG": "D4",
           "LHD-HET-HANG": "D5", "LHD-TRUNG": "D6", "LHD-SERI": "D7", "LHD-NHIEU-PHIEU": "D8, D9", "LHD-CO-HUY": "D10",
           "LHD-CHI-HUY-GIU": "D10", "LHD-NOI-KHAC": "D11", "LHD-KHONG-NOI": "D11", "LHD-TRUNG-TRONG": "D11", "L-0512": "D12", "L0512": "D12"}


class Seeder:
    def __init__(self, db):
        from app.core.vn_time import vn_today

        self.db = db
        self.today = vn_today()
        self.problems: list[str] = []
        self.done: list[str] = []
        self.skipped: list[str] = []
        self.key, self.step, self.created = "", 0, 0    # ca đang dựng, số thứ tự phiếu trong ca, số phiếu mới của ca

    # ── hạ tầng ────────────────────────────────────────────────────────────────────────────────────────────────
    def user(self, code: str):
        from app.modules.user.model import User

        user = self.db.query(User).filter(User.email == f"{code.lower()}@dego.test").first()
        if user is None:
            raise SystemExit(f"Thiếu tài khoản {code}: chạy python -m app.seed_tai_khoan_kho trước")
        return user

    def setup(self) -> None:
        from app.modules.employee.model import Employee
        from app.modules.product.model import ProductBrand
        from app.modules.stock.model import StockReason
        from app.modules.stock.reason_seed import ensure_stock_reasons

        db = self.db
        self.manager, self.keeper = self.user("KHO_QL"), self.user("KHO_TK")
        self.company_id = db.query(Employee.company_id).filter(Employee.id == self.manager.employee_id).scalar()
        if not self.company_id:
            raise SystemExit("KHO_QL chưa có công ty trên hồ sơ nhân sự")
        ensure_stock_reasons(db)
        self.reasons = {r.code: r.id for r in db.query(StockReason).all()}
        #  Một thương hiệu cố định cho mọi dòng: phiếu nhập để trống thì máy tự điền, phiếu xuất thì không, hai bên phải khớp.
        brands = db.query(ProductBrand).filter(ProductBrand.is_active.is_(True)).order_by(ProductBrand.id).all()
        brand = next((b for b in brands if b.default_company_id == self.company_id), brands[0] if brands else None)
        self.brand_id = brand.id if brand is not None else None
        self.products = self._products()
        self.suppliers = self._suppliers()
        self.site_a, self.subs_a = self._site("LHDEMOA", "Kho DEMO lô hàng A (thủ kho được giao)", with_held=True)
        self.site_b, self.subs_b = self._site("LHDEMOB", "Kho DEMO lô hàng B (thủ kho không được giao)")
        self._assign_keeper()
        db.commit()

    def _products(self) -> dict:
        from app.core.product_codes import ItemRole
        from app.modules.catalog.model import Unit
        from app.modules.product.model import Product

        unit = None
        for name in ("Chai", "Hộp", "Cái"):
            unit = self.db.query(Unit).filter(Unit.name == name, Unit.is_active.is_(True)).first()
            if unit is not None:
                break
        out = {}
        for code, name in PRODUCTS:
            product = self.db.query(Product).filter(Product.code == code).first()
            if product is None:
                product = Product(code=code, name=name, item_role=int(ItemRole.FINISHED), item_group="Thành phẩm",
                                  stock_unit_id=unit.id if unit else None, unit=unit.name if unit else "", is_active=True,
                                  created_by=self.manager.id, updated_by=self.manager.id)
                self.db.add(product)
                self.db.flush()
            out[code] = product
        return out

    def _suppliers(self) -> dict:
        from app.modules.supplier.model import Supplier

        out = {}
        for code, name in SUPPLIERS:
            supplier = self.db.query(Supplier).filter(Supplier.code == code).first()
            if supplier is None:
                supplier = Supplier(code=code, name=name, is_active=True, created_by=self.manager.id,
                                    updated_by=self.manager.id)
                self.db.add(supplier)
                self.db.flush()
            out[code] = supplier
        return out

    def _site(self, code: str, name: str, *, with_held: bool = False):
        from app.core.stock_codes import SubWarehouseKind, WarehouseType
        from app.modules.catalog.model import Warehouse
        from app.modules.stock import warehouse_admin

        site = self.db.query(Warehouse).filter(Warehouse.code == code).first()
        if site is None:
            subs = [{"code": "", "name": "Dùng được", "sub_kind": int(SubWarehouseKind.USABLE)},
                    {"code": "", "name": "Lỗi", "sub_kind": int(SubWarehouseKind.DEFECT)},
                    {"code": "", "name": "Chờ hủy", "sub_kind": int(SubWarehouseKind.SCRAP)}]
            if with_held:
                subs.append({"code": "", "name": "Giữ hộ", "sub_kind": int(SubWarehouseKind.HELD)})
            site = warehouse_admin.create_site(self.db, {"code": code, "name": name, "company_id": self.company_id,
                                                         "warehouse_type": int(WarehouseType.COMPANY), "subs": subs},
                                               self.manager.id)
        kinds = {int(w.sub_kind or 0): w for w in self.db.query(Warehouse).filter(Warehouse.parent_id == site.id)}
        return site, kinds

    def _assign_keeper(self) -> None:
        from app.core.auth import perm_cache_clear
        from app.modules.catalog.keeper_service import add_keeper
        from app.modules.catalog.model import WarehouseKeeper

        exists = (self.db.query(WarehouseKeeper.id)
                  .filter(WarehouseKeeper.warehouse_id == self.site_a.id, WarehouseKeeper.user_id == self.keeper.id).first())
        if exists is None:
            add_keeper(self.db, self.site_a, self.keeper.id, self.company_id, "DEMO lô hàng", self.manager.id)
            perm_cache_clear(self.keeper.id)

    def usable(self, site: str):
        from app.core.stock_codes import SubWarehouseKind

        return (self.subs_a if site == "A" else self.subs_b)[int(SubWarehouseKind.USABLE)]

    def sub(self, site: str, kind):
        return (self.subs_a if site == "A" else self.subs_b)[int(kind)]

    # ── phiếu ─────────────────────────────────────────────────────────────────────────────────────────────────
    def tagged(self, tag: str):
        from app.modules.stock.model import StockDoc

        return self.db.query(StockDoc).filter(StockDoc.note.like(f"%{TAG.format(tag)}%")).first()

    def doc(self, key: str, doc_type: int, reason: str, warehouse, lines: list[dict], *, text: str, days_ago: int = 0,
            partner=None, to_warehouse=None, maker=None):
        """Lập và xác nhận một phiếu. Mỗi phiếu mang thẻ riêng `<ca>.<thứ tự>`: chạy lại thì phiếu đã có được bỏ qua, ca hỏng
        giữa chừng chạy lại chỉ làm tiếp phần còn thiếu."""
        from app.modules.stock import doc_service, posting_service
        from app.modules.stock.schema import StockDocCreate

        self.step += 1
        tag = f"{self.key}.{self.step}"
        found = self.tagged(tag)
        if found is not None:
            return found

        full = [{"brand_id": self.brand_id, **line} for line in lines]
        body = {"doc_type": doc_type, "company_id": self.company_id, "warehouse_id": warehouse.id,
                "reason_id": self.reasons[reason], "doc_date": self.today - timedelta(days=days_ago),
                "partner_id": partner.id if partner is not None else None,
                "to_warehouse_id": to_warehouse.id if to_warehouse is not None else None,
                "note": f"DEMO {text} {TAG.format(tag)}"[:500], "lines": full}
        maker = maker or self.keeper
        created = doc_service.create_doc(self.db, StockDocCreate(**body).model_dump(), maker.id)
        self.db.commit()
        checker = self.manager if maker.id != self.manager.id else self.keeper
        result = posting_service.post_stock_doc(self.db, created.id, checker.id, acknowledged=True)
        if not result.posted:
            self.db.rollback()
            raise RuntimeError(f"{key}: không xác nhận được: " + "; ".join(e.message for e in result.errors))
        self.db.commit()
        self.created += 1
        return created

    def receive(self, key: str, product: str, lot_no: str | None, qty, *, site: str = "A", supplier: str | None = None,
                exp_days: int | None = None, mfg_days: int | None = None, days_ago: int = 0, sub=None, owner=None,
                serials: list[str] | None = None, text: str = "", create_new: bool = False):
        line = {"product_id": self.products[product].id, "qty": str(qty), "unit_cost": "1000"}
        if lot_no is not None:
            line["lot_no"] = lot_no
            if exp_days is not None:
                line["lot_exp_date"] = self.today + timedelta(days=exp_days)
            if mfg_days is not None:
                line["lot_mfg_date"] = self.today - timedelta(days=mfg_days)
        if owner is not None:
            line.update(owner_type=2, owner_id=owner.id)
        if serials:
            line["serial_nos"] = serials
        if create_new:
            line["lot_create_new"] = True                  # chọn *Tạo lô mới cho nơi này* ở hộp hỏi trùng số lô
        warehouse = sub if sub is not None else self.usable(site)
        return self.doc(key, 1, "NHAP_KHAC", warehouse, [line], text=text or f"nhập {product} lô {lot_no or 'không ghi'}",
                        days_ago=days_ago, partner=self.suppliers[supplier] if supplier else None)

    def lot(self, product: str, lot_no: str, supplier: str | None = None):
        from app.modules.stock.model import StockLot

        query = self.db.query(StockLot).filter(StockLot.product_id == self.products[product].id, StockLot.lot_no == lot_no)
        sid = self.suppliers[supplier].id if supplier else None
        query = query.filter(StockLot.supplier_id == sid) if sid else query.filter(StockLot.supplier_id.is_(None))
        return query.first()

    def issue(self, key: str, product: str, lot_no: str, qty, *, site: str = "A", supplier: str | None = None,
              days_ago: int = 0, text: str = ""):
        line = {"product_id": self.products[product].id, "qty": str(qty), "lot_id": self.lot(product, lot_no, supplier).id}
        return self.doc(key, 2, "XUAT_KHAC", self.usable(site), [line], text=text or f"xuất {product} lô {lot_no}",
                        days_ago=days_ago)

    def to_scrap(self, key: str, product: str, lot_no: str, qty, *, site: str = "A", days_ago: int = 0):
        from app.core.stock_codes import SubWarehouseKind

        line = {"product_id": self.products[product].id, "qty": str(qty), "lot_id": self.lot(product, lot_no).id}
        return self.doc(key, 3, "CHUYEN_HUY", self.usable(site), [line], text=f"chuyển chờ hủy lô {lot_no}",
                        days_ago=days_ago, to_warehouse=self.sub(site, SubWarehouseKind.SCRAP))

    def mark_unusable(self, product: str, lot_no: str) -> None:
        from app.modules.stock.lot_controller import LotPatchIn, update_lot

        lot = self.lot(product, lot_no)
        if lot is not None and lot.is_usable:
            update_lot(lot.id, LotPatchIn(is_usable=False, note="DEMO: mẫu thử không đạt"), self.db, self.manager)

    # ── các ca ────────────────────────────────────────────────────────────────────────────────────────────────
    def case(self, key: str, title: str, build) -> None:
        self.key, self.step, self.created = key, 0, 0
        try:
            build()
            (self.done if self.created else self.skipped).append(f"{key} {title}")
        except Exception as exc:  # noqa: BLE001 — một ca hỏng không chặn các ca khác, báo ở cuối
            self.db.rollback()
            self.problems.append(f"{key} {title}: {exc}")

    def run(self) -> None:
        from app.core.stock_codes import SubWarehouseKind

        self.setup()
        p1 = "LHDEMO01"

        def d1():
            self.receive("D1", p1, "LHD-HAI-KHO", 60, exp_days=200, mfg_days=100, days_ago=20, text="lô ở hai kho, phần kho A")
            self.receive("D1", p1, "LHD-HAI-KHO", 40, site="B", days_ago=18, text="lô ở hai kho, phần kho B")
        self.case("D1", "một lô ở hai kho", d1)

        self.case("D2", "một mã có mười hai lô", lambda: [
            self.receive("D2", "LHDEMO02", f"LHD-12-{i:02d}", 3 + i, exp_days=40 + 10 * i, mfg_days=200 - 10 * i,
                         days_ago=30 - i) for i in range(1, 13)])

        def d3():
            self.receive("D3", p1, "LHD-HET-HAN", 15, exp_days=-10, mfg_days=400, days_ago=60, text="lô đã hết hạn")
            self.receive("D3", p1, "LHD-SAP-HET", 25, exp_days=12, mfg_days=350, days_ago=50, text="lô sắp hết hạn")
            self.receive("D3", p1, "LHD-KHONG-HAN", 30, site="B", days_ago=40, text="lô chưa ghi hạn")
        self.case("D3", "hết hạn, sắp hết hạn, chưa ghi hạn", d3)

        def d4():
            self.receive("D4", p1, "LHD-KHONG-DUNG", 10, exp_days=300, mfg_days=30, days_ago=15, text="lô không dùng được")
            self.mark_unusable(p1, "LHD-KHONG-DUNG")
        self.case("D4", "lô không dùng được", d4)

        def d5():
            self.receive("D5", p1, "LHD-HET-HANG", 20, exp_days=250, days_ago=25, text="lô sẽ xuất hết")
            self.issue("D5", p1, "LHD-HET-HANG", 20, days_ago=5, text="xuất hết lô")
        self.case("D5", "lô hết hàng", d5)

        def d6():
            self.receive("D6", p1, "LHD-TRUNG", 12, supplier="LHDEMO-NCC1", exp_days=180, days_ago=22,
                         text="số lô trùng, nơi làm ra 1")
            self.receive("D6", p1, "LHD-TRUNG", 8, site="B", supplier="LHDEMO-NCC2", exp_days=210, days_ago=21,
                         text="số lô trùng, nơi làm ra 2", create_new=True)
        self.case("D6", "hai nơi làm ra trùng một số lô", d6)

        self.case("D7", "lô có seri", lambda: self.receive(
            "D7", "LHDEMO03", "LHD-SERI", 5, exp_days=720, days_ago=12, serials=[f"LHDSR{i:04d}" for i in range(1, 6)],
            text="lô có năm số seri"))

        def d8_d9():
            p4 = "LHDEMO04"
            self.receive("D8", p4, None, 7, days_ago=70, text="phần tồn chưa ghi lô")
            self.receive("D9", p4, "LHD-NHIEU-PHIEU", 50, exp_days=400, days_ago=66, text="nhập đầu, lô nhiều phiếu")
            for i in range(32):
                if i % 2 == 0:
                    self.receive("D9", p4, "LHD-NHIEU-PHIEU", 5, days_ago=64 - 2 * i, text=f"nhập thêm lần {i // 2 + 1}")
                else:
                    self.issue("D9", p4, "LHD-NHIEU-PHIEU", 3, days_ago=64 - 2 * i, text=f"xuất lần {i // 2 + 1}")
        self.case("D8", "mã có phần chưa ghi lô và hơn 30 phiếu (D9)", d8_d9)

        def d10():
            self.receive("D10", p1, "LHD-CO-HUY", 50, exp_days=150, days_ago=14, text="lô có một phần chờ hủy")
            self.to_scrap("D10", p1, "LHD-CO-HUY", 5, days_ago=3)
            self.receive("D10", p1, "LHD-CHI-HUY-GIU", 6, exp_days=90, days_ago=13, text="lô sẽ chỉ còn ở chờ hủy, giữ hộ")
            self.to_scrap("D10", p1, "LHD-CHI-HUY-GIU", 6, days_ago=2)
            self.receive("D10", p1, "LHD-CHI-HUY-GIU", 4, sub=self.sub("A", SubWarehouseKind.HELD),
                         owner=self.suppliers["LHDEMO-NCC2"], days_ago=2, text="nhập giữ hộ cùng lô")
        self.case("D10", "chờ hủy, giữ hộ", d10)

        def d11():
            self.receive("D11", "LHDEMO05", "LHD-NOI-KHAC", 9, supplier="LHDEMO-NCC2", exp_days=300, days_ago=10,
                         text="lô của nơi làm ra 2")
            self.receive("D11", "LHDEMO05", "LHD-KHONG-NOI", 11, exp_days=320, days_ago=9, text="lô chưa ghi nơi làm ra")
            #  Chốt 3, phiếu không nhà cung cấp: cùng số có một lô chưa ghi nơi làm ra và một lô của nơi làm ra 2, máy phải hỏi.
            self.receive("D11", "LHDEMO05", "LHD-TRUNG-TRONG", 4, exp_days=310, days_ago=9,
                         text="cùng số: lô chưa ghi nơi làm ra")
            self.receive("D11", "LHDEMO05", "LHD-TRUNG-TRONG", 5, supplier="LHDEMO-NCC2", exp_days=315, days_ago=8,
                         text="cùng số: lô của nơi làm ra 2", create_new=True)
        self.case("D11", "lô nơi làm khác, lô chưa ghi nơi làm ra", d11)

        def d12():
            self.receive("D12", "LHDEMO05", "L-0512", 6, exp_days=330, days_ago=8, text="chỉ có L-0512 (mã 05)")
            self.receive("D12", p1, "L-0512", 7, exp_days=340, days_ago=8, text="có cả L-0512 (mã 01)")
            self.receive("D12", p1, "L0512", 3, exp_days=345, days_ago=7, text="có cả L0512 (mã 01)")
        self.case("D12", "hai lô chỉ khác dấu gạch", d12)


# ── bảng tra: đọc lại bằng chính dịch vụ của màn ────────────────────────────────────────────────────────────────


def table_markdown(seeder: Seeder) -> str:
    from sqlalchemy import func

    from app.modules.stock import lot_list_service
    from app.modules.stock.model import StockBalance, StockLot

    db = seeder.db
    db.expire_all()
    lines = ["# Màn Lô hàng đợt 1: bảng tra dữ liệu thử", "",
             "Tệp do `python -m app.seed_lo_hang_mau --ghi-bang <tệp>` ghi ra, đừng sửa tay. Cách bấm: `huong-dan-bam-thu.md`.", "",
             f"Dữ liệu thử màn Lô hàng, dựng ngày {seeder.today:%d/%m/%Y}; cột *còn ngày* tính theo ngày này (dựng lại hôm khác thì",
             "số lượng giữ nguyên, số ngày còn trừ đi số ngày đã qua). Mọi mã hàng LHDEMO01..05, kho LHDEMOA và LHDEMOB.", ""]
    for label, user in (("KHO_QL (mọi kho của công ty)", seeder.manager), ("KHO_TK (chỉ kho LHDEMOA)", seeder.keeper)):
        s = lot_list_service.lot_list(db, user, q="LHDEMO")["summary"]
        lines.append(f"- Bốn ô số khi gõ `LHDEMO` vào ô tìm, {label}: Lô còn hàng **{s['in_stock']}**, Sắp hết hạn "
                     f"**{s['expiring']}**, Đã hết hạn **{s['expired']}**, Không dùng được **{s['unusable']}**")
    lines += ["", "| Ca | Lô | Mã hàng | Nơi làm ra | Hạn dùng (còn ngày) | Tồn KHO_QL | Đang ở (KHO_QL) | Tồn KHO_TK | Seri |",
              "|---|---|---|---|---|---|---|---|---|"]
    every = {"q": "LHDEMO", "include_empty": True, "sort": "product_code", "page_size": 100}
    manager = lot_list_service.lot_list(db, seeder.manager, **every)["items"]
    keeper = {i["id"]: i for i in lot_list_service.lot_list(db, seeder.keeper, **every)["items"]}
    for item in sorted(manager, key=lambda i: (i["product"]["code"], CASE_OF.get(i["lot_no"], "D2"), i["lot_no"])):
        exp = f"{item['exp_date']:%d/%m/%Y} ({item['days_left']})" if item["exp_date"] else "chưa ghi"
        sites = ", ".join(f"{s['name']}: {s['qty']:g}" for s in item["sites"]) or "-"
        mine = keeper.get(item["id"])
        flag = "" if item["is_usable"] else " (không dùng được)"
        lines.append(f"| {CASE_OF.get(item['lot_no'], 'D2')} | {item['lot_no']}{flag} | {item['product']['code']} | "
                     f"{item['supplier']['name'] if item['supplier'] else 'chưa ghi'} | {exp} | {item['qty']:g} | {sites} | "
                     f"{(format(mine['qty'], 'g')) if mine else 'không thấy'} | {item['serial_count'] or ''} |")
    lines += ["", "Chi tiết thêm:"]
    for lot_no in ("LHD-CO-HUY", "LHD-CHI-HUY-GIU"):
        lot = db.query(StockLot).filter(StockLot.product_id == seeder.products["LHDEMO01"].id, StockLot.lot_no == lot_no).first()
        if lot is None:
            continue
        detail = lot_list_service.lot_detail(db, seeder.manager, lot)
        rows = "; ".join(f"{b['warehouse']['name']} {b['qty']:g}{'' if b['counted'] else ' (không tính vào tồn)'}"
                         for b in detail["balances"])
        lines.append(f"- D10, thẻ *Đang ở đâu* của lô {lot_no}: {rows}. Dòng Tổng: **{detail['qty_total']:g}**.")
    no_lot = (db.query(func.coalesce(func.sum(StockBalance.qty), 0))
              .filter(StockBalance.product_id == seeder.products["LHDEMO04"].id, StockBalance.lot_id.is_(None)).scalar())
    lines.append(f"- D8: mã LHDEMO04 có **{float(no_lot):g}** chưa ghi lô ở kho LHDEMOA, cộng lô LHD-NHIEU-PHIEU.")
    lines.append("- D9: mã LHDEMO04 có 34 phiếu kho (một phiếu chưa ghi lô, 33 phiếu của lô LHD-NHIEU-PHIEU: 17 nhập, 16 xuất).")
    lines.append("- D7: lô LHD-SERI có năm số seri LHDSR0001 tới LHDSR0005.")
    lines.append("- D11, D12 dùng cho ca gõ số lô trên phiếu nhập: mã LHDEMO05 chỉ có L-0512; mã LHDEMO01 có cả L-0512 và L0512.")
    lines.append("- D11, chốt 3: mã LHDEMO05 có hai lô LHD-TRUNG-TRONG, một lô chưa ghi nơi làm ra và một lô của Nơi làm ra DEMO 2.")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if (settings.APP_ENV or "").lower() in BLOCKED_ENVS:
        print("DỪNG: không chạy dữ liệu thử trên prod")
        return 2
    import app.core.all_models  # noqa: F401 — nạp đủ mô hình trước khi truy vấn
    from app.core.database import SessionLocal

    db = SessionLocal()
    try:
        seeder = Seeder(db)
        seeder.run()
        table = table_markdown(seeder)
    finally:
        db.close()
    print(table)
    print("\nCa vừa dựng: " + (", ".join(seeder.done) or "không"))
    print("Ca đã có từ lượt trước (bỏ qua): " + (", ".join(seeder.skipped) or "không"))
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

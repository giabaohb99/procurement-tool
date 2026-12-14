"""Bộ lập kế hoạch cho MÃ (`tab_product`) từ ba sheet danh mục vật tư rồi DANH SÁCH TỔNG (duoc-CR-822, phase 01 mục 2.1). CHỈ ĐỌC.

Mỗi dòng nguồn ra đúng một kết cục: ADD / UPDATE (chỉ điền ô còn trống) / SKIP / REJECT kèm loại lệch. Hai nguồn cùng mã: dòng đầu
(danh mục trước, danh sách tổng sau) là chủ, dòng sau chỉ điền ô trống và ghi L04 khi khác. Ô lỗi công thức (`#N/A`...) là ô THIẾU.
"""
import re
from dataclasses import dataclass, field
from datetime import date, datetime

from app.modules.catalog.name_key import normalize_name_key
from app.modules.product_supplier_code.normalize import clean_item_code, normalize_item_code

from .cell_values import is_placeholder
from .db_snapshot import DbSnapshot
from .planner_product_name import pick_name as _pick_name
from .planner_products_merge import MergeMixin
from .plan_model import LEVEL_BLANK, LEVEL_INFO, LEVEL_WARN, Plan
from .sheet_reader import norm
from .source_rows import SheetResult, SourceRow
from .value_mapping import ValueMapping

CODE_RE = re.compile(r"^[A-Za-z]{2,4}\d+(\.\d+)?$")       # khuôn mã VTBB / hàng hóa (cấu trúc, không phải dữ liệu)
CATALOG_ROLES = ("bottle_catalog", "carton_catalog", "label_catalog")
DEFAULT_LABEL_UNIT = "cai"                                 # nhãn không ghi đơn vị -> đơn vị đếm mặc định (tệp 01 mục 15.1 điểm 16)
NAME_MAX, TRADE_MAX, CODE_MAX, NOTE_MAX = 255, 255, 50, 500


@dataclass
class Candidate:
    """Một mã sẽ nạp: giá trị đã quyết từ nguồn (chưa có id mới), cùng các dòng nguồn đã góp vào."""

    code: str
    key: str
    role: str
    row_no: int
    values: dict = field(default_factory=dict)
    rows: list[SourceRow] = field(default_factory=list)
    brand_code: str = ""
    legal_key: str = ""
    outcome: str = ""


def _short(row: SourceRow, fname: str) -> str:
    return row.text(fname)[:60]


def _prefix(code: str) -> str:
    return re.match(r"[A-Za-z]+", code).group(0).lower()  # type: ignore[union-attr]  # CODE_RE đảm bảo bắt đầu bằng chữ


class ProductPlanner(MergeMixin):
    def __init__(self, plan: Plan, db: DbSnapshot, mapping: ValueMapping, brand_codes: set[str], legal_keys: set[str]):
        self.plan, self.db, self.mapping = plan, db, mapping
        self.brand_codes, self.legal_keys = brand_codes, legal_keys
        self.cands: dict[str, Candidate] = {}

    def run(self, results: dict[str, SheetResult]) -> dict[str, Candidate]:
        for role in (*CATALOG_ROLES, "master_list"):
            if role in results:
                for row in results[role].rows:
                    self._row(row)
        self._finalize()
        return self.cands

    # ---- một dòng nguồn ----
    def _row(self, row: SourceRow) -> None:
        plan, role = self.plan, row.role
        plan.row_total[role] += 1
        for fname in row.errors:
            plan.stats[(role, "loi_o", fname)] += 1
        for fname in row.dirty:
            plan.disc("L20", LEVEL_INFO, role, row.row_no, "", fname, "ký tự lạ đã làm sạch")
        if "code" in row.errors:
            return plan.reject("L19", role, row.row_no, "", "code", "ô lỗi công thức ở cột khóa", row.errors["code"])
        code = clean_item_code(row.raw.get("code"))
        if not code:
            return plan.reject("L19", role, row.row_no, "", "code", "dòng có chữ mà không mã")
        plan.stats[(role, "co_ma")] += 1
        name, name_problem = _pick_name(row)
        if name_problem:
            plan.stats[(role, "ten_loi" if name_problem != "blank" else "ten_trong")] += 1
        unit_error = "unit" in row.errors
        unit_text = row.text("unit")
        if unit_error or (unit_text and is_placeholder(unit_text)):
            plan.stats[(role, "dvt_loi")] += 1
        elif not unit_text and role != "label_catalog":
            plan.stats[(role, "dvt_trong")] += 1
        if not CODE_RE.match(code):
            return plan.reject("L19", role, row.row_no, code, "code", "mã sai khuôn")
        if len(code) > CODE_MAX:
            return plan.reject("L13", role, row.row_no, code, "code", f"mã dài hơn {CODE_MAX} ký tự")
        key = normalize_item_code(code)
        if name_problem in ("error", "placeholder"):
            return plan.reject("L21", role, row.row_no, code, "name", "tên là ô lỗi công thức / chữ giữ chỗ", name_problem)
        if name_problem == "blank":
            return plan.reject("L13", role, row.row_no, code, "name", "thiếu tên")
        if len(name) > NAME_MAX:
            return plan.reject("L13", role, row.row_no, code, "name", f"tên dài hơn {NAME_MAX} ký tự")
        if unit_error or (unit_text and is_placeholder(unit_text)):
            return plan.reject("L21", role, row.row_no, code, "unit", "đơn vị là ô lỗi công thức / chữ giữ chỗ")
        existing = self.cands.get(key)
        if existing is not None:
            return self._merge(existing, row, code, name, unit_text)
        cand = Candidate(code, key, role, row.row_no, rows=[row])
        cand.values["name"] = name
        self._unit(cand, row, unit_text)
        self._group(cand, row)
        self._role(cand, row)
        if role == "master_list":
            self._master_fields(cand, row)
        self.cands[key] = cand

    def _unit(self, cand: Candidate, row: SourceRow, text: str) -> None:
        if not text:
            if row.role != "label_catalog":
                return self.plan.disc("L07", LEVEL_BLANK, row.role, row.row_no, cand.code, "unit", "thiếu đơn vị: để trống")
            text = DEFAULT_LABEL_UNIT
        key = normalize_name_key(text)
        key = normalize_name_key(self.mapping.get("unit_alias").get(key, key))
        unit_id = self.db.units.get(key)
        if unit_id is None:
            return self.plan.disc("L07", LEVEL_BLANK, row.role, row.row_no, cand.code, "unit", "đơn vị lạ: để trống", _short(row, "unit"))
        cand.values["stock_unit_id"] = unit_id

    def _group(self, cand: Candidate, row: SourceRow) -> None:
        if "group" in row.errors:
            return self.plan.disc("L21", LEVEL_WARN, row.role, row.row_no, cand.code, "group", "phân loại là ô lỗi công thức: để trống", row.errors["group"])
        text = row.text("group").strip("[] ")
        if not text or is_placeholder(text):
            return
        group_id = self.db.groups.get(normalize_name_key(text))
        if group_id is None:
            return self.plan.disc("L06", LEVEL_BLANK, row.role, row.row_no, cand.code, "group", "phân loại không có trong danh mục: để trống", text[:60])
        cand.values["item_group_id"] = group_id

    def _role(self, cand: Candidate, row: SourceRow) -> None:
        role = self.mapping.get("role_by_prefix").get(_prefix(cand.code))
        if role is None:
            role = self.mapping.get("role_by_group").get(norm(row.text("group")))
        if role is None and row.role in CATALOG_ROLES:
            role = 1                                           # sheet danh mục vật tư bao bì
        if role is None:
            self.plan.disc("L05", LEVEL_BLANK, row.role, row.row_no, cand.code, "item_role", "không suy được loại mã: để 0")
            role = 0
        cand.values["item_role"] = int(role)

    def _master_fields(self, cand: Candidate, row: SourceRow) -> None:
        plan, role = self.plan, row.role
        raw_trade = row.raw.get("trade_name")
        if isinstance(raw_trade, (date, datetime)):
            plan.disc("L13", LEVEL_BLANK, role, row.row_no, cand.code, "trade_name", "ô kiểu ngày: bỏ ô")
        elif row.text("trade_name") and not is_placeholder(row.text("trade_name")):
            trade = row.text("trade_name")
            if len(trade) > TRADE_MAX:
                plan.disc("L13", LEVEL_BLANK, role, row.row_no, cand.code, "trade_name", f"dài hơn {TRADE_MAX}: bỏ ô")
            else:
                cand.values["trade_name"] = trade
        brand_text = row.text("brand_text")
        if "brand_text" in row.errors:
            plan.disc("L21", LEVEL_WARN, role, row.row_no, cand.code, "brand_text", "thương hiệu là ô lỗi công thức: để trống", row.errors["brand_text"])
        elif brand_text and not is_placeholder(brand_text):
            code = self.mapping.lookup("brand", brand_text)
            if code and str(code).lower() in self.brand_codes:
                cand.brand_code = str(code).lower()
            else:
                plan.disc("L12", LEVEL_BLANK, role, row.row_no, cand.code, "brand_text", "thương hiệu không có trong ánh xạ: để dùng chung", brand_text[:60])
        legal = row.text("legal_name_text")
        if legal and not is_placeholder(legal):
            key = normalize_name_key(legal)
            if key in self.legal_keys:
                cand.legal_key = key
            else:
                plan.disc("L02", LEVEL_BLANK, role, row.row_no, cand.code, "legal_name_text", "tên đăng ký không khớp tên pháp lý: để trống", legal[:60])
        status = row.text("biz_text")
        if "biz_text" in row.errors:
            plan.disc("L21", LEVEL_WARN, role, row.row_no, cand.code, "biz_text", "tình trạng là ô lỗi công thức: để mặc định", row.errors["biz_text"])
        elif status and not is_placeholder(status):
            pair = self.mapping.status_for(status)
            if pair:
                cand.values["biz_status"], cand.values["design_status"] = pair
            else:
                cand.values["design_note"] = status[:NOTE_MAX]
                plan.disc("L12", LEVEL_INFO, role, row.row_no, cand.code, "biz_text", "tình trạng là chữ tự do: vào ghi chú thiết kế", status[:60])

    # ---- kết cục theo DB ----
    def _finalize(self) -> None:
        from .planner_products_db import decide_against_db
        for cand in self.cands.values():
            decide_against_db(self.plan, self.db, cand)

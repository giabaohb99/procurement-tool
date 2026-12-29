"""Bộ lập kế hoạch pháp lý: tên, hồ sơ (một dòng sheet một hồ sơ), bên, giấy, phạm vi (duoc-CR-822). CHỈ ĐỌC.

Khóa tên: `catalog/name_key.normalize_name_key` (cùng hàm `name_service`); mã tên `LN-<băm khóa>` để lượt sau vẫn tìm ra khi người đổi
tên trên màn. Khóa hồ sơ `source_ref` băm từ khóa tên + số giấy đăng ký + thứ tự trong cặp đó (quyết 9): sửa số giấy sinh hồ sơ mới nên khi
số hồ sơ của tên bằng số dòng nguồn của tên thì báo L11 và KHÔNG tạo.
"""
import hashlib
from collections import Counter

from app.modules.catalog.name_key import normalize_name_key

from .cell_values import is_placeholder
from .db_snapshot import DbSnapshot
from .plan_model import ADD, LEVEL_BLANK, LEVEL_INFO, SKIP, UPDATE, Plan
from .planner_catalogs import ProcessorIndex
from .planner_legal_children import plan_documents, plan_parties, plan_scopes, plan_unused_blocks
from .source_rows import SheetResult, SourceRow
from .value_mapping import ValueMapping

NAME_MAX, INGREDIENT_MAX, URL_MAX, CODE_PREFIX = 255, 500, 500, "LN-"


def name_code(key: str) -> str:
    return CODE_PREFIX + hashlib.sha1(key.encode("utf-8")).hexdigest()[:16]


def record_ref(key: str, reg_no: str, ordinal: int) -> str:
    return "P7:" + hashlib.sha1(f"{key}|{normalize_name_key(reg_no)}|{ordinal}".encode("utf-8")).hexdigest()[:20]


class LegalPlanner:
    def __init__(self, plan: Plan, db: DbSnapshot, mapping: ValueMapping, processors: ProcessorIndex):
        self.plan, self.db, self.mapping, self.processors = plan, db, mapping, processors
        self.names: dict[str, str] = {}            # khóa tên -> tên đã gộp khoảng trắng của dòng đầu
        self.ordinals: Counter = Counter()
        self.planned: Counter = Counter()          # số hồ sơ sẽ tạo của từng khóa tên

    def run(self, result: SheetResult) -> set[str]:
        keys_per_name = Counter(normalize_name_key(r.text("name")) for r in result.rows if r.text("name") and "name" not in r.errors)
        for row in result.rows:
            self._row(row, keys_per_name)
        return set(self.names) | set(self.db.legal_by_key)

    def _name_key(self, row: SourceRow) -> str | None:
        plan, role = self.plan, row.role
        if "name" in row.errors:
            plan.reject("L19", role, row.row_no, "", "name", "ô lỗi công thức ở cột khóa (tên pháp lý)", row.errors["name"])
            return None
        name = row.text("name")
        if not name:
            plan.reject("L19", role, row.row_no, "", "name", "dòng có chữ mà không có tên pháp lý")
        elif is_placeholder(name):
            plan.reject("L21", role, row.row_no, "", "name", "tên pháp lý là chữ giữ chỗ")
        elif len(name) > NAME_MAX:
            plan.reject("L13", role, row.row_no, "", "name", f"tên pháp lý dài hơn {NAME_MAX} ký tự")
        else:
            return normalize_name_key(name)
        return None

    def _row(self, row: SourceRow, keys_per_name: Counter) -> None:
        plan = self.plan
        plan.row_total[row.role] += 1
        for fname in row.errors:
            plan.stats[(row.role, "loi_o", fname)] += 1
        key = self._name_key(row)
        if key is None:
            return
        label = row.text("name")[:60]
        self._name(row, key, label)
        reg_no = row.text("reg_no")
        ordinal = self.ordinals[(key, reg_no)]
        self.ordinals[(key, reg_no)] += 1
        ref = record_ref(key, reg_no, ordinal)
        name_info = self.db.legal_by_code.get(name_code(key)) or self.db.legal_by_code.get(self.db.legal_by_key.get(key, ""))
        if ref in self.db.record_refs:
            plan.row_op(row.role, SKIP)
            return plan.entity("tab_legal_record", SKIP)
        if name_info and self.db.records_per_name.get(name_info["id"], 0) == keys_per_name[key]:
            plan.disc("L11", LEVEL_INFO, row.role, row.row_no, label, "reg_no", "số hồ sơ của tên bằng số dòng nguồn: có thể là sửa số giấy, không tạo", action=SKIP)
            plan.row_op(row.role, SKIP)
            return plan.entity("tab_legal_record", SKIP)
        plan.row_op(row.role, ADD)
        plan.entity("tab_legal_record", ADD)
        if self.planned[key] or (name_info and self.db.records_per_name.get(name_info["id"], 0)):
            plan.entity("tab_legal_name", ADD)     # mỗi pháp lý một hồ sơ: hồ sơ sau thì thêm một pháp lý cùng tên
        self.planned[key] += 1
        self._record_fields(row, label)
        plan_parties(plan, row, label)
        plan_documents(plan, row, label)
        plan_scopes(plan, row, label, self.processors, self.mapping)
        plan_unused_blocks(plan, row, label)

    def _name(self, row: SourceRow, key: str, label: str) -> None:
        plan = self.plan
        raw = row.text("name")
        if key in self.names:
            if self.names[key] != raw:
                plan.disc("L02", LEVEL_INFO, row.role, row.row_no, label, "name", "tên chỉ khác dấu / đ so với dòng đầu: gộp một tên", action=SKIP)
            return
        self.names[key] = raw
        existing = self.db.legal_by_code.get(name_code(key))
        if existing is None and key in self.db.legal_by_key:
            existing = self.db.legal_by_code[self.db.legal_by_key[key]]
            plan.disc("L02", LEVEL_INFO, row.role, row.row_no, label, "name", "trùng khóa tên với tên khác mã: dùng tên đã có", action=SKIP)
        category = self._category(row, label)
        ingredient = row.text("formula")
        if ingredient and len(ingredient) > INGREDIENT_MAX:
            plan.disc("L13", LEVEL_BLANK, row.role, row.row_no, label, "formula", f"công thức dài hơn {INGREDIENT_MAX}: bỏ ô")
            ingredient = ""
        if existing is None:
            return plan.entity("tab_legal_name", ADD)
        fill = (category != 9 and existing["category"] in (0, 9)) or (ingredient and not existing["ingredient"])
        plan.entity("tab_legal_name", UPDATE if fill else SKIP)

    def _category(self, row: SourceRow, label: str) -> int:
        if "category" in row.errors:
            self.plan.disc("L21", "cảnh báo", row.role, row.row_no, label, "category", "loại là ô lỗi công thức: để 9", row.errors["category"])
            return 9
        text = row.text("category")
        if not text or is_placeholder(text):
            return 9
        value = self.mapping.lookup("legal_category", text)
        if value is None:
            self.plan.disc("L12", LEVEL_BLANK, row.role, row.row_no, label, "category", "loại không có trong ánh xạ: để 9 (khác)", text[:60])
            return 9
        return int(value)

    def _record_fields(self, row: SourceRow, label: str) -> None:
        plan, m = self.plan, self.mapping
        for fname, block in (("biz_text", "biz_text"), ("ownership", "ownership"), ("supply", "supply_mode")):
            text = row.text(fname)
            if fname in row.errors:
                plan.disc("L21", "cảnh báo", row.role, row.row_no, label, fname, "ô lỗi công thức: để mặc định", row.errors[fname])
            elif text and not is_placeholder(text) and m.lookup(block, text) is None:
                plan.disc("L12", LEVEL_INFO, row.role, row.row_no, label, fname, "chữ tự do không có trong ánh xạ: vào ghi chú", text[:60])
        company = row.text("invoice_company")
        if company and not is_placeholder(company) and normalize_name_key(company) not in self.db.companies:
            plan.disc("L12", LEVEL_INFO, row.role, row.row_no, label, "invoice_company", "công ty nhận hóa đơn không khớp danh mục: vào ghi chú", company[:60])
        link = row.text("link")
        if link and len(link) > URL_MAX:
            plan.disc("L13", LEVEL_BLANK, row.role, row.row_no, label, "link", f"đường dẫn dài hơn {URL_MAX}: bỏ ô")
        elif link and not link.lower().startswith(("http://", "https://")):
            plan.disc("L12", LEVEL_INFO, row.role, row.row_no, label, "link", "không phải đường dẫn: vào ghi chú")

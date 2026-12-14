"""Bộ lập kế hoạch cho thương hiệu và nơi gia công (duoc-CR-822, bước 1, 2 của phase 02 mục 3). CHỈ ĐỌC."""
from app.modules.catalog.name_key import normalize_name_key

from .db_snapshot import DbSnapshot
from .plan_model import ADD, LEVEL_BLANK, SKIP, UPDATE, Plan
from .sheet_reader import norm
from .source_rows import SheetResult
from .value_mapping import ValueMapping


class ProcessorIndex:
    """Tra nơi gia công theo tên (sheet pháp lý ghi tên đầy đủ, DM NSX ghi tên viết tắt) qua `processor_alias` rồi nhà cung cấp trong DB."""

    def __init__(self, db: DbSnapshot, mapping: ValueMapping):
        self.db = db
        self.alias = mapping.get("processor_alias")
        self.planned: set[str] = set()          # khóa nhà cung cấp mà DM NSX sẽ bật cờ gia công

    def resolve(self, text: str) -> int | None:
        key = norm(text)
        key = normalize_name_key(self.alias.get(key, key))
        info = self.db.suppliers.get(key)
        if info and (info["is_processor"] or key in self.planned):
            return info["id"]
        return None


def plan_brands(plan: Plan, db: DbSnapshot, mapping: ValueMapping) -> set[str]:
    """Mã thương hiệu mà tệp ánh xạ khai; mã chưa có trong DB là việc thêm. Trả về tập mã (chữ thường) sẽ có sau khi nạp."""
    codes = {str(v).lower() for v in mapping.get("brand").values() if str(v).strip()}
    for code in sorted(codes):
        plan.entity("tab_product_brand", SKIP if code in db.brands else ADD)
    return codes | set(db.brands)


def plan_processors(plan: Plan, db: DbSnapshot, mapping: ValueMapping, result: SheetResult | None) -> ProcessorIndex:
    """DM NSX: chỉ BẬT CỜ cho nhà cung cấp đã có (không tạo); không khớp là L03. `internal_processors` bật cờ nội bộ."""
    index = ProcessorIndex(db, mapping)
    if result is None:
        plan.notes.append("nơi gia công: chưa đọc sheet danh mục nơi gia công, chỉ dùng cờ đang có trong DB")
        return index
    internal = set(mapping.get("internal_processors"))
    seen: set[str] = set()
    for row in result.rows:
        role = result.role
        short = row.text("short_name")
        if not short:
            plan.reject("L19", role, row.row_no, "", "short_name", "dòng có chữ mà không có tên viết tắt")
            continue
        key = normalize_name_key(short)
        if key in seen:
            plan.reject("L19", role, row.row_no, short, "short_name", "tên viết tắt lặp, lấy dòng đầu")
            continue
        seen.add(key)
        info = db.suppliers.get(key)
        if info is None:
            plan.disc("L03", LEVEL_BLANK, role, row.row_no, short, "short_name", "không có nhà cung cấp khớp: không bật cờ gia công, không tạo", action=SKIP)
            plan.row_op(role, SKIP)
            continue
        want_internal = key in internal and not info["is_internal"]
        if info["is_processor"] and not want_internal:
            plan.row_op(role, SKIP)
            plan.entity("tab_supplier", SKIP)
        else:
            plan.row_op(role, UPDATE)
            plan.entity("tab_supplier", UPDATE)
        index.planned.add(key)
    return index

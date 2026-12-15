"""Bộ lập kế hoạch cho giá trị TÍNH CHẤT (P2) từ ba sheet danh mục và cột Dòng sản phẩm của danh sách tổng (duoc-CR-822, phase 01 mục 2.2).

CHỈ ĐỌC. Số đổi về đơn vị gốc (ML / Gram / mm); khoảng, chữ lạ, số không rõ đơn vị khối lượng là L08 và KHÔNG ghi. Ô có sẵn giá
trị trên DB thì bỏ qua (không đè). Nhãn lựa chọn chưa có đếm riêng để Thiết kế soát.
"""
from decimal import Decimal

from app.modules.catalog.name_key import normalize_name_key

from .cell_values import clean_text, is_placeholder, parse_dimensions, parse_measure, parse_number, to_base
from .db_snapshot import DbSnapshot
from .plan_model import ADD, LEVEL_INFO, LEVEL_WARN, SKIP, Plan
from .source_rows import SourceRow

MAX_NUMBER = Decimal(10) ** 13      # trần theo `Numeric(18, 4)` của `tab_attribute_value.value_num` (13 chữ số phần nguyên, chừa dư); vượt thì loại ô, loại lệch L08
OPTION_MAX = 40          # nhãn lựa chọn dài hơn coi là ghi chú, không phải nhãn (rà P2)
_OPTION_FIELDS = {"neck": "co_chai", "color": "mau_sac", "material": "chat_lieu", "line": "dong_san_pham"}


def _l08(plan: Plan, row: SourceRow, key: str, column: str, detail: str, level: str = LEVEL_WARN) -> None:
    plan.disc("L08", level, row.role, row.row_no, key, column, detail, row.text(column)[:60])


def _measure(plan: Plan, row: SourceRow, key: str, column: str, want: tuple[str, ...]) -> list[tuple[str, Decimal]]:
    """Số đo của một ô: [(mã tính chất, số ở đơn vị gốc)] hoặc [] kèm L08. `want` là các nhóm hợp lệ, vd ("vol",)."""
    text = row.text(column)
    if not text or is_placeholder(text):
        return []
    number, group, unit = parse_measure(row.raw[column])
    if number is None:
        _l08(plan, row, key, column, "không phải số đo (khoảng hoặc chữ): không ghi")
        return []
    if number >= MAX_NUMBER:
        _l08(plan, row, key, column, "số vượt trần cột lưu (Numeric 18,4): không ghi")
        return []
    if not group:
        if want == ("vol",) and row.role == "bottle_catalog":
            _l08(plan, row, key, column, "không ghi đơn vị, coi là ML", LEVEL_INFO)
            return [("dung_tich", number)]
        _l08(plan, row, key, column, "không rõ đơn vị: không ghi")
        return []
    base = to_base(number, unit)
    if base >= MAX_NUMBER:
        _l08(plan, row, key, column, "số sau khi đổi đơn vị vượt trần cột lưu (Numeric 18,4): không ghi")
        return []
    if group == "vol" and "vol" in want:
        return [("dung_tich", base)]
    if group == "mass" and "mass" in want:
        return [("trong_luong", base)]
    _l08(plan, row, key, column, "đơn vị không hợp nhóm tính chất: không ghi")
    return []


def extract(plan: Plan, row: SourceRow, key: str) -> list[tuple[str, str, object]]:
    """Giá trị tính chất của một dòng: [(mã tính chất, 'num' | 'opt', số hoặc nhãn)]."""
    out: list[tuple[str, str, object]] = []
    role = row.role
    if role == "bottle_catalog":
        out += [(a, "num", v) for a, v in _measure(plan, row, key, "capacity", ("vol",))]
        if row.text("weight_size"):
            out += [(a, "num", v) for a, v in _measure(plan, row, key, "weight_size", ("mass",))]
    elif role == "label_catalog":
        out += [(a, "num", v) for a, v in _measure(plan, row, key, "measure", ("vol", "mass"))]
    elif role == "carton_catalog":
        if row.text("dims") and not is_placeholder(row.text("dims")):
            dims = parse_dimensions(row.raw["dims"])
            if dims is None:
                _l08(plan, row, key, "dims", "kích thước không đúng khuôn a x b x c: không ghi")
            else:
                if any(v >= MAX_NUMBER for v in dims):
                    _l08(plan, row, key, "dims", "kích thước vượt trần cột lưu (Numeric 18,4): không ghi")
                else:
                    out += [(a, "num", v) for a, v in zip(("dai", "rong", "cao"), dims)]
        if row.text("weight_size"):
            _l08(plan, row, key, "weight_size", "cột kích thước thứ hai không nạp", LEVEL_INFO)
    for fname, attr in _OPTION_FIELDS.items():
        if fname in row.errors:
            plan.disc("L21", LEVEL_WARN, role, row.row_no, key, fname, "ô lỗi công thức: bỏ ô", row.errors[fname])
            continue
        if fname not in row.raw:
            continue
        raw = row.raw[fname]
        number = parse_number(raw) if fname == "neck" else None
        label = str(int(number)) if number is not None and number == int(number) else clean_text(raw)[0]
        if not label or is_placeholder(label):
            continue
        if len(label) > OPTION_MAX:
            _l08(plan, row, key, fname, f"dài hơn {OPTION_MAX} ký tự, coi là ghi chú: không ghi")
            continue
        out.append((attr, "opt", label))
    return out


def plan_attributes(plan: Plan, db: DbSnapshot, cands: dict) -> None:
    new_options: set[tuple[str, str]] = set()
    missing_attrs: set[str] = set()
    for cand in cands.values():
        product = db.products.get(cand.key)
        done: dict[str, object] = {}
        for row in cand.rows:
            for attr_code, kind, payload in extract(plan, row, cand.code):
                if attr_code in done:
                    if normalize_name_key(str(done[attr_code])) != normalize_name_key(str(payload)):
                        _l08(plan, row, cand.code, attr_code, "tính chất lặp ở hai sheet với giá trị khác: giữ giá trị đầu", LEVEL_INFO)
                    continue
                done[attr_code] = payload
                attr = db.attributes.get(attr_code)
                if attr is None:
                    missing_attrs.add(attr_code)
                    continue
                if product and (product["id"], attr["id"]) in db.values:
                    plan.entity("tab_attribute_value", SKIP)
                    continue
                plan.entity("tab_attribute_value", ADD)
                if kind == "opt":
                    label_key = normalize_name_key(str(payload))
                    if label_key not in attr["options"] and (attr_code, label_key) not in new_options:
                        new_options.add((attr_code, label_key))
                        plan.entity("tab_attribute_option", ADD)
    for code in sorted(missing_attrs):
        plan.notes.append(f"DB chưa có tính chất {code} (bước 0 của lượt ghi sẽ dừng): bỏ mọi giá trị của tính chất này")

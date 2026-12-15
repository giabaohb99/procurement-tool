"""Phần con của hồ sơ pháp lý: bên, giấy tờ, phạm vi nơi gia công (duoc-CR-822, phase 01 mục 2.3). CHỈ ĐẾM và ghi lệch."""
from .cell_values import clean_text, is_placeholder, parse_date, split_parties
from .plan_model import ADD, LEVEL_BLANK, LEVEL_INFO, LEVEL_WARN, Plan
from .planner_catalogs import ProcessorIndex
from .source_rows import SourceRow
from .value_mapping import ValueMapping

PARTY_MAX, DOC_NO_MAX = 255, 100
PARTY_FIELDS = ("lessor", "lessee", "reg_party")
# (tên giấy, trường số, các trường ngày)
DOC_BLOCKS = (("auth", "auth_no", ("auth_from", "auth_to")), ("reg", "reg_no", ("reg_from", "reg_to")),
              ("cert", "cert_no", ("cert_date",)), ("decl", "decl_no", ("decl_date",)),
              ("notice", "notice_no", ("notice_from", "notice_to")))


def plan_parties(plan: Plan, row: SourceRow, key: str) -> None:
    for fname in PARTY_FIELDS:
        if fname in row.errors:
            plan.disc("L21", LEVEL_WARN, row.role, row.row_no, key, fname, "ô lỗi công thức: bỏ ô", row.errors[fname])
            continue
        if fname not in row.raw:
            continue
        for part in split_parties(str(row.raw[fname])):
            if len(part) > PARTY_MAX:
                plan.disc("L13", LEVEL_BLANK, row.role, row.row_no, key, fname, f"tên bên dài hơn {PARTY_MAX}: bỏ bên này")
            else:
                plan.entity("tab_legal_record_party", ADD)


def plan_documents(plan: Plan, row: SourceRow, key: str) -> None:
    for _block, no_field, date_fields in DOC_BLOCKS:
        no_text = row.text(no_field)
        has_date = False
        if no_field in row.errors:
            plan.disc("L21", LEVEL_WARN, row.role, row.row_no, key, no_field, "ô lỗi công thức: coi như trống", row.errors[no_field])
        for fname in date_fields:
            if fname in row.errors:                      # gồm ô ngày có số ngoài giới hạn (openpyxl trả ô lỗi)
                has_date = True
                plan.disc("L09", LEVEL_WARN, row.role, row.row_no, key, fname, "ô ngày lỗi: giấy không ngày", row.errors[fname])
        for fname in date_fields:
            if fname not in row.raw:
                continue
            _, state = parse_date(row.raw[fname])
            has_date = has_date or state != "blank"
            if state == "bad":
                plan.disc("L09", LEVEL_WARN, row.role, row.row_no, key, fname, "ô ngày không phải ngày: giấy không ngày, chữ gốc vào ghi chú",
                          clean_text(row.raw[fname])[0][:40])
        if no_text and is_placeholder(no_text):
            no_text = ""
        if not (no_text or has_date):
            continue
        if len(no_text) > DOC_NO_MAX:
            plan.disc("L13", LEVEL_BLANK, row.role, row.row_no, key, no_field, f"số giấy dài hơn {DOC_NO_MAX}: bỏ số")
        plan.entity("tab_legal_document", ADD)


def plan_scopes(plan: Plan, row: SourceRow, key: str, processors: ProcessorIndex, mapping: ValueMapping) -> None:
    for i in (1, 2, 3):
        fname = f"ncc{i}"
        if fname in row.errors:
            plan.disc("L21", LEVEL_WARN, row.role, row.row_no, key, fname, "ô lỗi công thức: bỏ ô", row.errors[fname])
            continue
        text = row.text(fname)
        if not text or is_placeholder(text):
            continue
        if processors.resolve(text) is None:
            plan.disc("L03", LEVEL_BLANK, row.role, row.row_no, key, fname, "nơi gia công không khớp: không tạo phạm vi", text[:60])
            continue
        plan.entity("tab_legal_record_scope", ADD)
        rel = row.text(f"rel{i}")
        if rel and mapping.lookup("relation", rel) is None:
            plan.disc("L12", LEVEL_INFO, row.role, row.row_no, key, f"rel{i}", "quan hệ không có trong ánh xạ: để 0", rel[:60])


def plan_unused_blocks(plan: Plan, row: SourceRow, key: str) -> None:
    """Khối hợp đồng nội bộ và thương hiệu dùng tên không nạp: có chữ thì L14 (thông tin)."""
    for prefix, label in (("internal_", "hợp đồng nội bộ"), ("brand_use_", "thương hiệu dùng tên")):
        if any(row.text(f) for f in row.raw if f.startswith(prefix)):
            plan.disc("L14", LEVEL_INFO, row.role, row.row_no, key, prefix.rstrip("_"), f"khối {label} không nạp mà nay có chữ")

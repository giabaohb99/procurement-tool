"""Quyết kết cục của một mã so với DB: ADD / UPDATE (chỉ điền ô trống) / SKIP; ghi L04, L02 khi DB đã có giá trị khác (duoc-CR-822)."""
from .cell_values import is_error_text, is_placeholder
from .db_snapshot import DbSnapshot
from .plan_model import ADD, LEVEL_INFO, SKIP, UPDATE, Plan


def _blank_name(name: str) -> bool:
    """Tên trên DB coi như trống: rỗng, ô lỗi công thức (#N/A từ lần nhập cũ) hoặc chữ giữ chỗ."""
    text = (name or "").strip()
    return not text or is_error_text(text) or is_placeholder(text)


def decide_against_db(plan: Plan, db: DbSnapshot, cand) -> None:
    info = db.products.get(cand.key)
    values = cand.values
    fills: list[str] = []
    link_fill = False          # gắn tên pháp lý là bước 7 riêng (`product_legal_link`), không tính là sửa ô của mã
    role = cand.role

    def differ(column: str, detail: str) -> None:
        plan.disc("L04", LEVEL_INFO, role, cand.row_no, cand.code, column, detail, "", SKIP)

    legal_id = None
    if cand.legal_key:
        legal_code = db.legal_by_key.get(cand.legal_key)
        legal_id = db.legal_by_code[legal_code]["id"] if legal_code else None
    if info is None:
        op = ADD
    else:
        if _blank_name(info["name"]):
            fills.append("name")
            if info["name"].strip():
                plan.stats[(role, "ma_db_ten_loi_se_dien")] += 1
        elif db_name_differs(info["name"], values.get("name", "")):
            differ("name", "DB đã có tên khác nguồn: không đè")
        for fname in ("stock_unit_id", "item_group_id"):
            if fname in values:
                if not info[fname]:
                    fills.append(fname)
                elif info[fname] != values[fname]:
                    differ(fname, "DB đã có giá trị khác nguồn: không đè")
        if values.get("trade_name"):
            if not info["trade_name"]:
                fills.append("trade_name")
            elif info["trade_name"] != values["trade_name"]:
                differ("trade_name", "DB đã có tên nhãn hiệu khác nguồn: không đè")
        if cand.brand_code:
            if not info["brand_id"]:
                fills.append("brand_id")
            elif db.brands.get(cand.brand_code) not in (None, info["brand_id"]):
                differ("brand_id", "DB đã có thương hiệu khác nguồn: không đè")
        if values.get("item_role") and not info["item_role"]:
            fills.append("item_role")
        if cand.legal_key:
            if not info["legal_name_id"]:
                link_fill = True
            elif legal_id is not None and info["legal_name_id"] not in db.legal_ids_by_key.get(cand.legal_key, ()):
                plan.disc("L02", LEVEL_INFO, role, cand.row_no, cand.code, "legal_name_id", "mã đã gắn tên pháp lý khác: giữ", "", SKIP)
        op = UPDATE if fills else SKIP
    status_default = info is None or (info["biz_status"], info["design_status"]) == (1, 0)
    if status_default and (values.get("biz_status", 1), values.get("design_status", 0)) != (1, 0):
        plan.entity("product_status", UPDATE)
    if cand.legal_key and (info is None or link_fill):
        plan.entity("product_legal_link", ADD)
    cand.outcome = op
    plan.row_op(role, op)
    plan.entity("tab_product", op)
    if op in (ADD, UPDATE):
        has_unit = "stock_unit_id" in values or bool(info and info["stock_unit_id"])
        has_group = "item_group_id" in values or bool(info and info["item_group_id"])
        for scope in (role, "tong"):
            plan.stats[(scope, "nap_duoc")] += 1
            if has_unit:
                plan.stats[(scope, "nap_du_ten_dvt")] += 1
                if has_group:
                    plan.stats[(scope, "nap_du_ten_dvt_phan_loai")] += 1


def db_name_differs(db_name: str, source_name: str) -> bool:
    from app.modules.catalog.name_key import normalize_name_key
    return normalize_name_key(db_name) != normalize_name_key(source_name)

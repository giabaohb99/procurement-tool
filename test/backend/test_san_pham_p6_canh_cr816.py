"""duoc-CR-816 P6: bài CANH cấu trúc (không chạy nghiệp vụ) — đường đọc giá trị nhật ký, chính sách đủ cột, AI / xuất chung không chạm
định mức, không xóa hàng loạt ở 13 bảng — (S) AST + đọc tệp."""
import re
import ast
from pathlib import Path

import pytest

import app as _app_pkg

APP = Path(_app_pkg.__file__).resolve().parent          # chạy được cả trên máy lẫn trong container (/app/app)

#  Tệp ĐƯỢC chạm vào cột / hàm đọc giá trị nhật ký, kèm lý do. Thêm tệp ngoài danh sách = có một đường đọc mới chưa qua chính sách.
READ_VALUE_WHITELIST = {
    "core/change_tracker.py": "máy GHI nhật ký thay đổi",
    "core/change_log_read_policy.py": "chính sách che lúc đọc",
    "core/crud.py": "biến cục bộ `before_values` của hook cập nhật, không phải cột nhật ký",
    "core/logging_policy.py": "chú thích về che nhật ký yêu cầu",
    "modules/change_log/model.py": "mô hình bảng",
    "modules/system_log/service.py": "đường đọc Nhật ký hệ thống (đã đi qua `mask_changes_for_viewer`)",
    "modules/product_history": "đường lịch sử theo bản ghi (đợt B, đi qua chính sách)",
    "modules/audit/tasks.py": "gói lưu trữ tháng (hệ quả đã nhận, quyết 2; chỉ quản trị tải được)",
    "modules/capability/cycle_sources.py": "chỉ đọc cột `status`",
    "modules/capability/cycle_specs.py": "chỉ chú thích",
}
NEEDLES = ("snapshot_json", "serialize_change")
#  `before_value` / `after_value` là cột của tab_change_log; phải dò theo CÁCH TRUY CẬP (`.before_value`, `"before_value"`), không theo chuỗi con:
#  biến cục bộ cùng tên của phần Kho (số dư trước / sau trong `stock/item_detail.py`) không đụng nhật ký (14/12/2026, bao-CR-810).
VALUE_COLUMN_ACCESS = re.compile(r"""(?:\.|["'])(?:before_value|after_value)\b""")

THIRTEEN_MODELS = {"ProductBrand", "Bom", "BomLine", "Attribute", "AttributeOption", "AttributeValue", "ItemGroupAttribute",
                   "ProductSupplierCode", "LegalName", "LegalRecord", "LegalRecordParty", "LegalDocument", "LegalRecordScope"}


def _py_files(sub=""):
    files = [p for p in (APP / sub).rglob("*.py") if "__pycache__" not in p.parts]
    assert files, f"không thấy tệp nào ở {APP / sub}: bài canh sẽ xanh giả"
    return files


def _rel(p: Path) -> str:
    return p.relative_to(APP).as_posix()


def test_only_whitelisted_files_touch_change_log_values():
    bad = []
    for p in _py_files():
        rel = _rel(p)
        if any(rel == w or rel.startswith(w + "/") for w in READ_VALUE_WHITELIST):
            continue
        text = p.read_text(encoding="utf-8")
        if any(n in text for n in NEEDLES) or VALUE_COLUMN_ACCESS.search(text):
            bad.append(rel)
    assert not bad, f"Đường đọc giá trị nhật ký chưa khai (phải đi qua core/change_log_read_policy.py): {bad}"


def test_system_log_service_applies_the_policy_everywhere_it_returns_changes_or_messages():
    text = (APP / "modules/system_log/service.py").read_text(encoding="utf-8")
    assert "mask_changes_for_viewer" in text and text.count("audit_message_for_viewer") >= 2 and "viewer_gates_of" in text


def test_audit_logs_endpoint_uses_policy_for_message_and_search():
    text = (APP / "modules/audit/controller.py").read_text(encoding="utf-8")
    assert "audit_message_for_viewer" in text and "blocked_actions" in text and "viewer_gates" in text


def test_policy_columns_exist_on_models_and_bom_not_masked_at_write():
    from app.core import change_tracker
    from app.core.change_log_read_policy import READ_GATED_ACTIONS, READ_GATED_COLUMNS, READ_GATED_TABLES
    from app.core.action_catalog import ACTION_CATALOG
    from app.modules.bom.model import Bom, BomLine
    from app.modules.legal_name.model import LegalDocument, LegalRecord, LegalRecordScope
    from app.modules.product_supplier_code.model import ProductSupplierCode

    from app.modules.production.model import ProductionOrder, ProductionOrderLine
    from app.modules.stock.model import StockDoc, StockDocLine

    models = {"tab_bom": Bom, "tab_bom_line": BomLine, "tab_stock_doc": StockDoc, "tab_stock_doc_line": StockDocLine,
              "tab_production_order": ProductionOrder, "tab_production_order_line": ProductionOrderLine,
              "tab_legal_record_scope": LegalRecordScope, "tab_legal_document": LegalDocument}   # duoc-CR-939
    for table, (_gate, cols) in READ_GATED_COLUMNS.items():
        assert cols <= {c.name for c in models[table].__table__.columns}, table
    assert set(READ_GATED_TABLES) == {ProductSupplierCode.__tablename__, "tab_waste_set", "tab_waste_set_item", "tab_bom_waste_item"}   # duoc-CR-924
    deny = change_tracker._table_field_denylist()
    assert "tab_bom" not in deny and "tab_bom_line" not in deny
    codes = {a.code for a in ACTION_CATALOG} if not isinstance(ACTION_CATALOG, dict) else set(ACTION_CATALOG)
    assert set(READ_GATED_ACTIONS) <= codes and "formula_view" in codes
    #  Khóa cha dùng để quy dòng con về cha (đợt B) KHÔNG được nằm trong cột che lúc đọc hay lúc ghi.
    parent_keys = {"tab_bom_line": {"bom_id"}, "tab_legal_record": {"legal_name_id"}, "tab_legal_record_scope": {"legal_record_id"}}
    for table, keys in parent_keys.items():
        assert not keys & READ_GATED_COLUMNS.get(table, (None, frozenset()))[1]
        assert not keys & deny.get(table, frozenset())
    assert LegalRecord.__tablename__ in parent_keys and LegalRecordScope.__tablename__ in parent_keys


#  duoc-CR-821: MỘT cửa có tên vào định mức cho AI (hai công cụ công thức). Bài canh AST riêng ở `test_ai_cua_dinh_muc_cr821.py` khóa chặt cách tệp đó
#  được chạm định mức và quét MỌI tệp của ba thư mục AI (import tuyệt đối / tương đối, `importlib`, chuỗi tên route). Thêm tệp ở đây = mở thêm cửa:
#  phải có lý do. Tiền tố bảng bị chặn GHI nằm ở `core/ai_write_deny_tables.py` nên `agent_hub/policy.py` không cần vào danh sách này.
AI_BOM_WHITELIST = {
    "modules/assistant/tools/product_bom_tool.py": "cửa DUY NHẤT: gọi lại route danh sách / thẻ / bung lượng của màn web (duoc-CR-821, quyết 6)",
}


@pytest.mark.parametrize("sub", ["modules/assistant", "modules/agent_hub", "modules/agent_gateway"])
def test_ai_modules_do_not_reach_bom(sub):
    for p in _py_files(sub):
        if _rel(p) in AI_BOM_WHITELIST:
            continue
        text = p.read_text(encoding="utf-8")
        assert "modules.bom" not in text and "tab_bom" not in text and "BomLine" not in text, _rel(p)


def test_shared_import_export_registries_do_not_list_bom_tables():
    for sub in ("modules/export_log", "modules/import_tool"):
        for p in _py_files(sub):
            text = p.read_text(encoding="utf-8")
            assert "tab_bom" not in text and "BomLine" not in text, _rel(p)


def _receiver_chain_models(node):
    """Tên model trong chuỗi `db.query(Model).filter(...).delete()` hoặc `delete(Model)`."""
    found = set()
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "query":
            found |= {a.id for a in sub.args if isinstance(a, ast.Name)}
    return found


def test_no_bulk_delete_on_the_thirteen_audited_tables():
    bad = []
    for p in _py_files():
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            if isinstance(node.func, ast.Attribute) and node.func.attr == "delete" and not node.args:
                if _receiver_chain_models(node.func.value) & THIRTEEN_MODELS:
                    bad.append(f"{_rel(p)}:{node.lineno}")
            if isinstance(node.func, ast.Name) and node.func.id == "delete" and any(
                    isinstance(a, ast.Name) and a.id in THIRTEEN_MODELS for a in node.args):
                bad.append(f"{_rel(p)}:{node.lineno}")
            if isinstance(node.func, ast.Attribute) and node.func.attr.startswith("bulk_") and node.func.attr != "bulk_save_objects_":
                if any(isinstance(a, ast.Name) and a.id in THIRTEEN_MODELS for a in node.args):
                    bad.append(f"{_rel(p)}:{node.lineno}")
    assert not bad, f"Xóa hàng loạt bỏ qua bộ theo dõi thay đổi: {bad}"


def test_record_many_is_seen_by_the_action_code_scanner():
    from test_bo_ma_hanh_dong_cr358 import RECORD_FUNCS
    assert "record_many" in RECORD_FUNCS
    assert 'record_many(db, user_id, ENTITY, chosen, "formula_view"' in (APP / "modules/bom/formula_view_log.py").read_text(encoding="utf-8")


# ── Canh *Xem công thức* (F10): đường đọc / đường ghi / người gọi ngoài ─────────────
FORMULA_FUNCS = {"serialize_bom_detail", "get_product_card", "explode_bom", "where_used", "pick_boms"}
LOG_FUNCS = {"log_formula_views", "log_detail_views", "log_lines_views"}

#  Hàm route ghi `formula_view` (đường ĐỌC trả dòng nguyên liệu, phụ gia).
FORMULA_VIEW_ROUTES = {"get_bom", "explode", "get_card", "where_used", "print_bom", "export_bom"}
#  Hàm route trả `serialize_bom_detail` mà KHÔNG ghi: đường GHI. Người gọi đã để dấu `bom_change` / `bom_status` cùng nhật ký thay đổi trong
#  cùng lượt gọi, và dữ liệu trả về là bản họ vừa có quyền sửa.
FORMULA_VIEW_EXEMPT = {
    "create_bom": "ghi: lập bản nháp", "update_bom": "ghi: sửa đầu phiếu", "save_bom_lines": "ghi: lưu dòng",
    "revise_bom": "ghi: lập bản thay", "activate_bom": "ghi: lên hiệu lực", "set_default_bom": "ghi: đặt mặc định",
    "retire_bom": "ghi: hết hiệu lực",
}
#  Tệp NGOÀI `modules/bom` được nhập hàm đọc định mức mà không gọi `log_formula_views` (nợ Kho: mỗi tệp một lý do thật).
EXTERNAL_CALLER_EXEMPT: dict[str, str] = {}


def _called_names(node) -> set[str]:
    out = set()
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call):
            f = sub.func
            out.add(f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else "")
    return out


def _route_functions(tree):
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and any(isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                                                     and isinstance(d.func.value, ast.Name) and d.func.value.id == "router"
                                                     for d in node.decorator_list):
            yield node


def test_every_bom_route_reading_formula_data_is_in_the_log_or_the_exempt_list():
    seen_logging, bad = set(), []
    for p in _py_files("modules/bom"):
        if "controller" not in p.name:
            continue
        for fn in _route_functions(ast.parse(p.read_text(encoding="utf-8"))):
            calls = _called_names(fn)
            if not calls & FORMULA_FUNCS and fn.name not in FORMULA_VIEW_ROUTES:
                continue
            logs = bool(calls & LOG_FUNCS)
            if fn.name in FORMULA_VIEW_ROUTES:
                seen_logging.add(fn.name)
                if not logs:
                    bad.append(f"{fn.name}: nằm trong danh sách ghi nhưng không gọi log_formula_views")
            elif fn.name not in FORMULA_VIEW_EXEMPT:
                bad.append(f"{_rel(p)}::{fn.name}: đường mới trả dữ liệu định mức, chưa khai ghi hay miễn")
            elif logs:
                bad.append(f"{fn.name}: khai miễn nhưng có gọi log_formula_views")
    assert not bad, bad
    assert seen_logging == FORMULA_VIEW_ROUTES, FORMULA_VIEW_ROUTES - seen_logging


def test_files_outside_bom_that_import_the_read_functions_must_log_views():
    bad = []
    for p in _py_files():
        rel = _rel(p)
        if rel.startswith("modules/bom/"):
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and (n.module or "").startswith("app.modules.bom")
                    for a in n.names}
        if imported & FORMULA_FUNCS and not (_called_names(tree) & LOG_FUNCS) and rel not in EXTERNAL_CALLER_EXEMPT:
            bad.append(f"{rel}: nhập {sorted(imported & FORMULA_FUNCS)} mà không gọi log_formula_views")
    assert not bad, bad


def test_log_formula_views_is_called_only_after_the_payload_is_built():
    """Nhật ký hỏng không được làm hỏng việc đọc: các đường đọc gọi hàm ghi SAU khi đã dựng dữ liệu trả về, và hàm tự nuốt lỗi."""
    text = (APP / "modules/bom/formula_view_log.py").read_text(encoding="utf-8")
    assert "except Exception" in text and "db.rollback()" in text


def test_record_many_inserts_with_one_statement_path_and_does_not_commit():
    text = (APP / "core/audit.py").read_text(encoding="utf-8")
    body = text[text.index("def record_many"):text.index("def record(")]
    code = body.split('"""')[2]                                       # bỏ docstring (nhắc từ "commit")
    assert "commit" not in code and "insert(AuditLog)" in code


def test_history_parent_keys_are_real_columns_and_never_masked():
    """Khóa cha dùng quy dòng con về cha phải là cột thật và KHÔNG bị che (lúc ghi hay lúc đọc), nếu không dòng con rơi hết."""
    from app.core import change_tracker
    from app.core.change_log_read_policy import READ_GATED_COLUMNS
    from app.modules.product_history.parent_resolver import SPECS
    deny = change_tracker._table_field_denylist()
    for spec in SPECS.values():
        assert spec.model.__tablename__ == spec.main_table
        for child in spec.children:
            cols = {c.name for c in child.model.__table__.columns}
            assert child.table == child.model.__tablename__ and child.parent_col in cols, child.table
            assert all(col in cols for col, _v in child.fixed)
            hidden = deny.get(child.table, frozenset()) | READ_GATED_COLUMNS.get(child.table, (None, frozenset()))[1]
            assert not ({child.parent_col} | {c for c, _v in child.fixed}) & hidden, child.table
            assert not change_tracker.is_sensitive_column(child.parent_col), child.table
            if child.via:
                assert any(c.table == child.via for c in spec.children)

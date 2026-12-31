"""duoc-CR-821 — bài CANH cửa định mức của AI (cấu trúc, không chạy nghiệp vụ): MỘT cửa có tên, khóa bằng AST (không dò chuỗi, nên
không lách được bằng `importlib`, `getattr` động, nhập cả module); mọi bảng của 13 mô hình + phiên xem công thức nằm dưới tiền tố bị
chặn GHI của bot quản trị.

GHI NỢ CÓ TÊN (người chốt: anh Được): kênh truy vấn quản trị của bot còn ĐỌC (SELECT) được `tab_bom_line`, `tab_change_log`...
(`policy.DATA_PLAN_READ = ACT`); chủ bot đã có shell nên chấp nhận. Cách chặn sau ghi ở `agent_hub/policy.py`
(`READ_DENY_TABLE_PREFIXES` + một nhánh ở `classify_sql`). Bài này KHÔNG khẳng định chặn ĐỌC.

GHI NỢ CÓ TÊN THỨ HAI (duoc-CR-825, người chốt: anh Được): khi công tắc `packaging_bom_source_shared` BẬT, Trợ lý AI đọc GIÁN TIẾP dòng vai 1 đến 5
của `tab_bom_line` qua công cụ giá bao bì (`assistant/tools/packaging_cost_tool.py` -> `packaging_cost/shared_bom_reader.py`), chỉ mã thành phần và
chi phí, không công thức vai khác; cam kết "AI chỉ qua một cửa" không còn đúng chữ cho riêng đường đó."""
import ast
import re
from pathlib import Path

import pytest

import app as _app_pkg

APP = Path(_app_pkg.__file__).resolve().parent
DOOR = APP / "modules/assistant/tools/product_bom_tool.py"
AI_DIRS = ("modules/assistant", "modules/agent_hub", "modules/agent_gateway")

#  Danh sách TRẮNG import của tệp cửa: (module, tên được nhập). Tên là None = chỉ cho phép đúng các tên trong tập.
ALLOWED_IMPORTS = {
    "__future__": {"annotations"},
    "fastapi": {"HTTPException"},
    "pydantic": {"ValidationError"},
    "app.core.bom_codes": {"BOM_SUPPLIER_SET", "BomStatus"},
    "app.core.logging_codes": {"AI_CHANNEL_MCP"},
    "app.core.request_context": {"current_ai_channel"},
    "app.core.scoping": {"apply_scope"},
    "app.modules.bom.content_access": {"ensure_product_bom_allowed"},     # duoc-CR-945: chỉ kiểm quyền, không trả dữ liệu
    "app.modules.bom.card_controller": {"get_card"},
    "app.modules.bom.controller": {"list_bom_headers"},
    "app.modules.bom.explode_controller": {"explode"},
    "app.modules.bom.schema": {"BomExplodeRequest"},
    "app.modules.product.model": {"Product"},
    ".base": {"ToolContext", "ToolSpec", "denied"},
    ".product_spec_common": {"DATA_NOT_INSTRUCTION", "clamp_int", "cut", "fmt_qty", "guarded", "page_of", "route_error", "to_decimal"},
    ".route_call": {"call_route"},
    ".salary_privacy": {"is_private_conversation"},
}
#  Route được phép gọi lại: danh sách tiêu đề (tìm bản, không dòng), thẻ sản phẩm, bung lượng. Không route nào khác.
ALLOWED_ROUTES = {"get_card", "list_bom_headers", "explode"}
FORBIDDEN_CALLS = {"__import__", "eval", "exec", "compile", "getattr", "setattr", "delattr", "globals", "locals", "vars", "importlib"}
FORBIDDEN_NAMES = {"BomLine", "Bom", "explode_bom", "pick_bom", "pick_boms", "where_used", "get_product_card", "serialize_bom_detail",
                   "select_bom", "load_bom_rows", "importlib", "log_formula_views", "log_detail_views", "log_lines_views"}


def _tree() -> ast.Module:
    return ast.parse(DOOR.read_text(encoding="utf-8"))


def _module_of(node: ast.ImportFrom) -> str:
    return "." * node.level + (node.module or "")


def test_cua_co_that_va_chi_import_trong_danh_sach_trang():
    assert DOOR.is_file()
    tree = _tree()
    seen = {}
    for node in ast.walk(tree):
        assert not isinstance(node, ast.Import), f"cấm `import x` trần ở tệp cửa (dòng {node.lineno}): chỉ `from ... import tên` có tên"
        if isinstance(node, ast.ImportFrom):
            names = {a.name for a in node.names}
            assert "*" not in names, node.lineno
            module = _module_of(node)
            assert module in ALLOWED_IMPORTS, f"module chưa khai trong danh sách trắng: {module} (dòng {node.lineno})"
            assert names <= ALLOWED_IMPORTS[module], f"{module} nhập thêm {sorted(names - ALLOWED_IMPORTS[module])}"
            seen.setdefault(module, set()).update(names)
    #  Mọi module của bom được nhập đều nằm trong tập route / lược đồ cho phép (không nhập module định mức nào khác).
    bom_modules = {m for m in seen if m.startswith("app.modules.bom")}
    assert bom_modules == {"app.modules.bom.card_controller", "app.modules.bom.content_access", "app.modules.bom.controller", "app.modules.bom.explode_controller",
                           "app.modules.bom.schema"}


def test_cam_importlib_eval_getattr_dong_va_ten_ham_loi_cua_dinh_muc():
    tree = _tree()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in FORBIDDEN_CALLS, f"{node.func.id}() ở dòng {node.lineno}"
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            assert node.func.attr not in FORBIDDEN_CALLS, f".{node.func.attr}() ở dòng {node.lineno}"
        if isinstance(node, ast.Name):
            assert node.id not in FORBIDDEN_NAMES, f"{node.id} ở dòng {node.lineno}"
        if isinstance(node, ast.Attribute):
            assert node.attr not in FORBIDDEN_NAMES, f".{node.attr} ở dòng {node.lineno}"
        if isinstance(node, ast.alias):
            assert node.name not in FORBIDDEN_NAMES and not node.name.startswith("importlib"), node.name
        #  Chuỗi trùng tên hàm / bảng định mức (lách bằng getattr(module, "explode_bom")) cũng không được có ngoài chú thích.
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) < 60:
            assert node.value not in FORBIDDEN_NAMES and not node.value.startswith("tab_bom"), repr(node.value)


def test_doi_so_dau_cua_moi_call_route_nam_trong_tap_route_cho_phep():
    tree = _tree()
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "call_route"]
    assert len(calls) == 4, "bốn chỗ gọi route: tìm bản (hai), thẻ, bung lượng"
    for call in calls:
        first = call.args[0]
        assert isinstance(first, ast.Name) and first.id in ALLOWED_ROUTES, f"đối số đầu call_route ở dòng {call.lineno} không nằm trong tập cho phép"
    assert {c.args[0].id for c in calls} == ALLOWED_ROUTES
    #  `call_route` không được truyền đi / gán lại (alias) — mọi lần dùng tên đó phải là hàm của một lời gọi.
    func_ids = {id(c.func) for c in calls}
    uses = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == "call_route" and isinstance(n.ctx, ast.Load)]
    assert all(id(n) in func_ids for n in uses)
    #  Tên route chỉ được dùng làm đối số đầu của call_route, không đem gọi trực tiếp.
    direct = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ALLOWED_ROUTES]
    assert direct == []


def test_chi_mot_tep_nhap_cong_cu_cong_thuc_la_so_cong_cu():
    """Dò bằng AST (câu `from ... import`), không dò chuỗi: chú thích nhắc tên tệp không tính."""
    users = []
    for sub in AI_DIRS:
        for p in (APP / sub).rglob("*.py"):
            if "__pycache__" in p.parts or p == DOOR:
                continue
            for node in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and (node.module or "").endswith("product_bom_tool"):
                    users.append(p.relative_to(APP).as_posix())
                elif isinstance(node, ast.ImportFrom) and any(a.name == "product_bom_tool" for a in node.names):
                    users.append(p.relative_to(APP).as_posix())
                elif isinstance(node, ast.Import) and any(a.name.endswith("product_bom_tool") for a in node.names):
                    users.append(p.relative_to(APP).as_posix())
    assert users == ["modules/assistant/tools/__init__.py"], users


def test_danh_sach_trang_cua_bai_canh_p6_chi_con_dung_mot_tep_cua():
    from test_san_pham_p6_canh_cr816 import AI_BOM_WHITELIST

    assert set(AI_BOM_WHITELIST) == {"modules/assistant/tools/product_bom_tool.py"}
    assert all(len(reason) > 20 for reason in AI_BOM_WHITELIST.values())
    assert (APP / "modules/agent_hub/policy.py").is_file()
    text = (APP / "modules/agent_hub/policy.py").read_text(encoding="utf-8")
    assert "tab_bom" not in text and "modules.bom" not in text and "BomLine" not in text   # prefix nằm ở core/ai_write_deny_tables.py


#  ── Quét AST MỌI tệp của ba thư mục AI (rà mã C2): ba dạng lách đã bị bắt ────────────────────────────────────────────────
#  Module mà AI không được nhập / dựng tên ngoài cửa của nó. Chữ cuối là phân đoạn ngay sau `app.modules.`.
BOM_FAMILY = {"bom", "product_history", "formula_view_session"}
MASTER_FAMILY = {"legal_name", "product_supplier_code"}
MASTER_DOOR = APP / "modules/assistant/tools/product_master_tool.py"
#  duoc-CR-903 (anh Được: "mcp cho các phần khác nữa"): cửa GHI tên pháp lý, chỉ tạo một tên và gắn tên có sẵn cho một mã, luôn qua đề xuất có
#  xác nhận. Không công thức, không hồ sơ / giấy tờ. Đúng các tên dưới đây, không hơn.
LEGAL_WRITE_DOOR = APP / "modules/assistant/tools/legal_name_draft.py"
LEGAL_WRITE_IMPORTS = {"app.modules.legal_name.model": {"LegalName", "LegalNameProduct"},
                       "app.modules.legal_name.lessee_names": {"load_lessee_names"}, "app.modules.legal_name.name_service": {"create_name"},
                       "app.modules.legal_name.product_link_service": {"link_products"}, "app.modules.legal_name.schema": {"LegalNameCreate"}}
#  Tệp được dùng `importlib` (dựng route theo tên lúc chạy): chính vì thế phải quét chuỗi tên và bảng khai của chúng.
IMPORTLIB_FILES = {"modules/assistant/change_service.py", "modules/assistant/tools/erp_read_tool.py", "modules/assistant/tools/report_summary_tool.py",
                   "modules/assistant/tools/approval_action_tool.py"}
DOTTED = re.compile(r"^(?:app\.modules\.)?(bom|product_history|formula_view_session|legal_name|product_supplier_code)\.")


def _ai_files():
    for sub in AI_DIRS:
        for p in (APP / sub).rglob("*.py"):
            if "__pycache__" not in p.parts:
                yield p


def _forbidden_for(p: Path) -> set[str]:
    if p == DOOR:
        return MASTER_FAMILY | {"product_history", "formula_view_session"}      # cửa định mức: chỉ `bom`
    if p == MASTER_DOOR:
        return BOM_FAMILY
    if p == LEGAL_WRITE_DOOR:
        return BOM_FAMILY | {"product_supplier_code"}
    return BOM_FAMILY | MASTER_FAMILY


def _imported_modules(p: Path, tree: ast.Module) -> list[tuple[int, str]]:
    """(dòng, phân đoạn đầu sau `app.modules.`) của mọi lệnh nhập, đã giải quyết import tương đối theo đường tệp."""
    pkg = ["app"] + list(p.relative_to(APP).parts[:-1])
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            base = pkg[:len(pkg) - (node.level - 1)] if node.level else []
            full = base + (node.module.split(".") if node.module else [])
            if full[:2] == ["app", "modules"]:
                if len(full) == 2:
                    found += [(node.lineno, a.name) for a in node.names]      # from app.modules import bom
                else:
                    found.append((node.lineno, full[2]))
        elif isinstance(node, ast.Import):
            for a in node.names:
                full = a.name.split(".")
                if full[:2] == ["app", "modules"] and len(full) > 2:
                    found.append((node.lineno, full[2]))
    return found


def test_quet_ast_moi_tep_ai_khong_nhap_module_dinh_muc_phap_ly_ngoai_cua():
    bad = []
    for p in _ai_files():
        tree = ast.parse(p.read_text(encoding="utf-8"))
        banned = _forbidden_for(p)
        bad += [f"{p.relative_to(APP)}:{line} nhập {mod}" for line, mod in _imported_modules(p, tree) if mod in banned]
    assert not bad, bad


def test_cua_ghi_ten_phap_ly_chi_nhap_dung_cac_ten_da_khai():
    seen = {}
    for node in ast.walk(ast.parse(LEGAL_WRITE_DOOR.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("app.modules.legal_name"):
            seen.setdefault(node.module, set()).update(a.name for a in node.names)
    assert seen == LEGAL_WRITE_IMPORTS


def test_quet_ast_chuoi_ten_route_dang_bom_dot_khong_co_ngoai_cua():
    """`_route("bom.explode_controller", ...)` dựng bằng importlib lúc chạy: không có chữ `modules.bom`, chỉ có chuỗi tên."""
    bad = []
    for p in _ai_files():
        tree = ast.parse(p.read_text(encoding="utf-8"))
        banned = _forbidden_for(p)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                m = DOTTED.match(node.value)
                if m and m.group(1) in banned:
                    bad.append(f"{p.relative_to(APP)}:{node.lineno} {node.value[:40]!r}")
            if isinstance(node, ast.Call):
                name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
                if name in ("_route", "import_module") and node.args and isinstance(node.args[0], ast.Constant):
                    head = str(node.args[0].value).removeprefix("app.modules.").split(".")[0]
                    if head in banned:
                        bad.append(f"{p.relative_to(APP)}:{node.lineno} {name}({node.args[0].value!r})")
    assert not bad, bad


def test_quet_ast_importlib_chi_o_ba_tep_da_khai_va_khong_ghep_chuoi_ten_module():
    for p in _ai_files():
        rel = p.relative_to(APP).as_posix()
        tree = ast.parse(p.read_text(encoding="utf-8"))
        users = [n for n in ast.walk(tree) if (isinstance(n, ast.Import) and any(a.name.split(".")[0] == "importlib" for a in n.names))
                 or (isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] == "importlib")
                 or (isinstance(n, ast.Name) and n.id == "__import__")]
        assert not users or rel in IMPORTLIB_FILES, f"{rel} dùng importlib / __import__ chưa khai: thêm vào IMPORTLIB_FILES kèm lý do"
        if rel in IMPORTLIB_FILES:
            #  Ở ba tệp này, mọi lời gọi `import_module` phải nhận đúng một f-string `app.modules.{biến}` (không ghép chữ để lách).
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "import_module":
                    arg = node.args[0]
                    if rel == "modules/assistant/change_service.py":        # tra bảng EXTERNAL_UNDO (được soi ở bài chạy thật bên dưới)
                        assert isinstance(arg, ast.Subscript) and getattr(arg.value, "id", "") == "EXTERNAL_UNDO", f"{rel}:{node.lineno}"
                        continue
                    assert isinstance(arg, ast.JoinedStr) and isinstance(arg.values[0], ast.Constant) \
                        and arg.values[0].value == "app.modules.", f"{rel}:{node.lineno}"


def test_bang_khai_erp_read_va_bao_cao_khong_tro_ve_module_dinh_muc_hay_phap_ly():
    """Bài chạy thật: nạp từng `list_route` / route báo cáo và soi `__module__` của hàm trả về (bắt cả tên dựng bằng chuỗi ghép)."""
    from app.modules.assistant.tools import erp_read_tool, report_summary_tool

    banned = BOM_FAMILY | MASTER_FAMILY
    seen = 0
    for table in (erp_read_tool.RESOURCES, erp_read_tool.OFFICE_RESOURCES):
        for key, res in table.items():
            if res.list_route is not None:
                mod = res.list_route().__module__
                assert mod.split(".")[2] not in banned, (key, mod)
                seen += 1
    for key, route in report_summary_tool.REPORTS.items():
        mod = route.load().__module__
        assert mod.split(".")[2] not in banned, (key, mod)
        seen += 1
    assert seen > 10
    from app.modules.assistant import change_service

    for entity, module in change_service.EXTERNAL_UNDO.items():
        assert module.split(".")[2] not in banned, (entity, module)


def test_tep_ngoai_danh_sach_trang_khong_co_chu_modules_bom():
    from test_san_pham_p6_canh_cr816 import AI_BOM_WHITELIST

    for sub in AI_DIRS:
        for p in (APP / sub).rglob("*.py"):
            rel = p.relative_to(APP).as_posix()
            if "__pycache__" in p.parts or rel in AI_BOM_WHITELIST:
                continue
            text = p.read_text(encoding="utf-8")
            assert "modules.bom" not in text and "tab_bom" not in text and "BomLine" not in text, rel


def test_tep_cong_cu_khong_cong_thuc_khong_cham_dinh_muc():
    for name in ("product_master_tool.py", "product_spec_common.py"):
        text = (APP / "modules/assistant/tools" / name).read_text(encoding="utf-8")
        assert "modules.bom" not in text and "BomLine" not in text and "tab_bom" not in text, name


# ── chặn GHI của bot quản trị ─────────────────────────────────────────────────────
def _thirteen_plus_session_tables() -> dict[str, str]:
    from app.core.base_model import Base
    import app.core.all_models  # noqa: F401 — nạp mọi mô hình vào registry
    from test_san_pham_p6_canh_cr816 import THIRTEEN_MODELS

    wanted = set(THIRTEEN_MODELS) | {"FormulaViewSession"}
    found = {m.class_.__name__: m.class_.__tablename__ for m in Base.registry.mappers if m.class_.__name__ in wanted}
    assert set(found) == wanted, f"thiếu mô hình trong registry: {wanted - set(found)}"
    return found


def test_moi_bang_cua_13_mo_hinh_va_phien_xem_nam_duoi_tien_to_bi_chan_ghi():
    from app.modules.agent_hub import policy

    tables = _thirteen_plus_session_tables()
    assert len(tables) == 14
    for model, table in tables.items():
        assert any(table.startswith(p) for p in policy.DATA_DENY_TABLE_PREFIXES), f"{model}: {table} chưa có tiền tố chặn GHI"
        assert policy.data_table_denied(table)


@pytest.mark.parametrize("verb_sql", ["UPDATE {t} SET note = 'x' WHERE id = 1", "INSERT INTO {t} (note) VALUES ('x')",
                                       "UPDATE `{t}` SET note = 'x' WHERE 1=1"])
def test_classify_sql_ghi_vao_bang_dinh_muc_bi_ra_lenh_cam(verb_sql):
    from app.modules.agent_hub import guardrails, policy

    for table in _thirteen_plus_session_tables().values():
        kind, _reason, tables = guardrails.classify_sql(verb_sql.format(t=table))
        assert kind == guardrails.SQL_WRITE and tables, (table, kind)
        assert all(policy.data_table_denied(t) for t in tables), table


def test_bang_khong_lien_quan_van_sua_duoc_va_chan_cu_con_nguyen():
    from app.modules.agent_hub import policy

    assert not policy.data_table_denied("tab_purchase_order") and not policy.data_table_denied("tab_supplier")
    assert not policy.data_table_denied("tab_packaging_bom")      # định mức BAO BÌ là phân hệ khác, không thuộc bảng bị chặn
    for table in ("tab_user", "tab_role", "tab_audit_log", "tab_change_log", "tab_agent_user_key"):
        assert policy.data_table_denied(table)


def test_bon_cong_cu_chi_doc_khong_phai_cong_cu_ghi_va_cong_thuc_co_ngan_sach_rieng():
    from app.modules.agent_hub import mcp

    four = {"product_bom_card", "product_bom_explode", "supplier_item_resolve", "product_legal_status"}
    assert four <= mcp.READ_TOOLS and not any(mcp.is_write_tool(n) for n in four)
    assert not four & (mcp.HIDDEN | set(mcp.MCP_RETIRED))
    assert mcp.FORMULA_TOOLS == {"product_bom_card", "product_bom_explode"}
    assert "supplier_item_resolve" in mcp.ROW_BUDGET_TOOLS

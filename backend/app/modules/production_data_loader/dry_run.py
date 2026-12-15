"""Chạy thử (duoc-CR-822, P7a đợt 1): đọc nguồn, chụp DB bằng phiên READ ONLY, lập kế hoạch, ghi báo cáo. KHÔNG ghi gì vào MySQL."""
import os
import time
from datetime import datetime

from .db_snapshot import load_snapshot
from .discrepancy_report import write_report
from .header_dictionary import NHAN_MAC, PHAP_LY, ROLES
from .plan_model import LEVEL_INFO, Plan
from .planner_attributes import plan_attributes
from .planner_catalogs import plan_brands, plan_processors
from .planner_legal import LegalPlanner
from .planner_products import ProductPlanner
from .sheet_reader import open_workbook, read_role
from .source_rows import SheetResult
from .summary_builder import build_sections
from .target_guard import check_output_dir, open_read_only_session
from .value_mapping import load_mapping


def read_sources(paths: dict[str, str | None], mapping, sheet_choice: dict[str, str]) -> tuple[dict[str, SheetResult], dict[str, float]]:
    """Đọc mọi vai của các tệp đã đưa vào; trả (kết quả theo vai, giây đọc theo vai). Lỗi cấu trúc là SourceError (dừng)."""
    results: dict[str, SheetResult] = {}
    timings: dict[str, float] = {}
    hints = mapping.get("sheet_hints")
    extra = mapping.get("headers")
    for kind in (NHAN_MAC, PHAP_LY):
        if not paths.get(kind):
            continue
        wb = open_workbook(paths[kind])
        try:
            for spec in (s for s in ROLES.values() if s.file_kind == kind):
                started = time.perf_counter()
                results[spec.role] = read_role(wb, spec, hints, {f: extra[f] for f in extra if f in spec.fields}, sheet_choice.get(spec.role))
                timings[spec.role] = time.perf_counter() - started
        finally:
            wb.close()
    return results, timings


def build_plan(results: dict[str, SheetResult], db, mapping) -> Plan:
    """Lập kế hoạch từ các vai đã đọc và phiên DB chỉ đọc. Thứ tự: thương hiệu, nơi gia công, pháp lý, mã, tính chất."""
    plan = Plan()
    snapshot = load_snapshot(db)
    brand_codes = plan_brands(plan, snapshot, mapping)
    processors = plan_processors(plan, snapshot, mapping, results.get("processor_list"))
    legal_keys: set[str] = set(snapshot.legal_by_key)
    plan.artifacts.update(snapshot=snapshot, brand_codes=brand_codes, processors=processors, mapping=mapping)
    if "legal_records" in results:
        legal_keys = LegalPlanner(plan, snapshot, mapping, processors).run(results["legal_records"])
    else:
        plan.notes.append("pháp lý: chưa đưa tệp pháp lý, không lập kế hoạch tên, hồ sơ; tên đăng ký của mã chỉ so với tên đã có trong DB")
    if any(r in results for r in ("master_list", "bottle_catalog", "carton_catalog", "label_catalog")):
        cands = ProductPlanner(plan, snapshot, mapping, brand_codes, legal_keys).run(results)
        plan_attributes(plan, snapshot, cands)
        plan.artifacts["cands"] = cands
    else:
        plan.notes.append("mã: chưa đưa tệp nhãn mác, không lập kế hoạch mã và tính chất")
    for role, res in results.items():
        if res.unmapped_columns:
            plan.disc("L15", LEVEL_INFO, role, 0, "", f"{res.unmapped_columns} cột", "cột không trường nào nhận")
    for block in mapping.defaulted:
        plan.disc("L16", LEVEL_INFO, "mapping", 0, "", block, "tệp ánh xạ không có khối này: dùng mặc định trong mã")
    return plan


def run(paths: dict[str, str | None], mapping_path: str | None, out_dir: str, sheet_choice: dict[str, str]) -> dict:
    """Một lượt chạy thử đầy đủ. Trả kế hoạch, tóm tắt (chỉ số đếm) và đường tệp báo cáo."""
    started = time.perf_counter()
    out = check_output_dir(out_dir)
    os.makedirs(out, exist_ok=True)
    mapping = load_mapping(mapping_path)
    results, timings = read_sources(paths, mapping, sheet_choice)
    t_read = time.perf_counter() - started
    session, target = open_read_only_session()
    try:
        plan = build_plan(results, session, mapping)
    finally:
        session.close()
    context = {"chế độ": "thu (chạy thử, phiên READ ONLY, không ghi database)", "database": target.database, "máy chủ": target.hostname,
               "đọc nguồn (giây)": round(t_read, 1), "khối ánh xạ dùng mặc định (L16)": ", ".join(mapping.defaulted) or "không"}
    context.update({f"đọc vai {role} (giây)": round(sec, 1) for role, sec in timings.items()})
    context["lập kế hoạch xong (giây)"] = round(time.perf_counter() - started, 1)
    sections = build_sections(plan, results, context)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    xlsx, md = os.path.join(out, f"bao-cao-lech-{stamp}.xlsx"), os.path.join(out, f"tom-tat-chay-thu-{stamp}.md")
    write_report(xlsx, md, plan, sections, results)
    return {"plan": plan, "results": results, "xlsx": xlsx, "md": md, "sections": sections, "timings": timings,
            "elapsed": round(time.perf_counter() - started, 1)}

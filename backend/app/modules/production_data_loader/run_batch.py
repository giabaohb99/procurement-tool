"""Lượt GHI của P7a (duoc-CR-822, phase 02 mục 1, 3): kiểm đích trên KẾT NỐI THẬT -> khóa cả lượt -> lô nạp -> bộ ghi tám bước -> đối chiếu.

Kế hoạch (chỉ đọc) chạy trước và đóng phiên; quyết định ghi hay không là của từng đối tượng sau khi khóa và đọc lại (A5).
"""
import os
import time
from datetime import datetime

from app.core.logging_codes import ACTOR_KIND_SCRIPT, SOURCE_SCRIPT
from app.core.named_lock import LockBusy, named_lock
from app.core.request_context import open_context

from .apply_catalogs import apply_brands, apply_processors, brand_names
from .apply_legal import apply_names, apply_records
from .apply_links_attributes import apply_links, apply_options, apply_values, attribute_items
from .apply_products import apply_products, apply_statuses
from .applier_core import Runner
from .backup_gate import ensure_backup
from .batch_record import close_batch, fail_stale_batches, open_batch
from .change_log_batching import ChangeLogBatcher
from .db_snapshot import load_snapshot
from .discrepancy_report import write_report
from .dry_run import build_plan, read_sources
from .legal_items import build_legal_items
from .loader_account import ensure_loader_user
from .planner_catalogs import ProcessorIndex
from .reconcile import before_after_rows, count_tables, plan_vs_actual_rows
from .source_rows import SourceError
from .summary_builder import build_sections
from .target_guard import check_output_dir, decide_write_target, read_connection_facts
from .value_mapping import load_mapping

MAX_AUDIT_ROWS = 60_000          # trần dòng nhật ký hành động dự kiến; vượt cần --chap-nhan-nhat-ky-lon


def estimate_audit_rows(plan) -> int:
    e = plan.entity_ops
    return (e[("tab_product", "ADD")] + e[("tab_product", "UPDATE")] + e[("product_status", "UPDATE")] + e[("product_legal_link", "ADD")]
            + 3 * e[("tab_legal_record", "ADD")] + e[("tab_legal_name", "ADD")] + min(e[("tab_attribute_value", "ADD")], e[("tab_product", "ADD")] + e[("tab_product", "UPDATE")]))


def run_steps(runner, plan, results, session_factory, user_id: int, batch_id: int) -> None:
    """Tám bước ghi theo thứ tự của phase 02 mục 3 (bước 0 và 11 nằm ở `apply_run`)."""
    art, mapping = plan.artifacts, plan.artifacts["mapping"]
    apply_processors(runner, art["snapshot"], mapping, results.get("processor_list"), user_id)
    brand_ids = apply_brands(runner, plan, brand_names(results, mapping), user_id)
    with session_factory() as db:
        fresh = load_snapshot(db)                      # cờ nơi gia công đã bật: tra phạm vi theo bản mới
    processors = ProcessorIndex(fresh, mapping)
    if "legal_records" in results:
        names, records, per_name = build_legal_items(results["legal_records"].rows, mapping)
        name_ids = apply_names(runner, names, user_id)
        apply_records(runner, records, per_name, name_ids, fresh, processors, mapping, user_id)
    cands = art.get("cands", {})
    if not cands:
        return
    product_ids = apply_products(runner, cands, art["snapshot"], brand_ids, user_id)
    apply_statuses(runner, cands, product_ids, batch_id, user_id)
    with session_factory() as db:
        after = load_snapshot(db)
    name_by_key = {key: after.legal_by_code[code]["id"] for key, code in after.legal_by_key.items()}
    apply_links(runner, cands, product_ids, name_by_key, user_id)
    items = {key: attribute_items(c) for key, c in cands.items()}
    apply_options(runner, items, session_factory, user_id)
    apply_values(runner, cands, items, product_ids, session_factory, user_id)


def apply_run(paths: dict, mapping_path: str | None, out_dir: str, sheet_choice: dict, *, session_factory=None, allow_local: bool = False,
              confirm_db: str = "", confirm_machine: str = "", accept_big_log: bool = False, nap_ms: int = 0,
              backup_file: str | None = None, backup_run=None) -> dict:
    started = time.perf_counter()
    out = check_output_dir(out_dir)
    os.makedirs(out, exist_ok=True)
    mapping = load_mapping(mapping_path)
    results, _timings = read_sources(paths, mapping, sheet_choice)
    if session_factory is None:
        from app.core.database import SessionLocal as session_factory
    with session_factory() as db:                      # kiểm đích TRƯỚC mọi việc ghi, trên kết nối thật
        facts = read_connection_facts(db)
        mode = decide_write_target(facts, allow_local=allow_local, confirm_db=confirm_db, confirm_machine=confirm_machine)
        backup = ""
        if mode == "local":                            # cổng sao lưu: đường local không có bản sao lưu mới thì không ghi gì
            backup = os.path.basename(ensure_backup(out, facts.database, backup_file, backup_run))
        user_id = ensure_loader_user(db)
        plan = build_plan(results, db, mapping)
        before = count_tables(db)
    estimate = estimate_audit_rows(plan)
    if estimate > MAX_AUDIT_ROWS and not accept_big_log:
        raise SourceError(f"dự kiến {estimate} dòng nhật ký hành động, vượt trần {MAX_AUDIT_ROWS}: cần --chap-nhan-nhat-ky-lon")
    try:
        with named_lock(f"{facts.database}:p7_import", 0):
            outcome = _locked_run(plan, results, session_factory, user_id, nap_ms, plan_total=sum(r.total_rows for r in results.values()))
    except LockBusy as exc:
        raise SourceError("đang có một lượt nạp khác chạy (khóa p7_import)") from exc
    runner, batcher, batch_id, ok, ctx = outcome
    with session_factory() as db:
        after = count_tables(db)
    elapsed = round(time.perf_counter() - started, 1)
    context = {"chế độ": f"ghi ({mode})", "database": facts.database, "sao lưu trước khi ghi": backup or "không cần (bản sao)", "lô nạp": batch_id, "kết thúc": "xong" if ok else "LỖI giữa chừng",
               "tổng thời gian (giây)": elapsed, "việc đã chạy": runner.unit_total, "dòng nhật ký thay đổi ghi": batcher.written,
               "đỉnh ctx.changes giữa hai lần flush": batcher.peak_pending, "dòng nhật ký hành động tăng": after["tab_audit_log"] - before["tab_audit_log"]}
    sections = build_sections(plan, results, context)
    sections.append(("Đối chiếu kế hoạch với thực ghi", plan_vs_actual_rows(plan, runner.entities)))
    sections.append(("Số đếm bảng trước và sau nạp", before_after_rows(before, after)))
    sections.append(("Việc theo bước và kết cục", [["bước", "kết cục", "số"]] + [[s, o, n] for (s, o), n in sorted(runner.counts.items())]))
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    xlsx, md = os.path.join(out, f"bao-cao-lech-ghi-{stamp}.xlsx"), os.path.join(out, f"tom-tat-ghi-{stamp}.md")
    write_report(xlsx, md, plan, sections, results)
    return {"plan": plan, "ok": ok, "xlsx": xlsx, "md": md, "sections": sections, "elapsed": elapsed, "batch_id": batch_id,
            "before": before, "after": after, "runner": runner}


def _locked_run(plan, results, session_factory, user_id: int, nap_ms: int, plan_total: int):
    with session_factory() as db:
        fail_stale_batches(db, user_id)
        batch_id = open_batch(db, user_id, plan_total)
    ok = True
    with open_context(SOURCE_SCRIPT, user_id=user_id, actor_kind=ACTOR_KIND_SCRIPT) as ctx:
        batcher = ChangeLogBatcher(ctx)
        runner = Runner(session_factory, plan, batcher, nap_ms)
        try:
            run_steps(runner, plan, results, session_factory, user_id, batch_id)
        except Exception:  # noqa: BLE001  lô FAILED kèm số đếm tới lúc dừng, rồi báo lại cho người chạy
            ok = False
            raise
        finally:
            batcher.flush()
            e, c = runner.entities, runner.counts
            created = sum(n for (_t, op), n in e.items() if op == "ADD")
            updated = sum(n for (_t, op), n in e.items() if op == "UPDATE")
            skipped = sum(n for (_s, o), n in c.items() if o == "skipped")
            failed = sum(n for (_s, o), n in c.items() if o == "failed")
            summary = f"thêm {created}, điền ô trống {updated}, bỏ qua {skipped}, lỗi {failed}" + ("" if ok else "; dừng giữa chừng")
            with session_factory() as db:
                close_batch(db, batch_id, user_id, ok=ok, created=created, updated=updated, skipped=skipped, failed=failed, summary=summary)
            batcher.flush()
    return runner, batcher, batch_id, ok, ctx


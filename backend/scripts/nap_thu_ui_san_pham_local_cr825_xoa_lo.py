"""Dọn đúng lô nạp thử giao diện: chỉ đụng mã `THUUI-*`, tên pháp lý mang `[THU UI]`, và bản giả `DEMO*` của bao-CR-818. Không đụng `THU825_*`, `ZZ-*`."""
import json

from sqlalchemy import text

from .nap_thu_ui_san_pham_local_cr825_chung import CODE_PREFIX, MARK, Ctx
from .nap_thu_ui_san_pham_local_cr825_phap_ly import DEMO_FILE
from .nap_thu_ui_san_pham_local_cr825_tai_khoan import delete_accounts


def _ids(ctx: Ctx, sql: str, **p) -> list[int]:
    return [r[0] for r in ctx.db.execute(text(sql), p)]


def _purge_logs(ctx: Ctx, entity: str, table: str, ids: list[int]) -> None:
    """Xóa dòng nhật ký và lịch sử thay đổi của các id (cả lô dưới 500 dòng nên dùng IN thẳng)."""
    if not ids:
        return
    marks = ",".join(str(int(i)) for i in ids)
    ctx.db.execute(text(f"delete from tab_audit_log where entity = :e and entity_id in ({marks})"), {"e": entity})
    ctx.db.execute(text(f"delete from tab_change_log where table_name = :t and row_id in ({marks})"), {"t": table})


def delete_batch(ctx: Ctx) -> None:
    """Xóa theo thứ tự phụ thuộc: phiên xem, định mức, cặp mã, pháp lý, mã sản phẩm, bản giả gia công, phiên đăng nhập tạo ra."""
    from app.modules.product.model import Product
    from app.modules.product.service import delete_product_with_links
    from scripts.seed_demo_processor_docs import remove

    pids = _ids(ctx, "select id from tab_product where code like :c", c=CODE_PREFIX + "%")
    bom_ids = _ids(ctx, f"select id from tab_bom where product_id in ({','.join(map(str, pids)) or '0'})")
    if bom_ids:
        marks = ",".join(map(str, bom_ids))
        ctx.db.execute(text(f"delete from tab_formula_view_session where bom_id in ({marks})"))
        ctx.db.execute(text(f"update tab_bom set replaces_bom_id = null where id in ({marks})"))
        ctx.db.execute(text(f"delete from tab_bom_line where bom_id in ({marks})"))
        _purge_logs(ctx, "bom", "tab_bom", bom_ids)
        ctx.db.execute(text(f"delete from tab_bom where id in ({marks})"))
    pair_ids = _ids(ctx, "select id from tab_product_supplier_code where supplier_item_code like :c", c=CODE_PREFIX + "%")
    if pair_ids:
        ctx.db.execute(text(f"delete from tab_product_supplier_code where id in ({','.join(map(str, pair_ids))})"))
    _purge_logs(ctx, "product_supplier_code", "tab_product_supplier_code", pair_ids)
    name_ids = _ids(ctx, "select id from tab_legal_name where name like :m", m=MARK + "%")
    if pids:
        #  Cố ý UPDATE thô: các mã này sắp bị xóa ngay bên dưới nên bộ đồng bộ sản phẩm (P1) không còn việc để làm;
        #  chỉ cần gỡ khóa ngoài `legal_name_id` trước khi xóa tên pháp lý thử. Chỉ áp cho mã tiền tố của lô thử.
        ctx.db.execute(text(f"update tab_product set legal_name_id = null where id in ({','.join(map(str, pids))})"))
    if name_ids:
        names = ",".join(map(str, name_ids))
        rec_ids = _ids(ctx, f"select id from tab_legal_record where legal_name_id in ({names})")
        if rec_ids:
            recs = ",".join(map(str, rec_ids))
            for table in ("tab_legal_document", "tab_legal_record_party", "tab_legal_record_scope"):
                ctx.db.execute(text(f"delete from {table} where legal_record_id in ({recs})"))
            ctx.db.execute(text(f"delete from tab_legal_record where id in ({recs})"))
        ctx.db.execute(text(f"delete from tab_legal_name where id in ({names})"))
        _purge_logs(ctx, "legal_name", "tab_legal_name", name_ids)
    ctx.db.commit()
    for pid in pids:
        obj = ctx.db.get(Product, pid)
        delete_product_with_links(ctx.db, obj)
    ctx.db.commit()
    _purge_logs(ctx, "product", "tab_product", pids)
    ctx.db.execute(text("delete from tab_login_session where user_agent = 'nap-thu-ui'"))
    ctx.db.commit()
    accounts = delete_accounts(ctx)
    counts = remove(ctx.db, json.loads(DEMO_FILE.read_text(encoding="utf-8")), apply=True)
    ctx.say(f"Đã dọn: {len(pids)} mã sản phẩm, {len(bom_ids)} bản định mức, {len(pair_ids)} cặp mã, {len(name_ids)} tên pháp lý, {accounts} tài khoản vai mfg_*; "
            f"bản giả gia công: {counts['suppliers']} nhà cung cấp, {counts['contracts']} hợp đồng, {counts['licenses']} giấy phép.")

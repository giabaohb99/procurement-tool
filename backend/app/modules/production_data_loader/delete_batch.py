"""Xóa lô nạp `--xoa-lo` (duoc-CR-822, phase 02 mục 4.2, 9): CHỈ bản ghi do tài khoản nạp liệu tạo trong khung giờ của lô VÀ còn nguyên.

"Còn nguyên" = `updated_by` vẫn là tài khoản nạp liệu (người đã sửa thì `updated_by` đổi, bản đó giữ). Mã gắn chứng từ, tên pháp lý còn mã
trỏ tới... bị service từ chối (400) thì bỏ qua và đếm. KHÔNG hoàn tác điền ô trống của mã đã có và cờ nơi gia công (không có bản chụp trước).
"""
from collections import Counter
from datetime import timedelta

from sqlalchemy import select

from app.modules.import_tool.model import ImportBatch, ImportStatus
from app.modules.legal_name.model import LegalName, LegalRecord
from app.modules.legal_name.name_service import delete_name
from app.modules.legal_name.record_service import delete_record
from app.modules.product.model import Product, ProductBrand
from app.modules.product.service import delete_product
from app.modules.product_attribute.model import AttributeOption
from app.modules.product_attribute.option_service import delete_option

from .applier_core import Runner
from .batch_record import PRODUCT_MASTER
from .loader_account import ensure_loader_user
from .plan_model import Plan
from .source_rows import SourceError


MARGIN = timedelta(seconds=1)      # đệm làm tròn giây giữa `created_at` (giây) và giờ lô; tài khoản nạp liệu không ai dùng nên đệm vô hại


def _untouched(model, user_id: int, start, end):
    return (model.created_by == user_id, model.updated_by == user_id, model.created_at >= start - MARGIN, model.created_at <= end + MARGIN)


def delete_batch(session_factory, batch_id: int) -> Counter:
    """Xóa theo thứ tự ngược lúc nạp: mã (kéo giá trị tính chất), hồ sơ, tên, nhãn lựa chọn, thương hiệu. Trả số đã xóa / bỏ qua."""
    with session_factory() as db:
        batch = db.get(ImportBatch, batch_id)
        if batch is None or batch.module != PRODUCT_MASTER:
            raise SourceError("không có lô nạp sản phẩm với số này")
        if batch.status not in (int(ImportStatus.DONE), int(ImportStatus.FAILED)) or batch.started_at is None:
            raise SourceError("chỉ xóa được lô đã xong hoặc đã lỗi")
        start, end = batch.started_at, batch.finished_at
        user_id = ensure_loader_user(db)
        if end is None:
            raise SourceError("lô chưa có giờ kết thúc")
        targets = {
            "product": [pid for (pid,) in db.execute(select(Product.id).where(*_untouched(Product, user_id, start, end)))],
            "record": [rid for (rid,) in db.execute(select(LegalRecord.id).where(*_untouched(LegalRecord, user_id, start, end)))],
            "name": [nid for (nid,) in db.execute(select(LegalName.id).where(*_untouched(LegalName, user_id, start, end)))],
            "option": [(oid, aid) for oid, aid in db.execute(select(AttributeOption.id, AttributeOption.attribute_id)
                                                             .where(*_untouched(AttributeOption, user_id, start, end)))],
            "brand": [bid for (bid,) in db.execute(select(ProductBrand.id).where(*_untouched(ProductBrand, user_id, start, end)))],
        }
    runner = Runner(session_factory, Plan())
    for pid in targets["product"]:
        runner.run("xoa_ma", "", 0, "", lambda db, pid=pid: (delete_product(db, pid, user_id), "deleted")[1])
    for rid in targets["record"]:
        runner.run("xoa_ho_so", "", 0, "", lambda db, rid=rid: (delete_record(db, rid, user_id), "deleted")[1])
    for nid in targets["name"]:
        runner.run("xoa_ten", "", 0, "", lambda db, nid=nid: (delete_name(db, nid, user_id), "deleted")[1])
    for oid, aid in targets["option"]:
        runner.run("xoa_nhan", "", 0, "", lambda db, oid=oid, aid=aid: (delete_option(db, aid, oid, user_id), "deleted")[1])
    for bid in targets["brand"]:
        def drop_brand(db, bid=bid):
            db.delete(db.get(ProductBrand, bid))
            db.commit()
            return "deleted"
        runner.run("xoa_thuong_hieu", "", 0, "", drop_brand)
    return Counter({f"{s}:{o}": n for (s, o), n in runner.counts.items()})

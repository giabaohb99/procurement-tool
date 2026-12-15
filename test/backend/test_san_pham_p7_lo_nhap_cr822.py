"""P7a đợt 2, lô nạp mã 25 và xóa lô (duoc-CR-822): lô chỉ số đếm, lô treo bị đánh FAILED, màn không hoàn tác, xóa chỉ bản ghi còn nguyên."""
from fastapi import HTTPException
from san_pham_p7_ghi_dung_chung_cr822 import base_data, candidate, factory_of, runner_for, snapshot
from sqlalchemy import func, select

from app.modules.import_tool import service as import_service
from app.modules.import_tool.model import ImportBatch, ImportMode, ImportModule, ImportStatus
from app.modules.product.model import Product
from app.modules.production_data_loader.apply_products import apply_products
from app.modules.production_data_loader.batch_record import close_batch, fail_stale_batches, open_batch
from app.modules.production_data_loader.delete_batch import delete_batch


def test_module_25_is_in_production_group_and_screen_revert_is_refused(db):
    assert int(ImportModule.PRODUCT_MASTER) == 25 and ImportModule.PRODUCT_MASTER in import_service._SUBSYSTEM_MODULES["production"]
    d = base_data(db)
    batch_id = open_batch(db, d["user"], 5)
    close_batch(db, batch_id, d["user"], ok=True, created=3, updated=1, skipped=0, failed=0, summary="thêm 3, điền ô trống 1")
    batch = db.get(ImportBatch, batch_id)
    res = import_service.revert_batch(db, batch, d["user"])
    assert res["ok"] is False and "dòng lệnh" in res["message"]
    assert batch.status == int(ImportStatus.DONE) and batch.mode == int(ImportMode.APPLY) and batch.error_summary == "thêm 3, điền ô trống 1"


def test_one_summary_audit_row_per_batch_and_stale_running_batch_is_failed(db):
    from app.modules.audit.model import AuditLog
    d = base_data(db)
    old = open_batch(db, d["user"], 1)                       # tiến trình trước bị giết: còn RUNNING
    assert fail_stale_batches(db, d["user"]) == 1
    db.expire_all()
    assert db.get(ImportBatch, old).status == int(ImportStatus.FAILED)
    new = open_batch(db, d["user"], 1)
    close_batch(db, new, d["user"], ok=True, created=1, updated=0, skipped=0, failed=0, summary="thêm 1")
    rows = db.execute(select(AuditLog).where(AuditLog.action == "import")).scalars().all()
    assert len(rows) == 1 and rows[0].doc_code == f"LO-{new}" and rows[0].message == "thêm 1"


def test_delete_batch_removes_only_untouched_records_created_by_the_batch(db):
    d = base_data(db)
    cands = {c.key: c for c in (candidate("NH060", "A", d["unit"], d["group"]), candidate("NH061", "B", d["unit"], d["group"]))}
    batch_id = open_batch(db, d["user"], 2)
    apply_products(runner_for(db), cands, snapshot(), {}, d["user"])
    close_batch(db, batch_id, d["user"], ok=True, created=2, updated=0, skipped=0, failed=0, summary="thêm 2")
    db.add(Product(code="NH099", name="Của người dùng", created_by=7, updated_by=7))
    touched = db.execute(select(Product).where(Product.code == "NH061")).scalars().one()
    touched.updated_by = 7                                    # người đã sửa NH061 sau lô
    db.commit()
    done = delete_batch(factory_of(db), batch_id)
    left = set(db.execute(select(Product.code)).scalars())
    assert left == {"NH061", "NH099"} and done["xoa_ma:deleted"] == 1
    assert db.execute(select(func.count()).select_from(ImportBatch)).scalar() == 1


def test_api_refuses_upload_commit_and_revert_of_a_module_25_batch(db, monkeypatch):
    """Ba đường HTTP của màn Nhập dữ liệu đều trả 400 với lô nạp sản phẩm (gác quyền để riêng, đã có bài của import_tool)."""
    import io
    from types import SimpleNamespace

    import pytest
    from fastapi import UploadFile

    from app.modules.import_tool import controller
    monkeypatch.setattr(controller, "_guard", lambda *a, **k: None)
    monkeypatch.setattr(controller, "_guard_module", lambda *a, **k: None)
    d = base_data(db)
    batch_id = open_batch(db, d["user"], 1)
    close_batch(db, batch_id, d["user"], ok=True, created=1, updated=0, skipped=0, failed=0, summary="thêm 1")
    user = SimpleNamespace(id=d["user"])
    with pytest.raises(HTTPException) as up:
        controller.upload_import(module=25, mode=0, file=UploadFile(io.BytesIO(b"x"), filename="a.xlsx"), db=db, user=user)
    with pytest.raises(HTTPException) as commit:
        controller.commit_import(batch_id, db=db, user=user)
    with pytest.raises(HTTPException) as revert:
        controller.revert_import(batch_id, db=db, user=user)
    assert (up.value.status_code, commit.value.status_code, revert.value.status_code) == (400, 400, 400)
    assert "dòng lệnh" in up.value.detail and "dòng lệnh" in revert.value.detail

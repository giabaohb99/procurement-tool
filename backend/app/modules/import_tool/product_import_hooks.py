"""Điểm cắm xóa / hoàn tác của adapter Excel danh mục `PRODUCT` (duoc-CR-809, P1).

Tách khỏi `catalog_import.py` để tệp khung không phình thêm. Bốn việc:
- `product_before_delete`: dòng *xóa* của Excel đi qua bộ đếm chứng từ như nút xóa (còn chứng từ thì 400), rồi xóa dây ảnh.
- `product_revert_blockers`: hoàn tác lô mà mã do lô tạo nay đã có chứng từ thì TỪ CHỐI CẢ LƯỢT kèm danh sách mã
  (khuôn ai-CR-169 / `revert_blockers` của Nhân sự), không xóa mã nào.
- `product_before_revert_delete`: nhánh hoàn tác xóa mã do lô tạo thì dây ảnh đi theo mã.

- `reference_revert_blockers`: cùng ý cho adapter Đơn vị tính / Phân loại: bản ghi do lô tạo mà nay đã có mã trỏ tới (bằng
  khóa ngoài thật `stock_unit_id` / `item_group_id`, hoặc bằng chữ) thì từ chối cả lượt, không để hoàn tác đụng khóa ngoài và trả 500.

`product.service` nạp trong thân hàm để khỏi vòng import với `catalog_import`.
"""
from sqlalchemy.orm import Session

from app.modules.product.model import Product

#  `ImportChange.was_new`: 0 = sửa · 1 = tạo mới · 2 = đã xóa (xem `catalog_import.apply`).
_WAS_NEW_CREATED = 1


def product_before_delete(db: Session, obj: Product) -> None:
    """Dòng xóa Excel: ném 400 nếu mã còn chứng từ, không thì xóa dây ảnh (nơi gọi tự `db.delete`)."""
    from app.modules.product import service

    service.ensure_deletable(db, obj)
    service.delete_product_links(db, obj)


def supplier_before_delete(db: Session, obj) -> None:
    """Dòng xóa Excel của Nhà cung cấp (duoc-CR-815, quyết 15): đi qua bộ đếm như nút xóa. Còn chứng từ hay cặp mã nhà cung cấp thì
    ném 400 (dòng đó báo lỗi, không xóa). Trước đây dòng xóa xóa thẳng, không qua bộ đếm."""
    from app.modules.supplier import service

    service.ensure_deletable(db, obj)


def unit_before_delete(db: Session, obj) -> None:
    """Dòng xóa Excel của Đơn vị tính (duoc-CR-815, rà mã G1): đi qua sổ chặn xóa như nút xóa, nên đơn vị còn mã, chứng từ, định mức hay cặp
    mã nhà cung cấp (đơn vị bên họ) trỏ tới thì ném 400 nói rõ ở đâu, thay vì câu chung *có thể đang được tham chiếu* của khóa ngoài."""
    from app.core import reference_guard

    reference_guard.ensure_deletable(db, "unit", obj)


def product_before_revert_delete(db: Session, obj: Product) -> None:
    """Hoàn tác xóa mã do lô tạo: dây ảnh đi theo. Chứng từ đã được `product_revert_blockers` chặn từ trước."""
    from app.modules.product import service

    service.delete_product_links(db, obj)


def product_revert_blockers(db: Session, changes, user_id: int, batch) -> list[str]:
    """Mỗi mã do lô tạo mà nay còn chứng từ: một dòng `<mã>: đang được dùng ở ...`. Rỗng = hoàn tác được."""
    from app.modules.product import service

    problems: list[str] = []
    for ch in changes:
        if int(ch.was_new or 0) != _WAS_NEW_CREATED:
            continue
        obj = db.get(Product, ch.survey_id)       # survey_id = id bản ghi (dùng chung cho mọi lô danh mục)
        if not obj:
            continue
        refs = service.count_references(db, obj.code)
        if refs:
            problems.append(f"{obj.code}: đang được dùng ở " + ", ".join(f"{n} {label}" for label, n in refs))
    return problems


def reference_revert_blockers(entity: str, model):
    """Tạo hàm `revert_blockers` cho adapter danh mục có sổ chặn xóa (`reference_guard`) khai ở `catalog/references.py`.

    Dòng nào do lô TẠO (`was_new = 1`) mà nay còn chỗ tham chiếu thì ghi một dòng `<tên>: đang được dùng ở ...`.
    """
    def blockers(db: Session, changes, user_id: int, batch) -> list[str]:
        from app.core import reference_guard
        from app.modules.catalog import references  # noqa: F401 — bảo đảm sổ đã đăng ký
        from app.modules.legal_name import references as _legal_references  # noqa: F401  duoc-CR-812: chặn của Công ty / thương hiệu

        problems: list[str] = []
        for ch in changes:
            if int(ch.was_new or 0) != _WAS_NEW_CREATED:
                continue
            obj = db.get(model, ch.survey_id)
            if not obj:
                continue
            refs = reference_guard.count_references(db, entity, obj)
            if refs:
                problems.append(f"{obj.name}: đang được dùng ở " + ", ".join(f"{n} {label}" for label, n in refs))
        return problems
    return blockers


def supplier_revert_blockers(db: Session, changes, user_id: int, batch) -> list[str]:
    """Hoàn tác lô Nhà cung cấp (duoc-CR-812): NCC do lô tạo mà nay còn chứng từ hay nằm trong hồ sơ pháp lý (bên, giấy tờ,
    phạm vi) thì từ chối cả lượt, kèm một dòng `<mã>: đang được dùng ở ...`. Nhà cung cấp không dùng sổ `reference_guard`."""
    from app.modules.supplier import service
    from app.modules.supplier.model import Supplier

    problems: list[str] = []
    for ch in changes:
        if int(ch.was_new or 0) != _WAS_NEW_CREATED:
            continue
        obj = db.get(Supplier, ch.survey_id)
        if not obj:
            continue
        refs = service.count_references(db, obj.code)
        if refs:
            problems.append(f"{obj.code}: đang được dùng ở " + ", ".join(f"{n} {label}" for label, n in refs))
    return problems

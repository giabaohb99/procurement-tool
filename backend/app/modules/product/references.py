"""Các bảng đang trỏ tới mã sản phẩm: một chỗ khai cho cả đếm một mã lẫn đếm cả lô (tách khỏi `service.py`, duoc-CR-909)."""
from sqlalchemy import func
from sqlalchemy.orm import Session

from .model import Product


def list_reference_columns() -> list[tuple[str, object, str]]:
    """Trả `(nhãn, cột, "code" | "id")` của mọi chỗ trỏ tới mã. Thêm bảng mới thì thêm một dòng ở đây.

    `tab_product` là bảng SKU: các bảng Thu mua, Kho nối bằng chuỗi mã, không có khóa ngoài (xem
    `doc/erp/mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md`); pháp lý, định mức, mã nhà cung cấp trỏ bằng id.
    ⚠️ KHÔNG lọc theo phạm vi dữ liệu, cố ý: chốt toàn vẹn phải đếm hết.
    """
    from app.modules.bom.model import Bom, BomLine
    from app.modules.goods_receipt.model import GoodsReceipt
    from app.modules.inventory.model import Inventory, InventoryMove
    from app.modules.legal_name.model import LegalRecordScope
    from app.modules.product_supplier_code.model import ProductSupplierCode
    from app.modules.purchase_history.model import PurchaseHistory
    from app.modules.purchase_order.model import POItem
    from app.modules.purchase_request.model import PurchaseRequestItem
    from app.modules.stock.model import StockBalance, StockDocLine, StockLevel, StockLot
    from app.modules.survey_request.model import SurveyRequestOption

    return [
        ("dòng yêu cầu mua hàng", PurchaseRequestItem.product_code, "code"),
        ("dòng đơn mua hàng", POItem.product_code, "code"),
        ("phiếu nhập kho", GoodsReceipt.product_code, "code"),
        ("dòng tồn kho", Inventory.product_code, "code"),
        ("phát sinh kho", InventoryMove.product_code, "code"),
        ("lịch sử mua hàng", PurchaseHistory.product_code, "code"),
        ("phương án yêu cầu báo giá", SurveyRequestOption.system_product_code, "code"),
        #  bao-CR-810: Kho sản xuất trỏ sản phẩm bằng id có khóa ngoài thật; bảng nào cũng chép `product_code` nên đếm theo mã.
        ("dòng phiếu kho sản xuất", StockDocLine.product_code, "code"),
        ("dòng tồn kho sản xuất", StockBalance.product_code, "code"),
        ("lô hàng", StockLot.product_code, "code"),
        ("mức tồn tối thiểu", StockLevel.product_code, "code"),
        #  duoc-CR-812: hồ sơ pháp lý trỏ mã bằng id có khóa ngoài thật (phạm vi theo mã).
        ("phạm vi hồ sơ pháp lý", LegalRecordScope.product_id, "id"),
        #  duoc-CR-814: định mức, MỌI trạng thái kể cả nháp (mã được làm ra, thành phần, mã cùng ruột).
        ("bản định mức", Bom.product_id, "id"),
        ("dòng định mức", BomLine.component_id, "id"),
        ("dòng định mức cùng ruột", BomLine.same_as_product_id, "id"),
        #  duoc-CR-815: cặp mã nhà cung cấp, MỌI trạng thái (xóa cặp trước rồi mới xóa mã).
        ("cặp mã nhà cung cấp", ProductSupplierCode.product_id, "id"),
    ]


def load_reference_counts(db: Session, product_ids: list[int]) -> dict[int, list[tuple[str, int]]]:
    """Đếm chứng từ của NHIỀU mã: mỗi bảng một truy vấn, không theo số mã. Mã không có chứng từ thì không có khóa."""
    result: dict[int, list[tuple[str, int]]] = {}
    if not product_ids:
        return result
    for label, column, kind in list_reference_columns():
        #  Nối ở CSDL chứ không so chuỗi ở Python: mã khác hoa thường vẫn khớp đúng như bộ đếm một mã.
        rows = (db.query(Product.id, func.count())
                .join(column.class_, column == (Product.code if kind == "code" else Product.id))
                .filter(Product.id.in_(product_ids), Product.code != "")
                .group_by(Product.id).all())
        for product_id, count in rows:
            result.setdefault(product_id, []).append((label, count))
    return result


def describe_references(code: str, refs: list[tuple[str, int]]) -> str:
    """Câu báo vì sao mã không xóa được."""
    detail = ", ".join(f"{n} {label}" for label, n in refs)
    return (f"Sản phẩm \"{code}\" đang được dùng ở {sum(n for _, n in refs)} chứng từ ({detail}), "
            "chỉ có thể ngưng dùng (bỏ tick \"Đang dùng\") chứ không xóa được.")

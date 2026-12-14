"""Đăng ký chứng từ cho phép bình luận (CR-029).

Mỗi entity bình luận → (entity CHA để kiểm quyền, nhãn hiển thị, đường dẫn FE của trang chi tiết).
Entity không có trong bảng này sẽ bị TỪ CHỐI — chống entity rác, đúng khuôn `FILE_POLICY`
của đính kèm (`core/file_registry.py`).

Muốn mở bình luận cho một phân hệ mới: thêm 1 dòng ở đây + 1 nhánh ở `doc_model()`,
không phải đụng tới model/bảng.
"""

COMMENT_POLICY: dict[str, tuple[str, str, str]] = {
    "purchase_request": ("purchase_request", "Yêu cầu mua hàng", "/purchase-requests"),
    "survey_request":   ("survey_request",   "Yêu cầu báo giá",  "/survey-requests"),
    "survey":           ("survey",           "Phiếu khảo sát",   "/surveys"),
    "purchase_order":   ("purchase_order",   "Đơn mua hàng",     "/purchase-orders"),
    #  Đặt xe & Duyệt dấu — trao đổi trên phiếu (route v2 để chuông dẫn đúng trang chi tiết).
    "vehicle_booking":  ("vehicle_booking",  "Yêu cầu đặt xe",   "/vehicle-booking"),
    "seal_request":     ("seal_request",     "Yêu cầu đóng dấu", "/approval-seal"),
    #  Danh mục Xe / Tài xế — trao đổi ngay trên trang chi tiết danh mục. Entity cha
    #  = chính nó (PUBLIC ở SCOPE_FIELDS), ai có `vehicle`/`driver` read thì trao đổi được.
    "vehicle":          ("vehicle",           "Xe",               "/vehicle-booking/vehicles"),
    "driver":           ("driver",            "Tài xế",           "/vehicle-booking/drivers"),
    #  Phân công văn thư — cấu hình Duyệt dấu. Entity CHA = `seal_type` (PUBLIC,
    #  ai có `seal_type.read` thì trao đổi được); `apply_scope` không lọc gì.
    "seal_clerk":       ("seal_type",         "Phân công văn thư", "/approval-seal/clerks"),
    # Diễn đàn (F1): entity cha chỉ để ĐẶT TÊN — `resolve_doc` rẽ nhánh riêng kiểm
    # theo luật audience của bài, KHÔNG kiểm RBAC (người thường không có grant nào).
    # Route ghi THẲNG dạng v2 (khuôn Văn thư): diễn đàn chỉ có trên `frontend-v2`,
    # ghi "/posts" thì `notification-link.toAppPath` bên FE trả null — chuông câm.
    "forum_post":       ("forum_post",       "Bài viết diễn đàn", "/forum/posts"),
    # Công việc trong phân hệ Dự án (E-01). Entity cha chỉ để đặt tên và cho lớp
    # RBAC — phạm vi THẬT là tư cách THÀNH VIÊN của danh sách chứa việc, nên
    # `resolve_doc` rẽ nhánh riêng qua `get_task_or_403` chứ KHÔNG dùng
    # `apply_scope` (`work_task` khai `PUBLIC` ở `SCOPE_FIELDS`, apply_scope
    # không lọc gì cho nó).
    # Route ghi dạng v2 và trỏ tới TRANG MỞ MỘT VIỆC (`/project/tasks/{id}`) —
    # panel chi tiết không có route riêng, trang đó lo việc dẫn về đúng dự án.
    "work_task":        ("work_task",        "Công việc",        "/project/tasks"),
    #  QLSX đợt đầu (261128) — trao đổi trên trang chi tiết mã hàng / loại mã / thuộc tính (quy ước UX-02 cột phải).
    #  Entity cha `product`, `item_group` đều PUBLIC ở SCOPE_FIELDS: ai đọc được danh mục thì trao đổi được.
    "product":          ("product",          "Mã hàng",          "/production/products"),
    "item_code_type":   ("item_group",       "Loại mã",          "/production/item-code-types"),
    "attribute":        ("item_group",       "Thuộc tính mã hàng", "/production/attributes"),
    "supplier_item_map": ("supplier_item_map", "Mã NCC gia công", "/production/supplier-item-maps"),
    #  QLSX 261128 P2: phiếu khai mã mới có phạm vi theo dòng (người khai / phòng / công ty) — `resolve_doc` soi phạm vi.
    "item_code_request": ("item_code_request", "Phiếu khai mã mới", "/production/item-code-requests"),
    "stock_doc": ("stock_doc", "Phiếu kho", "/inventory/stock-docs"),
    #  Kế hoạch 261207: chuỗi đơn hàng CRM → điều phối sản xuất — mỗi chứng từ có phạm vi theo dòng.
    "customer": ("customer", "Khách hàng", "/customer/customers"),
    "sales_order": ("sales_order", "Đơn hàng", "/customer/orders"),
    #  Lô thành phẩm và phương án dùng tồn kho (14/12/2026).
    "finished_lot": ("finished_lot", "Lô thành phẩm", "/inventory/finished-lots"),
    "stock_plan": ("stock_plan", "Phương án dùng tồn kho", "/inventory/stock-plans"),
    "production_order": ("production_order", "Đơn sản xuất", "/production/orders"),
    "outsource_order": ("outsource_order", "Lệnh gia công", "/production/outsource-orders"),
    "qc_inspection": ("qc_inspection", "Yêu cầu kiểm tra chất lượng", "/production/qc-requests"),
}


def policy(entity: str):
    """(entity cha, nhãn, route FE) — None nếu entity không được phép bình luận."""
    return COMMENT_POLICY.get(entity)


def doc_model(entity: str):
    """Model của chứng từ, để kiểm phạm vi dữ liệu.

    Import bên trong hàm để tránh vòng import với các module nghiệp vụ.
    """
    if entity == "purchase_request":
        from app.modules.purchase_request.model import PurchaseRequest
        return PurchaseRequest
    if entity == "survey_request":
        from app.modules.survey_request.model import SurveyRequest
        return SurveyRequest
    if entity == "survey":
        from app.modules.survey.model import Survey
        return Survey
    if entity == "purchase_order":
        from app.modules.purchase_order.model import PurchaseOrder
        return PurchaseOrder
    if entity == "vehicle_booking":
        from app.modules.vehicle_booking.model import VehicleBooking
        return VehicleBooking
    if entity == "vehicle":
        from app.modules.vehicle_booking.model import Vehicle
        return Vehicle
    if entity == "driver":
        from app.modules.vehicle_booking.model import Driver
        return Driver
    if entity == "seal_request":
        from app.modules.seal_request.model import SealRequest
        return SealRequest
    if entity == "seal_clerk":
        from app.modules.seal_clerk.model import SealClerk
        return SealClerk
    if entity == "forum_post":
        from app.modules.forum.model import ForumPost
        return ForumPost
    if entity == "work_task":
        from app.modules.work.task_model import WorkTask
        return WorkTask
    if entity == "product":
        from app.modules.product.model import Product
        return Product
    if entity == "item_code_type":
        from app.modules.item_master.model import ItemCodeType
        return ItemCodeType
    if entity == "attribute":
        from app.modules.item_master.model import Attribute
        return Attribute
    if entity == "supplier_item_map":
        from app.modules.item_master.model import SupplierItemMap
        return SupplierItemMap
    if entity == "item_code_request":
        from app.modules.item_code_request.model import ItemCodeRequest
        return ItemCodeRequest
    if entity == "stock_doc":
        from app.modules.stock_doc.model import StockDoc
        return StockDoc
    _models = {"customer": ("app.modules.customer.model", "Customer"),
               "sales_order": ("app.modules.sales_order.model", "SalesOrder"),
               "finished_lot": ("app.modules.finished_stock.model", "FinishedLot"),
               "stock_plan": ("app.modules.finished_stock.model", "StockPlan"),
               "production_order": ("app.modules.production_order.model", "ProductionOrder"),
               "outsource_order": ("app.modules.outsource_order.model", "OutsourceOrder"),
               "qc_inspection": ("app.modules.qc_inspection.model", "QcRequest")}
    if entity in _models:
        import importlib

        mod, cls = _models[entity]
        return getattr(importlib.import_module(mod), cls)
    return None

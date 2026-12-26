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
    # Phiếu kho sản xuất (bao-CR-810): trao đổi trên phiếu nhập / xuất / chuyển / điều chỉnh.
    # Phạm vi đi `apply_scope` của `stock_doc` (công ty + người lập). Route dạng v2.
    "stock_doc":        ("stock_doc",        "Phiếu kho",        "/inventory/docs"),
    #  Yêu cầu và Đơn hàng sản xuất (hop-dong-api.md mục 8.4): phạm vi đi `apply_scope` của chính khóa. Route dạng v2.
    "production_request": ("production_request", "Yêu cầu sản xuất", "/production/requests"),
    "production_order":   ("production_order",   "Đơn hàng sản xuất", "/production/orders"),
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
    if entity == "stock_doc":
        from app.modules.stock.model import StockDoc
        return StockDoc
    if entity == "production_request":
        from app.modules.production.model import ProductionRequest
        return ProductionRequest
    if entity == "production_order":
        from app.modules.production.model import ProductionOrder
        return ProductionOrder
    return None

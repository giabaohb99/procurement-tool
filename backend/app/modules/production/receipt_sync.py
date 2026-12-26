"""Đồng bộ một lần nhập của đơn hàng sản xuất sang phiếu kho (lát d; thiết kế dữ liệu mục 7; hop-dong-api mục 7.5).

TỆP CỦA AGENT 3 (bảng chia khu của A1): Agent 3 viết thân hàm; Agent 5 giữ chữ ký và gọi qua chữ ký này. Ngoài tệp này
Agent 3 không sửa tệp nào trong mô-đun sản xuất. Bản hiện tại là HÀM GIỮ CHỖ: không đụng sổ kho, chỉ trả về tình trạng
đang có của lần nhập, để mã lát d của Agent 5 chạy được trong lúc chờ.
"""
from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy.orm import Session


@dataclass(frozen=True)
class SyncResult:
    """Kết quả đồng bộ một lần nhập, trả về đúng một phần tử `receipts[]` của hợp đồng 7.2."""

    receipt_id: int
    state: int                 # `ProductionReceiptState`: 1 chờ ghi sổ, 2 khớp sổ, 3 đã gỡ khỏi sổ, 4 ghi sổ lỗi
    posted_qty: Decimal
    stock_doc_id: int | None
    stock_doc_code: str
    sync_error: str            # rỗng khi không lỗi; câu tiếng Việt cho người dùng, tối đa 500 ký tự


def sync_receipt(db: Session, receipt_id: int, actor_user_id: int) -> SyncResult:
    """Đưa sổ kho khớp với một lần nhập. Mỗi lần gọi là MỘT giao dịch riêng: hàm tự commit khi xong, tự rollback khi lỗi.

    Nơi gọi (Agent 5, `POST .../receipts` và nút làm lại) đã commit giao dịch 1 trước khi gọi, gọi lần lượt từng lần nhập
    có `state` 1 hoặc 4, không bọc nhiều lần gọi trong một giao dịch.

    Việc hàm làm (bảng ở thiết kế mục 7): lập phiếu, lập phiếu chênh, hoặc hủy rồi lập lại; lần nhập đã bỏ thì hủy phiếu và
    đặt `state` 3. Phiếu: `source_type` 8, `source_id` id đơn, dòng phiếu `source_line_id` id lần nhập, `is_auto` đúng.
    Trong cùng giao dịch: ghi `posted_qty`, `stock_doc_id`, `state`, `sync_error` của lần nhập, rồi gọi
    `order_status.apply_receipt_totals(db, [receipt.order_line_id])` (chuỗi tính lại của Agent 5), rồi commit.

    Lỗi nghiệp vụ (kho chưa bật sổ, tháng đã chốt, không đủ tồn...) KHÔNG ném ra: rollback, mở giao dịch mới chỉ ghi
    `state` 4 và `sync_error`, rồi trả kết quả. Chỉ lỗi lập trình mới được ném.
    """
    from .model import ProductionReceipt

    receipt = db.get(ProductionReceipt, receipt_id)
    if receipt is None:
        return SyncResult(receipt_id, 4, Decimal("0"), None, "", "Không tìm thấy lần nhập")
    #  GIỮ CHỖ: chưa lập phiếu kho; trả nguyên tình trạng hiện có.
    return SyncResult(receipt.id, receipt.state, receipt.posted_qty or Decimal("0"), receipt.stock_doc_id, "",
                      receipt.sync_error or "")

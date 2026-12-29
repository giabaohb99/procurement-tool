"""Chuông báo cho người lập khi định mức của họ được đổi sang *Hiệu lực* (duoc-CR-929). Gửi SAU commit; chuông hỏng không làm hỏng việc đã ghi.

Chuông chỉ nêu mã định mức và mã sản phẩm, không nêu dòng nào.
"""
import logging
from collections.abc import Iterable

from sqlalchemy.orm import Session

from app.modules.notification.model import Notification

from .model import Bom

log = logging.getLogger("app.bom")


def notify_authors_activated(db: Session, bom: Bom, author_ids: Iterable[int | None], actor_id: int) -> None:
    """Báo cho người lập và người sửa cuối, trừ chính người vừa đổi trạng thái."""
    bom_id = bom.id
    try:
        for user_id in sorted({i for i in author_ids if i} - {actor_id}):
            db.add(Notification(user_id=user_id, title=f"Định mức {bom.code} đã có hiệu lực", body=f"Sản phẩm {bom.product_code}.",
                                link=f"/production/boms/{bom_id}", created_by=actor_id))
        db.commit()
    except Exception:  # noqa: BLE001 — chuông hỏng không được làm hỏng việc đã ghi
        db.rollback()
        log.exception("Không gửi được chuông của bản định mức %s", bom_id)

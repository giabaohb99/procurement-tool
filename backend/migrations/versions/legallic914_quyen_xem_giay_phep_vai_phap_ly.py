"""duoc-CR-914: vai mẫu Pháp lý sản xuất (`mfg_legal`) được xem giấy phép nơi gia công, để vào được màn Hạn giấy tờ nơi gia công.

Seed không ghi đè vai đã có trên database nên phải chèn dòng quyền ở đây. Chỉ chèn khi vai có thật và CHƯA có dòng nào của khóa
`supplier_license` (người quản trị đã chỉnh tay thì giữ nguyên). Chạy lại được. Lùi: không xóa, vì không phân biệt được dòng này với
dòng người quản trị tự tick.

Revision ID: legallic914
Revises: sxdh831
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "legallic914"
down_revision: Union[str, None] = "sxdh831"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(sa.text(
        "INSERT INTO tab_permission (role_id, entity, scope, can_read, can_create, can_write, can_delete, can_approve, can_cancel, "
        "can_print, can_export, created_by, updated_by) "
        "SELECT r.id, 'supplier_license', 'all', 1, 0, 0, 0, 0, 0, 0, 0, 0, 0 FROM tab_role r WHERE r.code = 'mfg_legal' "
        "AND NOT EXISTS (SELECT 1 FROM tab_permission p WHERE p.role_id = r.id AND p.entity = 'supplier_license')"))


def downgrade() -> None:
    """Không xóa quyền (xem đầu tệp)."""

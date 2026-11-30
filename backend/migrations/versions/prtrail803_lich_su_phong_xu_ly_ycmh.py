"""duoc-CR-803 luot 9 — cot `tab_purchase_request.handler_dept_trail` (chong phong xu ly da di qua).

Revision ID: prtrail803
Revises: prret803
Create Date: 2026-11-30

JSON danh sach id phong (cu -> moi, toi da 20). Chuyen phong xu ly day phong dang giu vao; nut Tra ve (duong phong
ban) lay phong gan nhat ra. NULL = phieu cu / chua chuyen lan nao -> Tra ve di phong thu mua mac dinh nhu truoc.
Khong dien lui du lieu cu: he thong chua tung luu phong truoc nen khong co gi de dien.

VIET TAY, KHONG autogenerate.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "prtrail803"
down_revision: Union[str, None] = "prret803"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("tab_purchase_request", sa.Column("handler_dept_trail", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("tab_purchase_request", "handler_dept_trail")

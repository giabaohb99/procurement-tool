"""Nối hai nhánh migration: Sản phẩm (duoc-CR-918..930) và Đơn hàng sản xuất / Kho (bao-CR-810).

Revision ID: gopdev930
Revises: quyentab927, sxdh843
Create Date: 2026-12-29

Không đổi gì trong cơ sở dữ liệu.
"""
from typing import Sequence, Union

revision: str = "gopdev930"
down_revision: Union[str, Sequence[str], None] = ("quyentab927", "sxdh843")
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass

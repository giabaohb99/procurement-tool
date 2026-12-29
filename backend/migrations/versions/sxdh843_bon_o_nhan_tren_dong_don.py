"""Bốn ô duyệt nhãn, khảo sát VTBB, dự trù nhãn, dự trù BTP chuyển từ dòng yêu cầu sang dòng đơn (plan điều 59 bản 0.10, 61 L05).

Revision ID: sxdh843
Revises: sxdh842
Create Date: 2026-12-29

Lên: thêm bốn cột vào `tab_production_order_line`, chép giá trị của dòng yêu cầu sang mọi dòng đơn đang nối dòng đó (đơn nào cũng
nhận giá trị của dòng yêu cầu). Dòng yêu cầu CHƯA lên đơn mà có giá trị (rà Agent 3, A1 chốt 29/12) thì giữ bốn giá trị trong
`extra` của dòng yêu cầu, khóa `checks_before_order`; khi lên đơn từ dòng đó, hai mã dự trù điền sẵn vào dòng đơn
(`line_checks.prefill_from_request`). Rồi bỏ bốn cột ở `tab_production_request_line`.
Hạ: dựng lại bốn cột ở dòng yêu cầu; dòng có đơn lấy giá trị lớn nhất trong các dòng đơn nối tới, dòng chưa có đơn lấy lại từ
`extra` và bỏ khóa đó; rồi bỏ bốn cột ở dòng đơn. Chạy lại được: bước nào đã làm thì bỏ qua.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh843"
down_revision: Union[str, None] = "sxdh842"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ORDER_LINE = "tab_production_order_line"
REQUEST_LINE = "tab_production_request_line"
LINK = "tab_production_order_line_request"
CARRY = "$.checks_before_order"
COLUMNS = (
    ("label_approval", lambda: sa.Column("label_approval", sa.SmallInteger(), nullable=False, server_default="0")),
    ("packaging_survey", lambda: sa.Column("packaging_survey", sa.SmallInteger(), nullable=False, server_default="0")),
    ("label_plan_ref", lambda: sa.Column("label_plan_ref", sa.String(100), nullable=False, server_default="")),
    ("semi_plan_ref", lambda: sa.Column("semi_plan_ref", sa.String(100), nullable=False, server_default="")),
)


def _columns(table: str) -> set[str]:
    return {c["name"] for c in sa.inspect(op.get_bind()).get_columns(table)}


def upgrade() -> None:
    have = _columns(ORDER_LINE)
    for name, make in COLUMNS:
        if name not in have:
            op.add_column(ORDER_LINE, make())
    if "label_approval" in _columns(REQUEST_LINE):
        sets = ", ".join(f"ol.{name} = rl.{name}" for name, _ in COLUMNS)
        op.execute(f"UPDATE {ORDER_LINE} ol JOIN {LINK} k ON k.order_line_id = ol.id "
                   f"JOIN {REQUEST_LINE} rl ON rl.id = k.request_line_id SET {sets}")
        pairs = ", ".join(f"'{name}', rl.{name}" for name, _ in COLUMNS)
        op.execute(f"UPDATE {REQUEST_LINE} rl SET rl.extra = JSON_SET(COALESCE(rl.extra, JSON_OBJECT()), '{CARRY}', "
                   f"JSON_OBJECT({pairs})) "
                   f"WHERE NOT EXISTS (SELECT 1 FROM {LINK} k WHERE k.request_line_id = rl.id) "
                   "AND (rl.label_approval <> 0 OR rl.packaging_survey <> 0 OR rl.label_plan_ref <> '' "
                   "OR rl.semi_plan_ref <> '')")
    have = _columns(REQUEST_LINE)
    for name, _ in COLUMNS:
        if name in have:
            op.drop_column(REQUEST_LINE, name)


def downgrade() -> None:
    have = _columns(REQUEST_LINE)
    for name, make in COLUMNS:
        if name not in have:
            op.add_column(REQUEST_LINE, make())
    if "label_approval" in _columns(ORDER_LINE):
        sets = ", ".join(f"rl.{name} = x.{name}" for name, _ in COLUMNS)
        picks = ", ".join(f"MAX(ol.{name}) AS {name}" for name, _ in COLUMNS)
        op.execute(f"UPDATE {REQUEST_LINE} rl JOIN (SELECT k.request_line_id, {picks} FROM {LINK} k "
                   f"JOIN {ORDER_LINE} ol ON ol.id = k.order_line_id GROUP BY k.request_line_id) x "
                   f"ON x.request_line_id = rl.id SET {sets}")
    back = ", ".join(f"rl.{name} = JSON_UNQUOTE(JSON_EXTRACT(rl.extra, '{CARRY}.{name}'))" for name, _ in COLUMNS)
    op.execute(f"UPDATE {REQUEST_LINE} rl SET {back}, rl.extra = JSON_REMOVE(rl.extra, '{CARRY}') "
               f"WHERE rl.extra IS NOT NULL AND JSON_CONTAINS_PATH(rl.extra, 'one', '{CARRY}')")
    have = _columns(ORDER_LINE)
    for name, _ in COLUMNS:
        if name in have:
            op.drop_column(ORDER_LINE, name)

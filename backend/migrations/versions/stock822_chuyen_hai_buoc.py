"""bao-CR-810 Kho phase-02 muc 5.3: chuyen hai buoc qua kho Dang van chuyen.

1. Chi doi nhan `transfer_kind` (so kho khong doi dong nao), bo qua phieu huy (`reverses_doc_id`) va phieu co kho di la kho con
   cua Kho cang: kho di la kho con cua kho vat ly thuong va kho nhan la kho con cua Dang van chuyen -> 3; kho di la kho con cua
   Dang van chuyen va kho nhan khong phai -> 4. Ap cho ca phieu nhap va phieu da xac nhan.
2. Phieu NHAP mot buoc giua hai kho vat ly thuong khac nhau: `dest_warehouse_id` = kho nhan cu, `to_warehouse_id` = kho con dau
   (dang dung) cua Dang van chuyen, `transfer_kind` = 3.
3. In so phieu theo tung nhom de chu du an duyet truoc khi chay tren dev / prod. Chay lai duoc, lan hai khong doi them.

Duong lui: dat lai `transfer_kind` = 0 cho ma 3, 4; phieu nhap ma 3 tra lai kho nhan cu tu `dest_warehouse_id`. Viet tay, khong
import `app`.

Revision ID: stock822
Revises: gopfv821
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock822"
down_revision: Union[str, None] = "gopfv821"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

LEVEL_SITE, LEVEL_SUB = 1, 2
TYPE_TRANSIT, TYPE_PORT = 4, 5
DOC_TRANSFER = 3
DRAFT = 1
KIND_NORMAL, KIND_SEND, KIND_RECEIVE = 0, 3, 4
LOCAL_KINDS = (1, 2)


def _tree(conn):
    rows = conn.execute(sa.text("SELECT id, level, parent_id, warehouse_type, is_active, sort_order, code "
                                "FROM tab_warehouse")).mappings().all()
    by_id = {r["id"]: r for r in rows}

    def site_of(wid):
        w = by_id.get(wid)
        if w is None or w["level"] != LEVEL_SUB or not w["parent_id"]:
            return None
        parent = by_id.get(w["parent_id"])
        return parent if parent is not None and parent["level"] == LEVEL_SITE else None

    transit_sites = sorted((r for r in rows if r["level"] == LEVEL_SITE and r["warehouse_type"] == TYPE_TRANSIT),
                           key=lambda r: (r["sort_order"] or 0, r["code"] or ""))
    first_transit = None
    for site in transit_sites:
        subs = sorted((r for r in rows if r["parent_id"] == site["id"] and r["level"] == LEVEL_SUB and r["is_active"]),
                      key=lambda r: (r["sort_order"] or 0, r["code"] or ""))
        if subs:
            first_transit = subs[0]["id"]
            break
    return site_of, first_transit


def plan(conn) -> dict:
    """Cac nhom thay doi (khong ghi). Khoa: send_label, receive_label, draft_to_send, draft_leaving_transit, skipped_reversal,
    skipped_port; moi nhom la danh sach (id, so phieu, ...)."""
    site_of, first_transit = _tree(conn)

    def site_type(wid):
        site = site_of(wid)
        return site["warehouse_type"] if site is not None else None

    def is_normal(wid):
        t = site_type(wid)
        return t is not None and t not in (TYPE_TRANSIT, TYPE_PORT)

    docs = conn.execute(sa.text(
        "SELECT id, code, doc_no, status, warehouse_id, to_warehouse_id, dest_warehouse_id, transfer_kind, reverses_doc_id "
        "FROM tab_stock_doc WHERE doc_type = :t ORDER BY id"), {"t": DOC_TRANSFER}).mappings().all()
    out = {k: [] for k in ("send_label", "receive_label", "draft_to_send", "draft_leaving_transit", "skipped_reversal",
                           "skipped_port")}
    for d in docs:
        number = d["doc_no"] or d["code"]
        kind = int(d["transfer_kind"] or 0)
        if d["reverses_doc_id"]:
            if site_type(d["warehouse_id"]) == TYPE_TRANSIT or site_type(d["to_warehouse_id"]) == TYPE_TRANSIT:
                out["skipped_reversal"].append((d["id"], number))
            continue
        if site_type(d["warehouse_id"]) == TYPE_PORT:
            if site_type(d["to_warehouse_id"]) == TYPE_TRANSIT:
                out["skipped_port"].append((d["id"], number))
            continue
        if site_type(d["warehouse_id"]) == TYPE_TRANSIT:
            if site_type(d["to_warehouse_id"]) != TYPE_TRANSIT and kind != KIND_RECEIVE:
                out["receive_label"].append((d["id"], number))
            if d["status"] == DRAFT:
                out["draft_leaving_transit"].append((d["id"], number))
            continue
        if is_normal(d["warehouse_id"]) and site_type(d["to_warehouse_id"]) == TYPE_TRANSIT:
            if kind != KIND_SEND:
                out["send_label"].append((d["id"], number))
            continue
        if (d["status"] == DRAFT and kind not in LOCAL_KINDS and first_transit is not None and is_normal(d["warehouse_id"])
                and is_normal(d["to_warehouse_id"]) and site_of(d["warehouse_id"])["id"] != site_of(d["to_warehouse_id"])["id"]):
            out["draft_to_send"].append((d["id"], number, d["to_warehouse_id"], first_transit))
    return out


def apply(conn) -> dict:
    groups = plan(conn)
    for doc_id, _ in groups["send_label"]:
        conn.execute(sa.text("UPDATE tab_stock_doc SET transfer_kind = :k WHERE id = :i"), {"k": KIND_SEND, "i": doc_id})
    for doc_id, _ in groups["receive_label"]:
        conn.execute(sa.text("UPDATE tab_stock_doc SET transfer_kind = :k WHERE id = :i"), {"k": KIND_RECEIVE, "i": doc_id})
    for doc_id, _, old_to, transit in groups["draft_to_send"]:
        conn.execute(sa.text("UPDATE tab_stock_doc SET dest_warehouse_id = :d, to_warehouse_id = :t, transfer_kind = :k "
                             "WHERE id = :i"), {"d": old_to, "t": transit, "k": KIND_SEND, "i": doc_id})
    return groups


def _report(groups: dict) -> None:
    for key, items in groups.items():
        numbers = ", ".join(str(item[1]) for item in items)
        print(f"[stock822] {key}: {len(items)}" + (f" ({numbers})" if numbers else ""))


def upgrade() -> None:
    _report(apply(op.get_bind()))


def downgrade() -> None:
    conn = op.get_bind()
    conn.execute(sa.text("UPDATE tab_stock_doc SET to_warehouse_id = dest_warehouse_id, dest_warehouse_id = NULL "
                         "WHERE doc_type = :t AND status = :s AND transfer_kind = :k AND dest_warehouse_id IS NOT NULL "
                         "AND reverses_doc_id IS NULL"), {"t": DOC_TRANSFER, "s": DRAFT, "k": KIND_SEND})
    conn.execute(sa.text("UPDATE tab_stock_doc SET transfer_kind = :z WHERE transfer_kind IN (:a, :b)"),
                 {"z": KIND_NORMAL, "a": KIND_SEND, "b": KIND_RECEIVE})

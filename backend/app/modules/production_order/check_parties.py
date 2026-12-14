"""Các bên kiểm duyệt đơn sản xuất theo QT04 bước 2 và quy trình riêng của từng bên (QT5–QT9, sổ *QUY TRÌNH SẢN XUẤT* 09.07.2026).

Mỗi nhóm kiểm (`ProductionCheckGroup`) là MỘT bên, ghi người + ngày + ghi chú trên dòng `tab_production_order_check`. Chỉ người
giữ vai trò của bên đó mới bấm được nhóm của bên đó (Quản trị hệ thống chạy được mọi nhóm để kiểm thử, như C-06). Đủ điều kiện
gửi đơn NCC khi cả bảy nhóm Duyệt (cột *Đủ điều kiện gửi đơn NCC* của sheet ĐIỀU PHỐI).

Thứ tự bày theo dòng chảy QT04 bước 2: 2.1 Pháp lý → Xử lý sự cố → 2.2 NL/BTP → 2.3 VTBB → 2.4 Giá vốn tạm → 2.6 BĐM thành
phẩm (QLDL) → 2.7 QLSX duyệt giá. Số mã nhóm KHÔNG đổi (R2) nên thứ tự nằm ở đây chứ không ở số.
"""
from sqlalchemy.orm import Session

from app.core.production_codes import ProductionCheckGroup as G

#  nhóm → (quy trình gốc, bên phụ trách, các mã vai trò được bấm)
CHECK_PARTIES: dict[G, tuple[str, str, tuple[str, ...]]] = {
    G.LEGAL: ("QT5 Pháp lý sản xuất", "Pháp lý sản xuất", ("prod_legal",)),
    G.INCIDENT: ("QT11, QT12 Xử lý sự cố", "Xử lý sự cố (XLSC)", ("prod_incident",)),
    G.NL_BTP: ("QT8 Quản lý NL/BTP, QT7 BĐM BTP thuế", "Điều phối NL/BTP", ("prod_nl_btp",)),
    G.VTBB: ("QT9 Quản lý VTBB, QT7 BĐM VTBB thuế", "Điều phối VTBB", ("prod_vtbb",)),
    G.COST: ("QT3 mục 2.B, QT4 bước 2.4 Giá vốn tạm", "Giá vốn", ("prod_cost",)),
    G.QLDL: ("QT6 Quản lý NCC GC, QT7 BĐM thành phẩm", "QLDL", ("prod_data_admin",)),
    G.QLSX: ("QT4 bước 2.7 Duyệt giá đơn hàng", "Quản lý sản xuất", ("prod_manager",)),
}
CHECK_FLOW: tuple[G, ...] = tuple(CHECK_PARTIES)


def flow_rank(group: int) -> int:
    """Vị trí của nhóm trong dòng chảy QT04 bước 2 (nhóm lạ xuống cuối)."""
    try:
        return CHECK_FLOW.index(G(int(group)))
    except ValueError:
        return len(CHECK_FLOW)


def role_codes_of(db: Session, user_id: int) -> set[str]:
    from app.modules.role.model import Role
    from app.modules.user.model import UserRole

    return {c for (c,) in db.query(Role.code).join(UserRole, UserRole.role_id == Role.id)
            .filter(UserRole.user_id == user_id)}


def editable_groups(db: Session, user) -> set[int]:
    """Các nhóm người này được bấm: nhóm của vai trò mình giữ; Quản trị hệ thống được cả bảy."""
    codes = role_codes_of(db, user.id)
    if "admin" in codes:
        return {int(g) for g in CHECK_FLOW}
    return {int(g) for g, (_qt, _party, roles) in CHECK_PARTIES.items() if codes & set(roles)}

"""Áp MỘT sự kiện webvpn vào bản gương, theo bảng luật §2 của thiết kế (duoc-CR-805).

Webvpn là bên CHÍNH: hai bên cùng sửa thì bản webvpn thắng, dòng sổ mang cờ `vpn_conflict`. Hàm KHÔNG commit — cửa nhận
(`webhook_controller.py`) chốt cùng lúc với dòng sổ, và gọi trong `suppress_outbound()` để bộ nghe chờ-đẩy (P3) không
coi việc máy ghi là người dùng sửa. Dòng gương bị khóa `FOR UPDATE` trong lúc áp.

Phạm vi (anh Được chốt 07/12/2026: *"đồng bộ các cục liên quan đến quản lý máy chủ, ko đồng bộ user, user bên erp có
rồi"*): chỉ máy chủ, phạm vi máy chủ, tên miền, quyền kết nối, thiết bị, phiên, IP chặn, nhãn peer. Người dùng / công ty
/ phòng ban của webvpn chỉ giữ làm BẢNG ÁNH XẠ (id webvpn → nhân sự / pháp nhân / phòng ban ERP) vì quyền và phiên bên đó
trỏ bằng id của chúng; thành viên công ty / phòng ban của người dùng (`user_company`, `user_department`,
`company_department`) thì BỎ QUA — ERP dùng hồ sơ nhân sự của mình.

Chốt thứ tự: sự kiện có `occurred_at` cũ hơn `remote_event_at` của dòng thì bỏ qua (webhook không bảo đảm thứ tự, lần
gửi lại luôn tới muộn). Dòng đã xóa giữ mốc nên lệnh tạo cũ tới sau không làm nó sống lại.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable

from sqlalchemy.orm import Session

from app.core.base_model import mark_deleted
from app.core.vpn_codes import VpnLinkKind, VpnSyncState
from app.modules.sync_log.service import compute_hash

from . import inbound_mappers as mp
from .inbound_refs import RefResolver, cascade_delete
from .matching import match_remote_org, match_remote_user, resnapshot_dependents
from .model import (VpnAccess, VpnAppSession, VpnBlockedIp, VpnDevice, VpnLink, VpnPeerLabel, VpnRemoteOrg,
                    VpnRemoteUser, VpnServer, VpnServerDomain, VpnSession)
from .sync_source import WARN_CONFLICT, WARN_STUB_PARENT, WARN_UNMATCHED

ACTION_UPSERT = "upsert"
ACTION_DELETE = "delete"


@dataclass(frozen=True)
class RecordSpec:
    model: type
    mapper: Callable
    merge_keys: tuple[str, ...] = ()   # gộp dòng ERP chưa có `remote_id` (luật 2). Rỗng = không gộp (máy chủ)
    merge_any_remote: bool = False     # quyền: cặp (người, máy chủ) UNIQUE nên gộp theo cặp bất kể `remote_id` cũ
    org_kind: int = 0
    soft_delete: bool = True


@dataclass(frozen=True)
class LinkSpec:
    kind: int
    left_key: str
    left_ref: str
    right_key: str
    right_ref: str


RECORD_SPECS: dict[str, RecordSpec] = {
    "company": RecordSpec(VpnRemoteOrg, mp.map_company, org_kind=1),
    "department": RecordSpec(VpnRemoteOrg, mp.map_department, org_kind=2),
    "user": RecordSpec(VpnRemoteUser, mp.map_user),
    "server": RecordSpec(VpnServer, mp.map_server),
    "server_domain": RecordSpec(VpnServerDomain, mp.map_server_domain, merge_keys=("name",)),
    "access_grant": RecordSpec(VpnAccess, mp.map_access_grant, merge_keys=("remote_user_id", "server_id"),
                               merge_any_remote=True),
    "device": RecordSpec(VpnDevice, mp.map_device, merge_keys=("netbird_peer_id",)),
    "session": RecordSpec(VpnSession, mp.map_session, soft_delete=False),
    "app_session": RecordSpec(VpnAppSession, mp.map_app_session, soft_delete=False),
    "blocked_ip": RecordSpec(VpnBlockedIp, mp.map_blocked_ip, merge_keys=("ip",)),
    "peer_server_label": RecordSpec(VpnPeerLabel, mp.map_peer_server_label, merge_keys=("netbird_peer_id",)),
}

LINK_SPECS: dict[str, LinkSpec] = {
    "server_company": LinkSpec(int(VpnLinkKind.SERVER_ORG), "server_id", "server", "company_id", "company"),
    "server_department": LinkSpec(int(VpnLinkKind.SERVER_ORG), "server_id", "server", "department_id", "department"),
}

#  Thành viên tổ chức của người dùng webvpn — ERP KHÔNG đồng bộ (dùng hồ sơ nhân sự ERP). Nhận rồi bỏ qua, không báo lỗi,
#  để bên gửi không phải lọc.
IGNORED_ENTITIES = frozenset({"user_company", "user_department", "company_department"})

_HAS_SNAPSHOT = (VpnAccess, VpnDevice, VpnSession, VpnAppSession)
#  Cột trỏ tới bản ghi cha: cha đã bị webvpn xóa thì sự kiện của con là cũ (bên kia đã xóa dây chuyền) → bỏ qua.
_PARENT_COLUMNS = {"remote_user_id": VpnRemoteUser, "server_id": VpnServer}


@dataclass
class Outcome:
    changed: bool
    local_id: int = 0
    message: str = ""
    warnings: list[str] = field(default_factory=list)
    content_hash: str = ""


def is_known_entity(entity: str) -> bool:
    return entity in RECORD_SPECS or entity in LINK_SPECS or entity in IGNORED_ENTITIES


def link_key(entity: str, data: dict) -> str:
    """Khóa ghi sổ cho sự kiện bảng nối — dựng từ đúng hai khóa của nó, không phụ thuộc thứ tự / khóa thừa trong data."""
    spec = LINK_SPECS.get(entity)
    if spec is None:
        return ""
    return f"{data.get(spec.left_key)}:{data.get(spec.right_key)}"[:64]


def apply_event(db: Session, entity: str, action: str, remote_id: int | None, data: dict,
                occurred_at: datetime) -> Outcome:
    """Áp một sự kiện. `ValueError` = dữ liệu sai (sự kiện LỖI, ghi sổ, bên kia sửa rồi gửi lại)."""
    if action not in (ACTION_UPSERT, ACTION_DELETE):
        raise ValueError(f"action phải là {ACTION_UPSERT} hoặc {ACTION_DELETE}")
    if entity in IGNORED_ENTITIES:
        return Outcome(changed=False, message="ERP không đồng bộ thành viên tổ chức của người dùng (dùng nhân sự ERP)")
    if entity in LINK_SPECS:
        return _apply_link(db, LINK_SPECS[entity], action, data, occurred_at)
    spec = RECORD_SPECS.get(entity)
    if spec is None:
        raise ValueError(f"Chưa hỗ trợ loại dữ liệu {entity!r}")
    if not remote_id or remote_id < 0:
        raise ValueError("Thiếu remote_id (id bên webvpn)")
    if action == ACTION_DELETE:
        return _delete_record(db, entity, spec, remote_id, occurred_at)
    return _upsert_record(db, spec, remote_id, data, occurred_at)


def _is_stale(row, occurred_at: datetime) -> bool:
    return row is not None and row.remote_event_at is not None and occurred_at < row.remote_event_at


def _find_by_remote(db: Session, spec: RecordSpec, remote_id: int):
    query = db.query(spec.model).filter(spec.model.remote_id == remote_id)
    if spec.org_kind:
        query = query.filter(spec.model.kind == spec.org_kind)
    return query.with_for_update().first()


def _find_mergeable(db: Session, spec: RecordSpec, mapped: dict):
    if not spec.merge_keys or not all(mapped.get(k) for k in spec.merge_keys):
        return None
    query = db.query(spec.model).filter(*[getattr(spec.model, k) == mapped[k] for k in spec.merge_keys])
    if not spec.merge_any_remote:
        query = query.filter(spec.model.remote_id.is_(None))
    return query.with_for_update().first()


def _deleted_parent(db: Session, mapped: dict) -> str:
    for column, model in _PARENT_COLUMNS.items():
        parent = db.get(model, mapped[column]) if mapped.get(column) else None
        if parent is not None and parent.is_deleted:
            return column
    return ""


def _upsert_record(db: Session, spec: RecordSpec, remote_id: int, data: dict, occurred_at: datetime) -> Outcome:
    refs = RefResolver(db)
    mapped = spec.mapper(data, refs)
    #  Mật khẩu: cột mã hóa nằm ngoài dấu vân tay, cộng dấu SHA-256 của mã băm gốc để đổi mật khẩu vẫn là "có thay đổi".
    new_hash = compute_hash({**{k: v for k, v in mapped.items() if k not in mp.HASH_EXCLUDED},
                             **(mp.password_fingerprint(data) if spec.model is VpnRemoteUser else {})})
    row = _find_by_remote(db, spec, remote_id) or _find_mergeable(db, spec, mapped)
    if _is_stale(row, occurred_at):
        return Outcome(changed=False, local_id=row.id, message="Sự kiện cũ hơn bản đã áp, bỏ qua",
                       content_hash=new_hash)
    gone = _deleted_parent(db, mapped)
    if gone:
        return Outcome(changed=False, local_id=row.id if row else 0, content_hash=new_hash,
                       message=f"Bản ghi cha ({gone}) đã bị xóa bên webvpn, bỏ qua")
    outcome = Outcome(changed=True, content_hash=new_hash)

    if row is None:
        row = spec.model(remote_id=remote_id, **mapped)
        db.add(row)
        outcome.message = "Đã tạo"
    else:
        pending = row.sync_state != int(VpnSyncState.SYNCED)
        deleted = bool(getattr(row, "is_deleted", False))
        if not pending and not deleted and row.remote_hash == new_hash:
            row.remote_event_at = occurred_at
            return Outcome(changed=False, local_id=row.id, message="Không có gì thay đổi", content_hash=new_hash)
        if pending and ((row.remote_hash and row.remote_hash == new_hash)
                        or (row.pushed_hash and row.pushed_hash == new_hash)):
            #  Webvpn chưa đổi gì, hoặc chỉ xác nhận bản ERP ĐÃ ĐẨY trước đó, trong khi ERP còn bản mới hơn → giữ bản ERP.
            row.remote_id, row.remote_hash, row.remote_event_at = remote_id, new_hash, occurred_at
            return Outcome(changed=False, local_id=row.id, message="Giữ bản ERP đang chờ đẩy", content_hash=new_hash)
        if pending:
            differ = sorted(k for k, v in mapped.items() if k not in mp.HASH_EXCLUDED and getattr(row, k) != v)
            if differ:
                outcome.warnings.append(WARN_CONFLICT)
                outcome.message = "Hai bên cùng sửa, giữ bản webvpn; ô khác nhau: " + ", ".join(differ)
            else:
                outcome.message = "Webvpn đã nhận bản ERP"
        for key, value in mapped.items():
            setattr(row, key, value)
        row.remote_id = remote_id
        if deleted:
            row.is_deleted, row.deleted_at, row.deleted_by = False, None, 0
            outcome.message = outcome.message or "Hồi sinh dòng đã xóa"
        outcome.message = outcome.message or "Đã cập nhật"

    row.remote_hash = new_hash
    row.remote_updated_at = mp.moment(data, "updated_at")
    row.remote_event_at = occurred_at
    row.synced_at = datetime.utcnow()
    row.sync_state = int(VpnSyncState.SYNCED)
    db.flush()
    _after_upsert(db, row, outcome)
    if refs.stubbed:
        outcome.warnings.append(WARN_STUB_PARENT)
    outcome.local_id = row.id
    return outcome


def _after_upsert(db: Session, row, outcome: Outcome) -> None:
    if isinstance(row, VpnRemoteUser):
        if match_remote_user(db, row):
            resnapshot_dependents(db, row)
        if not row.employee_id:
            outcome.warnings.append(WARN_UNMATCHED)
    elif isinstance(row, VpnRemoteOrg):
        match_remote_org(db, row)
        if not row.erp_id:
            outcome.warnings.append(WARN_UNMATCHED)
    elif isinstance(row, _HAS_SNAPSHOT):
        owner = db.get(VpnRemoteUser, row.remote_user_id) if row.remote_user_id else None
        row.employee_id = owner.employee_id if owner else 0
        row.company_id = owner.company_id if owner else 0
    db.flush()


def _delete_record(db: Session, entity: str, spec: RecordSpec, remote_id: int, occurred_at: datetime) -> Outcome:
    row = _find_by_remote(db, spec, remote_id)
    if row is None:
        return Outcome(changed=False, message="Không có dòng nào để xóa")
    local_id = row.id
    if _is_stale(row, occurred_at):
        return Outcome(changed=False, local_id=local_id, message="Lệnh xóa cũ hơn bản đã áp, bỏ qua")
    if not spec.soft_delete:
        db.delete(row)
        db.flush()
        return Outcome(changed=True, local_id=local_id, message="Đã xóa phiên")
    if row.is_deleted:
        return Outcome(changed=False, local_id=local_id, message="Đã xóa từ trước")
    outcome = Outcome(changed=True, local_id=local_id, message="Đã xóa mềm")
    if row.sync_state != int(VpnSyncState.SYNCED):
        outcome.warnings.append(WARN_CONFLICT)
        outcome.message = "Webvpn xóa dòng ERP đang sửa dở, giữ quyết định của webvpn"
    mark_deleted(row, 0)
    row.sync_state = int(VpnSyncState.SYNCED)
    row.synced_at = datetime.utcnow()
    row.remote_event_at = occurred_at
    cascade_delete(db, entity, local_id)
    db.flush()
    return outcome


def _apply_link(db: Session, spec: LinkSpec, action: str, data: dict, occurred_at: datetime) -> Outcome:
    refs = RefResolver(db)
    stub = action == ACTION_UPSERT   # gỡ một liên kết chưa từng thấy thì không dựng dòng tạm cho cha
    left = getattr(refs, spec.left_ref)(mp.integer(data, spec.left_key), stub=stub)
    right = getattr(refs, spec.right_ref)(mp.integer(data, spec.right_key), stub=stub)
    if not left or not right:
        if not stub:
            return Outcome(changed=False, message="Không có liên kết để gỡ")
        raise ValueError(f"Thiếu {spec.left_key} hoặc {spec.right_key}")
    new_hash = compute_hash({"kind": spec.kind, "left": left, "right": right})
    row = db.query(VpnLink).filter(VpnLink.kind == spec.kind, VpnLink.left_id == left,
                                   VpnLink.right_id == right).with_for_update().first()
    if _is_stale(row, occurred_at):
        return Outcome(changed=False, local_id=row.id, message="Sự kiện cũ hơn bản đã áp, bỏ qua")
    pending = row is not None and row.sync_state != int(VpnSyncState.SYNCED)
    outcome = Outcome(changed=True, content_hash=new_hash)
    if action == ACTION_UPSERT:
        if row is None:
            row = VpnLink(kind=spec.kind, left_id=left, right_id=right)
            db.add(row)
            outcome.message = "Đã gắn"
        elif row.is_deleted:
            row.is_deleted, row.deleted_at, row.deleted_by = False, None, 0
            outcome.message = "Gắn lại liên kết đã gỡ"
            if pending:
                outcome.warnings.append(WARN_CONFLICT)
        elif not pending:
            row.remote_event_at = occurred_at
            return Outcome(changed=False, local_id=row.id, message="Đã có liên kết", content_hash=new_hash)
        else:
            outcome.message = "Webvpn đã nhận liên kết ERP"
    else:
        if row is None or row.is_deleted:
            return Outcome(changed=False, local_id=row.id if row else 0, message="Không có liên kết để gỡ")
        if pending:
            outcome.warnings.append(WARN_CONFLICT)
        mark_deleted(row, 0)
        outcome.message = "Đã gỡ liên kết"
    row.remote_hash = new_hash
    row.remote_event_at = occurred_at
    row.synced_at = datetime.utcnow()
    row.sync_state = int(VpnSyncState.SYNCED)
    db.flush()
    if refs.stubbed:
        outcome.warnings.append(WARN_STUB_PARENT)
    outcome.local_id = row.id
    return outcome

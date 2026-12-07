"""Nạp một ẢNH CHỤP trọn dữ liệu quản lý máy chủ của webvpn vào bản gương (duoc-CR-805).

Dùng cho lượt nạp đầu (anh Được 07/12/2026: *"lên vps đồng bộ data ngược"*) và sau này cho lượt đối chiếu trọn — cùng
đúng lõi áp sự kiện của cửa nhận webhook (`inbound_service.apply_event`), nên một dòng đi đường nào cũng ra cùng kết quả.

Ảnh chụp: `{"exported_at": "<giờ UTC lúc xuất>", "tables": {"server": [...], "access_grant": [...], ...}}`, mỗi dòng là
nguyên dòng bên webvpn (tên cột như bên đó). Mọi dòng mang `occurred_at = exported_at`: webhook thật tới sau (mốc mới
hơn) sẽ thắng, còn ảnh chụp cũ nạp lại sau webhook thì bị chốt thứ tự bỏ qua.

Thứ tự nạp: tổ chức → người dùng → máy chủ → tên miền / phạm vi → quyền / thiết bị / phiên. Đúng thứ tự thì không phải
dựng dòng tạm. Mỗi dòng một SAVEPOINT: dòng lỗi không kéo hỏng cả lượt.
Chưa làm (để lượt đối chiếu P5): xóa mềm dòng ERP không còn trong ảnh chụp.
"""
from collections import Counter
from datetime import datetime

from sqlalchemy.orm import Session

from app.modules.sync_log.constants import SyncStatus
from app.modules.sync_log.service import finish_run, open_run, suppress_outbound

from . import inbound_mappers as mp
from .inbound_service import ACTION_UPSERT, LINK_SPECS, apply_event
from .sync_source import JOB_LOAD_SNAPSHOT, SOURCE_WEBVPN

LOAD_ORDER = ("company", "department", "user", "server", "server_domain", "server_company", "server_department",
              "access_grant", "device", "session", "app_session", "blocked_ip", "peer_server_label")


def load_snapshot(db: Session, snapshot: dict, *, dry_run: bool = False, user_id: int = 0) -> dict:
    """Nạp ảnh chụp. `dry_run` = chạy đủ rồi LÙI LẠI hết (không ghi bản gương, không ghi sổ)."""
    occurred_at: datetime | None = mp.moment(snapshot, "exported_at")
    if occurred_at is None:
        raise ValueError("Ảnh chụp thiếu exported_at")
    tables = snapshot.get("tables") or {}
    unknown = sorted(set(tables) - set(LOAD_ORDER))
    if unknown:
        raise ValueError(f"Ảnh chụp có bảng lạ: {', '.join(unknown)}")

    run = None if dry_run else open_run(db, SOURCE_WEBVPN, JOB_LOAD_SNAPSHOT, user_id=user_id)
    stats: dict[str, Counter] = {}
    errors: list[str] = []
    with suppress_outbound():
        for entity in LOAD_ORDER:
            counter = stats.setdefault(entity, Counter())
            for row in tables.get(entity) or []:
                remote_id = None if entity in LINK_SPECS else row.get("id")
                #  Chạy thử KHÔNG dùng SAVEPOINT: cuối lượt lùi hết, và với driver SQLite (bài kiểm) một SAVEPOINT mở
                #  ngoài giao dịch thì lúc nhả ra là COMMIT luôn — chạy thử thành ghi thật.
                savepoint = None if dry_run else db.begin_nested()
                try:
                    outcome = apply_event(db, entity, ACTION_UPSERT, remote_id, row, occurred_at)
                    if savepoint is not None:
                        savepoint.commit()
                    counter["written" if outcome.changed else "skipped"] += 1
                    counter.update(outcome.warnings)
                except ValueError as exc:
                    if savepoint is not None:
                        savepoint.rollback()
                    counter["failed"] += 1
                    errors.append(f"{entity} #{remote_id or row}: {exc}")

    summary = {"exported_at": snapshot.get("exported_at"), "stats": {k: dict(v) for k, v in stats.items() if v},
               "errors": errors[:200]}
    if dry_run:
        db.rollback()
        return summary
    db.commit()
    total = Counter()
    for counter in stats.values():
        total.update(counter)
    finish_run(db, run, SyncStatus.FAILED if errors else SyncStatus.SUCCESS,
               message=f"Nạp ảnh chụp webvpn lúc {snapshot.get('exported_at')}: ghi {total['written']}, "
                       f"bỏ qua {total['skipped']}, lỗi {total['failed']}",
               fetched=sum(len(tables.get(e) or []) for e in LOAD_ORDER), written=total["written"],
               skipped=total["skipped"], cursor_to=str(snapshot.get("exported_at") or ""), detail=summary)
    summary["sync_log_id"] = run.id
    return summary

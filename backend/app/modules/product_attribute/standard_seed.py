"""Nạp bộ dữ liệu ban đầu của thuộc tính (duoc-CR-811): `ensure_standard_attributes(db)`.

⚠️ `start.prod.sh` chạy `seed_prod` MỖI LẦN deploy với `set -e`, nên hàm này TUYỆT ĐỐI không ném lỗi ra ngoài: nếu ném, container `api`
chết lặp và phải sửa tay trên prod. Vì vậy:
  * mỗi thuộc tính, mỗi phân loại nằm trong MỘT savepoint riêng; bắt `SQLAlchemyError` và `HTTPException`, thất bại chỉ log;
  * trước khi chèn kiểm cả ba khóa: `code`, `name_key` (thuộc tính) và `(attribute_id, label_key)` (lựa chọn). Trùng khóa TÊN mà khác `code`
    (người dùng đã đổi tên `mau` thành *Màu sắc*) thì bỏ qua và log, không chèn;
  * toàn hàm bọc `try`, lỗi còn lại chỉ log và trả kết quả đang có;
  * chạy MỘT LẦN cho mỗi phiên bản bộ dữ liệu (`SEED_VERSION`, đánh dấu ở `tab_setting`): lựa chọn đã xóa, bộ ô người dùng đã bỏ, phân loại
    mới tạo trùng tên họ không bị nạp lại mỗi lần deploy. Thiếu đơn vị gốc (ML / Gram / mm) thì CHỈ bỏ qua các thuộc tính số cần đơn vị đó (log cảnh báo), phần còn lại nạp và vẫn đánh dấu
    phiên bản: không bao giờ chạy lại cả bộ để rồi nạp lại thứ người dùng đã bỏ (rà mã N3). Thuộc tính người dùng tự tạo trùng `code`
    (`is_system` = false) không bị coi là của hệ thống: bỏ qua và log.
Bộ ô chỉ gán cho phân loại khớp họ tên (`FAMILY_ATTRIBUTE_CODES`) và CHƯA có bộ ô nào lúc nạp.
"""
import logging

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.product_codes import PHYSICAL_UNIT_CATEGORIES, AttributeDataType
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.catalog.name_key import normalize_name_key
from app.modules.setting.model import Setting

from .model import Attribute, AttributeOption, AttributeSection, ItemGroupAttribute
from .seed_data import (FAMILY_ATTRIBUTE_CODES, SECTION_ATTRIBUTE_CODES, SEED_ATTRIBUTES, SEED_VERSION, SEED_VERSION_KEY,
                        SeedAttribute)

log = logging.getLogger("app.product_attribute_seed")
_RECOVERABLE = (SQLAlchemyError, HTTPException)


def family_of(group_name: str) -> str | None:
    """Họ của phân loại theo tên: bằng họ hoặc bắt đầu bằng "<họ> " (đã bỏ dấu, chữ thường). `Chai Pet` thuộc họ `Chai`."""
    key = normalize_name_key(group_name)
    for family in FAMILY_ATTRIBUTE_CODES:
        fam_key = normalize_name_key(family)
        if key == fam_key or key.startswith(fam_key + " "):
            return family
    return None


def _seed_version(db: Session) -> int:
    row = db.query(Setting).filter(Setting.skey == SEED_VERSION_KEY).first()
    try:
        return int(row.svalue) if row else 0
    except (TypeError, ValueError):
        return 0


def _mark_version(db: Session) -> None:
    row = db.query(Setting).filter(Setting.skey == SEED_VERSION_KEY).first()
    if row is None:
        db.add(Setting(skey=SEED_VERSION_KEY, svalue=str(SEED_VERSION)))
    else:
        row.svalue = str(SEED_VERSION)


def _find_section_id(db: Session, code: str) -> int | None:
    """Nhóm hiển thị của thuộc tính chuẩn (nhóm do migration `attrsec895` dựng); nhóm đã bị xóa thì thuộc tính nằm ở *Khác*."""
    name = next((n for n, codes in SECTION_ATTRIBUTE_CODES.items() if code in codes), "")
    return db.query(AttributeSection.id).filter(AttributeSection.name_key == normalize_name_key(name)).scalar()


def _seed_one(db: Session, seed: SeedAttribute, order: int, result: dict) -> None:
    """Nạp một thuộc tính cùng lựa chọn, cộng số đếm vào `result`. Nơi gọi truyền một `result` tạm và chỉ gộp vào kết quả thật khi
    savepoint không lỗi."""
    attr = db.query(Attribute).filter(Attribute.code == seed.code).first()
    if attr is not None and (not attr.is_system or attr.data_type != seed.data_type):
        log.warning("Bỏ thuộc tính %s: mã đã có ở một thuộc tính không phải của hệ thống (hoặc khác kiểu)", seed.code)
        result["skipped"] += 1
        return
    if attr is None:
        key = normalize_name_key(seed.name)
        clash = db.query(Attribute.code).filter(Attribute.name_key == key).first()
        if clash is not None:
            log.warning("Bỏ thuộc tính %s: tên \"%s\" đã có ở thuộc tính mã %s", seed.code, seed.name, clash[0])
            result["skipped"] += 1
            return
        unit_id = None
        if seed.unit_name:
            unit = db.query(Unit).filter(Unit.name == seed.unit_name, Unit.is_base.is_(True)).first()
            if unit is None or int(unit.category or 0) not in PHYSICAL_UNIT_CATEGORIES:
                log.warning("Bỏ thuộc tính %s: chưa có đơn vị gốc \"%s\"", seed.code, seed.unit_name)
                result["skipped"] += 1
                return
            unit_id = unit.id
        attr = Attribute(code=seed.code, name=seed.name, name_key=key, data_type=seed.data_type, unit_id=unit_id,
                         section_id=_find_section_id(db, seed.code), is_system=True, sort_order=order, is_active=True, created_by=0, updated_by=0)
        db.add(attr)
        db.flush()
        result["attributes"] += 1
    if seed.data_type != AttributeDataType.CHOICE:
        return
    have_codes = {c for (c,) in db.query(AttributeOption.code).filter(AttributeOption.attribute_id == attr.id)}
    have_labels = {k for (k,) in db.query(AttributeOption.label_key).filter(AttributeOption.attribute_id == attr.id)}
    for position, (code, label) in enumerate(seed.options):
        label_key = normalize_name_key(label)
        if code in have_codes or label_key in have_labels:
            continue
        db.add(AttributeOption(attribute_id=attr.id, code=code, label=label, label_key=label_key, sort_order=position,
                               is_active=True, created_by=0, updated_by=0))
        have_codes.add(code)
        have_labels.add(label_key)
        result["options"] += 1
    db.flush()


def _link_groups(db: Session, result: dict) -> None:
    attrs = {a.code: a.id for a in db.query(Attribute).filter(Attribute.is_active.is_(True))}
    linked = {gid for (gid,) in db.query(ItemGroupAttribute.item_group_id).distinct()}
    for group in db.query(ItemGroup).order_by(ItemGroup.id).all():
        family = family_of(group.name)
        if family is None or group.id in linked:
            continue
        added = 0
        try:
            with db.begin_nested():
                for position, code in enumerate(FAMILY_ATTRIBUTE_CODES[family]):
                    if code in attrs:
                        db.add(ItemGroupAttribute(item_group_id=group.id, attribute_id=attrs[code], sort_order=position,
                                                  created_by=0, updated_by=0))
                        added += 1
                db.flush()
            result["group_links"] += added
        except _RECOVERABLE:
            log.exception("Bỏ bộ ô của phân loại %s", group.id)
            result["skipped"] += 1


def ensure_standard_attributes(db: Session) -> dict:
    """Nạp 15 thuộc tính hệ thống, 31 lựa chọn, bộ ô theo họ phân loại. Trả `{attributes, options, group_links, skipped}`. KHÔNG ném lỗi."""
    result = {"attributes": 0, "options": 0, "group_links": 0, "skipped": 0}
    try:
        if _seed_version(db) >= SEED_VERSION:
            return result
        for order, seed in enumerate(SEED_ATTRIBUTES, start=1):
            part = {"attributes": 0, "options": 0, "group_links": 0, "skipped": 0}
            try:
                with db.begin_nested():
                    _seed_one(db, seed, order, part)
                for key, n in part.items():
                    result[key] += n
            except _RECOVERABLE:
                log.exception("Bỏ thuộc tính %s", seed.code)
                result["skipped"] += 1
        _link_groups(db, result)
        _mark_version(db)
        db.commit()
    except Exception:  # noqa: BLE001 — seed chạy mỗi lần deploy với `set -e`, không được làm API chết
        log.exception("ensure_standard_attributes lỗi, bỏ qua")
        try:
            db.rollback()
        except Exception:  # noqa: BLE001
            log.exception("rollback sau lỗi seed thuộc tính cũng lỗi")
    return result

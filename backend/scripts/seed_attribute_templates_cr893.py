"""Nạp 15 mẫu thuộc tính hay dùng cho chai, nắp, thùng, nhãn (duoc-CR-893).

Số trong ngoặc ở mỗi dòng là số mã đang có cùng kiểu, đếm theo tên hàng ngày 24/12/2026. Phòng Sản xuất duyệt danh sách rồi mới nạp.

Chạy (mặc định CHỈ IN, không ghi):
    docker compose exec -T -e PYTHONPATH=/app api python scripts/seed_attribute_templates_cr893.py
    ... seed_attribute_templates_cr893.py --apply --user DEGO0001
Chạy lại an toàn: mẫu đã có tên đó thì bỏ qua, không ghi đè bản người dùng đã sửa.
"""
import argparse
import sys

from sqlalchemy.orm import Session

import app.core.all_models  # noqa: F401
from app.core.database import SessionLocal
from app.core.product_codes import ItemRole
from app.modules.catalog.model import ItemGroup
from app.modules.catalog.name_key import normalize_name_key
from app.modules.employee.model import Employee
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeTemplate
from app.modules.product_attribute.option_service import add_option
from app.modules.product_attribute.schema import AttributeOptionCreate, AttributeTemplateSave
from app.modules.product_attribute.template_service import save_template
from app.modules.user.model import User


def build_bottle(material: str, shape: str, neck: str, volume: int) -> dict:
    return {"chat_lieu": material, "hinh_dang": shape, "co_chai": neck, "dung_tich": volume}


def build_cap(material: str, neck: str) -> dict:
    return {"chat_lieu": material, "co_chai": neck}


def build_carton(volume: int, per_box: int) -> dict:
    return {"dung_tich": volume, "so_chai_mot_thung": per_box}


#  (tên mẫu, phân loại hàng, số mã đang có, giá trị điền sẵn). Màu, trọng lượng, kích thước đổi theo từng mã nên để người dùng tự điền.
TEMPLATES = [
    ("Chai PET tròn cổ 43 500ml", "Chai Pet", 13, build_bottle("PET", "Tròn", "43", 500)),
    ("Chai PET tròn cổ 38 500ml", "Chai Pet", 13, build_bottle("PET", "Tròn", "38", 500)),
    ("Chai PET vuông cổ 35 500ml", "Chai Pet", 6, build_bottle("PET", "Vuông", "35", 500)),
    ("Chai HDPE tròn cổ 43 250ml", "Chai Hdpe", 9, build_bottle("HDPE", "Tròn", "43", 250)),
    ("Chai HDPE tròn cổ 42.5 1 lít", "Chai Hdpe", 8, build_bottle("HDPE", "Tròn", "42.5", 1000)),
    ("Nắp PET cổ 43", "Nắp Pet", 24, build_cap("PET", "43")),
    ("Nắp PET cổ 35", "Nắp Pet", 18, build_cap("PET", "35")),
    ("Nắp PET cổ 38", "Nắp Pet", 15, build_cap("PET", "38")),
    ("Nắp HDPE cổ 43", "Nắp Hdpe", 16, build_cap("HDPE", "43")),
    ("Nắp HDPE cổ 50", "Nắp Hdpe", 14, build_cap("HDPE", "50")),
    ("Thùng 500ml x 40 chai", "Thùng", 49, build_carton(500, 40)),
    ("Thùng 1 lít x 20 chai", "Thùng", 28, build_carton(1000, 20)),
    ("Thùng 250ml x 40 chai", "Thùng", 22, build_carton(250, 40)),
    ("Nhãn giấy cán bóng", "Nhãn giấy", None, {"chat_lieu": "Giấy cán bóng"}),
    ("Nhãn decal bóng", "Nhãn Decal", None, {"chat_lieu": "Decal bóng"}),
]


def load_templates(db: Session, user: User, apply: bool) -> int:
    """In từng mẫu; `apply` thì ghi luôn. Trả số mẫu nạp (hoặc sẽ nạp)."""
    attrs = {a.code: a for a in db.query(Attribute).filter(Attribute.is_active.is_(True))}
    groups = {name for (name,) in db.query(ItemGroup.name)}
    taken = {key for (key,) in db.query(AttributeTemplate.name_key)}
    created = 0
    for name, group, count, values in TEMPLATES:
        problems = [f"thiếu thuộc tính {code}" for code in values if code not in attrs]
        if group not in groups:
            problems.append(f"thiếu phân loại {group}")
        if problems:
            print(f"LỖI    {name}: {', '.join(problems)}")
            continue
        if normalize_name_key(name) in taken:
            print(f"ĐÃ CÓ  {name}")
            continue
        items, notes = [], []
        for code, value in values.items():
            attr = attrs[code]
            if isinstance(value, int):
                items.append({"attribute_id": attr.id, "value": value})
                continue
            option = (db.query(AttributeOption)
                      .filter(AttributeOption.attribute_id == attr.id, AttributeOption.label == value).first())
            if option is None:
                notes.append(f"thêm lựa chọn {attr.name} {value}")
                if not apply:
                    continue
                option = add_option(db, attr.id, AttributeOptionCreate(label=value), user.id)
            items.append({"attribute_id": attr.id, "option_id": option.id})
        shown = ", ".join(f"{attrs[code].name}: {value}" for code, value in values.items())
        print(f"{'NẠP' if apply else 'SẼ NẠP'}  {name} | {group} | {shown}"
              + (f" | {count} mã" if count else "") + (f" | {', '.join(notes)}" if notes else ""))
        if apply:
            save_template(db, AttributeTemplateSave(name=name, item_role=ItemRole.PACKAGING, item_group=group, items=items), user)
        created += 1
    print(f"{'Đã nạp' if apply else 'Chạy thử, KHÔNG ghi. Sẽ nạp'} {created}/{len(TEMPLATES)} mẫu")
    return created


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="ghi thật; thiếu cờ này thì chỉ in")
    parser.add_argument("--user", default="DEGO0001", help="mã nhân sự đứng tên người tạo mẫu")
    args = parser.parse_args()
    db = SessionLocal()
    try:
        user = db.query(User).join(Employee, Employee.id == User.employee_id).filter(Employee.code == args.user).first()
        if user is None:
            print(f"Không có tài khoản {args.user}")
            return 1
        load_templates(db, user, args.apply)
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())

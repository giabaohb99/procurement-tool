"""duoc-CR-816 P6 phần Sản phẩm: bốn vai trò mẫu `mfg_*` (P6-01) — (S) SQLite.

Ma trận đúng bảng phase-01 mục 2; seed chỉ TẠO vai còn thiếu, một giao dịch, chạy lại không đổi gì; vai đã sửa tay giữ nguyên.
"""
import pytest

from app import seed
from app.core.permissions import ENTITIES
from app.core.scoping import SCOPE_FIELDS
from app.modules.role.model import Permission, Role

MFG = ("mfg_manager", "mfg_bom_editor", "mfg_legal", "mfg_bom_viewer")
CATALOG = ("supplier", "unit", "item_group", "warehouse", "department", "company")

#  khóa -> {vai: hành động}
MATRIX = {
    "bom": {"mfg_manager": {"read", "create", "write", "delete", "approve", "print", "export"},
            "mfg_bom_editor": {"read", "create", "write", "delete", "print", "export"},
            "mfg_legal": {"read", "print"}, "mfg_bom_viewer": {"read", "print"}},
    "legal_name": {"mfg_manager": {"read", "print", "export"}, "mfg_bom_editor": {"read"},
                   "mfg_legal": {"read", "create", "write", "delete", "print", "export"}, "mfg_bom_viewer": {"read"}},
    "product": {"mfg_manager": {"read", "create", "write", "approve"}, "mfg_bom_editor": {"read", "create", "write"},
                "mfg_legal": {"read"}, "mfg_bom_viewer": {"read"}},
}


def test_entities_count_unchanged_and_sys_entities_keep_bom_and_legal_name():
    assert len(ENTITIES) == 110 == len(SCOPE_FIELDS)  # 110 từ duoc-CR-939 (`allowed_processor`)
    assert {"bom", "legal_name"} <= seed._SYS_ENTITIES
    assert "bom" not in seed.STD_ROLES["pur_manager"]["perms"] and "legal_name" not in seed.STD_ROLES["pur_manager"]["perms"]


def test_roles_with_bom_or_legal_name_are_exactly_the_four_mfg_roles():
    #  duoc-CR-938: `product_info_viewer` xem được pháp lý nhưng không có định mức.
    #  duoc-CR-944: hai vai cấp lẻ chỉ xem định mức.
    for key, extra in (("bom", {"product_finished_bom_viewer", "product_formula_viewer"}), ("legal_name", {"product_info_viewer", "product_finished_info_viewer"})):
        assert {c for c, r in seed.STD_ROLES.items() if key in r["perms"]} == set(MFG) | extra


@pytest.mark.parametrize("entity", sorted(MATRIX))
@pytest.mark.parametrize("code", MFG)
def test_matrix_matches_design(entity, code):
    actions, scope = seed.STD_ROLES[code]["perms"][entity]
    assert set(actions) == MATRIX[entity][code] and scope == "all"


@pytest.mark.parametrize("code", MFG)
def test_catalog_reads_and_three_tail_loops_reach_the_new_roles(code):
    perms = seed.STD_ROLES[code]["perms"]
    for entity in CATALOG:
        assert perms[entity] == (["read"], "all")
    for entity in ("dossier_type", "work_schedule", "doc_folder"):       # ba vòng setdefault cuối tệp
        assert perms[entity][0] == ["read"]


def test_legal_role_can_open_processor_license_due_page():
    """duoc-CR-914: chỉ xem; ba vai còn lại không có khóa giấy phép nơi gia công."""
    assert seed.STD_ROLES["mfg_legal"]["perms"]["supplier_license"] == (["read"], "all")
    assert not any("supplier_license" in seed.STD_ROLES[c]["perms"] for c in MFG if c != "mfg_legal")


def test_viewer_has_no_bom_export_and_every_role_has_description():
    assert "export" not in seed.STD_ROLES["mfg_bom_viewer"]["perms"]["bom"][0]
    for code in MFG:
        assert seed.ROLE_DESCRIPTIONS[code] and seed.STD_ROLES[code]["name"].startswith("Sản xuất")


def _perm_rows(db):
    return sorted((r.code, p.entity, p.can_read, p.can_create, p.can_write, p.can_delete, p.can_approve, p.can_print, p.can_export)
                  for r, p in db.query(Role, Permission).join(Permission, Permission.role_id == Role.id).all())


def test_seed_creates_four_roles_and_second_run_changes_nothing(db):
    seed.seed_standard_roles(db)
    roles = {r.code: r for r in db.query(Role).filter(Role.code.in_(MFG)).all()}
    assert set(roles) == set(MFG)
    assert all(r.description == seed.ROLE_DESCRIPTIONS[r.code] for r in roles.values())
    bom = db.query(Permission).filter_by(role_id=roles["mfg_bom_viewer"].id, entity="bom").one()
    assert bom.can_read and bom.can_print and not bom.can_export and not bom.can_write
    before, n_roles = _perm_rows(db), db.query(Role).count()
    seed.seed_standard_roles(db)
    assert _perm_rows(db) == before and db.query(Role).count() == n_roles


def test_hand_edited_role_is_kept_and_unassigned(db):
    seed.seed_standard_roles(db)
    role = db.query(Role).filter_by(code="mfg_manager").one()
    perm = db.query(Permission).filter_by(role_id=role.id, entity="bom").one()
    perm.can_approve = False
    db.commit()
    seed.seed_standard_roles(db)
    db.refresh(perm)
    assert perm.can_approve is False
    from app.modules.user.model import UserRole
    assert db.query(UserRole).filter_by(role_id=role.id).count() == 0           # không gán ai


def test_new_role_is_one_transaction_no_empty_role_left_after_a_crash(db, monkeypatch):
    real_add = db.add

    def add(obj, *args, **kw):
        if isinstance(obj, Permission) and obj.entity == "bom":
            raise RuntimeError("sập giữa chừng")
        return real_add(obj, *args, **kw)

    monkeypatch.setattr(db, "add", add)
    with pytest.raises(RuntimeError):
        seed.seed_standard_roles(db)
    db.rollback()
    assert db.query(Role).filter(Role.code.in_(MFG)).count() == 0               # không có vai rỗng nào "đã có"

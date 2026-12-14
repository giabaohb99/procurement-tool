# -*- coding: utf-8 -*-
"""Nạp / gỡ dữ liệu GIẢ hợp đồng và giấy phép nơi gia công (bao-CR-818, HGP-10, phase-01 mục 9.2). CHỈ dev hoặc máy local.

Chạy (trong container api):
    python scripts/seed_demo_processor_docs.py <tệp.json> --db <tên DB đang nối>              # chạy thử, in số dòng
    python scripts/seed_demo_processor_docs.py <tệp.json> --db <tên DB đang nối> --apply      # ghi
    python scripts/seed_demo_processor_docs.py <tệp.json> --db <tên DB đang nối> --remove --apply   # gỡ

Tệp mẫu: `doc/erp/san-xuat/du-lieu/hop-dong-giay-phep-gia-cong-demo.json`. Mã mở đầu `DEMO` viết liền; ngày ghi bằng số ngày lệch so
với hôm nay (giờ Việt Nam). Chạy lại không tạo trùng (đã có mã thì bỏ qua).

Chặn bằng danh sách trắng (C6), áp cho cả nạp và gỡ: `APP_ENV == "dev"`, hoặc `APP_ENV` rỗng và `DEV_MODE` bật; `--db` phải trùng
`DB_NAME` đang nối và khác tên DB prod. Sai một điều kiện: in câu báo kèm cách sửa, thoát mã 2, không ghi gì.
"""
import argparse
import json
import sys
from datetime import timedelta
from pathlib import Path

PROD_DB_NAME = "procurement"
DEMO_PREFIX = "DEMO"


def check_environment(app_env: str, dev_mode: bool, db_arg: str | None, db_name: str) -> str | None:
    """Lý do KHÔNG được chạy (kèm cách sửa); None là được chạy."""
    env = (app_env or "").strip().lower()
    if not (env == "dev" or (env == "" and dev_mode)):
        return (f"Script chỉ chạy trên dev (APP_ENV=dev) hoặc máy local (APP_ENV trống và DEV_MODE=true); đang APP_ENV={app_env!r}, "
                f"DEV_MODE={dev_mode}. Không ghi gì.")
    if db_name == PROD_DB_NAME:
        return ("Máy local đang dùng tên DB giống prod; đổi DB_NAME trong .env sang tên khác (ví dụ procurement_local) rồi chạy lại. "
                "Không ghi gì.")
    if not db_arg or db_arg != db_name:
        return f"Chạy lại với --db {db_name} (tên DB đang nối, xem DB_NAME trong .env). Không ghi gì."
    return None


def _company_ids(db):
    from app.modules.company.model import Company
    return [cid for (cid,) in db.query(Company.id).order_by(Company.id).limit(2)]


def _resolve_company(code, companies: list[int]) -> int | None:
    """`null` là công ty đầu tiên theo id, `__second__` là công ty thứ hai; dữ liệu giả không ghi mã công ty thật."""
    if code is None:
        return companies[0] if companies else None
    if code == "__second__":
        return companies[1] if len(companies) > 1 else None
    return None


def load(db, payload: dict, apply: bool) -> dict:
    """Tạo nhà cung cấp giả, hợp đồng gia công, giấy phép; trả số dòng (sẽ) tạo. `apply=False` thì không ghi."""
    from app.core.vn_time import vn_today
    from app.modules.contract.model import Contract
    from app.modules.processor_check.expiry import read_processor_warn_days
    from app.modules.processor_check.model import SupplierLicense
    from app.modules.supplier.model import Supplier

    today = vn_today()
    offset = lambda d: None if d is None else today + timedelta(days=int(d))   # noqa: E731
    counts = {"suppliers": 0, "contracts": 0, "licenses": 0, "skipped": []}
    if read_processor_warn_days() != 90:
        print("Cảnh báo: ô cấu hình processor_expiry_warn_days khác 90, ca biên 90 ngày sẽ không đúng biên.")
    suppliers = {s.code: s for s in db.query(Supplier).filter(Supplier.code.like(f"{DEMO_PREFIX}%"))}
    for row in payload.get("suppliers", []):
        if not row["code"].startswith(DEMO_PREFIX) or row["code"] in suppliers:
            continue
        counts["suppliers"] += 1
        if apply:
            s = Supplier(code=row["code"], name=row["name"], is_processor=bool(row.get("is_processor", True)))
            db.add(s)
            db.flush()
            suppliers[s.code] = s
    companies = _company_ids(db)
    existing = {c for (c,) in db.query(Contract.code).filter(Contract.code.like(f"{DEMO_PREFIX}%"))}
    for row in payload.get("contracts", []):
        if not row["code"].startswith(DEMO_PREFIX) or row["code"] in existing:
            continue
        company_id = _resolve_company(row.get("company_code"), companies)
        if company_id is None:
            counts["skipped"].append(f"{row['code']}: không có công ty {row.get('company_code') or 'đầu tiên'}")
            continue
        counts["contracts"] += 1
        if apply:
            sup = suppliers.get(row["supplier_code"])
            start, end = offset(row.get("start_offset_days")), offset(row.get("end_offset_days"))
            db.add(Contract(code=row["code"], title=row["title"], party_type="supplier", party_code=row["supplier_code"],
                            party_name=sup.name if sup else "", company_id=company_id, contract_type=row.get("contract_type") or "",
                            start_date=start.isoformat() if start else "", end_date=end.isoformat() if end else "",
                            signed=bool(row["signed"]), status=row["status"], is_processing=True,
                            is_renewing=bool(row.get("is_renewing")), renewal_note=row.get("renewal_note") or ""))
    have_licenses = {n for (n,) in db.query(SupplierLicense.license_no).filter(SupplierLicense.license_no.like(f"{DEMO_PREFIX}%"))}
    rows = [r for r in payload.get("licenses", []) if r["license_no"].startswith(DEMO_PREFIX) and r["license_no"] not in have_licenses]
    #  Giấy bị thay phải có trước giấy thay nó: giấy nào được `replaces_key` trỏ tới thì tạo trước.
    referenced = {r.get("replaces_key") for r in rows if r.get("replaces_key")}
    rows.sort(key=lambda r: 0 if r["key"] in referenced else 1)
    by_key: dict[str, object] = {}
    for row in rows:
        counts["licenses"] += 1
        if not apply:
            continue
        sup = suppliers.get(row["supplier_code"])
        if sup is None:
            counts["skipped"].append(f"{row['key']}: không có nhà cung cấp {row['supplier_code']}")
            continue
        replaced = by_key.get(row.get("replaces_key")) if row.get("replaces_key") else None
        lic = SupplierLicense(supplier_id=sup.id, license_type=row["license_type"], license_name=row.get("license_name") or "",
                              license_no=row["license_no"], issuer=row.get("issuer") or "",
                              issued_date=offset(row.get("issued_offset_days")), valid_to=offset(row.get("valid_to_offset_days")),
                              is_perpetual=bool(row.get("is_perpetual")), is_renewing=bool(row.get("is_renewing")),
                              renewal_note=row.get("renewal_note") or "", replaces_id=replaced.id if replaced else None,
                              is_active=bool(row.get("is_active", True)))
        db.add(lic)
        db.flush()
        by_key[row["key"]] = lic
    if apply:
        db.commit()
    return counts


def remove(db, payload: dict, apply: bool) -> dict:
    """Gỡ giấy phép (kèm dây tệp) -> hợp đồng DEMO (xóa cứng) -> nhà cung cấp DEMO; nhà cung cấp còn tham chiếu thì bỏ qua và báo."""
    from app.modules.attachment.model import FileLink
    from app.modules.contract.model import Contract
    from app.modules.processor_check.model import SupplierLicense
    from app.modules.supplier.model import Supplier
    from app.modules.supplier.service import count_references

    codes = [r["code"] for r in payload.get("suppliers", []) if r["code"].startswith(DEMO_PREFIX)]
    contract_codes = [r["code"] for r in payload.get("contracts", []) if r["code"].startswith(DEMO_PREFIX)]
    counts = {"licenses": 0, "contracts": 0, "suppliers": 0, "skipped": []}
    sups = db.query(Supplier).filter(Supplier.code.in_(codes)).all()
    licenses = db.query(SupplierLicense).filter(SupplierLicense.supplier_id.in_([s.id for s in sups]),
                                                SupplierLicense.license_no.like(f"{DEMO_PREFIX}%")).all() if sups else []
    counts["licenses"] = len(licenses)
    contracts = db.query(Contract).filter(Contract.code.in_(contract_codes)).all()
    counts["contracts"] = len(contracts)
    if apply:
        ids = [lic.id for lic in licenses]
        if ids:
            db.query(FileLink).filter(FileLink.entity == "supplier_license", FileLink.entity_id.in_(ids)).delete(synchronize_session=False)
            db.query(SupplierLicense).filter(SupplierLicense.id.in_(ids)).update({SupplierLicense.replaces_id: None},
                                                                                synchronize_session=False)
            db.query(SupplierLicense).filter(SupplierLicense.id.in_(ids)).delete(synchronize_session=False)
        for c in contracts:
            db.delete(c)
        db.flush()
    for s in sups:
        refs = count_references(db, s.code) if apply else []
        if refs:
            counts["skipped"].append(f"{s.code}: còn " + ", ".join(f"{n} {label}" for label, n in refs))
            continue
        counts["suppliers"] += 1
        if apply:
            db.delete(s)
    if apply:
        db.commit()
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Nạp / gỡ dữ liệu giả hợp đồng và giấy phép nơi gia công (chỉ dev, local)")
    parser.add_argument("file", help="Tệp JSON dữ liệu giả")
    parser.add_argument("--db", help="Tên DB đang nối (phải trùng DB_NAME)")
    parser.add_argument("--apply", action="store_true", help="Ghi thật; bỏ trống là chạy thử")
    parser.add_argument("--remove", action="store_true", help="Gỡ dữ liệu giả thay vì nạp")
    args = parser.parse_args(argv)

    from app.core.config import settings
    reason = check_environment(settings.APP_ENV, settings.DEV_MODE, args.db, settings.DB_NAME)
    if reason:
        print(reason)
        return 2
    payload = json.loads(Path(args.file).read_text(encoding="utf-8"))

    import app.core.all_models  # noqa: F401
    from app.core.database import SessionLocal

    db = SessionLocal()
    try:
        counts = (remove if args.remove else load)(db, payload, args.apply)
    finally:
        db.close()
    verb = ("Đã gỡ" if args.remove else "Đã tạo") if args.apply else ("Sẽ gỡ" if args.remove else "Sẽ tạo")
    print(f"{verb}: {counts['suppliers']} nhà cung cấp, {counts['contracts']} hợp đồng, {counts['licenses']} giấy phép.")
    for line in counts["skipped"]:
        print(f"Bỏ qua: {line}")
    if not args.apply:
        print("Chạy thử, chưa ghi gì. Thêm --apply để ghi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

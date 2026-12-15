"""Dựng DỮ LIỆU TỔNG HỢP cho bài đo tốc độ phần Sản phẩm (duoc-CR-823), chỉ trên database TẠM `rv_perf_*` / `sp_perf_*`.

    docker compose exec -T api sh -c "DB_USER=root DB_PASSWORD=\\$DB_ROOT_PASSWORD DB_NAME=rv_perf_cr823 python -m scripts.kiem_toc_do_san_pham_cr823_du_lieu seed [--products 30000]"
    ... grow --products 60000     # thêm mã (và định mức, cặp mã, tính chất tỷ lệ) lên tổng mới, để đo độ dốc theo quy mô

Mã giả `ZZPERF*`, tên giả; KHÔNG chép dữ liệu thật. Quy mô mặc định gấp ~2 lần số liệu P7 (30.000 mã, ~9.000 bản định mức, ~60.000 dòng, 10.000
cặp mã nhà cung cấp, ~150.000 giá trị tính chất, ~1.300 hồ sơ pháp lý, 300.000 dòng thay đổi, 100.000 dòng nhật ký, 30.000 phiên xem công thức).
Từ chối mọi tên database không bắt đầu bằng `rv_perf_` hoặc `sp_perf_`, kiểm TRƯỚC khi mở kết nối.
"""
import random
import sys
import uuid
from datetime import date, datetime, timedelta

PREFIXES = ("rv_perf_", "sp_perf_")
TODAY = date(2026, 12, 14)
WORDS = ["chai", "nap", "thung", "nhan", "tem", "hop", "tui", "xo", "can", "seal", "bang keo", "dau bom", "mang co", "nhua pet", "nhua hdpe",
         "giay kraft", "bao pp", "thuoc", "hoat chat", "dung moi", "phu gia", "huong lieu", "mau", "chat mang"]
ACCENT = {"chai": "chai", "nap": "nắp", "thung": "thùng", "nhan": "nhãn", "hop": "hộp", "tui": "túi", "xo": "xô", "bang keo": "băng keo",
          "dau bom": "đầu bơm", "mang co": "màng co", "nhua pet": "nhựa PET", "giay kraft": "giấy kraft", "thuoc": "thuốc", "hoat chat": "hoạt chất"}
SIZES = ["50ml", "100ml", "250ml", "500ml", "1L", "5L", "20L", "kg", "gói 10g"]
BRANDS = ["DEGO", "ABA", "IDA", "KAI", "NOVA", "FITO", "AGRI", "BIO", "PRO"]


def guard_db_name(name: str) -> None:
    if not name.startswith(PREFIXES):
        raise SystemExit(f"Từ chối: database '{name}' không bắt đầu bằng {PREFIXES}")


def bulk(conn, sql: str, rows: list[dict], size: int = 3000) -> None:
    from sqlalchemy import text
    for k in range(0, len(rows), size):
        conn.execute(text(sql), rows[k:k + size])


def vi_name(rng: random.Random, i: int) -> str:
    w = rng.choice(WORDS)
    return f"{ACCENT.get(w, w).capitalize()} {rng.choice(SIZES)} {rng.choice(BRANDS)} mẫu {i % 997}"


def seed_reference(conn, rng) -> dict:
    """Đơn vị, nhóm, thương hiệu, nhà cung cấp, công ty, tính chất (+ lựa chọn), vai trò thử."""
    from sqlalchemy import text
    bulk(conn, "INSERT INTO tab_unit (code,name,is_active,created_by,updated_by) VALUES (:c,:n,1,0,0)",
         [{"c": f"ZZPU{i:03d}", "n": f"ĐV thử {i}"} for i in range(30)])
    bulk(conn, "INSERT INTO tab_item_group (code,name,std_days,std_days_unavail,note,apply_date,is_active,created_by,updated_by) "
               "VALUES (:c,:n,'','','','',1,0,0)", [{"c": f"ZZPG{i:03d}", "n": f"Nhóm hàng thử {i}"} for i in range(84)])
    bulk(conn, "INSERT INTO tab_product_brand (code,name,order_dept_code,is_active,created_by,updated_by) VALUES (:c,:n,'',1,0,0)",
         [{"c": f"ZZPB{i}", "n": b} for i, b in enumerate(BRANDS)])
    bulk(conn, "INSERT INTO tab_company (code,name,tax_code,address,invoice_email,parent,legal_rep_title,is_active,created_by,updated_by) "
               "VALUES (:c,:n,'','','',0,'',1,0,0)", [{"c": f"ZZPC{i}", "n": f"Công ty thử {i}"} for i in range(5)])
    bulk(conn, "INSERT INTO tab_supplier (code,name,legal_type,tax_code,address,supplier_type,contact_person,phone,payment_terms,bank_account,"
               "bank_name,vat,is_active,is_processor,created_by,updated_by) VALUES (:c,:n,'','','','','','','','','',0,1,:p,0,0)",
         [{"c": f"ZZPS{i:04d}", "n": f"NCC thử {i}", "p": 1 if i < 60 else 0} for i in range(400)])
    bulk(conn, "INSERT INTO tab_attribute (code,name,name_key,data_type,is_system,sort_order,is_active,created_by,updated_by) VALUES (:c,:n,:n,:t,0,:o,1,0,0)",
         [{"c": f"zzpa{i}", "n": f"zzpa{i}", "t": 1 if i < 20 else (2 if i < 35 else 3), "o": i} for i in range(40)])
    ids = {c: i for i, c in conn.execute(text("SELECT id, code FROM tab_attribute WHERE code LIKE 'zzpa%'")).all()}
    opts = [{"a": ids[f"zzpa{i}"], "c": f"o{j}", "l": f"lc{i}_{j}", "o": j} for i in range(20) for j in range(rng.randint(8, 30))]
    bulk(conn, "INSERT INTO tab_attribute_option (attribute_id,code,label,label_key,sort_order,is_active,created_by,updated_by) VALUES (:a,:c,:l,:l,:o,1,0,0)", opts)
    return {"units": [r[0] for r in conn.execute(text("SELECT id FROM tab_unit WHERE code LIKE 'ZZPU%' ORDER BY id"))],
            "groups": [(r[0], r[1]) for r in conn.execute(text("SELECT id,name FROM tab_item_group WHERE code LIKE 'ZZPG%' ORDER BY id"))],
            "brands": [r[0] for r in conn.execute(text("SELECT id FROM tab_product_brand WHERE code LIKE 'ZZPB%' ORDER BY id"))],
            "suppliers": [r[0] for r in conn.execute(text("SELECT id FROM tab_supplier WHERE code LIKE 'ZZPS%' ORDER BY id"))],
            "companies": [r[0] for r in conn.execute(text("SELECT id FROM tab_company WHERE code LIKE 'ZZPC%' ORDER BY id"))],
            "attr": ids}


def role_for(rng: random.Random) -> int:
    x = rng.random()
    return 1 if x < 0.50 else 2 if x < 0.55 else 4 if x < 0.93 else 3 if x < 0.97 else 0 if x < 0.99 else 5


def seed_products(conn, rng, ref: dict, start: int, end: int) -> None:
    from app.modules.product.search_text import build_product_search_text
    rows = []
    for i in range(start, end):
        name = vi_name(rng, i)
        gid, gname = rng.choice(ref["groups"])
        uid = rng.choice(ref["units"])
        code = f"ZZPERF{i:06d}"
        biz = 1 if rng.random() < 0.9 else rng.choice((2, 3))
        rows.append({"c": code, "n": name, "g": gname, "gid": gid, "u": f"ĐV thử {uid % 30}", "uid": uid,
                     "hh": f"HH{i % 4000:05d}" if rng.random() < 0.3 else "", "role": role_for(rng), "act": 1 if biz != 3 else 0,
                     "brand": rng.choice(ref["brands"]) if rng.random() < 0.85 else None, "biz": biz, "design": rng.choice((0, 0, 1, 3, 4)),
                     "legal": rng.choice((0, 0, 1, 2)), "st": build_product_search_text(code, name, "", "", "", "")})
    bulk(conn, "INSERT INTO tab_product (code,name,invoice_name,legal_name,item_group,unit,hh_code,hh_name,specs,is_active,item_role,item_group_id,"
               "stock_unit_id,brand_id,trade_name,tax_code,biz_status,design_status,legal_status,is_stock_item,track_lot,design_note,search_text,created_by,updated_by) "
               "VALUES (:c,:n,'','',:g,:u,:hh,'','',:act,:role,:gid,:uid,:brand,'','',:biz,:design,:legal,1,0,'',:st,0,0)", rows)


def seed_attribute_values(conn, rng, ref: dict, lo_id: int) -> None:
    from sqlalchemy import text
    opts: dict[int, list[int]] = {}
    for oid, aid in conn.execute(text("SELECT id, attribute_id FROM tab_attribute_option WHERE code LIKE 'o%' AND attribute_id IN (SELECT id FROM tab_attribute WHERE code LIKE 'zzpa%')")):
        opts.setdefault(aid, []).append(oid)
    attr = [(f"zzpa{i}", ref["attr"][f"zzpa{i}"]) for i in range(40)]
    rows = []
    for (pid,) in conn.execute(text("SELECT id FROM tab_product WHERE code LIKE 'ZZPERF%' AND id >= :lo"), {"lo": lo_id}):
        for code, aid in rng.sample(attr, rng.randint(3, 8)):
            n = int(code[4:])
            if n < 20:
                rows.append({"p": pid, "a": aid, "n": None, "o": rng.choice(opts[aid])})
            elif n < 35:
                rows.append({"p": pid, "a": aid, "n": round(rng.uniform(1, 5000), 4), "o": 0})
            else:
                rows.append({"p": pid, "a": aid, "n": rng.choice((0, 1)), "o": 0})
    bulk(conn, "INSERT INTO tab_attribute_value (source_type,source_id,attribute_id,value_text,value_num,value_unit_id,value_option_id,created_by,updated_by) "
               "VALUES (1,:p,:a,'',:n,NULL,:o,0,0)", rows)


def seed_boms(conn, rng, ref: dict, n_boms: int, tag: str, lo: int = 0) -> None:
    from sqlalchemy import text
    owners = [r[0:2] for r in conn.execute(text("SELECT id, code FROM tab_product WHERE code LIKE 'ZZPERF%' AND item_role IN (3,4) AND id >= :lo ORDER BY id"), {"lo": lo})]
    comps = [r[0:2] for r in conn.execute(text("SELECT id, code FROM tab_product WHERE code LIKE 'ZZPERF%' AND item_role IN (1,2) AND id >= :lo ORDER BY id"), {"lo": lo})]
    chai = comps[0]                                                      # một mã chai dùng chung cho ~25% định mức (đường tra ngược nóng)
    procs, unit = ref["suppliers"][:60], ref["units"][0]
    boms, lines, seen = [], [], set()
    for n in range(n_boms):
        pid, pcode = owners[n] if n < len(owners) else rng.choice(owners)
        ver = 1
        while (pid, ver) in seen:
            ver += 1
        seen.add((pid, ver))
        status = 3 if ver == 1 else rng.choice((1, 3, 4))
        boms.append({"code": f"BDM_{tag}_{n:06d}", "pid": pid, "pc": pcode, "ver": ver, "st": status, "df": 1 if (ver == 1) else 0,
                     "u": unit, "proc": rng.choice(procs) if ver == 1 and rng.random() < 0.3 else None,
                     "upd": datetime(2026, 12, 1) - timedelta(minutes=rng.randint(0, 300000))})
        lines.append((n, 100 if n % 100 == 0 else rng.randint(3, 12)))
    bulk(conn, "INSERT INTO tab_bom (code,product_id,product_code,version_no,status,is_default,processor_id,base_unit_id,base_qty,purpose,"
               "updated_at,created_by,updated_by) VALUES (:code,:pid,:pc,:ver,:st,:df,:proc,:u,1,1,:upd,0,0)", boms)
    bid = {c: i for i, c in conn.execute(text(f"SELECT id, code FROM tab_bom WHERE code LIKE 'BDM_{tag}_%'")).all()}
    rows = []
    for n, k in lines:
        for no in range(1, k + 1):
            cid, ccode = chai if (n % 4 == 0 and no == 1) else rng.choice(comps)
            rows.append({"b": bid[f"BDM_{tag}_{n:06d}"], "no": no, "role": rng.choice((1, 2, 3, 7, 9)), "cid": cid, "cc": ccode, "q": round(rng.uniform(0.1, 100), 4),
                         "u": unit, "sup": rng.choice((0, 1))})
    bulk(conn, "INSERT INTO tab_bom_line (bom_id,line_no,line_role,component_id,component_code,component_text,qty,qty_basis,unit_id,supplied_by,created_by,updated_by) "
               "VALUES (:b,:no,:role,:cid,:cc,'',:q,1,:u,:sup,0,0)", rows)


def seed_supplier_codes(conn, rng, ref: dict, n_pairs: int, tag: str, lo: int = 0) -> None:
    from sqlalchemy import text
    pids = [r[0] for r in conn.execute(text("SELECT id FROM tab_product WHERE code LIKE 'ZZPERF%' AND item_role IN (1,2) AND id >= :lo ORDER BY id"), {"lo": lo})]
    unit = ref["units"][1]
    rows = []
    for n in range(n_pairs):
        sid = rng.choice(ref["suppliers"])
        rows.append({"p": rng.choice(pids), "s": sid, "code": f"{tag}-{n:07d}", "nm": f"Hàng bên họ {n}", "u": unit, "st": rng.choice((2, 2, 2, 2, 1, 3)),
                     "cond": rng.choice((1, 1, 1, 2, 3))})
    seen, uniq = set(), []
    for r in rows:
        k = (r["p"], r["s"], r["cond"])
        r["df"] = 0 if k in seen else 1
        seen.add(k)
        uniq.append(r)
    bulk(conn, "INSERT INTO tab_product_supplier_code (product_id,supplier_id,supplier_item_code,supplier_item_name,supplier_unit_id,conversion_factor,"
               "stock_condition,is_default,status,note,created_by,updated_by) VALUES (:p,:s,:code,:nm,:u,1,:cond,:df,:st,'',0,0)", uniq)


def seed_legal(conn, rng, ref: dict) -> None:
    from sqlalchemy import text
    bulk(conn, "INSERT INTO tab_legal_name (code,name,category,active_ingredient,search_text,note,is_active,created_by,updated_by) VALUES (:c,:n,:cat,'',:s,'',1,0,0)",
         [{"c": f"ZZPL{i:04d}", "n": f"Tên pháp lý thử {i}", "cat": rng.choice((1, 2, 9)), "s": f"ten phap ly thu {i}"} for i in range(800)])
    names = [r[0] for r in conn.execute(text("SELECT id FROM tab_legal_name WHERE code LIKE 'ZZPL%' ORDER BY id"))]
    bulk(conn, "INSERT INTO tab_legal_record (legal_name_id,record_no,biz_status,note,is_active,created_by,updated_by) VALUES (:n,:no,:b,'',1,0,0)",
         [{"n": names[i % 800], "no": i // 800 + 1, "b": rng.choice((1, 1, 1, 2))} for i in range(1300)])
    recs = [r[0] for r in conn.execute(text("SELECT r.id FROM tab_legal_record r JOIN tab_legal_name n ON n.id=r.legal_name_id WHERE n.code LIKE 'ZZPL%'"))]
    docs = [{"r": rid, "t": rng.choice((1, 2, 3, 4)), "no": f"GP{rid}-{k}", "vt": TODAY + timedelta(days=rng.randint(-200, 700)), "ren": 1 if rng.random() < 0.05 else 0}
            for rid in recs for k in range(rng.randint(1, 3))]
    bulk(conn, "INSERT INTO tab_legal_document (legal_record_id,doc_type,doc_no,valid_from,valid_to,is_perpetual,is_renewing,renewal_note,note,is_active,created_by,updated_by) "
               "VALUES (:r,:t,:no,'2025-01-01',:vt,0,:ren,'','',1,0,0)", docs)
    pids = [r[0] for r in conn.execute(text("SELECT id FROM tab_product WHERE code LIKE 'ZZPERF%' AND item_role = 4 LIMIT 3000"))]
    scopes = [{"r": rng.choice(recs), "p": rng.choice(pids)} for _ in range(2500)] + [{"r": rng.choice(recs), "p": None, "b": rng.choice(ref["brands"])} for _ in range(500)]
    bulk(conn, "INSERT INTO tab_legal_record_scope (legal_record_id,brand_id,product_id,relation_type,note,created_by,updated_by) VALUES (:r,:b,:p,0,'',0,0)",
         [{"r": s["r"], "p": s["p"], "b": s.get("b")} for s in scopes])
    # 30% mã trỏ tới một tên pháp lý (khóa ngoài thật)
    conn.execute(text("UPDATE tab_product SET legal_name_id = :n0 + (id MOD 800) WHERE code LIKE 'ZZPERF%' AND item_role = 4 AND id MOD 3 = 0"), {"n0": names[0]})


def seed_logs(conn, rng, hot_bom: int) -> None:
    now = datetime(2026, 12, 1, 9, 0, 0)
    audits = [{"e": "bom", "i": hot_bom, "a": "formula_view", "m": "Xem công thức (mở chi tiết)", "u": 1, "t": now + timedelta(seconds=k * 7), "r": uuid.uuid4().bytes} for k in range(5000)]
    while len(audits) < 100000:
        audits.append({"e": rng.choice(("bom", "product", "legal_name")), "i": rng.randint(1, 30000), "a": rng.choice(("update", "bom_change", "formula_view")),
                       "m": "Sửa", "u": rng.randint(1, 50), "t": now - timedelta(minutes=rng.randint(1, 500000)), "r": uuid.uuid4().bytes})
    bulk(conn, "INSERT INTO tab_audit_log (entity,entity_id,action,message,created_by,updated_by,created_at,request_id,action_group,actor_kind) "
               "VALUES (:e,:i,:a,:m,:u,0,:t,:r,2,1)", audits, 5000)
    tables = ("tab_bom_line", "tab_product", "tab_attribute_value", "tab_legal_record", "tab_supplier", "tab_purchase_order")
    changes = [{"r": uuid.uuid4().bytes, "t": rng.choice(tables), "i": rng.randint(1, 200000), "u": rng.randint(1, 50)} for _ in range(300000)]
    bulk(conn, "INSERT INTO tab_change_log (request_id,table_name,row_id,op,field,before_value,after_value,created_by,is_masked) VALUES (:r,:t,:i,2,'note','x','y',:u,0)", changes, 5000)
    sessions = [{"u": rng.randint(1, 60), "b": hot_bom if k < 6000 else rng.randint(1, 8000), "s": now + timedelta(minutes=k)} for k in range(30000)]
    bulk(conn, "INSERT INTO tab_formula_view_session (user_id,bom_id,started_at,last_beat_at,visible_ms,active_ms,end_reason) VALUES (:u,:b,:s,:s,5000,4000,1)", sessions, 5000)


def main() -> None:
    from sqlalchemy import text
    mode = sys.argv[1] if len(sys.argv) > 1 else "seed"
    total = int(sys.argv[sys.argv.index("--products") + 1]) if "--products" in sys.argv else 30000
    from app.core.config import settings
    guard_db_name(settings.DB_NAME)
    import app.core.all_models  # noqa: F401
    from app.core.database import engine
    rng = random.Random(823)
    with engine.begin() as conn:
        if mode == "seed":
            ref = seed_reference(conn, rng)
            seed_products(conn, rng, ref, 0, total)
            seed_attribute_values(conn, rng, ref, 0)
            seed_boms(conn, rng, ref, int(total * 0.3), "A")
            seed_supplier_codes(conn, rng, ref, int(total / 3), "NCCA")
            seed_legal(conn, rng, ref)
            seed_logs(conn, rng, int(conn.execute(text("SELECT MIN(id) FROM tab_bom WHERE code LIKE 'BDM_A_%'")).scalar()))
        else:   # grow: thêm mã tới tổng `total`, cùng tỷ lệ định mức, cặp mã, tính chất
            have = conn.execute(text("SELECT COUNT(*) FROM tab_product WHERE code LIKE 'ZZPERF%'")).scalar()
            lo = conn.execute(text("SELECT MAX(id) FROM tab_product")).scalar() + 1
            ref = {"units": [r[0] for r in conn.execute(text("SELECT id FROM tab_unit WHERE code LIKE 'ZZPU%' ORDER BY id"))],
                   "groups": [(r[0], r[1]) for r in conn.execute(text("SELECT id,name FROM tab_item_group WHERE code LIKE 'ZZPG%' ORDER BY id"))],
                   "brands": [r[0] for r in conn.execute(text("SELECT id FROM tab_product_brand WHERE code LIKE 'ZZPB%' ORDER BY id"))],
                   "suppliers": [r[0] for r in conn.execute(text("SELECT id FROM tab_supplier WHERE code LIKE 'ZZPS%' ORDER BY id"))],
                   "attr": {c: i for i, c in conn.execute(text("SELECT id, code FROM tab_attribute WHERE code LIKE 'zzpa%'")).all()}}
            seed_products(conn, rng, ref, have, total)
            seed_attribute_values(conn, rng, ref, lo)
            seed_boms(conn, rng, ref, int((total - have) * 0.3), "B", lo)
            seed_supplier_codes(conn, rng, ref, int((total - have) / 3), "NCCB", lo)
    with engine.connect() as c:
        for t in ("tab_product", "tab_bom", "tab_bom_line", "tab_product_supplier_code", "tab_attribute_value", "tab_legal_record", "tab_legal_document",
                  "tab_audit_log", "tab_change_log", "tab_formula_view_session"):
            print(t, c.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar())


if __name__ == "__main__":
    main()

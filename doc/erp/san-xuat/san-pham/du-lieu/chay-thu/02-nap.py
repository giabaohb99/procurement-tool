"""Nạp thử dữ liệu thật vào database sp_thu (MySQL local của stack dự án). Chỉ in SỐ ĐẾM.
Chạy: python -I 02-nap.py <tệp nhãn mác> <tệp pháp lý> <tệp ánh xạ JSON>
Tệp ánh xạ (thương hiệu, tên nơi gia công, phân loại sang loại mã) là dữ liệu cần các bộ phận xác nhận (mục 15.2 của tệp 01);
bản dùng lúc chạy thử là tự đoán và để ngoài repo. Mật khẩu lấy từ biến SP_THU_PASSWORD, không có thì hỏi container db local.
"""
import sys, re, os, io, json, subprocess, unicodedata, collections, datetime, warnings, time
warnings.simplefilter('ignore')
import openpyxl, pymysql
from openpyxl.utils import column_index_from_string as CI

LABEL, LEGAL, MAPPING = sys.argv[1], sys.argv[2], json.load(io.open(sys.argv[3], encoding='utf-8'))
PW = os.environ.get('SP_THU_PASSWORD') or subprocess.check_output(
    ['docker', 'exec', 'procurement-tool-db-1', 'printenv', 'MYSQL_ROOT_PASSWORD']).decode().strip()
db = pymysql.connect(host='127.0.0.1', port=3306, user='root', password=PW, database='sp_thu', charset='utf8mb4', autocommit=False)
cur = db.cursor()
T0 = time.time()
REPORT = collections.OrderedDict()   # báo cáo lệch: tên -> số


def note(k, n=1):
    REPORT[k] = REPORT.get(k, 0) + n


def s(v):
    return '' if v is None else ' '.join(str(v).replace('​', '').split())


def fold(v):
    t = unicodedata.normalize('NFD', s(v).replace('đ', 'd').replace('Đ', 'D'))
    return ' '.join(''.join(ch for ch in t if unicodedata.category(ch) != 'Mn').lower().split())


def q(sql, args=None):
    cur.execute(sql, args)
    return cur.fetchall()


def cell(r, col):
    i = CI(col) - 1
    return r[i] if i < len(r) else None


def bad(v):
    t = s(v)
    return t == '' or t.startswith('#') or t in ('-', 'x', 'X', '//')


def sheet(wb, name, min_row, max_col):
    ws = [x for x in wb.worksheets if x.title.strip().upper().startswith(name.upper())][0]
    return list(ws.iter_rows(min_row=min_row, max_col=max_col, values_only=True))


# ---------------------------------------------------------------- S1 đơn vị (mục 4.2)
UNITS = [  # tên, nhóm, hệ số, gốc, số nguyên, ký hiệu, các cách viết gộp về
    ('Gram', 2, 1, 1, 0, 'g', ['g', 'gr', 'gram']), ('Kg', 2, 1000, 0, 0, 'kg', ['kg']), ('Tấn', 2, 1000000, 0, 0, 'tấn', []),
    ('ML', 3, 1, 1, 0, 'ml', ['ml']), ('Lít', 3, 1000, 0, 0, 'l', ['l', 'lit', 'lít']),
    ('mm', 4, 1, 1, 0, 'mm', []), ('cm', 4, 10, 0, 0, 'cm', []), ('m', 4, 1000, 0, 0, 'm', []), ('m2', 5, 1, 1, 0, 'm2', []),
    ('Cái', 1, None, 0, 1, '', []), ('Bộ', 1, None, 0, 1, '', []), ('Cây', 1, None, 0, 1, '', []), ('Viên', 1, None, 0, 1, '', []),
    ('Chai', 6, None, 0, 1, '', []), ('Thùng', 6, None, 0, 1, '', []), ('Hộp', 6, None, 0, 1, '', []), ('Bịch', 6, None, 0, 1, '', []),
    ('Cuộn', 6, None, 0, 1, '', []), ('Túi', 6, None, 0, 1, '', ['Túi/Gói']), ('Can', 6, None, 0, 1, '', []), ('Xô', 6, None, 0, 1, '', []),
    ('Gói', 6, None, 0, 1, '', []), ('Lon', 6, None, 0, 1, '', []), ('Bao', 6, None, 0, 1, '', []),
]
unit_by_key = {}
unit_name = {}   # id -> tên chuẩn trong danh mục (cột chữ trên mã chép tên này)


def load_units():
    have = {fold(n): i for i, n in q('select id, name from tab_unit')}
    dup = len(q('select 1 from tab_unit group by lower(name) having count(*) > 1'))
    note('đơn vị trùng tên trước khi thêm unique', dup)
    for name, cat, fac, base, whole, sym, alias in UNITS:
        k = fold(name)
        if k in have:
            cur.execute('update tab_unit set category=%s, factor_to_base=%s, is_base=%s, must_be_whole=%s, symbol=%s where id=%s',
                        (cat, fac, base, whole, sym, have[k]))
        else:
            cur.execute('insert into tab_unit (code, name, is_active, created_by, updated_by, category, factor_to_base, is_base, must_be_whole, symbol)'
                        ' values (%s,%s,1,0,0,%s,%s,%s,%s,%s)', (name, name, cat, fac, base, whole, sym))
            have[k] = cur.lastrowid
        unit_by_key[k] = have[k]
        for a in alias:
            unit_by_key[fold(a)] = have[k]
    for k, i in have.items():
        unit_by_key.setdefault(k, i)
    cur.execute('alter table tab_unit add unique key uq_unit_name (name)')
    db.commit()
    unit_name.update(dict(q('select id, name from tab_unit')))


def unit_id(name, create=True):
    k = fold(name)
    if not k or bad(name):
        return None
    if k not in unit_by_key and create:   # đơn vị lạ trên sheet: thêm, nhóm 0 (chưa phân nhóm)
        nm = s(name)[:25]
        cur.execute('insert into tab_unit (code, name, is_active, created_by, updated_by) values (%s,%s,1,0,0)', (nm, nm))
        unit_by_key[k] = cur.lastrowid
        unit_name[cur.lastrowid] = nm
        note('đơn vị lạ trên sheet, thêm vào nhóm 0')
    return unit_by_key.get(k)


# ---------------------------------------------------------------- S2 nơi gia công
SUP_COLS = None
proc_by_key = {}
ALIAS_NCC = MAPPING['processor_alias']   # tên đầy đủ ở sheet pháp lý (đã bỏ dấu) -> tên viết tắt ở DM NSX (đã bỏ dấu)


def load_processors(wb):
    global SUP_COLS
    SUP_COLS = q("select column_name, data_type from information_schema.columns where table_schema='sp_thu' and table_name='tab_supplier'"
                 " and column_default is null and is_nullable='NO' and extra not like '%%auto_increment%%'")
    by_code = {fold(c): i for i, c in q('select id, code from tab_supplier')}
    abbrs = [s(r[2]) for r in sheet(wb, 'DM NSX', 2, 4) if r[2] not in (None, '')]
    for a in abbrs:
        k = fold(a)
        if k in proc_by_key:
            continue
        if k in by_code:
            cur.execute('update tab_supplier set is_processor=1 where id=%s', (by_code[k],))
            proc_by_key[k] = by_code[k]
            note('nơi gia công khớp nhà cung cấp đang có theo mã')
        else:
            vals = {'code': ('GC-' + a)[:50], 'name': a}
            cols, args = [], []
            for c, t in SUP_COLS:
                cols.append(c)
                args.append(vals.get(c, 0 if t in ('bigint', 'int', 'smallint', 'tinyint', 'float', 'decimal') else ''))
            cur.execute('insert into tab_supplier (%s, is_processor) values (%s, 1)' % (','.join(cols), ','.join(['%s'] * len(cols))), args)
            proc_by_key[k] = cur.lastrowid
            note('nơi gia công chưa có trong danh mục nhà cung cấp, tạo dòng thử')
    cur.execute("update tab_supplier set is_internal=1 where id=%s", (proc_by_key.get('dego', 0),))
    db.commit()


def proc_id(name):
    k = fold(name)
    k = ALIAS_NCC.get(k, k)
    return proc_by_key.get(k)


# ---------------------------------------------------------------- S3 thương hiệu
BRAND_MAP = MAPPING['brand']   # giá trị trên sheet (đã bỏ dấu) -> mã thương hiệu
brand_id = {}


def load_brands():
    for code in sorted(set(BRAND_MAP.values())):
        cur.execute('insert into tab_product_brand (code, name) values (%s,%s)', (code, code))
        brand_id[code] = cur.lastrowid
    db.commit()


def brand_of(v):
    return brand_id.get(BRAND_MAP.get(fold(v), ''))


# ---------------------------------------------------------------- S4 pháp lý
CAT = {'thuoc bvtv': 1, 'phan bon': 2, 'che pham': 3, 'che pham sinh hoc': 4, 'che pham diet con trung': 5}
BIZ = {'dang kd': 1, 'chua kd': 2, 'ngung kd': 3, 'ngung su dung': 4, 'cap nhat khi co nhu cau': 5}
OWN = {'so huu': 1, 'thue ten doc quyen': 2, 'thue dai tra': 3, 'doc quyen phan phoi': 4, 'mua hang thanh pham': 5,
       'nhan uq tu khach': 6, 'nhan uq tu khach, co gia han phap ly': 7}
REL = {'so huu': 1, 'phan phoi': 2, 'thue ten': 3, 'nhan uq': 4}
legal_by_key = {}


def as_date(v):
    if isinstance(v, datetime.datetime):
        return v.date()
    if isinstance(v, datetime.date):
        return v
    return None


def add_doc(rec_id, doc_type, no, d_issued, d_from, d_to):
    raw = [x for x in (d_issued, d_from, d_to) if isinstance(x, str) and not bad(x)]
    txt_to = fold(d_to) if isinstance(d_to, str) else ''
    if bad(no) and as_date(d_issued) is None and as_date(d_from) is None and as_date(d_to) is None and not raw:
        return 0
    perpetual = 1 if 'vo han' in txt_to or 'vo thoi han' in txt_to else 0
    extra = [x for x in raw if 'vo han' not in fold(x)]
    if extra:
        note('ô ngày không phải ngày (chữ gốc vào ghi chú)')
    cur.execute('insert into tab_legal_document (legal_record_id, doc_type, doc_no, issued_date, valid_from, valid_to, is_perpetual, note)'
                ' values (%s,%s,%s,%s,%s,%s,%s,%s)',
                (rec_id, doc_type, '' if bad(no) else s(no)[:100], as_date(d_issued), as_date(d_from), as_date(d_to), perpetual,
                 ' | '.join(s(x) for x in extra)[:500]))
    return 1


def load_legal():
    wb = openpyxl.load_workbook(LEGAL, read_only=True, data_only=True)
    ws = [x for x in wb.worksheets if '30.10' in x.title][0]
    companies = {fold(n): i for i, n in q('select id, name from tab_company')}
    companies.update({fold(c): i for i, c in q('select id, code from tab_company')})
    n_rec = n_doc = n_party = n_scope = 0
    rec_no = collections.Counter()
    used_codes = set()
    for rn, r in enumerate(ws.iter_rows(min_row=4, max_col=62, values_only=True), start=4):
        name = s(cell(r, 'C'))
        if not name:
            continue
        k = fold(name)
        if k not in legal_by_key:
            code = re.sub(r'[^a-z0-9]+', '_', k).strip('_')[:44] or 'ten'
            base, i = code, 2
            while code in used_codes:
                code = '%s_%d' % (base, i)
                i += 1
            used_codes.add(code)
            ingredient = s(cell(r, 'D'))
            if len(ingredient) > 500:
                note('công thức pháp lý dài hơn 500 ký tự (bị cắt)')
            try:
                cur.execute('insert into tab_legal_name (code, name, category, active_ingredient, search_text) values (%s,%s,%s,%s,%s)',
                            (code, name[:255], CAT.get(fold(cell(r, 'B')), 9), ingredient[:500], (k + ' ' + fold(ingredient))[:800]))
                legal_by_key[k] = cur.lastrowid
            except pymysql.err.IntegrityError:
                note('tên pháp lý khác nhau nhưng MySQL coi là trùng (khóa unique theo bảng so chữ)')
                legal_by_key[k] = q('select id from tab_legal_name where name=%s', (name[:255],))[0][0]
        lid = legal_by_key[k]
        rec_no[lid] += 1
        own_raw = fold(cell(r, 'K'))
        own = OWN.get(own_raw, 0)
        extra_note = s(cell(r, 'K')) if own_raw and not own else ''
        if extra_note:
            note('hình thức sở hữu là chữ tự do (vào ghi chú)')
        supply = {'tu cau thanh': 1, 'mua thanh pham': 2}.get(fold(cell(r, 'AU')), 0)
        inv_raw = s(cell(r, 'AV'))
        inv = companies.get(fold(inv_raw))
        if inv_raw and not inv:
            note('công ty nhận hóa đơn không khớp danh mục công ty')
        url = s(cell(r, 'AH'))
        if len(url) > 500:
            note('đường dẫn hồ sơ dài hơn 500 ký tự (bị cắt)')
        cur.execute('insert into tab_legal_record (legal_name_id, record_no, biz_status, ownership_type, supply_mode, invoice_in_company_id,'
                    ' document_url, source_ref, note) values (%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                    (lid, rec_no[lid], BIZ.get(fold(cell(r, 'E')), 5), own, supply, inv, url[:500], 'PL3010:r%d' % rn,
                     ' | '.join(x for x in (extra_note, s(cell(r, 'AJ')), ('HĐ đầu vào: ' + inv_raw) if inv_raw and not inv else '') if x)[:500]))
        rid = cur.lastrowid
        n_rec += 1
        for col, role in (('I', 1), ('J', 2), ('Q', 3)):
            raw = cell(r, col)
            if bad(raw):
                continue
            for part in re.split(r'[\n;]+', str(raw)):
                if s(part):
                    cur.execute('insert into tab_legal_record_party (legal_record_id, party_role, party_name, company_id, supplier_id)'
                                ' values (%s,%s,%s,%s,%s)', (rid, role, s(part)[:255], companies.get(fold(part)), proc_id(part)))
                    n_party += 1
        n_doc += add_doc(rid, 1, cell(r, 'F'), None, cell(r, 'G'), cell(r, 'H'))
        n_doc += add_doc(rid, 2, cell(r, 'N'), None, cell(r, 'O'), cell(r, 'P'))
        n_doc += add_doc(rid, 3, cell(r, 'T'), cell(r, 'U'), None, None)
        n_doc += add_doc(rid, 4, cell(r, 'X'), cell(r, 'Y'), None, None)
        n_doc += add_doc(rid, 5, cell(r, 'AB'), None, cell(r, 'AC'), cell(r, 'AD'))
        for c_name, c_rel in (('AM', 'AN'), ('AO', 'AP'), ('AQ', 'AR')):
            raw = cell(r, c_name)
            if bad(raw):
                continue
            pid = proc_id(raw)
            if not pid:
                note('nơi gia công ở sheet pháp lý không khớp danh mục (không tạo phạm vi)')
                continue
            cur.execute('insert into tab_legal_record_scope (legal_record_id, supplier_id, relation_type) values (%s,%s,%s)',
                        (rid, pid, REL.get(fold(cell(r, c_rel)), 0)))
            n_scope += 1
    db.commit()
    print('pháp lý: tên', len(legal_by_key), '| hồ sơ', n_rec, '| bên', n_party, '| giấy tờ', n_doc, '| phạm vi nơi gia công', n_scope)


# ---------------------------------------------------------------- S5 sản phẩm
ROLE_BY_GROUP = MAPPING['role_by_group']   # phân loại (đã bỏ dấu) -> loại mã
PACK_PREFIX = ('NHG', 'NDT', 'NTN', 'NHD', 'ND', 'NHP', 'HOP', 'THC', 'THI', 'NAP', 'CHT', 'CPT', 'CAN', 'TUI', 'XO')
group_by_key = {}
prod = {}   # mã (chữ hoa) -> id


def search_text(code, name, trade, invoice, hh_code, hh_name):
    return fold(' '.join(x for x in (code, name, trade, invoice, hh_code, hh_name) if x))[:1200]


def group_id(name, create=False):
    k = fold(name).strip('[] ')
    if not k:
        return None, ''
    if k not in group_by_key and create:
        nm = s(name).strip('[] ')[:100]
        cur.execute("insert into tab_item_group (code, name, std_days, std_days_unavail, note, apply_date, is_active, created_by, updated_by)"
                    " values (%s,%s,'','','','',1,0,0)", ('SPT%03d' % (len(group_by_key) + 1), nm))
        group_by_key[k] = (cur.lastrowid, nm)
        note('phân loại chưa có trong danh mục, thêm dòng thử')
    return group_by_key.get(k, (None, ''))


def backfill_products():
    for i, n in q('select id, name from tab_item_group'):
        group_by_key[fold(n)] = (i, n)
    rows = q('select id, code, name, invoice_name, item_group, unit, is_active, hh_code, hh_name from tab_product')
    upd = []
    for pid, code, name, inv, grp, unit, active, hh_code, hh_name in rows:
        prod[code.upper()] = pid
        gid, _ = group_id(grp)
        uid = unit_by_key.get(fold(unit))
        if grp and not gid:
            note('mã đang có: phân loại chữ không khớp danh mục phân loại')
        if not grp:
            note('mã đang có: chưa có phân loại')
        if not unit:
            note('mã đang có: chưa có đơn vị')
        elif not uid:
            note('mã đang có: đơn vị chữ không khớp danh mục đơn vị')
        role = ROLE_BY_GROUP.get(fold(grp), 1 if code.upper().startswith(PACK_PREFIX) else (3 if code.upper().startswith('BTP') else 0))
        upd.append((role, gid, uid, 1 if active else 3, search_text(code, name, '', inv, hh_code, hh_name), pid))
    cur.executemany('update tab_product set item_role=%s, item_group_id=%s, stock_unit_id=%s, biz_status=%s, search_text=%s where id=%s', upd)
    db.commit()
    print('mã đang có:', len(rows), '| loại mã:', dict(collections.Counter(u[0] for u in upd)))


def upsert_product(code, name, role, grp_name, unit_raw, brand=None, legal=None, trade='', design=0, biz=1, design_note=''):
    """Mã đã có: chỉ điền ô đang trống. Mã chưa có: thêm."""
    key = code.upper()
    gid, gname = group_id(grp_name, create=True) if grp_name else (None, '')
    uid = unit_id(unit_raw)
    uname = unit_name.get(uid, '') if uid else ''
    if key in prod:
        cur.execute('update tab_product set brand_id=coalesce(brand_id,%s), legal_name_id=coalesce(legal_name_id,%s),'
                    " stock_unit_id=coalesce(stock_unit_id,%s), unit=if(unit='',%s,unit), item_group_id=coalesce(item_group_id,%s),"
                    " trade_name=if(trade_name='',%s,trade_name), item_role=if(item_role=0,%s,item_role),"
                    ' design_status=if(design_status=0,%s,design_status) where id=%s',
                    (brand, legal, uid, uname, gid, trade[:255], role, design, prod[key]))
        note('mã trên sheet đã có trên ERP (chỉ điền ô trống)')
        return prod[key]
    cur.execute('insert into tab_product (code, name, invoice_name, legal_name, item_group, unit, is_active, created_by, updated_by,'
                ' item_role, item_group_id, stock_unit_id, brand_id, legal_name_id, trade_name, biz_status, design_status, design_note, search_text)'
                " values (%s,%s,'','',%s,%s,%s,0,0,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (code[:50], (name or code)[:255], gname, uname, 0 if biz == 3 else 1, role, gid, uid, brand, legal, trade[:255], biz, design,
                 design_note[:500], search_text(code, name, trade, '', '', '')))
    prod[key] = cur.lastrowid
    note('mã trên sheet chưa có trên ERP (thêm mới)')
    return prod[key]


DST = {}   # mã hàng -> thông tin cần cho định mức


def load_products(wb):
    seen = set()
    for r in sheet(wb, 'DANH SÁCH TỔNG', 3, 44):
        code = s(r[0])
        if not code:
            continue
        if not re.fullmatch(r'[A-Za-z]{2,4}\d+(\.\d+)?', code):
            note('mã trên DANH SÁCH TỔNG sai khuôn (bỏ qua)')
            continue
        if code.upper() in seen:
            note('mã lặp trên DANH SÁCH TỔNG (lấy dòng đầu)')
            continue
        seen.add(code.upper())
        is_hh = code.upper().startswith('HH')
        status = fold(cell(r, 'B'))
        biz = 2 if 'tam ngung' in status else (3 if 'ngung' in status else 1)
        design = 4 if status == 'da in' else (1 if status == 'chua in' else 0)
        legal_raw = s(cell(r, 'G'))
        legal = legal_by_key.get(fold(legal_raw))
        if legal_raw and not legal:
            note('tên đăng ký của mã không khớp sheet pháp lý (để trống tên pháp lý)')
        brand_raw = s(cell(r, 'E'))
        brand = brand_of(brand_raw)
        if brand_raw and not brand:
            note('thương hiệu / đại diện trên sheet không có trong bảng ánh xạ thử (để dùng chung)')
        pid = upsert_product(code, s(cell(r, 'X')) or s(cell(r, 'I')), 4 if is_hh else 1, 'Thành phẩm' if is_hh else '',
                             cell(r, 'O') if is_hh else 'Cái', brand, legal, s(cell(r, 'I')), design, biz,
                             s(cell(r, 'B')) if design == 0 and biz == 1 else '')
        if is_hh:
            DST[code.upper()] = {'id': pid, 'spec': s(cell(r, 'L')), 'carton': cell(r, 'M'), 'material': s(cell(r, 'H')),
                                 'legal': fold(legal_raw), 'line': s(cell(r, 'F')), 'proc': s(cell(r, 'K'))}
    db.commit()
    for name, hrow, c_code, c_name, c_grp, c_unit in (('DM CHAI', 3, 'D', 'E', 'B', 'J'), ('DM THÙNG', 4, 'C', 'D', 'B', 'L'),
                                                      ('DM TÚINHÃN', 4, 'D', 'E', 'C', 'I')):
        for r in sheet(wb, name, hrow, 22):
            code = s(cell(r, c_code))
            if not re.fullmatch(r'[A-Za-z]{2,4}\d+(\.\d+)?', code):
                continue
            upsert_product(code, s(cell(r, c_name)), 1, s(cell(r, c_grp)), cell(r, c_unit) if not bad(cell(r, c_unit)) else 'Cái')
    db.commit()
    print('mã sau khi nạp:', q('select count(*) from tab_product')[0][0], '| mã hàng có thông tin định mức:', len(DST))


# ---------------------------------------------------------------- S6 tính chất
attr = {}


def make_attr(code, name, dtype, unit=None):
    cur.execute('insert into tab_attribute (code, name, name_key, data_type, unit_id, is_system) values (%s,%s,%s,%s,%s,1)',
                (code, name, fold(name), dtype, unit_by_key.get(fold(unit)) if unit else None))
    attr[code] = {'id': cur.lastrowid, 'opt': {}, 'unit': unit}


def option(code, label):
    a = attr[code]
    k = fold(label)[:100]
    if k not in a['opt']:
        oc = re.sub(r'[^a-z0-9]+', '_', k).strip('_')[:46] or 'x'
        base, i = oc, 2
        while oc in {v[1] for v in a['opt'].values()}:
            oc = '%s_%d' % (base, i)
            i += 1
        cur.execute('insert into tab_attribute_option (attribute_id, code, label, label_key) values (%s,%s,%s,%s)', (a['id'], oc, s(label)[:100], k))
        a['opt'][k] = (cur.lastrowid, oc)
    return a['opt'][k][0]


VALS = {}   # (source_id, attribute_id, option_id) -> dòng: một mã một dòng cho mỗi tính chất


def set_val(pid, code, num=None, unit=None, opt=None):
    a = attr[code]
    key = (pid, a['id'])
    if key in VALS:
        note('giá trị tính chất lặp cho cùng một mã (giữ giá trị đầu)')
        return
    VALS[key] = (1, pid, a['id'], num, unit_by_key.get(fold(unit)) if unit else None, opt or 0)


def parse_measure(txt):
    """'500ml' -> (500, 'ml', 'dung_tich'); '1 kg' -> (1000, 'kg', 'trong_luong'). Trả None khi không chắc."""
    m = re.fullmatch(r'(\d+(?:[.,]\d+)?)\s*(ml|l|lit|lít|g|gr|gram|kg)', s(txt).lower())
    if not m:
        return None
    n = float(m.group(1).replace(',', '.'))
    u = m.group(2)
    if u in ('ml',):
        return n, 'ml', 'dung_tich'
    if u in ('l', 'lit', 'lít'):
        return n * 1000, 'l', 'dung_tich'
    if u in ('g', 'gr', 'gram'):
        return n, 'g', 'trong_luong'
    return n * 1000, 'kg', 'trong_luong'


def load_attributes(wb):
    make_attr('dung_tich', 'Dung tích', 2, 'ML')
    make_attr('trong_luong', 'Trọng lượng', 2, 'Gram')
    for c, n in (('dai', 'Dài'), ('rong', 'Rộng'), ('cao', 'Cao'), ('mep_dan', 'Mép dán')):
        make_attr(c, n, 2, 'mm')
    for c, n in (('co_chai', 'Cổ chai'), ('mau', 'Màu sắc'), ('chat_lieu', 'Chất liệu'), ('dong_san_pham', 'Dòng sản phẩm')):
        make_attr(c, n, 4)
    for r in sheet(wb, 'DM CHAI', 3, 19):
        pid = prod.get(s(cell(r, 'D')).upper())
        if not pid:
            continue
        m = parse_measure(cell(r, 'K'))
        if m:
            set_val(pid, m[2], m[0], m[1])
        elif not bad(cell(r, 'K')):
            note('DM CHAI: dung tích không tách được (khoảng hoặc chữ)')
        if not bad(cell(r, 'M')):
            set_val(pid, 'co_chai', opt=option('co_chai', re.sub(r'\.0$', '', s(cell(r, 'M')))))
        if not bad(cell(r, 'N')):
            set_val(pid, 'mau', opt=option('mau', s(cell(r, 'N'))))
        if not bad(cell(r, 'O')):
            set_val(pid, 'chat_lieu', opt=option('chat_lieu', s(cell(r, 'O'))))
    for r in sheet(wb, 'DM THÙNG', 4, 22):
        pid = prod.get(s(cell(r, 'C')).upper())
        if not pid:
            continue
        m = re.fullmatch(r'\(?\s*(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)\s*(?:cm)?\s*\)?', s(cell(r, 'K')).lower())
        if m:
            for c, v in zip(('dai', 'rong', 'cao'), m.groups()):
                set_val(pid, c, float(v.replace(',', '.')) * 10, 'cm')
        elif not bad(cell(r, 'K')):
            note('DM THÙNG: kích thước không tách được')
        if not bad(cell(r, 'P')):
            set_val(pid, 'chat_lieu', opt=option('chat_lieu', s(cell(r, 'P'))))
    for r in sheet(wb, 'DM TÚINHÃN', 4, 22):
        pid = prod.get(s(cell(r, 'D')).upper())
        if not pid:
            continue
        m = parse_measure(cell(r, 'M'))
        if m:
            set_val(pid, m[2], m[0], m[1])
        if not bad(cell(r, 'H')) and len(s(cell(r, 'H'))) < 40:
            set_val(pid, 'chat_lieu', opt=option('chat_lieu', s(cell(r, 'H'))))
    for code, d in DST.items():
        if d['line']:
            set_val(d['id'], 'dong_san_pham', opt=option('dong_san_pham', d['line']))
    cur.executemany('insert into tab_attribute_value (source_type, source_id, attribute_id, value_num, value_unit_id, value_option_id)'
                    ' values (%s,%s,%s,%s,%s,%s)', list(VALS.values()))
    cur.execute('insert into tab_item_group_attribute (item_group_id, attribute_id) select distinct p.item_group_id, v.attribute_id'
                ' from tab_attribute_value v join tab_product p on p.id = v.source_id where p.item_group_id is not null')
    db.commit()
    print('tính chất:', len(attr), '| lựa chọn:', sum(len(a['opt']) for a in attr.values()), '| giá trị:', len(VALS))


# ---------------------------------------------------------------- S7 định mức
def load_boms(wb):
    cai = unit_by_key[fold('Cái')]
    stock_unit = dict(q('select id, stock_unit_id from tab_product'))
    roots = {}   # (nguyên liệu, tên pháp lý, quy cách) -> mã gốc của nhóm cùng ruột
    boms, lines = [], []
    n = 0
    for r in sheet(wb, 'Bang chi tiet dinh muc', 6, 27):
        code = s(cell(r, 'B')).upper()
        if not code:
            continue
        pid = prod.get(code)
        if not pid:
            note('định mức: mã hàng không có ở danh mục (bỏ dòng)')
            continue
        d = DST.get(code, {})
        proc_raw = s(cell(r, 'Z'))
        proc = None if bad(proc_raw) else proc_id(proc_raw)
        if not bad(proc_raw) and not proc:
            note('định mức: nhà máy đóng hàng viết tắt không có ở DM NSX (để dùng chung)')
        try:
            carton = int(float(cell(r, 'F')))
        except (TypeError, ValueError):
            carton = 0
            note('định mức: quy cách thùng không phải số (để 0)')
        if d.get('carton') not in (None, '') and carton:
            try:
                if int(float(d['carton'])) != carton:
                    note('hai sheet ghi khác quy cách thùng cho cùng một mã')
            except (TypeError, ValueError):
                pass
        base_unit = stock_unit.get(pid) or cai
        if not stock_unit.get(pid):
            note('định mức: mã hàng thiếu đơn vị tồn (tạm lấy Cái)')
        n += 1
        bom_id = n
        boms.append((bom_id, 'BDM_%s_01' % code, pid, code, proc, carton, base_unit))
        ln = 0
        # dòng ruột: lượng theo quy cách sản phẩm, mô tả theo cột nguyên liệu, chưa có mã
        m = parse_measure(d.get('spec', ''))
        if m or d.get('material'):
            key = (fold(d.get('material', '')), d.get('legal', ''), fold(d.get('spec', '')))
            same = None
            if key[0]:
                if key in roots and roots[key] != pid:
                    same = roots[key]
                roots.setdefault(key, pid)
            ln += 1
            qty, u = (None, None)
            if m:
                qty, u = (m[0] / 1000.0, 'Lít') if m[2] == 'dung_tich' else (m[0] / 1000.0, 'Kg')
            else:
                note('định mức: quy cách sản phẩm không tách được lượng ruột')
            lines.append((bom_id, ln, 8, None, '', (d.get('material') or 'Ruột')[:255], qty, 1, unit_by_key.get(fold(u)) if u else None, 0, same))
        for col_code, col_name, role, basis in (('Q', 'H', 1, 1), ('R', 'I', 2, 1), ('S', 'J', 3, 1), ('T', 'L', 6, 1), ('U', 'K', 4, 2),
                                                ('V', 'M', 5, 2), ('W', 'N', 7, 1), ('X', 'O', 7, 1), ('Y', 'P', 7, 1)):
            c_raw, n_raw = s(cell(r, col_code)), s(cell(r, col_name))
            if bad(c_raw) and bad(n_raw):
                continue
            cid = prod.get(c_raw.upper()) if not bad(c_raw) else None
            if not bad(c_raw) and not cid:
                note('định mức: mã vật tư không có ở danh mục (dòng không có mã, giữ chữ)')
            if bad(c_raw) and not bad(n_raw):
                note('định mức: ô vật tư có tên nhưng mã lỗi hoặc trống')
            if basis == 2 and not carton:
                note('định mức: có dòng theo thùng nhưng quy cách thùng bằng 0')
            ln += 1
            text = '' if cid else (('%s: %s' % (c_raw, n_raw)) if not bad(c_raw) else n_raw)[:255]
            lines.append((bom_id, ln, role, cid, c_raw.upper() if cid else '', text, 1, basis, stock_unit.get(cid) if cid else None, 0, None))
    cur.executemany('insert into tab_bom (id, code, product_id, product_code, version_no, status, is_default, processor_id, carton_qty, base_qty,'
                    ' base_unit_id) values (%s,%s,%s,%s,1,3,1,%s,%s,1,%s)', boms)
    cur.executemany('insert into tab_bom_line (bom_id, line_no, line_role, component_id, component_code, component_text, qty, qty_basis, unit_id,'
                    ' supplied_by, same_as_product_id) values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)', lines)
    db.commit()
    print('định mức:', len(boms), 'bản |', len(lines), 'dòng | nhóm cùng ruột:', len(roots))


if __name__ == '__main__':
    wb = openpyxl.load_workbook(LABEL, read_only=True, data_only=True)
    load_units()
    load_processors(wb)
    load_brands()
    load_legal()
    backfill_products()
    load_products(wb)
    load_attributes(wb)
    load_boms(wb)
    print('--- báo cáo lệch (số đếm) ---')
    for k, v in REPORT.items():
        if v:
            print('%7d | %s' % (v, k))
    print('--- số dòng từng bảng ---')
    for (t,) in q("select table_name from information_schema.tables where table_schema='sp_thu' order by 1"):
        print('%7d | %s' % (q('select count(*) from `%s`' % t)[0][0], t))
    print('xong sau %.0f giây' % (time.time() - T0))

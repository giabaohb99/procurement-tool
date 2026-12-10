"""Chạy thử phần truy xuất trên sp_thu: ba hàm dùng chung (chọn bản, bung lượng, kiểm pháp lý) và các báo cáo B01..B16.
In số đếm, thời gian, mã (không in tên). Chạy sau 02-nap.py: python -I 03-truy-xuat.py
"""
import os, subprocess, time, datetime, decimal, math, collections, sys
import pymysql

PW = os.environ.get('SP_THU_PASSWORD') or subprocess.check_output(
    ['docker', 'exec', 'procurement-tool-db-1', 'printenv', 'MYSQL_ROOT_PASSWORD']).decode().strip()
db = pymysql.connect(host='127.0.0.1', port=3306, user='root', password=PW, database='sp_thu', charset='utf8mb4', autocommit=True)
cur = db.cursor(pymysql.cursors.DictCursor)
D = decimal.Decimal
TODAY = datetime.date(2026, 12, 10)
NQ = [0]
RESULT = []   # (mã kiểm, đạt?, mô tả)


def q(sql, args=None):
    NQ[0] += 1
    cur.execute(sql, args)
    return cur.fetchall()


def one(sql, args=None):
    r = q(sql, args)
    return list(r[0].values())[0] if r else None


def timed(label, sql, args=None, show=None):
    t = time.time()
    rows = q(sql, args)
    ms = (time.time() - t) * 1000
    extra = '' if show is None else ' | ' + str(show(rows))
    print('  %-58s %6d dòng %7.1f ms%s' % (label, len(rows), ms, extra))
    return rows


def check(code, ok, text):
    RESULT.append((code, bool(ok), text))
    print('  [%s] %s: %s' % ('ĐẠT' if ok else 'SAI', code, text))


def uid(name):
    return one('select id from tab_unit where name=%s', (name,))


def pid(code):
    return one('select id from tab_product where code=%s', (code,))


def sup(abbr):
    return one('select id from tab_supplier where code=%s or code=%s', ('GC-' + abbr, abbr))


# ====================================================================== dữ liệu giả cho ba hàm (mã có số 9)
def seed_fake():
    if pid('HH9036'):
        return
    chai, kg, lit, cai = uid('Chai'), uid('Kg'), uid('Lít'), uid('Cái')
    ida, aba = (one('select id from tab_product_brand where code=%s', (c,)) for c in ('IDA', 'ABA'))

    def product(code, role, unit, brand=None, stock=1, lot=0):
        cur.execute("insert into tab_product (code, name, invoice_name, legal_name, item_group, unit, is_active, created_by, updated_by, item_role,"
                    " stock_unit_id, brand_id, is_stock_item, track_lot, search_text) values (%s,%s,'','','','',1,0,0,%s,%s,%s,%s,%s,%s)",
                    (code, code + ' (giả)', role, unit, brand, stock, lot, code.lower() + ' gia'))
        return cur.lastrowid

    def bom(code, product_id, ver, status, default, proc, carton, base_qty, base_unit, density=None, replaces=None):
        cur.execute('insert into tab_bom (code, product_id, product_code, version_no, replaces_bom_id, status, is_default, processor_id, carton_qty,'
                    ' base_qty, base_unit_id, density) values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                    (code, product_id, code.split('_')[1], ver, replaces, status, default, proc, carton, base_qty, base_unit, density))
        return cur.lastrowid

    def line(bom_id, no, role, comp, qty, unit, basis=1, by=0, loss=None, pin=None):
        cur.execute('insert into tab_bom_line (bom_id, line_no, line_role, component_id, component_code, qty, qty_basis, unit_id, supplied_by, loss_pct,'
                    ' component_bom_id) values (%s,%s,%s,%s,(select code from tab_product where id=%s),%s,%s,%s,%s,%s,%s)',
                    (bom_id, no, role, comp, comp, qty, basis, unit, by, loss, pin))

    hl, bats = sup('HL'), sup('BATS')
    hh = product('HH9036', 4, chai, ida)
    btp = product('BTPR9001', 3, kg, lot=1)
    nl1, nl2 = product('NLT9001', 2, kg, lot=1), product('NLT9002', 2, kg, lot=1)
    phi = product('PPT9001', 5, kg, stock=0)
    c, n, nh, th = product('CHT9001', 1, cai), product('NAP9001', 1, cai), product('NHG9036', 1, cai, ida), product('THC9001', 1, cai)
    b = bom('BDM_HH9036_01', hh, 1, 3, 1, hl, 20, 1, chai)
    line(b, 1, 8, btp, 1, lit); line(b, 2, 1, c, 1, cai); line(b, 3, 2, n, 1, cai); line(b, 4, 3, nh, 1, cai)
    line(b, 5, 4, nh, 1, cai, basis=2); line(b, 6, 5, th, 1, cai, basis=2)
    b2 = bom('BDM_BTPR9001_01', btp, 1, 3, 1, None, 0, 1000, kg, density=D('1.05'))
    line(b2, 1, 9, nl1, D('52.6'), kg, by=1); line(b2, 2, 9, nl2, D('947.4'), kg, by=3); line(b2, 3, 11, phi, 1000, kg)
    # mục 6.5: một mã, hai nơi làm, một bản thay
    x = product('HH9050', 4, chai, ida)
    x1 = bom('BDM_HH9050_01', x, 1, 4, 0, hl, 20, 1, chai)
    bom('BDM_HH9050_02', x, 2, 3, 1, bats, 24, 1, chai)
    bom('BDM_HH9050_03', x, 3, 3, 1, hl, 20, 1, chai, replaces=x1)
    # mục 6.8: bảy tình huống pháp lý
    def legal(code, docs_per_record, scope=None):
        cur.execute("insert into tab_legal_name (code, name, category) values (%s,%s,1)", (code, 'Tên thử ' + code))
        lid = cur.lastrowid
        for i, docs in enumerate(docs_per_record, start=1):
            cur.execute('insert into tab_legal_record (legal_name_id, record_no) values (%s,%s)', (lid, i))
            rid = cur.lastrowid
            for days, renewing in docs:
                cur.execute('insert into tab_legal_document (legal_record_id, doc_type, doc_no, valid_to, is_renewing) values (%s,2,%s,%s,%s)',
                            (rid, 'giả', TODAY + datetime.timedelta(days=days), renewing))
            for dim, val in (scope or {}).get(i, []):
                cur.execute('insert into tab_legal_record_scope (legal_record_id, %s) values (%%s,%%s)' % dim, (rid, val))
        return lid
    cases = [('L9001', [[(400, 0)]], None, ida), ('L9002', [[(90, 0)]], None, ida), ('L9003', [[(-30, 1)]], None, ida),
             ('L9004', [[(-30, 0)]], None, ida), ('L9005', [[(-30, 0)], [(400, 0)]], None, ida),
             ('L9006', [[(400, 0)]], {1: [('brand_id', aba)]}, ida), ('L9007', [[]], None, ida),
             ('L9008', [[(400, 0)]], {1: [('supplier_id', hl)]}, ida)]
    for i, (code, docs, scope, brand) in enumerate(cases, start=1):
        lid = legal(code, docs, scope)
        p = product('HH91%02d' % i, 4, chai, brand)
        cur.execute('update tab_product set legal_name_id=%s, legal_status=%s where id=%s', (lid, 1 if code == 'L9007' else 0, p))
    cur.execute('update tab_product set legal_status=2 where code=%s', ('HH9036',))
    # cặp mã nhà cung cấp cho B13
    for code, their, status, cond in (('CHT9001', 'A-001', 2, 1), ('NAP9001', 'A-002', 1, 1), ('CHT9001', 'A-001-L', 2, 2)):
        cur.execute('insert into tab_product_supplier_code (product_id, supplier_id, supplier_item_code, supplier_item_name, status, stock_condition,'
                    ' is_default) values (%s,%s,%s,%s,%s,%s,1)', (pid(code), hl, their, 'tên bên họ (giả)', status, cond))


# ====================================================================== hàm 1: chọn bản định mức (mục 6.6)
def pick_bom(product_id, processor_id=None, purpose=1, company_id=None, pinned=None):
    warn = []
    if pinned:
        b = q('select id, status from tab_bom where id=%s', (pinned,))[0]
        hops = 0
        while b and b['status'] != 3 and hops < 20:
            nxt = q('select id, status from tab_bom where replaces_bom_id=%s', (b['id'],))
            b = nxt[0] if nxt else None
            hops += 1
        if b and b['status'] == 3:
            return b['id'], warn
        warn.append('bản ghim đã hết hiệu lực và chuỗi thay thế bị đứt')
    base = ('select id from tab_bom where default_slot=%s and purpose=%s and company_key=%s and processor_key=%s')
    if processor_id is not None:
        r = q(base, (product_id, purpose, company_id or 0, processor_id))
        if r:
            return r[0]['id'], warn
    r = q(base, (product_id, purpose, company_id or 0, 0))
    if r:
        return r[0]['id'], warn
    if processor_id is None:   # thẻ sản phẩm không truyền nơi làm
        r = q('select id from tab_bom where default_slot=%s and purpose=%s and company_key=%s', (product_id, purpose, company_id or 0))
        if len(r) == 1:
            return r[0]['id'], warn
        if len(r) > 1:
            return [x['id'] for x in r], warn + ['nhiều bản mặc định, người dùng chọn']
    return None, warn + ['không có bản mặc định cho bộ này']


# ====================================================================== hàm 2: bung lượng (mục 6.7)
UNITS = {}


def unit(i):
    if not UNITS:
        for r in q('select id, name, category, factor_to_base, must_be_whole from tab_unit'):
            UNITS[r['id']] = r
    return UNITS.get(i)


def convert(qty, from_u, to_u, density):
    """Trả (lượng theo đơn vị đích, cảnh báo). Cùng nhóm dùng hệ số; thể tích sang khối lượng nhân tỷ trọng."""
    f, t = unit(from_u), unit(to_u)
    if not f or not t or from_u == to_u:
        return qty, None
    if f['category'] == t['category'] and f['factor_to_base'] and t['factor_to_base']:
        return qty * f['factor_to_base'] / t['factor_to_base'], None
    if f['category'] == 3 and t['category'] == 2:
        if density is None:
            return qty, 'dòng thể tích thiếu tỷ trọng, giữ đơn vị của dòng'
        litre = qty * f['factor_to_base'] / D(1000)
        return litre * density * D(1000) / t['factor_to_base'], None
    return qty, 'khác nhóm đơn vị, không tự đổi'


def explode(bom_id, qty, depth=0, out=None, warns=None, top=True):
    out = [] if out is None else out
    warns = [] if warns is None else warns
    if depth > 10:
        raise RuntimeError('quá 10 tầng')
    b = q('select b.*, p.stock_unit_id from tab_bom b join tab_product p on p.id=b.product_id where b.id=%s', (bom_id,))[0]
    lines = q('select l.*, p.stock_unit_id, p.code pcode from tab_bom_line l left join tab_product p on p.id=l.component_id'
              ' where l.bom_id=%s order by l.line_no, l.id', (bom_id,))
    q_base, w = convert(D(qty), b['stock_unit_id'], b['base_unit_id'], None)
    child = {}
    for l in lines:   # chọn bản tầng dưới cho mọi thành phần có mã
        if l['component_id'] and l['component_id'] not in child:
            child[l['component_id']] = pick_bom(l['component_id'], b['processor_id'], b['purpose'], b['company_id'], l['component_bom_id'])[0]
    agg = collections.OrderedDict()
    for l in lines:
        if l['qty'] is None:
            continue
        loss = D(1) + (l['loss_pct'] or D(0)) / D(100)
        if l['qty_basis'] == 1:
            amount = q_base / b['base_qty'] * l['qty'] * loss
        else:
            pack = b['carton_qty'] if l['qty_basis'] == 2 else b['box_qty']
            if not pack:
                warns.append('dòng theo thùng / hộp nhưng quy cách bằng 0: %s' % (l['pcode'] or l['component_text']))
                continue
            amount = D(qty) / D(pack) * l['qty'] * loss
        if not l['component_id']:
            out.append((depth, None, l['component_text'], l['line_role'], l['supplied_by'], amount, l['unit_id']))
            continue
        dens = l['density']
        cb = child.get(l['component_id'])
        if dens is None and isinstance(cb, int):
            dens = one('select density from tab_bom where id=%s', (cb,))
        amount, w = convert(amount, l['unit_id'], l['stock_unit_id'], dens)
        if w:
            warns.append('%s: %s' % (l['pcode'], w))
        key = (l['component_id'], l['supplied_by'])
        if key not in agg:
            agg[key] = [l['pcode'], l['line_role'], D(0), l['stock_unit_id'] if not w else l['unit_id']]
        agg[key][2] += amount
    for (cid, by), (pcode, role, amount, u) in agg.items():
        whole = (unit(u) or {}).get('must_be_whole')
        amount = D(math.ceil(amount)) if whole else amount.quantize(D('0.001'), rounding=decimal.ROUND_HALF_UP)
        out.append((depth, pcode, '', role, by, amount, u))
        cb = child.get(cid)
        if isinstance(cb, int):
            explode(cb, amount, depth + 1, out, warns, False)
    return out, warns


# ====================================================================== hàm 3: kiểm pháp lý (mục 6.8)
DOC_STATE = ("CASE WHEN d.id IS NULL THEN NULL WHEN d.is_perpetual=1 THEN 1 WHEN d.valid_to IS NULL THEN (CASE WHEN d.doc_type IN (3,4) THEN 1 ELSE 3 END)"
             " WHEN d.valid_to >= %(today)s + INTERVAL 181 DAY THEN 1 WHEN d.valid_to >= %(today)s THEN 2 WHEN d.is_renewing=1 THEN 4 ELSE 5 END")
REC_STATE = ("(SELECT r.id rid, r.legal_name_id, COALESCE(MAX(" + DOC_STATE + "), 0) st, MIN(d.valid_to) nearest"
             " FROM tab_legal_record r LEFT JOIN tab_legal_document d ON d.legal_record_id=r.id AND d.is_active=1 WHERE r.is_active=1 GROUP BY r.id, r.legal_name_id)")


def scope_ok(dim, value_sql):
    """Hồ sơ rs KHÔNG bị loại ở một chiều: không có dòng chiều đó, hoặc đầu vào trống, hoặc giá trị nằm trong các dòng."""
    return ("(%(v)s IS NULL OR NOT EXISTS (SELECT 1 FROM tab_legal_record_scope s WHERE s.legal_record_id=rs.rid AND s.%(d)s IS NOT NULL)"
            " OR EXISTS (SELECT 1 FROM tab_legal_record_scope s WHERE s.legal_record_id=rs.rid AND s.%(d)s = %(v)s))") % {'d': dim, 'v': value_sql}


# bảng dẫn xuất: mỗi mã một dòng (số hồ sơ của tên, số hồ sơ áp dụng, tình trạng tốt nhất trong các hồ sơ áp dụng có giấy tờ)
def product_legal_sql(where_product, company='NULL', processor='NULL'):
    # Không dùng LATERAL để chạy được cả trên SQLite của bộ kiểm: điều kiện phạm vi nằm thẳng trong hàm gom.
    app = ("(rs.rid IS NOT NULL AND " + scope_ok('product_id', 'p.id') + " AND " + scope_ok('brand_id', 'p.brand_id') + " AND "
           + scope_ok('company_id', company) + " AND " + scope_ok('supplier_id', processor) + ")")
    return ("SELECT p.id, p.legal_name_id, p.legal_status, COUNT(rs.rid) n_rec, COALESCE(SUM(CASE WHEN " + app + " THEN 1 ELSE 0 END),0) n_app,"
            " MIN(CASE WHEN " + app + " AND rs.st>0 THEN rs.st END) best"
            " FROM tab_product p LEFT JOIN " + REC_STATE + " rs ON rs.legal_name_id=p.legal_name_id"
            " WHERE " + where_product + " GROUP BY p.id, p.legal_name_id, p.legal_status")


DISPLAY = ("CASE WHEN x.legal_name_id IS NULL OR x.n_rec=0 THEN x.legal_status WHEN x.n_app=0 THEN 8"
           " WHEN x.best IS NULL THEN x.legal_status ELSE x.best+2 END")
NAMES = {0: 'không áp dụng', 1: 'thiếu giấy tờ', 2: 'đủ (tay)', 3: 'còn hạn', 4: 'sắp hết hạn', 5: 'thiếu ngày', 6: 'hết hạn, đang gia hạn',
         7: 'hết hạn', 8: 'chưa có hồ sơ áp dụng'}


def legal_display(product_id, company=None, processor=None):
    sql = "SELECT " + DISPLAY + " disp FROM (" + product_legal_sql('p.id=%(pid)s', '%(co)s', '%(pr)s') + ") x"
    return q(sql, {'today': TODAY, 'pid': product_id, 'co': company, 'pr': processor})[0]['disp']


# ====================================================================== chạy
def run():
    seed_fake()
    P = {'today': TODAY}
    print('\n== HÀM 1. Chọn bản định mức (mục 6.6, tình huống 6.5)')
    x, hl, bats, aga = pid('HH9050'), sup('HL'), sup('BATS'), sup('AGA')
    code = lambda b: one('select code from tab_bom where id=%s', (b,)) if isinstance(b, int) else b
    check('C-01', code(pick_bom(x, hl)[0]) == 'BDM_HH9050_03', 'nơi làm Hà Long lấy bản 03 (bản thay của bản 01)')
    check('C-02', code(pick_bom(x, bats)[0]) == 'BDM_HH9050_02', 'nơi làm Basel lấy bản 02')
    check('C-03', pick_bom(x, aga)[0] is None, 'nơi làm khác, không có bản dùng chung: trả không có, không đoán')
    check('C-04', code(pick_bom(x, bats, pinned=one("select id from tab_bom where code='BDM_HH9050_01'"))[0]) == 'BDM_HH9050_03',
          'ghim bản 01 đã hết hiệu lực: đi theo chuỗi thay thế tới bản 03')
    r = pick_bom(x)
    check('C-05', isinstance(r[0], list) and len(r[0]) == 2, 'không truyền nơi làm, mã có hai bản mặc định: trả danh sách để chọn')
    check('C-06', code(pick_bom(pid('BTPR9001'), hl)[0]) == 'BDM_BTPR9001_01', 'tầng dưới: không có bản riêng của nơi làm thì lấy bản dùng chung')
    try:
        cur.execute("insert into tab_bom (code, product_id, version_no, status, is_default, processor_id, base_unit_id) values"
                    " ('BDM_HH9050_99', %s, 99, 3, 1, %s, %s)", (x, hl, uid('Chai')))
        cur.execute("delete from tab_bom where code='BDM_HH9050_99'")
        check('C-07', False, 'bản mặc định thứ hai cùng bộ PHẢI bị chặn')
    except pymysql.err.IntegrityError as e:
        check('C-07', 'uq_bom_default' in str(e), 'cơ sở dữ liệu chặn bản mặc định thứ hai cùng mã, nơi làm, mục đích, công ty')

    print('\n== HÀM 2. Bung lượng (mục 6.7, số mong đợi lấy từ tài liệu)')
    b = pick_bom(pid('HH9036'), hl)[0]
    for qty, exp in ((802, {'BTPR9001': '842.1', 'CHT9001': '802', 'NAP9001': '802', 'NHG9036': '843', 'THC9001': '41', 'NLT9001': '44.294',
                           'NLT9002': '797.806', 'PPT9001': '842.1'}),
                     (2000, {'BTPR9001': '2100', 'CHT9001': '2000', 'NAP9001': '2000', 'NHG9036': '2100', 'THC9001': '100', 'NLT9001': '110.46',
                             'NLT9002': '1989.54', 'PPT9001': '2100'})):
        out, warns = explode(b, qty)
        got = {o[1]: o[5] for o in out if o[1]}
        bad = {k: (str(got.get(k)), v) for k, v in exp.items() if got.get(k) is None or D(v) != got[k]}
        check('E-%d' % qty, not bad and not warns, '%d chai: 8 thành phần qua 2 tầng khớp tài liệu%s' % (qty, '' if not bad else ' | LỆCH ' + str(bad)))

    print('\n== HÀM 3. Kiểm pháp lý (mục 6.8), hôm nay = %s' % TODAY)
    for code_, want, text in (('HH9101', 3, 'giấy còn 400 ngày: còn hạn'), ('HH9102', 4, 'giấy còn 90 ngày: sắp hết hạn'),
                              ('HH9103', 6, 'giấy quá hạn, đang gia hạn'), ('HH9104', 7, 'giấy quá hạn'),
                              ('HH9105', 3, 'hai hồ sơ, một hết hạn một còn hạn: lấy tốt nhất'),
                              ('HH9106', 8, 'hồ sơ chỉ áp cho thương hiệu ABA, mã thuộc IDA: chưa có hồ sơ áp dụng'),
                              ('HH9107', 1, 'hồ sơ không có giấy tờ: theo trạng thái chuyển tay (thiếu giấy tờ)'),
                              ('HH9036', 2, 'mã không gắn tên pháp lý: theo trạng thái chuyển tay (đủ)')):
        got = legal_display(pid(code_))
        check('L-' + code_, got == want, '%s -> %s' % (text, NAMES.get(got)))
    p8 = pid('HH9108')
    check('L-NCC-1', legal_display(p8) == 3, 'hồ sơ giới hạn nơi làm Hà Long, chưa chọn nơi làm: không loại, còn hạn')
    check('L-NCC-2', legal_display(p8, processor=hl) == 3, 'cùng hồ sơ, nơi làm Hà Long: còn hạn')
    check('L-NCC-3', legal_display(p8, processor=bats) == 8, 'cùng hồ sơ, nơi làm Basel: chưa có hồ sơ áp dụng (chỉ cảnh báo)')

    print('\n== B01. Danh sách mã')
    timed('thành phẩm, trang 1 (50 dòng), xếp theo mã', "select id, code, item_role, brand_id, legal_name_id, biz_status, design_status from tab_product"
          " where item_role=4 and is_active=1 order by code, id limit 50")
    page = [r['id'] for r in q("select id from tab_product where item_role=4 and is_active=1 order by code, id limit 50")]
    ids = ','.join(str(i) for i in page)
    timed('  tình trạng pháp lý của 50 mã trong trang (1 truy vấn)', "SELECT x.id, " + DISPLAY + " disp FROM (" + product_legal_sql('p.id IN (%s)' % ids) + ") x", P)
    timed('  có định mức hiệu lực của 50 mã trong trang (1 truy vấn)', 'select product_id, count(*) n from tab_bom where status=3 and product_id in (%s) group by product_id' % ids)
    timed('đếm theo loại mã', 'select item_role, count(*) n from tab_product group by item_role', show=lambda r: {x['item_role']: x['n'] for x in r})
    timed('lọc thương hiệu ABA + thành phẩm, trang 1', "select p.id from tab_product p join tab_product_brand b on b.id=p.brand_id where b.code='ABA' and p.item_role=4 order by p.code, p.id limit 50")
    timed('lọc dùng chung (không thương hiệu), đếm', 'select count(*) n from tab_product where brand_id is null', show=lambda r: r[0]['n'])
    timed('tìm chữ "nap" trên search_text, trang 1', "select id from tab_product where code like 'nap%%' or search_text like '%%nap%%' order by code, id limit 50", ())
    timed('tìm chữ "nap": đếm cả bảng', "select count(*) n from tab_product where code like 'nap%%' or search_text like '%%nap%%'", (), show=lambda r: r[0]['n'])
    timed('tìm chữ "ida": đếm cả bảng', "select count(*) n from tab_product where search_text like '%%ida%%'", (), show=lambda r: r[0]['n'])
    rows = timed('lọc theo tình trạng pháp lý trên CẢ BẢNG (đếm 9 giá trị)', "SELECT " + DISPLAY + " disp, COUNT(*) n FROM (" + product_legal_sql('p.item_role=4') + ") x GROUP BY disp ORDER BY disp", P,
                 show=lambda r: {NAMES[x['disp']]: x['n'] for x in r})
    timed('chưa có định mức hiệu lực (thành phẩm), đếm', "select count(*) n from tab_product p where p.item_role=4 and not exists (select 1 from tab_bom b where b.product_id=p.id and b.status=3)", show=lambda r: r[0]['n'])

    print('\n== B02. Tra vật tư theo tính chất')
    a = {r['code']: r['id'] for r in q('select id, code from tab_attribute')}
    g = timed('phân loại nào có bộ ô (đếm)', 'select g.name, count(*) n from tab_item_group_attribute ga join tab_item_group g on g.id=ga.item_group_id group by g.id, g.name', show=len)
    chai_groups = [r['id'] for r in q("select distinct p.item_group_id id from tab_attribute_value v join tab_product p on p.id=v.source_id where v.attribute_id=%s and p.item_group_id is not null", (a['dung_tich'],))]
    opt43 = one("select id from tab_attribute_option where attribute_id=%s and label_key='43'", (a['co_chai'],))
    gl = ','.join(str(i) for i in chai_groups) or '0'
    timed('dung tích 450 đến 500 ml (gõ 0,45 đến 0,5 l, đổi về ml)', "select p.id, p.code from tab_product p where p.item_group_id in (" + gl + ") and exists (select 1 from tab_attribute_value v"
          " where v.source_type=1 and v.source_id=p.id and v.attribute_id=%s and v.value_num between %s and %s) order by p.code, p.id limit 50", (a['dung_tich'], D('0.45') * 1000, D('0.5') * 1000))
    timed('dung tích 450..500 ml VÀ cổ 43', "select p.id from tab_product p where p.item_group_id in (" + gl + ") and exists (select 1 from tab_attribute_value v where v.source_type=1 and v.source_id=p.id"
          " and v.attribute_id=%s and v.value_num between 450 and 500) and exists (select 1 from tab_attribute_value v where v.source_type=1 and v.source_id=p.id and v.attribute_id=%s and v.value_option_id in (%s))"
          " order by p.code, p.id limit 50", (a['dung_tich'], a['co_chai'], opt43 or 0))
    timed('xếp theo dung tích tăng dần (nối một lần)', "select p.id, v.value_num from tab_product p join tab_attribute_value v on v.source_type=1 and v.source_id=p.id and v.attribute_id=%s"
          " where p.item_group_id in (" + gl + ") order by v.value_num, p.id limit 50", (a['dung_tich'],))
    timed('ô có / không / chưa ghi: mã có bộ ô mà chưa điền ô nào', "select count(*) n from tab_product p where exists (select 1 from tab_item_group_attribute ga where ga.item_group_id=p.item_group_id)"
          " and not exists (select 1 from tab_attribute_value v where v.source_type=1 and v.source_id=p.id)", show=lambda r: r[0]['n'])

    print('\n== B03. Thẻ sản phẩm (một mã thật có định mức và tên pháp lý)')
    card = q("select p.id, p.code from tab_product p join tab_bom b on b.product_id=p.id where p.item_role=4 and p.legal_name_id is not null and p.code not like 'HH9%%' order by p.code limit 1", ())[0]
    n0, t = NQ[0], time.time()
    prod = q('select p.*, b.code brand, u.name unit_name, ln.name legal from tab_product p left join tab_product_brand b on b.id=p.brand_id left join tab_unit u on u.id=p.stock_unit_id'
             ' left join tab_legal_name ln on ln.id=p.legal_name_id where p.id=%s', (card['id'],))[0]
    boms = q('select * from tab_bom where product_id=%s and status=3', (card['id'],))
    chosen = [b for b in boms if b['is_default']]
    lines = q('select l.*, p.code pcode, p.name pname from tab_bom_line l left join tab_product p on p.id=l.component_id where l.bom_id in (%s) order by l.bom_id, l.line_no'
              % (','.join(str(b['id']) for b in chosen) or '0'))
    recs = q("select rs.rid, rs.st, rs.nearest from " + REC_STATE + " rs where rs.legal_name_id=%(ln)s", {'today': TODAY, 'ln': prod['legal_name_id']})
    rid = ','.join(str(r['rid']) for r in recs) or '0'
    scopes = q('select * from tab_legal_record_scope where legal_record_id in (%s)' % rid)
    docs = q('select legal_record_id, doc_type, valid_to, is_renewing from tab_legal_document where is_active=1 and legal_record_id in (%s)' % rid)
    print('  mã %s: %d truy vấn, %.1f ms | bản hiệu lực %d, mặc định %d, dòng %d | hồ sơ pháp lý %d, phạm vi %d, giấy tờ %d | hiện: %s'
          % (card['code'], NQ[0] - n0, (time.time() - t) * 1000, len(boms), len(chosen), len(lines), len(recs), len(scopes), len(docs), NAMES[legal_display(card['id'])]))
    check('B03', NQ[0] - n0 - 0 <= 7, 'thẻ sản phẩm dùng số truy vấn cố định (6), không tăng theo số dòng định mức')

    print('\n== B04. Phiếu định mức + bung theo số lượng (mã thật ở B03, 1.000 đơn vị)')
    t = time.time()
    out, warns = explode(chosen[0]['id'], 1000)
    print('  %d dòng ra, %d cảnh báo, %.1f ms | vai và lượng: %s' % (len(out), len(warns), (time.time() - t) * 1000,
          [(o[3], str(o[5]), (unit(o[6]) or {}).get('name')) for o in out]))
    t = time.time()
    n_ok = n_warn = 0
    sample = q("select id from tab_bom where status=3 and code not like 'BDM_HH9%%' order by id limit 300", ())
    for b_ in sample:
        o, w = explode(b_['id'], 1000)
        n_ok += 1
        n_warn += 1 if w else 0
    print('  bung 300 bản thật liên tiếp: %.0f ms tổng, %.1f ms mỗi bản | số bản có cảnh báo: %d' % ((time.time() - t) * 1000, (time.time() - t) * 1000 / 300, n_warn))

    print('\n== B05. Danh sách định mức')
    timed('trang 1 xếp theo ngày sửa', 'select b.id, b.code, b.product_code, b.status, b.is_default, b.processor_id, b.carton_qty from tab_bom b order by b.updated_at desc, b.id desc limit 50')
    timed('lọc nơi làm Hà Long + hiệu lực, đếm', 'select count(*) n from tab_bom where processor_id=%s and status=3', (hl,), show=lambda r: r[0]['n'])
    timed('lọc dùng chung (không nơi làm), đếm', 'select count(*) n from tab_bom where processor_id is null', show=lambda r: r[0]['n'])
    timed('theo nơi làm (đếm)', 'select coalesce(s.code, "(dùng chung)") ncc, count(*) n from tab_bom b left join tab_supplier s on s.id=b.processor_id group by ncc order by n desc', show=lambda r: [(x['ncc'], x['n']) for x in r[:8]])
    timed('có dòng chưa có mã (không tính dòng nơi gia công lo), đếm bản', 'select count(distinct l.bom_id) n from tab_bom_line l where l.component_id is null and l.supplied_by<>3 and l.line_role<>8', show=lambda r: r[0]['n'])
    timed('số dòng và số dòng chưa có mã của 50 bản trong trang', 'select bom_id, count(*) n, sum(component_id is null) n0 from tab_bom_line where bom_id in (select id from (select id from tab_bom order by updated_at desc, id desc limit 50) t) group by bom_id')

    print('\n== B06. Vật tư dùng ở đâu')
    top = q('select l.component_id, p.code, count(*) n from tab_bom_line l join tab_product p on p.id=l.component_id where l.line_role=1 group by l.component_id, p.code order by n desc limit 1')[0]
    timed('chai dùng nhiều nhất (%s): các mã hàng đang dùng' % top['code'], 'select p.code, b.code bom, b.processor_id, l.line_role, l.qty from tab_bom_line l join tab_bom b on b.id=l.bom_id and b.status=3'
          ' join tab_product p on p.id=b.product_id where l.component_id=%s order by p.code', (top['component_id'],))
    timed('tra ngược nhiều tầng từ NLT9001 lên thành phẩm (đệ quy)', "with recursive up as (select b.product_id, 1 lv from tab_bom_line l join tab_bom b on b.id=l.bom_id and b.status=3 where l.component_id=%s"
          " union select b.product_id, up.lv+1 from up join tab_bom_line l on l.component_id=up.product_id join tab_bom b on b.id=l.bom_id and b.status=3 where up.lv<10)"
          " select p.code, up.lv from up join tab_product p on p.id=up.product_id", (pid('NLT9001'),), show=lambda r: [(x['code'], x['lv']) for x in r])

    print('\n== B07. Các mã cùng ruột (ruột chưa có mã, theo same_as_product_id)')
    big = q('select same_as_product_id root, count(*) n from tab_bom_line where same_as_product_id is not null group by root order by n desc limit 1')[0]
    timed('nhóm cùng ruột lớn nhất', 'select p.code, b.carton_qty, l.qty from tab_bom_line l join tab_bom b on b.id=l.bom_id join tab_product p on p.id=b.product_id'
          ' where l.line_role=8 and (l.same_as_product_id=%s or b.product_id=%s)', (big['root'], big['root']), show=len)
    timed('số nhóm cùng ruột và cỡ nhóm', 'select n, count(*) so_nhom from (select same_as_product_id, count(*)+1 n from tab_bom_line where same_as_product_id is not null group by 1) t group by n order by n',
          show=lambda r: [(x['n'], x['so_nhom']) for x in r[:10]])
    bad_root = one('select count(*) from tab_bom_line l join tab_bom b on b.product_id=l.same_as_product_id join tab_bom_line l2 on l2.bom_id=b.id and l2.line_role=8 where l.same_as_product_id is not null and l2.same_as_product_id is not null')
    check('B07', bad_root == 0, 'mọi dòng cùng ruột đều trỏ về mã gốc (mã gốc không trỏ tiếp)')

    print('\n== B08. Lịch sử phiên bản (HH9050)')
    vs = q('select id, code, version_no, replaces_bom_id, status, is_default from tab_bom where product_id=%s order by version_no', (x,))
    by_id = {v['id']: v for v in vs}
    replaced = {v['replaces_bom_id'] for v in vs if v['replaces_bom_id']}
    chains = []
    for v in vs:
        if v['id'] not in replaced:   # bản mới nhất của một chuỗi
            ch, c_ = [], v
            while c_:
                ch.append(c_['code'][-2:] + ('*' if c_['is_default'] else ''))
                c_ = by_id.get(c_['replaces_bom_id'])
            chains.append(' <- '.join(ch))
    check('B08', sorted(chains) == ['02*', '03* <- 01'], 'ghép chuỗi thay thế: %s' % chains)

    print('\n== B09. Mã chưa đủ điều kiện lên đơn (thành phẩm, từng điều một)')
    R4 = "p.item_role=4 and p.code not like 'HH9%%'"
    for label, cond in (
            ('chưa có định mức hiệu lực', 'not exists (select 1 from tab_bom b where b.product_id=p.id and b.status=3)'),
            ('định mức mặc định có dòng chưa có mã (bên lo không phải nơi gia công, không tính ruột)', 'exists (select 1 from tab_bom b join tab_bom_line l on l.bom_id=b.id where b.default_slot=p.id and l.component_id is null and l.supplied_by<>3 and l.line_role<>8)'),
            ('dòng ruột chưa có mã', 'exists (select 1 from tab_bom b join tab_bom_line l on l.bom_id=b.id where b.default_slot=p.id and l.component_id is null and l.line_role=8)'),
            ('chưa gắn tên pháp lý', 'p.legal_name_id is null'),
            ('thiết kế chưa duyệt hoặc cần in lại', 'p.design_status in (1,2,5)'),
            ('tạm ngưng', 'p.biz_status=2'),
            ('thiếu đơn vị tồn', 'p.stock_unit_id is null'),
            ('dòng theo thùng mà quy cách thùng bằng 0', 'exists (select 1 from tab_bom b join tab_bom_line l on l.bom_id=b.id where b.default_slot=p.id and l.qty_basis=2 and b.carton_qty=0)'),
            ('dòng ghim bản định mức đã hết hiệu lực', 'exists (select 1 from tab_bom b join tab_bom_line l on l.bom_id=b.id join tab_bom pb on pb.id=l.component_bom_id where b.default_slot=p.id and pb.status=4)')):
        timed(label, 'select count(*) n from tab_product p where ' + R4 + ' and ' + cond, (), show=lambda r: r[0]['n'])
    timed('giấy tờ hết hạn hoặc thiếu ngày (theo hàm pháp lý, cả bảng)', "SELECT COUNT(*) n FROM (" + product_legal_sql(R4) + ") x WHERE " + DISPLAY + " IN (5,6,7)", P, show=lambda r: r[0]['n'])
    timed('chưa có hồ sơ pháp lý áp dụng', "SELECT COUNT(*) n FROM (" + product_legal_sql(R4) + ") x WHERE " + DISPLAY + " = 8", P, show=lambda r: r[0]['n'])

    print('\n== B10. Tên pháp lý và hạn giấy tờ (một dòng một hồ sơ)')
    ST = {0: 'không có giấy tờ', 1: 'còn hạn', 2: 'sắp hết hạn', 3: 'thiếu ngày', 4: 'hết hạn, đang gia hạn', 5: 'hết hạn'}
    timed('trang 1, xếp theo tên rồi số hồ sơ', "select n.code, r.record_no, rs.st, rs.nearest from tab_legal_record r join tab_legal_name n on n.id=r.legal_name_id join " + REC_STATE + " rs on rs.rid=r.id order by n.name, r.record_no, r.id limit 50", P)
    timed('đếm hồ sơ theo tình trạng hạn', "select rs.st, count(*) n from " + REC_STATE + " rs join tab_legal_name n on n.id=rs.legal_name_id where n.code not like 'L9%%' group by rs.st order by rs.st", P, show=lambda r: {ST[x['st']]: x['n'] for x in r})
    timed('xếp theo mức xấu rồi ngày hết hạn gần nhất', "select rs.rid from " + REC_STATE + " rs order by rs.st desc, rs.nearest is null, rs.nearest, rs.rid limit 50", P)
    timed('lọc theo bên (tên bên có chữ "dego"), đếm hồ sơ', "select count(distinct legal_record_id) n from tab_legal_record_party where party_name like '%%dego%%'", (), show=lambda r: r[0]['n'])
    timed('số mã đang dùng từng hồ sơ của 50 hồ sơ trong trang', "select r.id, count(p.id) n from tab_legal_record r left join tab_product p on p.legal_name_id=r.legal_name_id where r.id in (select id from (select id from tab_legal_record order by id limit 50) t) group by r.id")
    timed('tên pháp lý có nhiều hồ sơ (đếm theo số hồ sơ)', 'select c, count(*) n from (select legal_name_id, count(*) c from tab_legal_record group by 1) t group by c order by c', show=lambda r: {x['c']: x['n'] for x in r})

    print('\n== B11. Giấy tờ sắp hết hạn và mã bị ảnh hưởng')
    timed('giấy hết hạn trong 180 ngày tới (hồ sơ đang kinh doanh)', "select d.id, d.legal_record_id, d.valid_to, datediff(d.valid_to, %(today)s) con from tab_legal_document d join tab_legal_record r on r.id=d.legal_record_id"
          " where d.is_active=1 and r.biz_status=1 and d.valid_to between %(today)s and %(today)s + interval 180 day order by d.valid_to, d.id", P)
    timed('giấy đã hết hạn (hồ sơ đang kinh doanh), đếm', "select count(*) n from tab_legal_document d join tab_legal_record r on r.id=d.legal_record_id where d.is_active=1 and r.biz_status=1 and d.valid_to < %(today)s", P, show=lambda r: r[0]['n'])
    timed('mã bị ảnh hưởng: mang tên đó và KHÔNG còn hồ sơ nào còn hạn', "SELECT COUNT(*) n FROM (" + product_legal_sql('p.legal_name_id is not null') + ") x WHERE x.n_app>0 AND (x.best IS NULL OR x.best>=4)", P, show=lambda r: r[0]['n'])
    timed('mã có ít nhất một hồ sơ hết hạn nhưng vẫn còn hồ sơ khác còn hạn', "SELECT COUNT(*) n FROM (" + product_legal_sql('p.legal_name_id is not null') + ") x WHERE x.best in (1,2) AND EXISTS (SELECT 1 FROM " + REC_STATE
          + " rs WHERE rs.legal_name_id=x.legal_name_id AND rs.st>=4)", P, show=lambda r: r[0]['n'])

    print('\n== B12. Nơi gia công được phép')
    timed('theo nơi gia công: số tên, số hồ sơ', 'select s.code, count(distinct r.legal_name_id) ten, count(*) ho_so from tab_legal_record_scope sc join tab_legal_record r on r.id=sc.legal_record_id join tab_supplier s on s.id=sc.supplier_id'
          ' group by s.id, s.code order by ho_so desc', show=lambda r: [(x['code'], x['ten'], x['ho_so']) for x in r])
    timed('hồ sơ không giới hạn nơi làm (không có dòng nơi gia công), đếm', 'select count(*) n from tab_legal_record r where not exists (select 1 from tab_legal_record_scope sc where sc.legal_record_id=r.id and sc.supplier_id is not null)', show=lambda r: r[0]['n'])
    timed('theo quan hệ', 'select relation_type, count(*) n from tab_legal_record_scope where supplier_id is not null group by 1', show=lambda r: {x['relation_type']: x['n'] for x in r})
    timed('đối chiếu: định mức làm ở nơi KHÔNG có trong phạm vi hồ sơ của tên (cảnh báo)', "select count(*) n from tab_bom b join tab_product p on p.id=b.product_id where b.status=3 and b.processor_id is not null and p.legal_name_id is not null"
          " and exists (select 1 from tab_legal_record r join tab_legal_record_scope sc on sc.legal_record_id=r.id and sc.supplier_id is not null where r.legal_name_id=p.legal_name_id)"
          " and not exists (select 1 from tab_legal_record r join tab_legal_record_scope sc on sc.legal_record_id=r.id where r.legal_name_id=p.legal_name_id and sc.supplier_id=b.processor_id)", show=lambda r: r[0]['n'])

    print('\n== B13. Tra ngược mã nhà cung cấp')
    def resolve(supplier_id, their_code, cond=1):
        if not their_code:
            return None
        r = q('select product_id from tab_product_supplier_code where supplier_id=%s and supplier_item_code=%s and stock_condition=%s and status=2', (supplier_id, their_code, cond))
        return r[0]['product_id'] if len(r) == 1 else None
    check('B13-1', resolve(hl, 'A-001') == pid('CHT9001'), 'cặp đã duyệt: đổi được mã bên họ sang mã mình')
    check('B13-2', resolve(hl, 'A-002') is None, 'cặp chờ duyệt: không dùng để đổi mã')
    check('B13-3', resolve(hl, 'A-001-L', 2) == pid('CHT9001'), 'cùng mã mình, tình trạng lỗi mang mã bên họ khác: đổi đúng')

    print('\n== B16. Dữ liệu chưa sạch (quét cả bảng)')
    for label, sql in (
            ('mã chưa có loại mã', 'select count(*) n from tab_product where item_role=0'),
            ('chưa có phân loại (id)', 'select count(*) n from tab_product where item_group_id is null'),
            ('  trong đó cột chữ phân loại có giá trị nhưng không khớp danh mục', "select count(*) n from tab_product where item_group_id is null and item_group<>''"),
            ('chưa có đơn vị tồn', 'select count(*) n from tab_product where stock_unit_id is null'),
            ('đơn vị chưa có nhóm', 'select count(*) n from tab_product p join tab_unit u on u.id=p.stock_unit_id where u.category=0'),
            ('giá trị tính chất mồ côi', 'select count(*) n from tab_attribute_value v left join tab_product p on p.id=v.source_id where v.source_type=1 and p.id is null'),
            ('định mức: nhãn dán thùng có mà không có thùng', 'select count(*) n from tab_bom b where exists (select 1 from tab_bom_line l where l.bom_id=b.id and l.line_role=4) and not exists (select 1 from tab_bom_line l where l.bom_id=b.id and l.line_role=5)'),
            ('định mức thiếu dòng bao bì chứa (vai 1)', 'select count(*) n from tab_bom b where not exists (select 1 from tab_bom_line l where l.bom_id=b.id and l.line_role=1)'),
            ('chai và nắp cùng định mức lệch cổ (cả hai có ghi cổ)', "select count(*) n from tab_bom b join tab_bom_line l1 on l1.bom_id=b.id and l1.line_role=1 join tab_bom_line l2 on l2.bom_id=b.id and l2.line_role=2"
             " join tab_attribute_value v1 on v1.source_type=1 and v1.source_id=l1.component_id and v1.attribute_id=" + str(a['co_chai']) +
             " join tab_attribute_value v2 on v2.source_type=1 and v2.source_id=l2.component_id and v2.attribute_id=" + str(a['co_chai']) + " where v1.value_option_id<>v2.value_option_id")):
        timed(label, sql, show=lambda r: r[0]['n'])

    print('\n== T5b. Kiểm vòng lặp định mức trên toàn bộ dữ liệu')
    timed('đệ quy qua mọi bản chưa hết hiệu lực, tìm mã tự chứa mình', "with recursive t as (select b.product_id root, l.component_id comp, 1 lv from tab_bom b join tab_bom_line l on l.bom_id=b.id where b.status<>4 and l.component_id is not null"
          " union select t.root, l.component_id, t.lv+1 from t join tab_bom b on b.product_id=t.comp and b.status<>4 join tab_bom_line l on l.bom_id=b.id where l.component_id is not null and t.lv<10)"
          " select count(*) n from t where root=comp", show=lambda r: r[0]['n'])

    print('\n== TỔNG KẾT: %d/%d điểm kiểm đạt' % (sum(1 for r in RESULT if r[1]), len(RESULT)))
    for c, ok, text in RESULT:
        if not ok:
            print('  SAI:', c, text)


if __name__ == '__main__':
    run()

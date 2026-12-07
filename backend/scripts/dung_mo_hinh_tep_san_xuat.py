"""Dựng bản đồ cấu trúc các tệp Google Sheets của phòng Sản xuất (bản xuất .xlsx) thành bộ tài liệu .md + một tệp HTML tra cứu.

Chỉ lấy CẤU TRÚC (tệp, sheet, cột, công thức, liên kết giữa các sheet), KHÔNG lấy số liệu trong ô, nên không mang dữ liệu
mẫu hay thông tin cá nhân ra ngoài. Tệp tải về là dữ liệu không tin cậy: chỉ đọc bằng openpyxl, không chạy macro, chạy
script bằng `python -I`.

Cách chạy (mỗi lần phòng gửi bản mới thì chạy lại, đừng sửa tay tệp sinh ra):

    python -I backend/scripts/dung_mo_hinh_tep_san_xuat.py <thư mục nguồn> <thư mục .md> <tệp .html> [<thư mục tài liệu san-xuat>]

Thư mục nguồn có ba thư mục con: `moi2/` (hai Drive QL Giá vốn và QLDL), `moi/` (tệp gốc thư mục FORM DRIVE) và
`cu/` (bản cũ; chỉ lấy các tệp chưa có bản mới).
"""
import collections
import glob
import html
import json
import os
import re
import sys
import unicodedata

import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter

MAX_ROWS = 3000
HEADER_SCAN_ROWS = 25
OLD_KEEP = ['BC SỰ CỐ SX', 'BC VTBB', 'BC ĐP THÀNH PHẨM', 'ĐIỀU PHỒI THÀNH PHẨM', 'CHECKLIST NCC GC MỚI',
            'ĐÁNH GIÁ NGƯNG', 'ĐÁNH GIÁ ĐỊNH KÌ']
# Tên sheet mang tên người: hiển thị bằng nhãn trung tính.
SHEET_ALIAS = {'Nháp Hương': 'Nháp (cá nhân)'}
# Mã tệp Google Sheets được IMPORTRANGE trỏ tới: đổi sang tên tệp (tra bằng Drive). Mã không có ở đây là tệp chưa có quyền xem.
KNOWN_FILE_IDS = {
    '1r2cdUNe-5VK3TLZAGg-tGJr8uvyeE9PopgZiL_InMSs': 'DRIVE ĐẦU VÀO SX 11.09.2026 (chốt)',
    '1-nWdHKbfq07Y11klmAeo4BN5gObEfyCT589M9VQBpFs': 'Bản sao của ĐIỀU PHỐI THÀNH PHẨM (NHÁP)',
    '1Wqh2nukr95Nmi-n8p2-B5tbXfOmSfqAYOMYztjEYq5c': 'PHÁP LÝ SẢN PHẨM (CHUNG) (tệp ngoài thư mục, chưa có bản sao)',
}
GROUPS = [('moi2/Drive QL Giá vốn/', 'Drive QL Giá vốn'), ('moi2/Drive QLDL (mới)/', 'Drive QLDL (mới)'),
          ('moi/', 'Thư mục FORM DRIVE PHÒNG SẢN XUẤT (MỚI)'), ('moi3/', 'Thư mục FORM DRIVE PHÒNG SẢN XUẤT (MỚI)'),
          ('cu/', 'Bản cũ chưa có bản mới')]
# Nguồn phòng đã bỏ hoặc chủ dự án cho bỏ qua (07/12): không đưa vào danh sách cần xin thêm.
DROPPED_SOURCES = [(re.compile(r'^chưa rõ: sheet 1\.'), 'sheet 1.x đã bỏ, chữ chú còn sót'),
                   (re.compile(r'(?i)th[oố]ng k[eê] h[oợ]p [dđ][oồ]ng ncc'), 'bỏ qua theo chủ dự án')]

REF = re.compile(r"(\$?)([A-Z]{1,3})(\$?)(\d+)(?![\d(])")
SHEET_REF = re.compile(r"'((?:[^']|'')+)'!|([\w.]+)!")
DUMMY = re.compile(r'__xludf\.DUMMYFUNCTION\("(.*?)"\)\s*,', re.S)
URL_ID = re.compile(r'https://docs\.google\.com/spreadsheets/d/([A-Za-z0-9_-]{20,})[^"\s)]*')
CUE_IN_LABEL = re.compile(r'(?i)(lấy\s+từ|nhận\s+từ|chạy\s+từ|copy\s+từ|chép\s+từ|nhận thông tin 100)')
DECLARED_CALC = re.compile(r'(?i)(chạy\s*(công thức|auto|tự động)|công thức chạy|tự tính|^\s*CT\s*$)')
CONST = re.compile(r'(?<![\w.$])(\d+\.\d+|\d{2,})(?![\w.])')


def nfc(s):
    return unicodedata.normalize('NFC', s)


def ascii_slug(s):
    s = nfc(s).replace('đ', 'd').replace('Đ', 'D')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


# Che tên người: danh xưng + tên viết hoa, và các tên đã gặp trong nguồn (so khớp đúng hoa thường, trọn từ).
HONORIFIC = re.compile(r'\b(Chị|Anh|Cô|Chú|Bác|Ms\.?|Mr\.?|Mrs\.?)\s+[A-ZĐÀ-Ỹ][\wÀ-ỹ]*(\s+[A-ZĐÀ-Ỹ][\wÀ-ỹ]*)?')
KNOWN_PEOPLE = re.compile(r'\b(Loan|Ngân|Trinh|Mạnh Đan|Julia Kel|Julia|King Elong|Hương)\b')
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')
PHONE = re.compile(r'(?<!\d)0\d{9}(?!\d)')


def mask(s):
    s = HONORIFIC.sub('(người)', nfc(str(s)))
    s = KNOWN_PEOPLE.sub('(người)', s)
    s = EMAIL.sub('(email)', s)
    return PHONE.sub('(số điện thoại)', s)


def clean(v, limit=80):
    return mask(' '.join(str(v).split()))[:limit]


def file_label(fid):
    return KNOWN_FILE_IDS.get(fid, 'tệp ngoài chưa có quyền xem, mã ...' + fid[-6:])


def unwrap(formula):
    """Bóc hàm riêng của Google Sheets khỏi vỏ __xludf.DUMMYFUNCTION và thay đường dẫn tệp bằng tên tệp."""
    m = DUMMY.search(formula)
    if m:
        formula = '=' + m.group(1).replace('""', '"')
    return mask(URL_ID.sub(lambda u: '[tệp: ' + file_label(u.group(1)) + ']', formula))


def relative(formula, row, col):
    def rep(m):
        c = column_index_from_string(m.group(2))
        r = int(m.group(4))
        cs = m.group(2) if m.group(1) else 'C[%+d]' % (c - col)
        rs = m.group(4) if m.group(3) else 'R[%+d]' % (r - row)
        return cs + rs
    return REF.sub(rep, formula)


def is_label(v):
    return isinstance(v, str) and not v.startswith('=') and 0 < len(v.strip()) <= 80


def pick_files(root):
    files = sorted(glob.glob(root + '/moi2/*/*.xlsx')) + sorted(glob.glob(root + '/moi/*.xlsx'))
    files += sorted(glob.glob(root + '/moi3/*.xlsx'))
    files += [f for f in sorted(glob.glob(root + '/cu/*/*.xlsx'))
              if any(nfc(k) in nfc(os.path.basename(f)) for k in OLD_KEEP)]
    return files


def read_sheet(ws):
    cells = {}
    for r_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if r_idx > MAX_ROWS:
            break
        for c_idx, v in enumerate(row, start=1):
            if v is not None and v != '':
                cells[(r_idx, c_idx)] = v
    return cells


def model_sheet(ws, sheet_names):
    cells = read_sheet(ws)
    n_rows = len({r for r, _ in cells})
    title = ''
    for r in range(1, 4):
        texts = [clean(cells[(r, c)], 160) for c in range(1, 30) if is_label(cells.get((r, c))) or
                 (isinstance(cells.get((r, c)), str) and not str(cells.get((r, c))).startswith('='))]
        if texts:
            title = ' · '.join(texts)[:240]
            break
    # Dòng tiêu đề cột: dòng có nhiều ô chữ ngắn nhất trong 25 dòng đầu.
    score = {r: sum(1 for c in range(1, 200) if is_label(cells.get((r, c)))) for r in range(1, HEADER_SCAN_ROWS + 1)}
    header_row = max(score, key=lambda r: (score[r], -r)) if score and max(score.values()) >= 3 else 0
    # Dòng tiêu đề phụ chỉ nhận khi nó lấp các ô trống của dòng tiêu đề (tiêu đề gộp ô); nếu không, đó là dòng dữ liệu.
    sub_row = 0
    if header_row:
        fills = sum(1 for c in range(1, 200)
                    if is_label(cells.get((header_row + 1, c))) and not is_label(cells.get((header_row, c))))
        overlaps = sum(1 for c in range(1, 200)
                       if is_label(cells.get((header_row + 1, c))) and is_label(cells.get((header_row, c))))
        if fills >= 2 and fills >= overlaps:
            sub_row = header_row + 1
    data_start = (sub_row or header_row) + 1 if header_row else 1

    max_col = max([c for _, c in cells] or [0])
    columns = []
    group = ''
    for c in range(1, max_col + 1):
        if header_row and header_row > 1:
            g = cells.get((header_row - 1, c))
            if is_label(g):
                group = clean(g, 50)
        name_parts = []
        if header_row:
            h = cells.get((header_row, c))
            if is_label(h):
                name_parts.append(clean(h))
            if sub_row:
                s = cells.get((sub_row, c))
                if is_label(s):
                    name_parts.append(clean(s))
        patterns = collections.OrderedDict()
        for r in range(data_start, MAX_ROWS + 1):
            v = cells.get((r, c))
            if isinstance(v, str) and v.startswith('='):
                f = unwrap(v)
                key = relative(f, r, c)
                p = patterns.setdefault(key, {'raw': f, 'first': r, 'count': 0})
                p['count'] += 1
        if not name_parts and not patterns:
            continue
        name = ' / '.join(name_parts) if name_parts else '(không tên)'
        if group and name_parts and group not in name_parts:
            full = group + ' > ' + name
        else:
            full = name
        refs = set()
        consts = set()
        for p in patterns.values():
            if p['raw'].lower().startswith('=row('):
                continue
            for m in SHEET_REF.finditer(p['raw']):
                ref = (m.group(1) or m.group(2) or '').replace("''", "'").strip()
                if ref and ref != ws.title:
                    refs.add(ref)
            for m in CONST.finditer(re.sub(r'"[^"]*"', '', p['raw'])):
                consts.add(m.group(1))
        formulas = [p for p in patterns.values() if not p['raw'].lower().startswith('=row(')]
        formulas.sort(key=lambda p: -p['count'])
        declared = any(isinstance(v, str) and not v.startswith('=') and DECLARED_CALC.search(v)
                       for (r, cc), v in cells.items() if cc == c)
        if formulas:
            kind = 'tính'
        elif CUE_IN_LABEL.search(full):
            kind = 'lấy từ nơi khác'
        elif declared:
            kind = 'ghi là tính, chưa có công thức'
        else:
            kind = 'nhập'
        columns.append({
            'col': get_column_letter(c), 'name': full,
            'kind': kind,
            'formula': formulas[0]['raw'][:500] if formulas else '',
            'formula_cells': sum(p['count'] for p in formulas),
            'other_patterns': max(0, len(formulas) - 1),
            'refs': sorted(refs), 'consts': sorted(consts, key=lambda x: float(x))[:8],
        })
    # Công thức ở vùng trên dòng tiêu đề (ô tổng, ô tham số) cũng ghi lại.
    top_formulas = []
    for (r, c), v in sorted(cells.items()):
        if r < data_start and isinstance(v, str) and v.startswith('=') and not v.lower().startswith('=row('):
            top_formulas.append({'cell': get_column_letter(c) + str(r), 'formula': unwrap(v)[:300]})
    sheet_refs = set()
    for col in columns:
        sheet_refs.update(col['refs'])
    for t in top_formulas:
        for m in SHEET_REF.finditer(t['formula']):
            ref = (m.group(1) or m.group(2) or '').replace("''", "'").strip()
            if ref and ref != ws.title:
                sheet_refs.add(ref)
    ext = sorted({m.group(1) for col in columns for m in re.finditer(r'\[tệp: ([^\]]+)\]', col['formula'])})
    is_toc = fold(ws.title) in ('muc luc', 'danh muc sheet')
    cue_texts = []
    toc_rows = []
    if is_toc:
        # Sheet Mục lục: mỗi dòng là tên một sheet kèm mô tả; gán mô tả về đúng sheet ở bước dựng liên kết.
        by_row = collections.defaultdict(list)
        for (r, c), v in sorted(cells.items()):
            if isinstance(v, str) and not v.startswith('='):
                by_row[r].append(clean(v, 300))
        toc_rows = [v for _, v in sorted(by_row.items()) if len(v) >= 2][:200]
    else:
        for v in cells.values():
            if isinstance(v, str) and not v.startswith('=') and CUE.search(v) and len(cue_texts) < 60:
                t = clean(v, 220)
                if t not in cue_texts:
                    cue_texts.append(t)
    keys = sorted({k for k in (key_of(c['name'].split(' > ')[-1].split(' / ')[0]) for c in columns) if k})
    return {
        'toc_rows': toc_rows,
        'name': SHEET_ALIAS.get(ws.title, ws.title), 'raw_name': ws.title, 'rows': n_rows, 'title': title,
        'header_row': header_row, 'columns': columns, 'top_formulas': top_formulas[:40],
        'refs_local': sorted(r for r in sheet_refs if r in sheet_names),
        'refs_other': sorted(r for r in sheet_refs if r not in sheet_names), 'refs_files': ext,
        'cue_texts': cue_texts, 'keys': keys, 'purpose': '', 'step_type': '', 'steps': [], 'links': [],
    }


# Chữ chú cho biết dữ liệu đi từ đâu tới đâu.
CUE = re.compile(r'(?i)(lấy\s+(từ|dữ liệu|thông tin)|nhận\s+(từ|thông tin|dữ liệu)|chạy\s+(từ|dữ liệu)|copy|chép\s+từ|'
                 r'chuyển\s+(sang|qua|về)|đẩy\s+(sang|qua|về)|gửi\s+(sang|qua|về)|nguồn\s*:|→\s*drive|từ\s+sheet|sang\s+sheet|'
                 r'liên kết|importrange)')
CUE_OUT = re.compile(r'(?i)(chuyển|đẩy|gửi)\s+(sang|qua|về)|sang\s+sheet|→')
KEY_WORDS = re.compile(r'^(ma|so don|so hd|so hop dong|so lo|lsx|so lsx|dmh|so dmh|so chung tu|so hoa don|so phieu)\b')
GENERIC_KEYS = {'ma', 'stt', 'so', 'ma so'}
GENERIC_SHEETS = {'muc luc', 'danh muc', 'tong hop', 'dashboard', 'huong dan', 'huong dan su dung', 'data', 'cau hinh',
                  'quy tac', 'sheet1', 'trang tinh1', 'bao cao', 'nhap', 'mau'}


def fold(s):
    return ' '.join(ascii_slug(s).split('-'))


def key_of(name):
    k = fold(name)
    if KEY_WORDS.search(k) and k not in GENERIC_KEYS and len(k) <= 40:
        return k
    return ''


class SheetIndex:
    """Tra tên sheet / tên tệp xuất hiện trong một đoạn chữ."""

    def __init__(self, model):
        self.model = model
        self.sheets = [(f, i, fold(s['raw_name'])) for f in model for i, s in enumerate(f['sheets'])]
        self.files = [(f, fold(re.sub(r'^\d+\.\s*', '', f['name']))) for f in model]

    def file_by_number(self, group, number):
        for f in self.model:
            if f['group'] == group and re.match(r'^%s\.\s' % number, f['name']):
                return f
        return None

    def find(self, text, here=None, allow_files=True):
        """Trả danh sách đích (tệp, chỉ số sheet hoặc None) nhắc tới trong đoạn chữ."""
        t = fold(text)
        found = []
        for m in re.finditer(r'sheet\s+(\d+(?:\s\d+)*)\b', t):
            prefix = m.group(1)
            if here:
                for i, s in enumerate(here['sheets']):
                    if fold(s['raw_name']).startswith(prefix + ' ') or fold(s['raw_name']) == prefix:
                        found.append((here, i))
                        break
        if here:
            for m in re.finditer(r'drive\s+(\d)\b', t):
                f = self.file_by_number(here['group'], m.group(1))
                if f and f is not here:
                    found.append((f, None))
        best = None
        for f, i, n in self.sheets:
            if n in GENERIC_SHEETS:
                continue
            # Cùng tệp: tên từ 6 ký tự; khác tệp: tên phải đủ riêng (từ 14 ký tự) để khỏi khớp nhầm.
            if len(n) < (6 if f is here else 14):
                continue
            if (' ' + n + ' ') in (' ' + t + ' '):
                score = (f is here, len(n))
                if best is None or score > best[0]:
                    best = (score, f, i)
        if best:
            found.append((best[1], best[2]))
        if allow_files:
            for f, n in self.files:
                if len(n) >= 10 and n in t and f is not here:
                    # Đã nêu tên tệp thì tìm tiếp tên sheet của tệp đó (cho phép tên ngắn như Data TP).
                    rest = t.split(n, 1)[1]
                    hit = None
                    for i, s in enumerate(f['sheets']):
                        sn = fold(s['raw_name'])
                        if len(sn) >= 4 and sn not in GENERIC_SHEETS and (' ' + sn + ' ') in (' ' + rest + ' '):
                            if hit is None or len(sn) > len(fold(f['sheets'][hit]['raw_name'])):
                                hit = i
                    found.append((f, hit))
        out = []
        for x in found:
            if x not in out:
                out.append(x)
        return out


def add_link(src, dst, kind, basis):
    """src, dst: (tệp, chỉ số sheet hoặc None) hoặc chuỗi tên nguồn ngoài. Ghi vào sheet đích (nhận) và sheet nguồn (cấp)."""
    link = {'src': src, 'dst': dst, 'type': kind, 'basis': basis[:200]}
    for end in (src, dst):
        if isinstance(end, tuple) and end[1] is not None:
            lst = end[0]['sheets'][end[1]]['links']
            if not any(l['src'] == src and l['dst'] == dst and l['type'] == kind for l in lst):
                lst.append(link)
    return link


def build_links(model, root):
    idx = SheetIndex(model)
    all_links = []
    by_name = {f['name']: f for f in model}
    # 1. Công thức: sheet trỏ tới sheet khác (chắc chắn).
    for f in model:
        names = {s['raw_name']: i for i, s in enumerate(f['sheets'])}
        for i, s in enumerate(f['sheets']):
            for r in s['refs_local']:
                raw = next((k for k in names if SHEET_ALIAS.get(k, k) == r), r)
                if raw in names:
                    all_links.append(add_link((f, names[raw]), (f, i), 'công thức', 'công thức trỏ sang sheet này'))
            for label in s['refs_files']:
                target = next((g for n, g in by_name.items() if fold(n) in fold(label)), None)
                all_links.append(add_link((target, None) if target else label, (f, i), 'công thức',
                                          'IMPORTRANGE từ tệp khác'))
    # 2. Hướng dẫn của hai Drive: bước B1..B14 và bảng mô tả từng sheet.
    steps = []
    for f in model:
        if not re.match(r'^0\.\s', f['name']):
            continue
        wb = openpyxl.load_workbook(os.path.join(root, f['source']), read_only=True, data_only=True)
        for ws in wb.worksheets:
            rows = [[clean(v, 400) if v is not None else '' for v in r] for r in ws.iter_rows(values_only=True)]
            if 'quy trình' in ws.title.lower():
                for r in rows:
                    if r and re.match(r'^B\d+$', r[0] or '') and len(r) >= 6:
                        m = re.search(r'Drive\s*(\d)', r[2] or '')
                        target = idx.file_by_number(f['group'], m.group(1)) if m else None
                        matched = []
                        if target:
                            for piece in re.split(r'[,/·→]|\s-\s', re.sub(r'Drive\s*\d\s*:', ',', r[3] or '')):
                                p = fold(piece.replace('★', ''))
                                if len(p) < 3:
                                    continue
                                for i, s in enumerate(target['sheets']):
                                    n = fold(s['raw_name'])
                                    if n and (p == n or (len(p) >= 5 and p in n) or (len(n) >= 5 and n in p)):
                                        if i not in matched:
                                            matched.append(i)
                                        break
                            for i in matched:
                                target['sheets'][i]['steps'].append('%s %s' % (r[0], r[1]))
                        outs = []
                        for dm in re.finditer(r'Drive\s*((?:\d\s*,\s*)*\d)', r[5] or ''):
                            for d in re.findall(r'\d', dm.group(1)):
                                g = idx.file_by_number(f['group'], d)
                                if g and target and g is not target:
                                    all_links.append(add_link((target, None), (g, None), 'hướng dẫn',
                                                              '%s: %s' % (r[0], r[5])))
                                    outs.append(g['name'])
                        steps.append({'group': f['group'], 'step': r[0], 'work': r[1], 'file': target,
                                      'sheets': matched, 'how': r[4], 'result': r[5], 'outs': outs})
            if 'chi tiết sheet' in ws.title.lower():
                current = None
                for r in rows:
                    head = re.match(r'^(\d)\.\s+(.+?)\s*\(\d+\s*sheet\)', r[0] or '') if r else None
                    if head:
                        current = idx.file_by_number(f['group'], head.group(1))
                        continue
                    if current and r and re.match(r'^\d+(\.0)?$', r[0] or '') and len(r) >= 5 and r[1]:
                        p = fold(r[1])
                        for i, s in enumerate(current['sheets']):
                            n = fold(s['raw_name'])
                            if n == p or (len(p) >= 6 and (p in n or n in p)):
                                s['purpose'] = r[4]
                                s['step_type'] = ' · '.join(x for x in (r[2], r[3]) if x and x != '–')
                                src = re.search(r'Nguồn\s*:\s*(.+)$', r[4] or '')
                                if src:
                                    hits = idx.find(src.group(1), here=None)
                                    if hits:
                                        for h in hits[:2]:
                                            all_links.append(add_link(h, (current, i), 'hướng dẫn', r[4]))
                                    else:
                                        all_links.append(add_link('ngoài: ' + src.group(1).strip()[:80], (current, i),
                                                                  'hướng dẫn', r[4]))
                                break
    # 3. Chữ chú trong sheet: "lấy từ sheet 1.2.1", "chuyển sang Drive 4"... Sheet Mục lục: mô tả gán về sheet được tả.
    for f in model:
        if re.match(r'^0\.\s', f['name']):
            continue
        names = [(i, fold(s['raw_name'])) for i, s in enumerate(f['sheets'])]
        for s in f['sheets']:
            for row in s.get('toc_rows', []):
                target = None
                for cell in row:
                    c = fold(cell)
                    hit = next((i for i, n in names if n and (c == n or (len(n) >= 4 and c.startswith(n + ' ')))), None)
                    if hit is not None:
                        target = hit
                        break
                if target is None:
                    continue
                desc = max((x for x in row if fold(x) != names[target][1]), key=len, default='')
                if len(desc) < 15:
                    continue
                ts = f['sheets'][target]
                if not ts['purpose']:
                    ts['purpose'] = desc + ' (theo Mục lục)'
                if CUE.search(desc):
                    ts['cue_texts'].append('Mục lục: ' + desc)
        for i, s in enumerate(f['sheets']):
            for t in s['cue_texts']:
                hits = idx.find(t, here=f)
                if not hits and not CUE_OUT.search(t):
                    m = re.search(r'(?i)sheet\s+["\']?([\d.]+[^,;|"\']{0,40})', t)
                    if m:
                        all_links.append(add_link('chưa rõ: sheet ' + m.group(1).strip(), (f, i), 'chữ chú', t))
                for h in hits:
                    if h == (f, i) or (h[0] is f and h[1] is None):
                        continue
                    if CUE_OUT.search(t):
                        all_links.append(add_link((f, i), h, 'chữ chú', t))
                    else:
                        all_links.append(add_link(h, (f, i), 'chữ chú', t))
    # 4. Đoán theo cột khóa chung (mã đơn, mã BTP, số HĐ...): khóa càng hiếm càng nặng ký.
    df = collections.Counter(k for f in model for s in f['sheets'] for k in set(s['keys']))
    import math
    entries = [(f, i, set(s['keys'])) for f in model for i, s in enumerate(f['sheets']) if len(s['keys']) >= 2]
    for a in range(len(entries)):
        fa, ia, ka = entries[a]
        cands = []
        for b in range(len(entries)):
            if a == b:
                continue
            fb, ib, kb = entries[b]
            shared = ka & kb
            if len(shared) >= 2:
                score = sum(1 / math.log(1 + df[k]) for k in shared)
                cands.append((score, fb, ib, shared))
        cands.sort(key=lambda x: -x[0])
        for score, fb, ib, shared in cands[:3]:
            if score < 1.2:
                continue
            already = any(isinstance(l['src'], tuple) and isinstance(l['dst'], tuple) and
                          {(id(l['src'][0]), l['src'][1]), (id(l['dst'][0]), l['dst'][1])} ==
                          {(id(fa), ia), (id(fb), ib)} for l in fa['sheets'][ia]['links'])
            if not already and (id(fb), ib) > (id(fa), ia):
                all_links.append(add_link((fa, ia), (fb, ib), 'đoán',
                                          'cùng cột khóa: ' + ', '.join(sorted(shared)[:5])))
    return all_links, steps


def end_label(end):
    if isinstance(end, str):
        return end
    f, i = end
    if f is None:
        return '?'
    return f['name'] if i is None else f['name'] + ' › ' + f['sheets'][i]['name']


def end_link(end, from_file=None):
    if isinstance(end, str) or end[0] is None:
        return md_escape(end_label(end))
    f, i = end
    target = f['slug'] + '.md' + ('#' + anchor(f, i) if i is not None else '')
    if from_file is f and i is not None:
        target = '#' + anchor(f, i)
    return '[%s](%s)' % (md_escape(end_label(end)), target)


def build_model(root):
    model = []
    for idx, path in enumerate(pick_files(root), start=1):
        rel = os.path.relpath(path, root).replace(os.sep, '/')
        group = next((g for prefix, g in GROUPS if rel.startswith(prefix)), 'Khác')
        wb = openpyxl.load_workbook(path, read_only=True, data_only=False)
        names = set(wb.sheetnames)
        sheets = [model_sheet(ws, names) for ws in wb.worksheets]
        base = os.path.splitext(os.path.basename(path))[0]
        model.append({'id': '%02d' % idx, 'group': group, 'name': base, 'source': rel,
                      'slug': '%02d-%s' % (idx, ascii_slug(base)[:60]), 'sheets': sheets})
        print('doc', rel, len(sheets), 'sheet', file=sys.stderr)
    # Chiều ngược: sheet này cấp dữ liệu cho sheet nào (trong cùng tệp).
    for f in model:
        feeds = collections.defaultdict(set)
        for s in f['sheets']:
            for r in s['refs_local']:
                feeds[r].add(s['raw_name'])
        for s in f['sheets']:
            s['feeds'] = sorted(SHEET_ALIAS.get(x, x) for x in feeds.get(s['raw_name'], ()))
            s['refs_local'] = [SHEET_ALIAS.get(x, x) for x in s['refs_local']]
    return deep_mask(model)


def deep_mask(obj, key=''):
    if isinstance(obj, dict):
        return {k: deep_mask(v, k) for k, v in obj.items()}
    if isinstance(obj, list):
        return [deep_mask(v, key) for v in obj]
    if isinstance(obj, str) and key not in ('source', 'slug', 'raw_name', 'id'):
        return mask(obj)
    return obj


def doc_mentions(model, doc_dir):
    if not doc_dir:
        return
    docs = {}
    for p in sorted(glob.glob(doc_dir + '/chuc-nang/1[0-9]-*.md')):
        docs[os.path.basename(p)] = ('../../chuc-nang/' + os.path.basename(p), nfc(open(p, encoding='utf-8').read()).lower())
    for f in model:
        for s in f['sheets']:
            key = ' '.join(nfc(s['raw_name']).split()).lower()
            s['docs'] = [(n, link) for n, (link, text) in docs.items() if len(key) >= 4 and key in ' '.join(text.split())]


def anchor(f, i):
    return 'f%s-s%d' % (f['id'], i)


def md_escape(s):
    return str(s).replace('|', '\\|').replace('\n', ' ')


def serialize(model, links, steps):
    """Gắn liên kết vào từng sheet / tệp ở dạng dễ in: nhận từ, cấp cho, liên quan (đoán)."""
    def ref(end):
        if isinstance(end, str) or end[0] is None:
            return {'label': end_label(end), 'f': '', 's': -1}
        return {'label': end_label(end), 'f': end[0]['id'], 's': -1 if end[1] is None else end[1]}

    for f in model:
        f['in'], f['out'] = [], []
        for s in f['sheets']:
            s['in'], s['out'], s['near'] = [], [], []
    seen = set()
    for l in links:
        key = (end_label(l['src']), end_label(l['dst']), l['type'])
        if key in seen:
            continue
        seen.add(key)
        src, dst = l['src'], l['dst']
        if l['type'] == 'đoán':
            for a, b in ((src, dst), (dst, src)):
                a[0]['sheets'][a[1]]['near'].append(dict(ref(b), type='đoán', basis=l['basis']))
            continue
        for end, side, other in ((dst, 'in', src), (src, 'out', dst)):
            if isinstance(end, tuple) and end[0] is not None:
                holder = end[0] if end[1] is None else end[0]['sheets'][end[1]]
                holder[side].append(dict(ref(other), type=l['type'], basis=l['basis']))
    out_steps = []
    for st in steps:
        f = st['file']
        out_steps.append({'group': st['group'], 'step': st['step'], 'work': st['work'], 'how': st['how'],
                          'result': st['result'], 'f': f['id'] if f else '', 'file': f['name'] if f else '',
                          'sheets': [{'s': i, 'name': f['sheets'][i]['name']} for i in st['sheets']] if f else []})
    return out_steps


TYPE_NOTE = {'công thức': 'chắc chắn', 'hướng dẫn': 'theo tệp hướng dẫn', 'chữ chú': 'theo chữ chú trong sheet',
             'đoán': 'đoán theo cột khóa chung'}


def link_md(item, here):
    if item['f']:
        f = next(x for x in MODEL_REF if x['id'] == item['f'])
        target = ('#' + anchor(f, item['s'])) if (f is here and item['s'] >= 0) else (
            f['slug'] + '.md' + ('#' + anchor(f, item['s']) if item['s'] >= 0 else ''))
        text = '[%s](%s)' % (md_escape(item['label']), target)
    else:
        text = md_escape(item['label'])
    return '%s *(%s)*' % (text, TYPE_NOTE.get(item['type'], item['type']))


MODEL_REF = []


def write_md(model, steps, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    # Dọn tệp sheet của lần dựng trước (số thứ tự đổi khi thêm tệp nguồn), giữ tệp khác trong thư mục.
    for name in os.listdir(out_dir):
        if re.match(r'^\d\d-.+\.md$', name):
            os.remove(os.path.join(out_dir, name))
    MODEL_REF[:] = model
    total_sheets = sum(len(f['sheets']) for f in model)
    total_cols = sum(len(s['columns']) for f in model for s in f['sheets'])
    total_calc = sum(1 for f in model for s in f['sheets'] for c in s['columns'] if c['kind'] == 'tính')
    n_links = collections.Counter(x['type'] for f in model for s in f['sheets'] for x in s['in'] + s['near'])
    lines = [
        '# Bản đồ các tệp của phòng Sản xuất', '',
        '| | |', '|---|---|', '| Bản | dựng bằng máy |', '| Người phụ trách | chưa giao |', '| Trạng thái | Nháp |',
        '| CR liên quan | — |', '',
        '**Tệp sinh bằng máy, đừng sửa tay.** Dựng bằng `backend/scripts/dung_mo_hinh_tep_san_xuat.py` từ bản xuất .xlsx '
        'của các tệp Google Sheets phòng Sản xuất. Chỉ ghi cấu trúc (tệp, sheet, cột, công thức, liên kết), không ghi số liệu; '
        'tên người đã được che. Bản tra cứu dạng cây có ô tìm kiếm: tệp `tra-cuu.html` dựng cùng lúc (không nằm trong repo).',
        '',
        'Quy mô: %d tệp, %d sheet, %d cột (%d cột tính bằng công thức). Liên kết giữa các sheet: %d theo công thức, '
        '%d theo tệp hướng dẫn, %d theo chữ chú, %d đoán theo cột khóa chung.' % (
            len(model), total_sheets, total_cols, total_calc, n_links['công thức'], n_links['hướng dẫn'],
            n_links['chữ chú'], n_links['đoán'] // 2),
        '',
        '## Cách đọc', '',
        '- Bấm từng dòng để mở như cây thư mục: nhóm Drive, tệp, sheet. Mỗi sheet ở trang của tệp có: mục đích, bước làm việc, '
        '**nhận dữ liệu từ**, **cấp dữ liệu cho**, **liên quan (đoán)**, bảng cột.',
        '- Độ tin của liên kết: *chắc chắn* (công thức trỏ sang) > *theo tệp hướng dẫn* > *theo chữ chú trong sheet* > '
        '*đoán theo cột khóa chung* (hai sheet có chung các cột mã như mã đơn, mã BTP; chỉ là gợi ý để hỏi lại).',
        '- Cột **nhập** là người gõ; **lấy từ nơi khác** là cột có chữ chú *Lấy từ / Nhận từ* (chép từ sheet khác, '
        'không gõ tay); **tính** là công thức (ghi công thức ô đầu, ô dưới kéo theo); **ghi là tính, chưa có '
        'công thức** là sheet có chữ chú *Chạy công thức* / *CT* nhưng bản xuất chỉ có số gõ tay. *Hằng số* là số viết cứng '
        'trong công thức (vd 1.05), thường là quy ước cần hỏi phòng.',
        '- Tra theo tên cột: [`chi-muc-cot.md`](chi-muc-cot.md).',
        '', '## Cây danh mục', '',
    ]
    groups = []
    for f in model:
        if f['group'] not in groups:
            groups.append(f['group'])
    for g in groups:
        files = [f for f in model if f['group'] == g]
        lines += ['<details><summary><b>%s</b> (%d tệp)</summary>' % (html.escape(g), len(files)), '']
        for f in files:
            lines += ['<blockquote><details><summary>%s (%d sheet)</summary>' % (html.escape(f['name']), len(f['sheets'])), '']
            lines.append('- [Mở trang của tệp](%s.md)' % f['slug'])
            for i, s in enumerate(f['sheets']):
                bits = []
                if s['steps']:
                    bits.append(', '.join(x.split(' ')[0] for x in s['steps']))
                if s['purpose']:
                    bits.append(s['purpose'][:90])
                lines.append('- [%s](%s.md#%s)%s' % (md_escape(s['name']), f['slug'], anchor(f, i),
                                                    (' — ' + md_escape(' · '.join(bits))) if bits else ''))
            lines += ['', '</details></blockquote>', '']
        lines += ['</details>', '']
    lines += ['## Bước làm việc theo tệp hướng dẫn', '']
    for g in groups:
        st = [x for x in steps if x['group'] == g]
        if not st:
            continue
        lines += ['<details><summary><b>%s</b> (%d bước)</summary>' % (html.escape(g), len(st)), '',
                  '| Bước | Việc | Tệp | Sheet | Kết quả / chuyển tiếp |', '|---|---|---|---|---|']
        for x in st:
            f = next((m for m in model if m['id'] == x['f']), None)
            sheets = ', '.join('[%s](%s.md#%s)' % (md_escape(y['name']), f['slug'], anchor(f, y['s']))
                               for y in x['sheets']) if f else ''
            lines.append('| %s | %s | %s | %s | %s |' % (x['step'], md_escape(x['work']),
                                                        ('[%s](%s.md)' % (md_escape(f['name']), f['slug'])) if f else '',
                                                        sheets, md_escape(x['result'])))
        lines += ['', '</details>', '']
    pending = [(f, i, s) for f in model for i, s in enumerate(f['sheets'])
               if any(c['kind'].startswith('ghi là') for c in s['columns'])]
    if pending:
        lines += ['## Sheet có cột ghi là tính nhưng chưa có công thức', '',
                  'Các sheet này đang là bản phác: số gõ tay, chữ chú nói là công thức. Cần phòng cho công thức thật.', '']
        for f, i, s in pending:
            cols = [c['col'] + ' ' + c['name'] for c in s['columns'] if c['kind'].startswith('ghi là')]
            lines.append('- [%s · %s](%s.md#%s): %s' % (md_escape(f['name']), md_escape(s['name']), f['slug'],
                                                        anchor(f, i), md_escape(', '.join(cols)[:300])))
    ext = collections.Counter(x['label'] for f in model for s in f['sheets'] for x in s['in'] if not x['f'])
    dropped = collections.Counter()
    for label in list(ext):
        note = next((n for rx, n in DROPPED_SOURCES if rx.search(label)), None)
        if note:
            dropped[label + ' (' + note + ')'] += ext.pop(label)
    if dropped:
        lines += ['', '## Chữ chú trỏ tới nguồn đã bỏ', '',
                  'Không cần xin thêm; các dòng chú này đã cũ, khi phòng sửa sheet nên xóa đi:', '']
        for label, n in dropped.most_common():
            lines.append('- %s (%d sheet)' % (md_escape(label), n))
    if ext:
        lines += ['', '## Nguồn ngoài chưa có trong bộ tệp', '',
                  'Sheet nhận dữ liệu từ những tệp dưới đây nhưng bộ tệp đang có không chứa chúng (cần xin thêm):', '']
        for label, n in ext.most_common():
            lines.append('- %s (%d sheet nhận)' % (md_escape(label), n))
    open(os.path.join(out_dir, 'README.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')

    for f in model:
        out = ['# %s' % f['name'], '', 'Nhóm: %s. Nguồn: `%s`. [Về cây danh mục](README.md)' % (f['group'], f['source']), '']
        if f['in'] or f['out']:
            out += ['Cả tệp: ' + '; '.join(['nhận từ ' + link_md(x, f) for x in f['in']] +
                                            ['chuyển cho ' + link_md(x, f) for x in f['out']]), '']
        out += ['## Mục lục', '']
        for i, s in enumerate(f['sheets']):
            out.append('- [%s](#%s)' % (md_escape(s['name']), anchor(f, i)))
        for i, s in enumerate(f['sheets']):
            out += ['', '<a id="%s"></a>' % anchor(f, i), '', '## %s' % md_escape(s['name']), '']
            if s['purpose']:
                out.append('- **Mục đích (theo hướng dẫn):** %s' % md_escape(s['purpose']))
            if s['step_type']:
                out.append('- **Bước · loại nghiệp vụ:** %s' % md_escape(s['step_type']))
            if s['steps']:
                out.append('- **Bước làm việc:** %s' % md_escape('; '.join(s['steps'])))
            if s['title']:
                out.append('- **Dòng đầu sheet:** *%s*' % md_escape(s['title']))
            out.append('- **Quy mô:** %d dòng có chữ; dòng tiêu đề cột: %s.' % (s['rows'], s['header_row'] or 'không rõ'))
            for label, key in (('Nhận dữ liệu từ', 'in'), ('Cấp dữ liệu cho', 'out'), ('Liên quan (đoán)', 'near')):
                if s[key]:
                    out.append('- **%s:**' % label)
                    for x in s[key][:15]:
                        out.append('  - %s — %s' % (link_md(x, f), md_escape(x['basis'][:140])))
            if s['refs_other']:
                out.append('- **Tham chiếu khác** (vùng đặt tên hoặc sheet không có trong tệp): ' +
                           ', '.join(md_escape(x) for x in s['refs_other'][:15]))
            if s.get('docs'):
                out.append('- **Tài liệu chức năng có nhắc:** ' + ', '.join('[%s](%s)' % d for d in s['docs']))
            if s['columns']:
                out += ['', '| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |', '|---|---|---|---|---|']
                for c in s['columns']:
                    formula = '`%s`' % c['formula'].replace('`', "'").replace('|', '\\|') if c['formula'] else ''
                    if c['other_patterns']:
                        formula += ' (+%d mẫu khác)' % c['other_patterns']
                    out.append('| %s | %s | %s | %s | %s |' % (c['col'], md_escape(c['name']), c['kind'], formula,
                                                              ', '.join(c['consts'])))
            if s['top_formulas']:
                out += ['', 'Ô tính phía trên bảng (tổng, tham số):', '']
                for t in s['top_formulas'][:20]:
                    out.append('- `%s`: `%s`' % (t['cell'], t['formula'].replace('`', "'").replace('|', '\\|')))
        open(os.path.join(out_dir, f['slug'] + '.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')

    index = collections.defaultdict(list)
    for f in model:
        for i, s in enumerate(f['sheets']):
            for c in s['columns']:
                leaf = c['name'].split(' > ')[-1]
                if leaf == '(không tên)':
                    continue
                index[leaf].append('[%s · %s](%s.md#%s)' % (md_escape(f['name'][:30]), md_escape(s['name'][:30]),
                                                              f['slug'], anchor(f, i)))
    out = ['# Chỉ mục tên cột', '', 'Mọi tên cột của mọi sheet, xếp theo vần; mỗi tên kèm chỗ xuất hiện. '
           '[Về cây danh mục](README.md)', '']
    letter = None
    for name in sorted(index, key=lambda n: ascii_slug(n) or n):
        first = (ascii_slug(name)[:1] or '#').upper()
        if first != letter:
            letter = first
            out += ['', '## ' + letter, '']
        places = sorted(set(index[name]))
        out.append('- **%s**: %s' % (md_escape(name), ' · '.join(places[:12]) + (' ...' if len(places) > 12 else '')))
    open(os.path.join(out_dir, 'chi-muc-cot.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')


HTML_TEMPLATE = r"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<title>Bản đồ tệp phòng Sản xuất</title><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{font:14px/1.5 Segoe UI,system-ui,Arial,sans-serif;margin:0;color:#1d2733;background:#fff}
header{position:sticky;top:0;background:#1a4d6b;color:#fff;padding:10px 16px;z-index:2;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
header input{flex:1;min-width:260px;max-width:640px;font-size:15px;padding:6px 10px;border-radius:5px;border:0}
header button{background:#2f6f94;color:#fff;border:0;border-radius:5px;padding:6px 10px;cursor:pointer}
#stat{font-size:12.5px;opacity:.85}
#tree{padding:10px 18px 40px}
details{margin:0 0 0 18px}#tree>details{margin-left:0}
summary{cursor:pointer;padding:2px 4px;border-radius:4px;list-style:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
summary::-webkit-details-marker{display:none}
summary:before{content:'\25B8';display:inline-block;width:14px;color:#6b7785}
details[open]>summary:before{content:'\25BE'}
summary:hover{background:#eef3f7}
.ic{display:inline-block;min-width:44px;font-size:11px;color:#fff;border-radius:3px;padding:0 4px;margin-right:6px;text-align:center}
.g{background:#1a4d6b}.f{background:#2f8f6f}.s{background:#7a8a99}.k{background:#b07a1a}.st{background:#8a4fb0}
.meta{color:#5b6672;font-size:12.5px;margin-left:6px}
.box{margin:2px 0 6px 36px;font-size:13px}
.box div{margin:1px 0}
.lk{color:#1a4d6b;cursor:pointer;text-decoration:underline}
.t-congthuc{color:#0b6b3a}.t-huongdan{color:#1a4d6b}.t-chuchu{color:#7a5a00}.t-doan{color:#9a3b3b}
table{border-collapse:collapse;margin:4px 0 8px 36px;font-size:12.5px;max-width:calc(100% - 40px)}
td,th{border:1px solid #e3e7ec;padding:2px 6px;vertical-align:top;text-align:left}
th{background:#f1f4f7}code{font-family:Consolas,monospace;font-size:12px;word-break:break-all}
mark{background:#ffe58a}.hide{display:none}.flash>summary{background:#ffe58a}
</style></head><body>
<header><input id="q" placeholder="Tìm tệp, sheet, cột, công thức, bước... (gõ không dấu cũng được)" autofocus>
<button id="open">Mở hết</button><button id="close">Gập hết</button><span id="stat"></span></header>
<div id="tree"></div>
<script>
const D = __DATA__;
const fold = s => (s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/đ/g,'d').replace(/Đ/g,'D').toLowerCase();
const esc = s => String(s==null?'':s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const TN = {'công thức':'chắc chắn','hướng dẫn':'theo hướng dẫn','chữ chú':'theo chữ chú','đoán':'đoán'};
const TC = {'công thức':'t-congthuc','hướng dẫn':'t-huongdan','chữ chú':'t-chuchu','đoán':'t-doan'};
function linkItem(x){ const lab = x.f ? '<span class="lk" data-f="'+x.f+'" data-s="'+x.s+'">'+esc(x.label)+'</span>' : esc(x.label);
  return '<div>'+lab+' <i class="'+TC[x.type]+'">('+TN[x.type]+')</i> <span class="meta">'+esc(x.basis)+'</span></div>'; }
function sheetNode(f,s,i){
  let h='<details class="sheet" id="n-'+f.id+'-'+i+'" data-text="'+esc(fold([f.name,s.name,s.title,s.purpose,s.step_type,(s.steps||[]).join(' '),s.columns.map(c=>c.name+' '+c.formula).join(' ')].join(' ')))+'">';
  h+='<summary><span class="ic s">sheet</span>'+esc(s.name)+'<span class="meta">'+s.rows+' dòng · '+s.columns.length+' cột'+(s.steps&&s.steps.length?' · '+esc(s.steps.map(x=>x.split(' ')[0]).join(', ')):'')+(s.purpose?' · '+esc(s.purpose.slice(0,80)):'')+'</span></summary><div class="box">';
  if(s.purpose) h+='<div><b>Mục đích:</b> '+esc(s.purpose)+'</div>';
  if(s.step_type) h+='<div><b>Bước · loại:</b> '+esc(s.step_type)+'</div>';
  if(s.steps&&s.steps.length) h+='<div><b>Bước làm việc:</b> '+esc(s.steps.join('; '))+'</div>';
  if(s.title) h+='<div><b>Dòng đầu:</b> <i>'+esc(s.title)+'</i></div>';
  const grp=(lab,arr)=>arr&&arr.length?'<details open><summary><span class="ic k">'+lab+'</span>'+arr.length+'</summary><div class="box">'+arr.map(linkItem).join('')+'</div></details>':'';
  h+=grp('nhận từ',s.in)+grp('cấp cho',s.out)+grp('liên quan',s.near);
  if(s.docs&&s.docs.length) h+='<div><b>Tài liệu chức năng có nhắc:</b> '+esc(s.docs.map(d=>d[0]).join(', '))+'</div>';
  h+='</div>';
  if(s.columns.length){ h+='<details class="cols"><summary><span class="ic k">cột</span>'+s.columns.length+' cột ('+s.columns.filter(c=>c.kind==='tính').length+' tính)</summary><table><tr><th>Cột</th><th>Tên</th><th>Loại</th><th>Công thức (ô đầu)</th><th>Hằng số</th></tr>';
    s.columns.forEach(c=>{ h+='<tr data-text="'+esc(fold(c.name+' '+c.formula))+'"><td>'+c.col+'</td><td>'+esc(c.name)+'</td><td>'+esc(c.kind)+'</td><td><code>'+esc(c.formula)+'</code>'+(c.other_patterns?' <span class="meta">(+'+c.other_patterns+' mẫu)</span>':'')+'</td><td>'+esc(c.consts.join(', '))+'</td></tr>'; });
    h+='</table></details>'; }
  return h+'</details>'; }
function build(){ let h='', groups=[];
  D.files.forEach(f=>{ if(!groups.includes(f.group)) groups.push(f.group); });
  groups.forEach(g=>{ const fs=D.files.filter(f=>f.group===g);
    h+='<details class="grp"><summary><span class="ic g">nhóm</span>'+esc(g)+'<span class="meta">'+fs.length+' tệp</span></summary>';
    fs.forEach(f=>{ h+='<details class="file"><summary><span class="ic f">tệp</span>'+esc(f.name)+'<span class="meta">'+f.sheets.length+' sheet</span></summary>';
      if((f.in&&f.in.length)||(f.out&&f.out.length)) h+='<div class="box"><b>Cả tệp:</b>'+(f.in||[]).map(x=>linkItem(Object.assign({},x,{label:'nhận từ '+x.label}))).join('')+(f.out||[]).map(x=>linkItem(Object.assign({},x,{label:'chuyển cho '+x.label}))).join('')+'</div>';
      f.sheets.forEach((s,i)=>{ h+=sheetNode(f,s,i); }); h+='</details>'; });
    h+='</details>'; });
  const gs=[...new Set(D.steps.map(x=>x.group))];
  h+='<details class="grp"><summary><span class="ic st">bước</span>Bước làm việc theo tệp hướng dẫn</summary>';
  gs.forEach(g=>{ h+='<details><summary><span class="ic g">nhóm</span>'+esc(g)+'</summary>';
    D.steps.filter(x=>x.group===g).forEach(x=>{ h+='<details class="step" data-text="'+esc(fold(x.step+' '+x.work+' '+x.how+' '+x.result+' '+x.file))+'"><summary><span class="ic st">'+esc(x.step)+'</span>'+esc(x.work)+'<span class="meta">'+esc(x.file)+'</span></summary><div class="box">';
      if(x.how) h+='<div><b>Cách làm:</b> '+esc(x.how)+'</div>'; if(x.result) h+='<div><b>Kết quả:</b> '+esc(x.result)+'</div>';
      x.sheets.forEach(y=>{ h+='<div>sheet: <span class="lk" data-f="'+x.f+'" data-s="'+y.s+'">'+esc(y.name)+'</span></div>'; });
      h+='</div></details>'; }); h+='</details>'; });
  h+='</details>';
  document.getElementById('tree').innerHTML=h;
  document.querySelectorAll('.lk').forEach(a=>a.onclick=()=>jump(a.dataset.f,+a.dataset.s)); }
function jump(f,s){ document.getElementById('q').value=''; filter('');
  const n = s>=0 ? document.getElementById('n-'+f+'-'+s) : null; if(!n) return;
  let p=n; while(p){ if(p.tagName==='DETAILS') p.open=true; p=p.parentElement; }
  n.classList.add('flash'); setTimeout(()=>n.classList.remove('flash'),1500); n.scrollIntoView({block:'center'}); }
function filter(q){ q=fold(q.trim()); let ns=0;
  document.querySelectorAll('details.sheet, details.step').forEach(d=>{ const ok=!q||d.dataset.text.includes(q); d.classList.toggle('hide',!ok); if(ok&&q) ns++; });
  document.querySelectorAll('details.sheet tr[data-text]').forEach(r=>r.classList.toggle('hide', !!q && !r.dataset.text.includes(q) && !r.closest('details.sheet').dataset.text.slice(0,200).includes(q)));
  document.querySelectorAll('details.file, details.grp, #tree details:not(.sheet):not(.step):not(.cols)').forEach(d=>{
    const vis = d.querySelectorAll('details.sheet:not(.hide), details.step:not(.hide)').length; if(q){ d.classList.toggle('hide', vis===0 && !d.classList.contains('sheet')); d.open = vis>0; } else d.classList.remove('hide'); });
  if(q) document.querySelectorAll('details.sheet:not(.hide)').forEach(d=>{ const c=d.querySelector('details.cols'); const hit=d.querySelectorAll('tr[data-text]:not(.hide)').length; d.open=true; if(c) c.open = hit>0 && hit<d.querySelectorAll('tr[data-text]').length; });
  document.getElementById('stat').textContent = q ? ns+' mục khớp' : STAT; }
const STAT = D.files.length+' tệp · '+D.files.reduce((a,f)=>a+f.sheets.length,0)+' sheet · dựng bằng máy, không chứa số liệu';
build(); filter('');
let t; document.getElementById('q').oninput=e=>{clearTimeout(t); t=setTimeout(()=>filter(e.target.value),200);};
document.getElementById('open').onclick=()=>document.querySelectorAll('#tree details:not(.hide):not(.cols)').forEach(d=>d.open=true);
document.getElementById('close').onclick=()=>document.querySelectorAll('#tree details').forEach(d=>d.open=false);
</script></body></html>
"""


def write_html(model, steps, path):
    keep = ('name', 'rows', 'title', 'purpose', 'step_type', 'steps', 'columns', 'in', 'out', 'near', 'docs')
    files = [{'id': f['id'], 'group': f['group'], 'name': f['name'], 'in': f['in'], 'out': f['out'],
              'sheets': [{k: s.get(k, []) for k in keep} for s in f['sheets']]} for f in model]
    data = json.dumps({'files': files, 'steps': steps}, ensure_ascii=False).replace('</', '<\\/')
    open(path, 'w', encoding='utf-8', newline='\n').write(HTML_TEMPLATE.replace('__DATA__', data))


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    root, md_dir, html_path = sys.argv[1], sys.argv[2], sys.argv[3]
    doc_dir = sys.argv[4] if len(sys.argv) > 4 else ''
    model = build_model(root)
    doc_mentions(model, doc_dir)
    links, steps = build_links(model, root)
    steps = serialize(model, links, steps)
    write_md(model, steps, md_dir)
    write_html(model, steps, html_path)
    print('Xong: %d tệp, %d sheet, %d liên kết' % (len(model), sum(len(f['sheets']) for f in model), len(links)))


if __name__ == '__main__':
    main()

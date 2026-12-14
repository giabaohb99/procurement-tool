"""Bộ đọc `.xlsx` an toàn (duoc-CR-822, phase 02 mục 8): `read_only`, chỉ `iter_rows`, KHÔNG dùng `max_row` / `max_column` (và bỏ `<dimension>` của sheet bằng `reset_dimensions`).

Chọn sheet theo gợi ý tên + chữ ký cột; dò dòng tiêu đề trong 12 dòng đầu; nhận cột theo TÊN hoặc theo NEO + độ lệch.
Ô lỗi công thức (`#N/A`...) là ô thiếu: vào `SourceRow.errors`, không bao giờ vào `raw`.
"""
import os
import warnings
import zipfile
from itertools import chain, islice

from openpyxl import load_workbook

from app.core.text_fold import fold

from .cell_values import clean_text, is_error_text
from .header_dictionary import RoleSpec
from .source_rows import SheetResult, SourceError, SourceRow

# ô ngày có số ngoài giới hạn: openpyxl cảnh báo rồi trả ô lỗi; ta xử lý như ô lỗi (L09), không cần in cảnh báo
warnings.filterwarnings("ignore", category=UserWarning, module=r"openpyxl\..*")

MAX_FILE_BYTES = 50 * 1024 * 1024
MAX_ROWS_PER_SHEET = 200_000
# chống bom nén (rà mã N3): tệp thật khoảng 77 MB giải nén, tỉ lệ nén lớn nhất khoảng 36
MAX_UNCOMPRESSED_BYTES = 600 * 1024 * 1024
MAX_ZIP_ENTRIES = 5_000
MAX_COMPRESSION_RATIO = 250
HEADER_PROBE_ROWS = 12


def norm(text: object) -> str:
    """Chuẩn hóa tên cột / tên sheet: bỏ dấu, chữ thường, gộp khoảng trắng."""
    return " ".join(fold(clean_text(text)[0]).split())


def _alias_hit(alias: str, name: str) -> bool:
    return name.startswith(alias[:-1]) if alias.endswith("*") else name == alias


def check_zip_safety(path: str) -> None:
    """Từ chối zip có dấu hiệu bom nén hoặc tên mục nguy hiểm TRƯỚC khi mở: tổng cỡ giải nén, số mục, tỉ lệ nén từng mục, tên có `..` / tuyệt đối."""
    try:
        with zipfile.ZipFile(path) as zf:
            infos = zf.infolist()
    except zipfile.BadZipFile as exc:
        raise SourceError("tệp không phải .xlsx hợp lệ (zip hỏng)") from exc
    if len(infos) > MAX_ZIP_ENTRIES:
        raise SourceError(f"tệp có quá {MAX_ZIP_ENTRIES} phần tử zip")
    if sum(i.file_size for i in infos) > MAX_UNCOMPRESSED_BYTES:
        raise SourceError(f"tổng cỡ giải nén vượt trần {MAX_UNCOMPRESSED_BYTES // 1024 // 1024} MB")
    for info in infos:
        parts = info.filename.replace("\\", "/").split("/")
        if info.filename.startswith(("/", "\\")) or ".." in parts:
            raise SourceError("tệp có tên phần tử zip nguy hiểm (đường tuyệt đối hoặc ..)")
        if info.file_size > 1024 * 1024 and info.file_size / max(info.compress_size, 1) > MAX_COMPRESSION_RATIO:
            raise SourceError(f"tỉ lệ nén bất thường (trên {MAX_COMPRESSION_RATIO} lần): nghi bom nén")


def open_workbook(path: str):
    """Mở sổ làm việc không tin cậy: chỉ `.xlsx`, phải là zip, trần cỡ tệp; không nạp liên kết ngoài."""
    if not path.lower().endswith(".xlsx"):
        raise SourceError("chỉ nhận tệp .xlsx (từ chối .xlsm, .xlsb và đuôi khác)")
    if not os.path.isfile(path):
        raise SourceError("không thấy tệp nguồn")
    if os.path.getsize(path) > MAX_FILE_BYTES:
        raise SourceError("tệp nguồn vượt trần 50 MB")
    if not zipfile.is_zipfile(path):
        raise SourceError("tệp không phải .xlsx hợp lệ (không phải zip)")
    check_zip_safety(path)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return load_workbook(path, read_only=True, data_only=True, keep_links=False)
    except Exception as exc:  # noqa: BLE001  tệp hỏng đủ kiểu: chỉ lộ tên lớp lỗi, không lộ đường dẫn
        raise SourceError(f"không mở được tệp nguồn ({type(exc).__name__})") from exc


def _column_names(head: list[tuple], upto: int, ncols: int) -> list[set[str]]:
    """Mỗi cột: tập tên đã chuẩn hóa của MỌI ô tiêu đề (mọi tầng) trong cột đó."""
    names: list[set[str]] = [set() for _ in range(ncols)]
    for row in head[:upto]:
        for i, cell in enumerate(row[:ncols]):
            text = norm(cell)
            if text and not is_error_text(cell):
                names[i].add(text)
    return names


def _find_columns(spec: RoleSpec, names: list[set[str]], aliases: dict[str, tuple[str, ...]], strict: bool) -> tuple[dict[str, int], list[str]]:
    """Trường -> chỉ số cột. Trả thêm danh sách trường chưa khớp. Khớp hai cột -> SourceError (cột mơ hồ)."""
    found: dict[str, int] = {}
    missing: list[str] = []
    for fname, alist in aliases.items():
        hits = [i for i, ns in enumerate(names) if any(_alias_hit(a, n) for a in alist for n in ns)]
        if len(hits) == 1:
            found[fname] = hits[0]
        elif len(hits) > 1:
            if strict:
                raise SourceError(f"cột mơ hồ: trường {fname} của vai {spec.role} khớp {len(hits)} cột")
            found[fname] = hits[0]          # chữ ký đủ; chỗ mơ hồ sẽ dừng ở lượt khóa cột chặt
        else:
            missing.append(fname)
    return found, missing


def _find_blocks(spec: RoleSpec, names: list[set[str]], found: dict[str, int]) -> None:
    """Khối neo (năm khối giấy, ba cột nơi gia công...): neo duy nhất + độ lệch + tiêu đề con mong đợi; lệch là dừng."""
    for bname, (anchors, bfields) in spec.blocks.items():
        hits = [i for i, ns in enumerate(names) if any(_alias_hit(a, n) for a in anchors for n in ns)]
        if len(hits) != 1:
            raise SourceError(f"khối {bname} của vai {spec.role}: tìm thấy {len(hits)} neo (cần đúng 1), khối đổi bố cục")
        for bf in bfields:
            col = hits[0] + bf.offset
            # không có `<dimension>` thì dòng không được đệm tới cột cuối: cột con không đòi tiêu đề (`expect` rỗng) mà nằm ngoài dòng vẫn hợp lệ
            if col < 0 or (bf.expect and (col >= len(names) or not any(n.startswith(bf.expect) for n in names[col]))):
                raise SourceError(f"khối {bname} của vai {spec.role}: ô tiêu đề con của {bf.name} không như mong đợi, khối đổi bố cục")
            found[bf.name] = col


def _probe(spec: RoleSpec, head: list[tuple], aliases: dict[str, tuple[str, ...]]) -> tuple[int, dict[str, int]] | None:
    """Dòng khóa (chỉ số trong `head`) và bản đồ cột nếu đủ chữ ký; None nếu sheet không hợp."""
    ncols = max((len(r) for r in head), default=0)
    if ncols == 0:
        return None
    for key_idx in range(len(head)):
        key_names = _column_names([head[key_idx]], 1, ncols)          # chữ ký phải nằm ngay trên dòng khóa
        found, _ = _find_columns(spec, key_names, aliases, strict=False)
        if all(f in found for f in spec.required):
            names = _column_names(head[max(0, key_idx - 1):key_idx + 1 + spec.sub_rows], key_idx + 1 + spec.sub_rows, ncols)
            found, _ = _find_columns(spec, names, aliases, strict=True)
            _find_blocks(spec, names, found)
            return key_idx, found
    return None


def read_role(wb, spec: RoleSpec, hint_override: dict[str, str] | None = None, extra_headers: dict[str, tuple[str, ...]] | None = None,
              sheet_choice: str | None = None) -> SheetResult:
    """Đọc một vai: chọn sheet rồi đọc hết dòng dữ liệu. Thiếu trường bắt buộc / nhiều sheet hợp mà không gợi ý -> SourceError."""
    aliases = {f: tuple(a) + tuple((extra_headers or {}).get(f, ())) for f, a in spec.fields.items()}
    hints = (hint_override or {}).get(spec.role)
    hint_list = (norm(hints),) if hints else spec.sheet_hints
    candidates = [ws for ws in wb.worksheets if sheet_choice is None or norm(ws.title) == norm(sheet_choice)]
    if hint_list and sheet_choice is None:
        by_hint = [ws for ws in candidates if any(h in norm(ws.title) for h in hint_list)]
        candidates = by_hint or candidates
    matches = []
    for ws in candidates:
        if hasattr(ws, "reset_dimensions"):
            ws.reset_dimensions()         # `<dimension>` sai (vd A1:A1 do trình xuất lạ) làm `iter_rows` cắt cụt im lặng (rà mã N1)
        rows_iter = ws.iter_rows(values_only=True)
        head = list(islice(rows_iter, HEADER_PROBE_ROWS))
        try:
            probed = _probe(spec, head, aliases)
        except SourceError:
            if len(candidates) == 1:
                raise
            continue
        if probed:
            matches.append((ws, head, rows_iter, probed))
    if not matches:
        raise SourceError(f"vai {spec.role}: không sheet nào đủ trường bắt buộc {', '.join(spec.required)}")
    if len(matches) > 1:
        raise SourceError(f"vai {spec.role}: {len(matches)} sheet cùng đủ chữ ký, cần chỉ rõ bằng --sheet {spec.role}=<tên>")
    ws, head, rows_iter, (key_idx, found) = matches[0]
    first_data = key_idx + 1 + spec.sub_rows               # chỉ số 0 trong `head`
    ncols = max((len(r) for r in head), default=0)
    mapped_cols = set(found.values())
    return _collect(spec, ws.title, key_idx + 1, first_data, head, rows_iter, found, mapped_cols, ncols)


def _collect(spec: RoleSpec, title: str, header_row: int, first_data: int, head: list[tuple], rows_iter, found: dict[str, int],
             mapped_cols: set[int], ncols: int) -> SheetResult:
    rows: list[SourceRow] = []
    total = 0
    for offset, values in enumerate(chain(head[first_data:], rows_iter)):
        row_no = first_data + offset + 1
        if row_no > MAX_ROWS_PER_SHEET:
            raise SourceError(f"vai {spec.role}: sheet vượt trần {MAX_ROWS_PER_SHEET} dòng")
        row = SourceRow(spec.role, row_no)
        for fname, col in found.items():
            cell = values[col] if col < len(values) else None
            if cell is None or (isinstance(cell, str) and not cell.strip()):
                continue
            if is_error_text(cell):
                row.errors[fname] = str(cell).strip().upper()
                continue
            text, dirty = clean_text(cell)
            if dirty:
                row.dirty.add(fname)
            if isinstance(cell, str) and not text:
                continue
            row.raw[fname] = cell
        row.extra_text_cols = sum(1 for i, c in enumerate(values) if i not in mapped_cols and c not in (None, "") and clean_text(c)[0])
        if row.has_content():
            total += 1
            rows.append(row)
    return SheetResult(spec.role, title, header_row, rows, found, max(0, ncols - len(mapped_cols)), total)

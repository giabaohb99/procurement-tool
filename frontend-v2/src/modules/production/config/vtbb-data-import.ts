import type { PackagingExcelImportKind } from '@/modules/procurement/config/packaging-excel-imports'
import { IMPORT_MODULE_VTBB_DATA } from '@/modules/system/config/import-meta'

/**
 * Nạp sheet Data VTBB của tệp DRIVE ĐẦU VÀO SX (QLSX 261128 P1 mục 1.8; câu E3, E4) — đọc thẳng tệp gốc nên không có tệp mẫu.
 * Quyền khớp `_MODULE_GUARDS` ở backend: `product.write` + quyền `import`.
 */
export const VTBB_DATA_IMPORT: PackagingExcelImportKind = {
  module: IMPORT_MODULE_VTBB_DATA,
  label: 'Nạp Data VTBB',
  title: 'Nạp Data VTBB từ tệp DRIVE ĐẦU VÀO SX',
  description:
    'Chọn đúng tệp DRIVE ĐẦU VÀO SX (.xlsx) của phòng Sản xuất, hệ đọc sheet Data VTBB cả bốn khối. Mã đã có giữ tên ERP, chỉ điền ô và thuộc tính đang trống; ô lệch được liệt kê để rà soát. Mã chưa có chỉ tạo khi đủ thuộc tính bắt buộc. Chạy thử trước, xem nhật ký rồi bấm Ghi thật.',
  entity: 'product',
  action: 'write',
}

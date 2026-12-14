import type { PackagingExcelImportKind } from '@/modules/procurement/config/packaging-excel-imports'
import { IMPORT_MODULE_SUPPLIER_ITEM_MAP } from '@/modules/system/config/import-meta'

/**
 * Nhập Excel bảng mã NCC gia công (QLSX 261128 P1 mục 1.8) — dùng lại nút nhập của cụm Giá NVL sản xuất: tải lên, LUÔN chạy
 * thử, sang trang lô xem nhật ký rồi mới Ghi thật. Quyền khớp `_MODULE_GUARDS` ở backend: `supplier_item_map.create`.
 */
export const SUPPLIER_ITEM_MAP_IMPORT: PackagingExcelImportKind = {
  module: IMPORT_MODULE_SUPPLIER_ITEM_MAP,
  label: 'Nhập từ Excel',
  title: 'Nhập mã NCC gia công',
  description:
    'Mỗi dòng một cặp: NCC gia công, Mã hàng của NCC, Mã DEGO; tùy chọn Tên hàng của NCC, Số lượng trong 1 đơn vị NCC, Ghi chú. Mã NCC là bộ nhiều mã DEGO thì ghi mỗi thành phần một dòng. Dòng mới vào Chưa chốt và cần người khác chốt. Chạy thử trước, xem nhật ký rồi bấm Ghi thật.',
  entity: 'supplier_item_map',
  action: 'create',
  templateName: 'mau-nhap-ma-ncc-gia-cong.xlsx',
}

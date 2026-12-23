import type { LinesTableColumn } from '@/shared/data-table/types'
import type { BomLineField } from '../components/bom-line-cell'

/**
 * Cột của bảng dòng sửa được. `field` null là cột khung (STT, thao tác). Cột phụ ẩn ở *Bảng rút gọn*, vẫn có trong hộp dòng.
 * *Lượng cần*, *Đơn vị*, *Cách tính* đứng liền nhau vì ba ô này đọc chung mới ra nghĩa (duoc-CR-874).
 */
export interface BomEditColumn extends LinesTableColumn {
  field: BomLineField | null
}

export const BOM_EDIT_COLUMNS: BomEditColumn[] = [
  { key: 'stt', header: 'STT', width: 48, hideable: false, sortable: false, field: null },
  { key: 'role', header: 'Vai', width: 150, sortable: false, field: 'role' },
  { key: 'component', header: 'Mã thành phần', width: 230, sortable: false, field: 'component' },
  { key: 'qty', header: 'Lượng cần', width: 130, align: 'right', sortable: false, field: 'qty' },
  { key: 'unit', header: 'Đơn vị', width: 110, sortable: false, field: 'unit' },
  { key: 'basis', header: 'Cách tính', width: 150, sortable: false, field: 'basis' },
  { key: 'loss', header: 'Hao hụt %', width: 90, align: 'right', sortable: false, field: 'loss' },
  { key: 'supplied', header: 'Bên lo', width: 120, sortable: false, field: 'supplied' },
  { key: 'text', header: 'Mô tả (khi chưa có mã)', width: 170, sortable: false, field: 'text' },
  { key: 'pin', header: 'Ghim bản', width: 160, sortable: false, field: 'pin' },
  { key: 'density', header: 'Tỷ trọng', width: 110, align: 'right', sortable: false, compactHidden: true, field: 'density' },
  { key: 'same_as', header: 'Mã cùng ruột', width: 220, sortable: false, compactHidden: true, field: 'same_as' },
  { key: 'note', header: 'Ghi chú', width: 200, sortable: false, compactHidden: true, field: 'note' },
  { key: 'actions', header: 'Thao tác', width: 120, hideable: false, sortable: false, field: null },
]

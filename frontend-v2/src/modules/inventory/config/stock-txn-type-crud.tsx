import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_BUCKET, STOCK_DIRECTION, STOCK_TXN_GROUP, labelOf } from '@/shared/constants/statuses'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { STOCK_TXN_TYPE_API } from '../api/stock-doc-api'
import type { StockTxnType } from '../types/stock-doc'

const opts = (set: readonly { value: string; label: string }[]) => set.map((o) => ({ value: o.value, label: o.label }))

/**
 * Danh mục loại giao dịch kho (kế hoạch 261128 P3; tạm chốt A3: theo sheet Admin 23 loại, có màn thêm / sửa và ghi nguồn).
 * Gác bằng khóa `warehouse` (danh mục Kho). Không đổi mã, chiều, nhóm tồn sau khi tạo — dòng sổ cũ sẽ đọc sai nghĩa; loại
 * đã có giao dịch chỉ ngưng dùng, không xóa.
 */
export const STOCK_TXN_TYPE_CRUD_CONFIG: CrudConfig<StockTxnType> = {
  entity: 'warehouse',
  auditEntity: 'stock_txn_type',
  title: 'Loại giao dịch kho',
  description: 'Chiều nhập / xuất, nhóm tồn chịu tác động (thực tế, tạm, lỗi) và nguồn định nghĩa của từng loại.',
  unitLabel: 'loại',
  apiPath: STOCK_TXN_TYPE_API,
  storageKey: 'inventory.stock-txn-types',
  listRoute: appRoutes.inventory.stockTxnTypes,
  createRoute: appRoutes.inventory.stockTxnTypeNew,
  detailRoute: (id) => appRoutes.inventory.stockTxnTypeDetail(id),
  searchParam: 'name',
  searchPlaceholder: 'Tìm theo tên loại…',
  defaultSort: { by: 'sort_order', dir: 'asc' },
  getItemName: (r) => `${r.name} (${r.code})`,
  quickFilters: [
    { key: 'txn_group', label: 'Nhóm', type: 'select', options: opts(STOCK_TXN_GROUP) },
    { key: 'bucket', label: 'Nhóm tồn', type: 'select', options: opts(STOCK_BUCKET) },
  ],
  columns: [
    { key: 'code', header: 'Mã', width: 170, sortable: true, hideable: false, cell: (r) => <span className="font-mono text-xs">{r.code}</span> },
    { key: 'name', header: 'Loại giao dịch', width: 220, sortable: true, hideable: false, cell: (r) => <span className="font-medium">{r.name}</span> },
    { key: 'txn_group', header: 'Nhóm', width: 160, cell: (r) => labelOf(STOCK_TXN_GROUP, String(r.txn_group)) },
    { key: 'direction', header: 'Chiều', width: 80, cell: (r) => labelOf(STOCK_DIRECTION, String(r.direction)) },
    { key: 'bucket', header: 'Nhóm tồn', width: 100, cell: (r) => <Badge variant="secondary">{labelOf(STOCK_BUCKET, String(r.bucket))}</Badge> },
    { key: 'description', header: 'Diễn giải', width: 360, wrap: true, cell: (r) => r.description || '—' },
    { key: 'source', header: 'Nguồn', width: 180, cell: (r) => r.source || '—' },
    { key: 'is_active', header: 'Trạng thái', width: 110, cell: (r) => (r.is_active ? 'Đang dùng' : 'Ngưng dùng') },
  ],
  formFields: [
    { name: 'code', label: 'Mã', type: 'text', required: true, readonlyOnEdit: true, hint: 'Không sửa sau khi tạo.' },
    { name: 'name', label: 'Tên loại giao dịch', type: 'text', required: true },
    {
      name: 'direction',
      label: 'Chiều',
      type: 'select',
      required: true,
      readonlyOnEdit: true,
      options: opts(STOCK_DIRECTION),
      defaultValue: '1',
    },
    {
      name: 'bucket',
      label: 'Nhóm tồn chịu tác động',
      type: 'select',
      required: true,
      readonlyOnEdit: true,
      options: opts(STOCK_BUCKET),
      defaultValue: '1',
    },
    { name: 'txn_group', label: 'Nhóm', type: 'select', required: true, options: opts(STOCK_TXN_GROUP), defaultValue: '1' },
    { name: 'item_scope', label: 'Phạm vi mã hàng', type: 'text', hint: 'Để trống = dùng chung; ghi NL/BTP nếu chỉ cho nguyên liệu, BTP.' },
    { name: 'description', label: 'Diễn giải', type: 'textarea', fullWidth: true },
    { name: 'source', label: 'Nguồn định nghĩa', type: 'text', hint: 'Nơi lấy định nghĩa, vd DRIVE ĐẦU VÀO SX › Admin.' },
    { name: 'is_loss', label: 'Là hao hụt / đổ bỏ', type: 'switch', defaultValue: false },
    { name: 'sort_order', label: 'Thứ tự', type: 'number', defaultValue: 0 },
    { name: 'is_active', label: 'Đang dùng', type: 'switch', defaultValue: true },
  ],
}

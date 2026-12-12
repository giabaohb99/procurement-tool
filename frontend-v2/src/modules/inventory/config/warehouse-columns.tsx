import { WAREHOUSE_TYPE, labelOf } from '@/shared/constants/statuses'
import type { DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { formatDateTime } from '@/shared/utils/format-date'
import type { Warehouse } from '../types/warehouse'

/**
 * Cột của bảng kho: danh mục Kho và tab Kho con của màn chi tiết kho dùng chung (tab kia bỏ cột *Thuộc kho tổng* vì mọi
 * dòng cùng một kho cha). Tách khỏi `warehouse-crud.tsx` để tab Kho con không phải nhập ngược cấu hình đang nhập nó.
 */
export const WAREHOUSE_COLUMNS: DataTableColumn<Warehouse>[] = [
  {
    key: 'code',
    header: 'Mã kho',
    width: 140,
    sortable: true,
    hideable: false,
    cell: (w) => <span className="font-semibold text-primary">{w.code}</span>,
  },
  {
    key: 'name',
    header: 'Tên kho',
    width: 280,
    sortable: true,
    hideable: false,
    cell: (w) => <span className="font-medium">{w.name}</span>,
  },
  {
    key: 'warehouse_type',
    header: 'Loại kho',
    width: 170,
    cell: (w) => w.warehouse_type_label || labelOf(WAREHOUSE_TYPE, String(w.warehouse_type ?? 0)),
  },
  {
    key: 'parent_name',
    header: 'Thuộc kho tổng',
    width: 200,
    cell: (w) =>
      w.is_group ? <Badge variant="outline">Là kho tổng</Badge> : <span>{w.parent_name || ''}</span>,
  },
  {
    key: 'uses_stock_ledger',
    header: 'Sổ kho sản xuất',
    width: 150,
    cell: (w) => (w.uses_stock_ledger ? <Badge variant="default">Đang dùng</Badge> : ''),
  },
  {
    key: 'company_name',
    header: 'Công ty',
    width: 220,
    defaultHidden: true,
    cell: (w) => w.company_name || '',
  },
  {
    key: 'supplier_name',
    header: 'Nơi gia công',
    width: 220,
    defaultHidden: true,
    cell: (w) => w.supplier_name || '',
  },
  {
    key: 'address',
    header: 'Địa chỉ',
    width: 400,
    cell: (w) => (
      <span className="truncate text-muted-foreground" title={w.address}>
        {w.address || '—'}
      </span>
    ),
  },
  {
    key: 'is_active',
    header: 'Trạng thái',
    width: 140,
    cell: (w) => (
      <Badge variant={w.is_active ? 'default' : 'secondary'}>
        {w.is_active ? 'Đang dùng' : 'Ngừng'}
      </Badge>
    ),
  },
  {
    // bao-CR-300 (ticket 21) — cột "Ngày cập nhật", bấm lần đầu ra mới nhất trước.
    key: 'updated_at',
    header: 'Ngày cập nhật',
    width: 150,
    sortable: true,
    sortDescFirst: true,
    cell: (w) => formatDateTime(w.updated_at) || '',
  },
]

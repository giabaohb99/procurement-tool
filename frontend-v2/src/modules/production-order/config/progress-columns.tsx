import { appRoutes } from '@/shared/constants/app-routes'
import { PRODUCTION_RECEIPT_KIND } from '@/shared/constants/statuses'
import { RowLink, type DataTableColumn } from '@/shared/data-table'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { OrderStatusBadge, OrderWarningBadge } from '../components/order-status-badge'
import { FileCountBadge, LabResultBadge, ReceiveStateBadge } from '../components/progress-badges'
import type { ProductionProgressRow, ProductionProgressSortKey } from '../types/production-progress'

type Column = DataTableColumn<ProductionProgressRow> & { key: ProductionProgressSortKey }

const RECEIPT_KIND_LABEL = new Map(PRODUCTION_RECEIPT_KIND.map((option) => [Number(option.value), option.label]))

const text = (key: ProductionProgressSortKey, header: string, width: number): Column => ({
  key,
  header,
  width,
  sortable: true,
  wrap: true,
  cell: (row) => row[key],
})

const date = (
  key: 'order_date' | 'sent_date' | 'expected_date' | 'doc_date' | 'invoice_date',
  header: string,
  width: number,
): Column => ({
  key,
  header,
  width,
  sortable: true,
  sortDescFirst: true,
  cell: (row) => formatDate(row[key]),
})

/** Số 0 vẫn hiện *0*; ô trống chỉ dành cho dòng chưa có lần nhập. */
const quantity = (
  key: 'qty_ordered' | 'receipt_qty' | 'line_qty_produced' | 'line_qty_received',
  header: string,
  width: number,
): Column => ({
  key,
  header,
  width,
  align: 'right',
  sortable: true,
  cell: (row) => row[key] !== null && <span className="tabular-nums">{formatQuantity(row[key]) || '0'}</span>,
})

/** 27 cột của màn *Tiến độ sản xuất*, đúng thứ tự bản mẫu. `key` cũng là khóa sắp xếp gửi máy chủ. */
export const PROGRESS_COLUMNS: Column[] = [
  {
    key: 'order_code',
    header: 'Mã ĐHSX',
    width: 130,
    sortable: true,
    hideable: false,
    defaultPinned: true,
    cell: (row) =>
      row.order_id ? (
        <RowLink to={appRoutes.production.orderDetail(row.order_id)}>{row.order_code}</RowLink>
      ) : (
        <span className="font-semibold">{row.order_code}</span>
      ),
  },
  {
    key: 'request_code',
    header: 'Mã YCSX',
    width: 130,
    sortable: true,
    cell: (row) =>
      row.request_id ? (
        <RowLink to={appRoutes.production.requestDetail(row.request_id)}>{row.request_code}</RowLink>
      ) : (
        row.request_code
      ),
  },
  text('company_name', 'Công ty', 140),
  text('brand_name', 'Thương hiệu', 140),
  text('processor_name', 'Nơi gia công', 150),
  text('owner_name', 'Người phụ trách', 180),
  date('order_date', 'Ngày đơn', 115),
  text('product_code', 'Mã SP', 100),
  text('product_name', 'Tên SP', 170),
  text('unit_name', 'ĐVT', 80),
  quantity('qty_ordered', 'SL đặt', 100),
  {
    key: 'status',
    header: 'Tiến độ',
    width: 230,
    sortable: true,
    cell: (row) => <OrderStatusBadge status={row.status} label={row.status_label} />,
  },
  date('sent_date', 'Ngày gửi NCC', 135),
  date('expected_date', 'Dự kiến có hàng', 150),
  {
    key: 'receipt_kind',
    header: 'Loại phiếu',
    width: 150,
    sortable: true,
    cell: (row) => row.receipt_kind !== null && RECEIPT_KIND_LABEL.get(row.receipt_kind),
  },
  text('stock_doc_code', 'Số phiếu', 115),
  date('doc_date', 'Ngày phiếu', 120),
  quantity('receipt_qty', 'SL phiếu', 105),
  text('lot_no', 'Số lô', 120),
  {
    key: 'lab_result',
    header: 'Kết quả Lab',
    width: 130,
    sortable: true,
    cell: (row) => <LabResultBadge row={row} />,
  },
  text('invoice_no', 'Số HĐ', 110),
  date('invoice_date', 'Ngày HĐ', 115),
  quantity('line_qty_produced', 'Đã SX', 100),
  quantity('line_qty_received', 'Đã nhận về', 120),
  {
    key: 'receive_state',
    header: 'Tình trạng nhận',
    width: 150,
    sortable: true,
    cell: (row) => <ReceiveStateBadge state={row.receive_state} />,
  },
  {
    key: 'warning',
    header: 'Cảnh báo',
    width: 115,
    sortable: true,
    cell: (row) => <OrderWarningBadge warning={row.warning} />,
  },
  {
    key: 'file_count',
    header: 'Hồ sơ CT',
    width: 155,
    sortable: true,
    cell: (row) => <FileCountBadge count={row.file_count} />,
  },
]

const SORT_KEYS = new Set<string>(PROGRESS_COLUMNS.map((column) => column.key))

/** Khóa sắp xếp nằm trên đường dẫn nên người dùng gõ gì cũng được; khóa lạ thì bỏ. */
export function isProgressSortKey(key: string): key is ProductionProgressSortKey {
  return SORT_KEYS.has(key)
}

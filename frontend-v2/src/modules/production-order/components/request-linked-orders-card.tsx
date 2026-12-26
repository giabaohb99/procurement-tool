import { ClipboardList } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { useRequestOrders } from '../hooks/use-production-requests'
import type { RequestLinkedOrder } from '../types/production-request'
import { LazyCard } from './lazy-card'
import { OrderStatusBadge, OrderWarningBadge } from './order-status-badge'

const quantity = (value: string) => <span className="tabular-nums">{formatQuantity(value)}</span>

/** Người xem mở được đơn hay không do máy chủ quyết: không mở được thì dòng không có `order_id`. */
const orderHref = (row: RequestLinkedOrder) =>
  row.order_id ? appRoutes.production.orderDetail(row.order_id) : undefined

const COLUMNS: DataTableColumn<RequestLinkedOrder>[] = [
  {
    key: 'order_code',
    header: 'Đơn hàng sản xuất',
    width: 145,
    hideable: false,
    cell: (row) => {
      const href = orderHref(row)
      return href ? (
        <RowLink to={href}>{row.order_code}</RowLink>
      ) : (
        <span className="font-semibold">{row.order_code}</span>
      )
    },
  },
  { key: 'order_date', header: 'Ngày đơn', width: 100, cell: (row) => formatDate(row.order_date) },
  { key: 'processor_name', header: 'Nơi gia công', width: 140, wrap: true, cell: (row) => row.processor_name },
  { key: 'product_code', header: 'Mã hàng', width: 90, cell: (row) => row.product_code },
  {
    key: 'status',
    header: 'Trạng thái',
    width: 200,
    wrap: true,
    cell: (row) => (
      <OrderStatusBadge status={row.status} label={row.status_label} isManual={row.is_manual} approval={row} />
    ),
  },
  {
    key: 'warning',
    header: 'Cảnh báo',
    width: 95,
    cell: (row) => <OrderWarningBadge warning={row.warning} />,
  },
  { key: 'sent_date', header: 'Ngày gửi NCC', width: 110, cell: (row) => formatDate(row.sent_date) },
  { key: 'expected_date', header: 'Dự kiến có hàng', width: 125, cell: (row) => formatDate(row.expected_date) },
  { key: 'qty_ordered', header: 'SL đặt', width: 85, align: 'right', cell: (row) => quantity(row.qty_ordered) },
  { key: 'qty_produced', header: 'NCC đã làm', width: 100, align: 'right', cell: (row) => quantity(row.qty_produced) },
  { key: 'qty_received', header: 'Đã nhận về', width: 100, align: 'right', cell: (row) => quantity(row.qty_received) },
]

/** Thẻ *Đơn hàng sản xuất liên kết* của Yêu cầu: tải riêng, mỗi dòng là một dòng đơn làm cho yêu cầu này. */
export function RequestLinkedOrdersCard({ requestId }: { requestId: number }) {
  return (
    <LazyCard title="Đơn hàng sản xuất liên kết" icon={ClipboardList} actions={<RequestLinkedOrdersCount requestId={requestId} />}>
      {() => <RequestLinkedOrdersTable requestId={requestId} />}
    </LazyCard>
  )
}

/** Số đơn ở đầu thẻ, chung một lần gọi với bảng bên dưới. */
function RequestLinkedOrdersCount({ requestId }: { requestId: number }) {
  const { data } = useRequestOrders(requestId)
  return data && <span className="text-sm text-muted-foreground">{data.order_count} đơn</span>
}

function RequestLinkedOrdersTable({ requestId }: { requestId: number }) {
  const navigate = useNavigate()
  const { data, isLoading, isError } = useRequestOrders(requestId)
  const canOpen = data?.can_open_order ?? false

  return (
    <div className="space-y-2">
      <DataTable
        columns={COLUMNS}
        rows={data?.items}
        getRowId={(row) => `${row.order_code}-${row.request_line_id}`}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        emptyMessage="Chưa có đơn hàng sản xuất nào được lên từ yêu cầu này."
        errorMessage="Không tải được các đơn liên kết."
        storageKey="production-request-orders"
        getRowHref={orderHref}
        onRowClick={
          canOpen
            ? (row) => {
                const href = orderHref(row)
                if (href) navigate(href)
              }
            : undefined
        }
      />
      {data && !canOpen && (
        <p className="text-xs text-muted-foreground">
          Kinh doanh xem được trạng thái và số của đơn, không mở màn Đơn hàng sản xuất.
        </p>
      )}
    </div>
  )
}

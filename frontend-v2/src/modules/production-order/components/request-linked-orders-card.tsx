import { ClipboardList } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { FormCard } from '@/shared/ui/form-card'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { ORDER_STATUS, approvalSubLabel, orderStatusDef } from '../config/order-status'
import { useRequestOrders } from '../hooks/use-production-requests'
import type { RequestLinkedOrder } from '../types/production-request'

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
    cell: (row) => {
      const sub = row.status === ORDER_STATUS.NOT_SENT ? approvalSubLabel(row) : row.is_manual ? 'đặt tay' : ''
      return (
        <span className="flex flex-wrap items-center gap-1">
          <Badge variant="outline" className={TONE_CLASS[orderStatusDef(row.status).tone]}>
            {row.status_label}
          </Badge>
          {sub && <span className="text-xs text-muted-foreground">{sub}</span>}
        </span>
      )
    },
  },
  {
    key: 'warning',
    header: 'Cảnh báo',
    width: 95,
    cell: (row) =>
      row.warning && (
        <Badge variant="outline" className={row.warning === 'late' ? TONE_CLASS.danger : TONE_CLASS.pending}>
          {row.warning === 'late' ? 'Trễ đơn' : 'Lưu ý'}
        </Badge>
      ),
  },
  { key: 'sent_date', header: 'Ngày gửi NCC', width: 110, cell: (row) => formatDate(row.sent_date) },
  { key: 'expected_date', header: 'Dự kiến có hàng', width: 125, cell: (row) => formatDate(row.expected_date) },
  { key: 'qty_ordered', header: 'SL đặt', width: 85, align: 'right', cell: (row) => quantity(row.qty_ordered) },
  { key: 'qty_produced', header: 'NCC đã làm', width: 100, align: 'right', cell: (row) => quantity(row.qty_produced) },
  { key: 'qty_received', header: 'Đã nhận về', width: 100, align: 'right', cell: (row) => quantity(row.qty_received) },
]

/** Thẻ *Đơn hàng sản xuất liên kết* của Yêu cầu: tải riêng, mỗi dòng là một dòng đơn làm cho yêu cầu này. */
export function RequestLinkedOrdersCard({ requestId }: { requestId: number }) {
  const navigate = useNavigate()
  const { data, isLoading, isError } = useRequestOrders(requestId)
  const canOpen = data?.can_open_order ?? false

  return (
    <FormCard
      title="Đơn hàng sản xuất liên kết"
      icon={ClipboardList}
      actions={data && <span className="text-sm text-muted-foreground">{data.order_count} đơn</span>}
      contentClassName="space-y-2"
    >
      <DataTable
        columns={COLUMNS}
        rows={data?.items}
        getRowId={(row) => `${row.order_code}-${row.request_line_id}`}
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
    </FormCard>
  )
}

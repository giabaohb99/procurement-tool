import { useMemo } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Card } from '@/shared/ui/card'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SectionHeading } from '@/shared/ui/section-heading'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { SalesOrder, SalesOrderLine } from '../types/sales-order'
import { productionRequestTone, productionStatusTone } from '../utils/sales-order-rules'
import { CrmStatusPill } from './crm-status-pill'

/**
 * Tab "Sản xuất" của trang đơn: hai trục tình trạng (xác nhận SX / tiến độ SX), lý do phía sản xuất từ chối, số đã sản xuất /
 * đã nhập kho / đã giao từng dòng — đều do phía sản xuất cập nhật ngược. Link sang đơn sản xuất chỉ hiện cho người đọc được
 * đơn sản xuất.
 */
export function SalesOrderProductionTab({ order }: { order: SalesOrder }) {
  const { can } = usePermission()
  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'no', header: 'STT', width: 56, sortable: false },
      { key: 'product_code', header: 'Mã hàng hóa', width: 260 },
      { key: 'qty', header: 'SL đặt', width: 110, align: 'right' },
      { key: 'qty_produced', header: 'SL đã SX', width: 110, align: 'right' },
      { key: 'qty_stocked', header: 'SL đã nhập kho', width: 130, align: 'right' },
      { key: 'qty_delivered', header: 'SL đã giao', width: 110, align: 'right' },
    ],
    [],
  )
  const renderCell = (key: string, row: SalesOrderLine, index: number) => {
    switch (key) {
      case 'no':
        return index + 1
      case 'product_code':
        return (
          <span>
            <span className="font-medium">{row.product_code}</span>
            {row.product_name && <span className="ml-1 text-muted-foreground">{row.product_name}</span>}
          </span>
        )
      case 'qty':
      case 'qty_produced':
      case 'qty_stocked':
      case 'qty_delivered':
        return formatQuantity(row[key] ?? 0) || '0'
      default:
        return null
    }
  }

  return (
    <div className="space-y-5">
      <Card className="gap-4 p-5">
        <SectionHeading>Tình trạng sản xuất</SectionHeading>
        <div className="grid gap-4 md:grid-cols-2">
          <div className="space-y-1.5">
            <Label>Tình trạng xác nhận SX</Label>
            <div className="flex min-h-9 items-center">
              <CrmStatusPill
                tone={productionRequestTone(order.production_request_status)}
                label={order.production_request_status_label ?? ''}
              />
            </div>
          </div>
          <div className="space-y-1.5">
            <Label>Tình trạng SX</Label>
            <div className="flex min-h-9 items-center">
              <CrmStatusPill tone={productionStatusTone(order.production_status)} label={order.production_status_label ?? ''} />
            </div>
          </div>
          <div className="space-y-1.5">
            <Label>Hạn sản xuất</Label>
            <ReadOnlyValue>{formatDate(order.production_due)}</ReadOnlyValue>
          </div>
          <div className="space-y-1.5">
            <Label>Gửi yêu cầu lúc</Label>
            <ReadOnlyValue>{formatDateTime(order.production_requested_at)}</ReadOnlyValue>
          </div>
          {order.production_reject_reason && (
            <div className="space-y-1.5 md:col-span-2">
              <Label>Lý do phía sản xuất từ chối</Label>
              <ReadOnlyValue multiline>{order.production_reject_reason}</ReadOnlyValue>
            </div>
          )}
          {order.production_order_id > 0 && can('production_order', 'read') && (
            <div className="space-y-1.5">
              <Label>Đơn sản xuất</Label>
              <ReadOnlyValue>
                <Link
                  className="text-primary underline-offset-2 hover:underline"
                  to={appRoutes.production.productionOrderDetail(order.production_order_id)}
                >
                  Mở đơn sản xuất
                </Link>
              </ReadOnlyValue>
            </div>
          )}
        </div>
      </Card>
      <LinesTable
        columns={columns}
        rows={order.lines ?? []}
        storageKey="customer.sales-order-progress"
        rowKey={(row, index) => row.id ?? index}
        renderCell={renderCell}
        title="Tiến độ theo dòng"
        emptyMessage="Đơn chưa có dòng hàng hóa."
      />
    </div>
  )
}

import { useMemo } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { Card } from '@/shared/ui/card'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { useCustomerOrders } from '../hooks/use-customers'
import type { SalesOrder } from '../types/sales-order'
import { productionRequestTone, salesOrderStatusTone } from '../utils/sales-order-rules'
import { CrmStatusPill } from './crm-status-pill'

/**
 * Tab Đơn hàng trên trang khách: đơn của khách mà người xem có quyền xem (tối đa 200 đơn mới nhất, máy chủ lọc phạm vi).
 * Bảng nạp đủ một lần nên không phân trang.
 */
export function CustomerOrdersTab({ customerId }: { customerId: number }) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canRead = can('sales_order', 'read')
  const { data, isLoading, isError } = useCustomerOrders(customerId, canRead)

  const columns = useMemo<DataTableColumn<SalesOrder>[]>(
    () => [
      {
        key: 'code',
        header: 'Số đơn hàng',
        width: 130,
        hideable: false,
        cell: (r) => (
          <RowLink to={appRoutes.customer.orderDetail(r.id)} className="font-semibold">
            {r.code}
          </RowLink>
        ),
      },
      { key: 'order_date', header: 'Ngày đặt hàng', width: 120, cell: (r) => formatDate(r.order_date) },
      { key: 'description', header: 'Diễn giải', width: 240, wrap: true, cell: (r) => r.description },
      { key: 'amount', header: 'Giá trị đơn hàng', width: 150, align: 'right', cell: (r) => formatMoney(r.amount) },
      {
        key: 'status',
        header: 'Tình trạng',
        width: 140,
        cell: (r) => <CrmStatusPill tone={salesOrderStatusTone(r.status)} label={r.status_label ?? ''} />,
      },
      {
        key: 'production_request_status',
        header: 'Xác nhận SX',
        width: 140,
        cell: (r) => (
          <CrmStatusPill
            tone={productionRequestTone(r.production_request_status)}
            label={r.production_request_status_label ?? ''}
          />
        ),
      },
    ],
    [],
  )

  if (!canRead) {
    return <Card className="p-5 text-sm text-muted-foreground">Bạn không có quyền xem đơn hàng.</Card>
  }
  return (
    <Card className="p-4">
      <DataTable
        columns={columns}
        rows={data?.items}
        getRowId={(r) => r.id}
        isLoading={isLoading}
        isError={isError}
        idColumn={false}
        emptyMessage="Khách này chưa có đơn hàng nào."
        storageKey="customer.customer-orders"
        onRowClick={(r) => navigate(appRoutes.customer.orderDetail(r.id))}
        getRowHref={(r) => appRoutes.customer.orderDetail(r.id)}
      />
    </Card>
  )
}

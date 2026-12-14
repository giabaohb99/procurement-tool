import { useMemo } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { useProductOutsourceHistory } from '../hooks/use-product-related'
import type { ProductOutsourceRow } from '../types/product-related'
import { outsourceStatusTone } from '../utils/coordination-tone'
import { CoordinationStatusPill } from './coordination-status-pill'

const QTY_KEYS = ['qty', 'qty_produced', 'qty_stocked'] as const

/**
 * Phần **Nhận hàng gia công** của khối Lịch sử mua hàng trên trang thành phẩm (kế hoạch 261207, 08/12/2026): thành phẩm gia
 * công không đi qua đơn mua hàng nên sổ mua hàng của Thu mua trống; đây là các lần đặt gia công — đơn ATP / ITP, lệnh, NCC, SL
 * đặt / có hàng / đã nhập kho, ngày, lô. Không có giá (phí gia công chưa nằm trên lệnh). Lệnh lịch sử nạp từ sổ Excel không có
 * đơn sản xuất trên ERP nên mã đơn hiện chữ trơn.
 */
export function ProductOutsourceHistory({ productId }: { productId: number }) {
  const { data, isLoading, isError } = useProductOutsourceHistory(productId)
  const rows = data?.rows ?? []

  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'production_order_code', header: 'Mã đơn', width: 130, defaultPinned: true, hideable: false },
      { key: 'code', header: 'Lệnh gia công', width: 130 },
      { key: 'sent_date', header: 'Ngày gửi NCC', width: 110 },
      { key: 'supplier_name', header: 'NCC gia công', width: 220, wrap: true },
      { key: 'qty', header: 'SL đặt', width: 100, align: 'right' },
      { key: 'qty_produced', header: 'NCC có hàng', width: 110, align: 'right' },
      { key: 'last_ready_date', header: 'Ngày có hàng', width: 110 },
      { key: 'qty_stocked', header: 'Đã nhập kho', width: 110, align: 'right' },
      { key: 'last_stocked_at', header: 'Ngày nhập kho', width: 110 },
      { key: 'lots', header: 'Lô', width: 110, compactHidden: true },
      { key: 'status', header: 'Trạng thái', width: 150 },
      { key: 'company_name', header: 'Công ty', width: 200, wrap: true, compactHidden: true },
    ],
    [],
  )

  const renderCell = (key: string, row: ProductOutsourceRow) => {
    if ((QTY_KEYS as readonly string[]).includes(key)) {
      const value = row[key as (typeof QTY_KEYS)[number]]
      return value ? `${formatQuantity(value)} ${row.unit}` : ''
    }
    switch (key) {
      case 'production_order_code':
        return row.production_order_id ? (
          <Link
            className="font-medium text-primary hover:underline"
            to={appRoutes.production.productionOrderDetail(row.production_order_id)}
          >
            {row.production_order_code}
          </Link>
        ) : (
          <span title="Đơn nạp từ sổ Excel, chưa có đơn sản xuất trên ERP">
            {row.production_order_code}
          </span>
        )
      case 'code':
        return (
          <Link
            className="text-primary hover:underline"
            to={appRoutes.production.outsourceOrderDetail(row.id)}
          >
            {row.code}
          </Link>
        )
      case 'sent_date':
      case 'last_ready_date':
      case 'last_stocked_at':
        return formatDate(row[key])
      case 'status':
        return (
          <CoordinationStatusPill label={row.status_label} tone={outsourceStatusTone(row.status)} />
        )
      default: {
        const value = (row as unknown as Record<string, unknown>)[key]
        return value == null ? '' : String(value)
      }
    }
  }

  if (isLoading) return <Skeleton className="h-24 w-full" />
  if (isError) return <p className="text-sm text-muted-foreground">Không tải được lịch sử gia công.</p>
  return (
    <LinesTable
      columns={columns}
      rows={rows}
      storageKey="production.product.outsource-history"
      rowKey={(row) => row.id}
      renderCell={renderCell}
      title={
        <span className="text-sm text-muted-foreground">
          {rows.length} lần đặt gia công · đã nhập kho {formatQuantity(data?.total_stocked ?? 0)}{' '}
          {rows[0]?.unit ?? ''}
          {data?.truncated ? ' (chỉ hiện các lần gần nhất)' : ''}
        </span>
      }
      emptyMessage="Chưa có lần đặt gia công nào cho mã này."
    />
  )
}

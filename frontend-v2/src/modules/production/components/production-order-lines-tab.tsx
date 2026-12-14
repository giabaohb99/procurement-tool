import { Factory, Pencil } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import type { ProductionOrder, ProductionOrderLine } from '../types/production-order'
import { outsourceNewFromLine } from '../utils/coordination-links'
import { ProductionOrderLineDialog } from './production-order-line-dialog'

interface ProductionOrderLinesTabProps {
  order: ProductionOrder
  /** Đơn còn mở và người xem có `production_order.write`. */
  canEditLines: boolean
  /** Đơn đã xác nhận và người xem có `outsource_order.create`. */
  canPlanOutsource: boolean
}

/**
 * Tab *Hàng hóa* của đơn sản xuất: SL đặt → mẫu Lab → tạm giữ → cần SX → đã lập lệnh / còn lập lệnh → đã SX → đã nhập kho.
 * Cột Đơn giá chỉ dựng khi máy chủ báo người xem thấy giá (`can_see_price`, khóa `production_price.read`) — ẩn hẳn cột chứ
 * không để ô trống, vì menu "Cột" vẫn để lộ là có giá.
 */
export function ProductionOrderLinesTab({ order, canEditLines, canPlanOutsource }: ProductionOrderLinesTabProps) {
  const navigate = useNavigate()
  const [editing, setEditing] = useState<ProductionOrderLine | null>(null)
  const lines = order.lines ?? []
  const showPrice = order.can_see_price
  const hasActions = canEditLines || canPlanOutsource

  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'line_no', header: '#', width: 48 },
      { key: 'product_code', header: 'Mã thành phẩm', width: 140, defaultPinned: true, hideable: false },
      { key: 'product_name', header: 'Tên thành phẩm', width: 240, wrap: true },
      { key: 'unit', header: 'ĐVT', width: 70 },
      { key: 'qty_ordered', header: 'SL đặt', width: 100, align: 'right' },
      { key: 'qty_sample', header: 'Mẫu Lab', width: 90, align: 'right' },
      { key: 'qty_reserved', header: 'Tạm giữ (kho)', width: 150, align: 'right' },
      { key: 'qty_needed', header: 'Cần SX', width: 100, align: 'right' },
      { key: 'qty_planned', header: 'Đã lập lệnh', width: 110, align: 'right' },
      { key: 'remaining_to_plan', header: 'Còn lập lệnh', width: 110, align: 'right' },
      { key: 'qty_produced', header: 'Đã SX', width: 100, align: 'right' },
      { key: 'qty_stocked', header: 'Đã nhập kho', width: 110, align: 'right' },
      ...(showPrice ? [{ key: 'unit_price', header: 'Đơn giá', width: 120, align: 'right' as const }] : []),
      { key: 'sample_note', header: 'Lý do đổi mẫu', width: 200, wrap: true, compactHidden: true },
      ...(hasActions ? [{ key: 'actions', header: 'Thao tác', width: 190, hideable: false, sortable: false }] : []),
    ],
    [showPrice, hasActions],
  )

  const renderCell = (key: string, row: ProductionOrderLine) => {
    switch (key) {
      case 'qty_reserved':
        if (!row.qty_reserved) return ''
        return (
          <span className={row.reserve_released ? 'text-muted-foreground line-through' : undefined}>
            {formatQuantity(row.qty_reserved)}
            {row.reserve_warehouse_code ? ` (${row.reserve_warehouse_code})` : ''}
          </span>
        )
      case 'qty_ordered':
      case 'qty_sample':
      case 'qty_needed':
      case 'qty_planned':
      case 'qty_produced':
      case 'qty_stocked':
        return formatQuantity(row[key])
      case 'remaining_to_plan':
        return (
          <span className={row.remaining_to_plan > 0 ? 'font-semibold text-warning' : 'text-muted-foreground'}>
            {formatQuantity(row.remaining_to_plan)}
          </span>
        )
      case 'unit_price':
        return row.unit_price != null ? formatUnitPrice(row.unit_price) : ''
      case 'actions':
        return (
          <div className="flex items-center gap-1">
            {canEditLines && (
              <Button type="button" size="sm" variant="ghost" onClick={() => setEditing(row)} aria-label={`Sửa dòng ${row.product_code}`}>
                <Pencil />
                Sửa
              </Button>
            )}
            {canPlanOutsource && row.remaining_to_plan > 0 && (
              <Button
                type="button"
                size="sm"
                variant="outline"
                onClick={() => navigate(outsourceNewFromLine(order.id, row.id))}
              >
                <Factory />
                Lập lệnh GC
              </Button>
            )}
          </div>
        )
      default: {
        const value = (row as Record<string, unknown>)[key]
        return value == null ? '' : String(value)
      }
    }
  }

  return (
    <>
      <LinesTable
        columns={columns}
        rows={lines}
        storageKey={`production.production-order-lines.${showPrice ? 'price' : 'noprice'}`}
        rowKey={(row) => row.id}
        renderCell={renderCell}
        title={`Hàng hóa (${lines.length})`}
        emptyMessage="Đơn chưa có dòng hàng."
      />
      {editing && <ProductionOrderLineDialog orderId={order.id} line={editing} onClose={() => setEditing(null)} />}
    </>
  )
}

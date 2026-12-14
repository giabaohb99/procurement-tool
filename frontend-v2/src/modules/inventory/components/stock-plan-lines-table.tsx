import { useMemo } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { StockPlanLine } from '../types/finished-stock'
import { describeLot } from '../utils/finished-stock-rules'
import { ExpiryCell } from './stock-status-pill'

/** Các lô lấy hàng của một phương án — dùng ở trang phương án và thẻ phương án trên đơn hàng. */
export function StockPlanLinesTable({ lines, storageKey }: { lines: StockPlanLine[]; storageKey: string }) {
  const { can } = usePermission()
  const canOpenLot = can('finished_lot', 'read')
  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'product_code', header: 'Mã hàng', width: 230, wrap: true },
      { key: 'qty', header: 'SL lấy', width: 100, align: 'right' },
      { key: 'qty_ordered', header: 'SL đặt', width: 100, align: 'right' },
      { key: 'lot_no', header: 'Số lô', width: 200, wrap: true },
      { key: 'outsource_order_code', header: 'Lệnh sản xuất', width: 130 },
      { key: 'mfg_date', header: 'Ngày sản xuất', width: 120 },
      { key: 'expiry_date', header: 'Hạn sử dụng', width: 190 },
      { key: 'producer_name', header: 'Nơi sản xuất', width: 220, wrap: true },
      { key: 'warehouse_code', header: 'Đang ở kho', width: 140 },
      { key: 'to_warehouse_code', header: 'Kho giao', width: 140 },
    ],
    [],
  )
  const renderCell = (key: string, row: StockPlanLine) => {
    switch (key) {
      case 'product_code':
        return (
          <span>
            <span className="font-medium">{row.product_code}</span>
            <span className="block text-xs text-muted-foreground">{row.product_name}</span>
          </span>
        )
      case 'qty':
        return <span className="font-semibold tabular-nums">{formatQuantity(row.qty)}</span>
      case 'qty_ordered':
        return <span className="tabular-nums">{formatQuantity(row.qty_ordered)}</span>
      case 'lot_no':
        return row.lot_id > 0 && canOpenLot ? (
          <Link className="text-primary underline-offset-2 hover:underline" to={appRoutes.inventory.finishedLotDetail(row.lot_id)}>
            {describeLot(row)}
          </Link>
        ) : (
          describeLot(row)
        )
      case 'mfg_date':
        return formatDate(row.mfg_date)
      case 'expiry_date':
        return <ExpiryCell date={row.expiry_date} state={row.expiry_state} />
      case 'to_warehouse_code':
        return row.to_warehouse_code || 'Giao từ kho đang chứa'
      default:
        return (row as Record<string, unknown>)[key] as string
    }
  }
  return (
    <LinesTable
      columns={columns}
      rows={lines}
      storageKey={storageKey}
      rowKey={(r) => r.id}
      renderCell={renderCell}
      title={`Lấy từ ${lines.length} chỗ hàng`}
      emptyMessage="Phương án chưa có lô nào."
    />
  )
}

import { Tag, Warehouse } from 'lucide-react'
import type { ReactNode } from 'react'

import { STOCK_CONDITION_CODE } from '@/shared/constants/statuses'
import { formatBrandName } from '@/modules/inventory/utils/stock-brand'
import type { useStockBalances } from '@/modules/inventory/hooks/use-stock-balances'
import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatMoney, formatQuantity } from '@/shared/utils/format-money'
import { CardField, CardFields } from './product-card-fields'

export type StockRow = NonNullable<ReturnType<typeof useStockBalances>['data']>['items'][number]

/** Màu nhãn tình trạng hàng theo MÃ (nhãn chữ do máy chủ trả): thường xanh lá, lỗi đỏ, thu hồi / chờ kiểm là hàng chờ xử lý. */
function conditionTone(condition: number): StatusTone {
  if (condition === STOCK_CONDITION_CODE.NORMAL) return 'done'
  if (condition === STOCK_CONDITION_CODE.DEFECT) return 'danger'
  return 'pending'
}

export function ConditionBadge({ row }: { row: StockRow }) {
  return (
    <Badge variant="outline" className={cn('shrink-0 border-transparent', TONE_CLASS[conditionTone(row.condition)])}>
      {row.condition_label || row.condition}
    </Badge>
  )
}

/** Kho vật lý › kho con; kho cũ chưa xếp ba cấp chỉ có tên kho con. */
export function WarehouseText({ row }: { row: StockRow }) {
  if (!row.site_name) return <span className="font-medium">{row.warehouse_name || '—'}</span>
  return (
    <span>
      <span className="font-medium">{row.site_name}</span>
      <span className="text-muted-foreground"> › {row.warehouse_name || '—'}</span>
    </span>
  )
}

/** Giá trị của thẻ: `null` = không được xem (bỏ ô); chữ *Chưa có giá* khi còn hàng mà giá trị 0 (máy chủ không phân biệt *chưa có giá* với *giá 0*). */
function valueText(row: StockRow): string | null {
  if (!row.can_see_value || row.value === undefined) return null
  if (Number(row.qty) > 0 && Number(row.value) === 0) return 'Chưa có giá'
  return formatMoney(row.value)
}

/**
 * Một dòng tồn ở màn hẹp (duoc-CR-834, `DataTable.mobileCard` của tab Tồn kho). Đầu thẻ: kho con (biểu tượng kho) + nhãn tình trạng;
 * thân: thương hiệu (biểu tượng thẻ), lưới số lượng / lô / hạn dùng / giá trị. Ô giá trị chỉ có khi `showValue` (người xem có
 * `stock_value.read`); ô hạn dùng chỉ có ở dòng có lô (`expiry` do tab truyền vào để dùng chung luật chữ và màu, duoc-CR-854).
 */
export function StockBalanceCard({ row, showValue, expiry }: { row: StockRow; showValue: boolean; expiry?: ReactNode }) {
  const value = showValue ? valueText(row) : null
  return (
    <div className="space-y-2.5 text-sm">
      <div className="flex items-start justify-between gap-2">
        <span className="flex min-w-0 items-center gap-2 font-medium">
          <span className="flex size-8 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-primary">
            <Warehouse className="size-4" aria-hidden />
          </span>
          <span className="min-w-0 break-words [overflow-wrap:anywhere]"><WarehouseText row={row} /></span>
        </span>
        <ConditionBadge row={row} />
      </div>
      <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
        <Tag className="size-3.5 shrink-0" aria-hidden />
        <span className="min-w-0 break-words">{formatBrandName(row.brand_name)}</span>
      </p>
      <CardFields className="rounded-md bg-muted/40 p-2.5">
        <CardField label="Số lượng" numeric>{formatQuantity(row.qty)} {row.unit_name}</CardField>
        <CardField label="Lô">{row.lot_no}</CardField>
        {row.lot_no && expiry ? <CardField label="Hạn dùng">{expiry}</CardField> : null}
        <CardField label="Giá trị (VNĐ)" numeric className={value === 'Chưa có giá' ? '[&_dd]:font-normal [&_dd]:text-muted-foreground' : undefined}>{value}</CardField>
      </CardFields>
    </div>
  )
}

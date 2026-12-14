import { PackageCheck, PackageSearch } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { StockPlanLinesTable } from '@/modules/inventory/components/stock-plan-lines-table'
import { StockStatusPill } from '@/modules/inventory/components/stock-status-pill'
import type { StockPlan } from '@/modules/inventory/types/finished-stock'
import { stockPlanTone } from '@/modules/inventory/utils/finished-stock-rules'
import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_PLAN_STATUS_CODE as SP } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { formatDateTime } from '@/shared/utils/format-date'
import type { SalesOrderLine, StockCheckRow } from '../types/sales-order'
import { describeOrderStock, summarizeOrderStock } from '../utils/stock-choice'

interface SalesOrderStockNoticeProps {
  lines: SalesOrderLine[]
  checks: (StockCheckRow | undefined)[]
  /** Mở hộp chọn; bỏ trống khi người xem không được chọn. */
  onChoose?: () => void
}

/** Cảnh báo trên bảng dòng hàng: đơn không đủ tồn kho, hoặc kho đang đủ mà chưa chọn dùng. */
export function SalesOrderStockNotice({ lines, checks, onChoose }: SalesOrderStockNoticeProps) {
  const summary = summarizeOrderStock(lines, checks)
  const text = describeOrderStock(summary)
  if (!text) return null
  return (
    <div role="status" className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-warning/50 bg-warning/5 px-3 py-2 text-sm">
      <div className="min-w-0 flex-1">
        <p className="font-medium">{text.title}</p>
        <p className="text-muted-foreground">{text.body}</p>
      </div>
      {onChoose && summary.hasStock && (
        <Button type="button" size="sm" variant={summary.undecided > 0 ? 'default' : 'outline'} onClick={onChoose}>
          <PackageSearch />
          {summary.undecided > 0 ? 'Chọn dùng tồn kho' : 'Đổi lựa chọn'}
        </Button>
      )}
    </div>
  )
}

/** Thẻ *Hàng lấy từ tồn kho* trên đơn: trạng thái phương án, lý do trả lại, từng lô sẽ giao. */
export function SalesOrderStockPlanCard({ plan, onRechoose }: { plan: StockPlan; onRechoose?: () => void }) {
  const { can } = usePermission()
  const who = [plan.decided_by_name, plan.decided_by_name ? formatDateTime(plan.decided_at) : ''].filter(Boolean).join(' · ')
  return (
    <Card className="gap-4 py-4">
      <CardHeader className="min-h-9 flex flex-row items-center justify-between gap-3 border-b px-4 pb-3!">
        <CardTitle className="flex flex-wrap items-center gap-2 text-base text-navy dark:text-foreground">
          Hàng lấy từ tồn kho
          <StockStatusPill label={plan.status_label} tone={stockPlanTone(plan.status)} />
        </CardTitle>
        <span className="text-sm">
          {can('stock_plan', 'read') ? (
            <Link className="text-primary underline-offset-2 hover:underline" to={appRoutes.inventory.stockPlanDetail(plan.id)}>
              {plan.code}
            </Link>
          ) : (
            <span className="text-muted-foreground">{plan.code}</span>
          )}
        </span>
      </CardHeader>
      <CardContent className="space-y-3 px-4">
        {plan.status === SP.RETURNED && (
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-warning/50 bg-warning/5 px-3 py-2 text-sm">
            <div className="min-w-0 flex-1">
              <p className="font-medium">Điều phối trả lại: cần chọn lại</p>
              <p className="whitespace-pre-line text-muted-foreground">{[plan.return_reason, who].filter(Boolean).join('\n')}</p>
            </div>
            {onRechoose && (
              <Button type="button" size="sm" onClick={onRechoose}>
                <PackageSearch />
                Chọn lại
              </Button>
            )}
          </div>
        )}
        {plan.status !== SP.RETURNED && who && (
          <p className="flex items-center gap-1.5 text-sm text-muted-foreground">
            <PackageCheck className="size-4" aria-hidden="true" />
            {who}
            {plan.decision_note ? `: ${plan.decision_note}` : ''}
          </p>
        )}
        <StockPlanLinesTable lines={plan.lines ?? []} storageKey="customer.sales-order.stock-plan" />
      </CardContent>
    </Card>
  )
}

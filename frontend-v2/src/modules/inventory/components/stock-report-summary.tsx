import { AlertTriangle, ChevronDown, ChevronUp } from 'lucide-react'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import type { StockReportView } from '../hooks/use-stock-report-view'
import type { StockReportChartItem } from '../types/stock-report'
import { tileText } from '../utils/stock-report-chart'
import { ReportChartView } from './stock-report-charts'

/** Giá trị trên đường dẫn của ô lọc: `true` thành `1` (ô bool đọc `1`). */
function filterValue(value: string | number | boolean): string {
  return value === true ? '1' : value === false ? '' : String(value)
}

/**
 * Khối tóm tắt phía trên bảng báo cáo (plan 261219 mục 5, Q3: mặc định mở, gập được): ô số và tối đa một hình, máy chủ tính
 * trên toàn bộ dòng sau lọc. Bấm ô số có `filter` hoặc bấm một phần của hình là đặt ô lọc tương ứng (bấm lại phần đang lọc là
 * bỏ lọc); hình không có ô lọc mà dòng có kho vật lý thì bấm mở màn kho đó.
 */
export function StockReportSummary({ view }: { view: StockReportView }) {
  const [open, setOpen] = useState(true)
  const navigate = useNavigate()
  const { can } = usePermission()
  const tiles = view.result?.tiles ?? []
  const chart = view.result?.chart ?? null
  if (!tiles.length && !chart) return null

  const applyFilter = (filter: Record<string, string | number | boolean>) => {
    const changes = Object.fromEntries(Object.entries(filter).map(([key, value]) => [key, filterValue(value)]))
    const already = Object.entries(changes).every(([key, value]) => (view.values[key] ?? '') === value)
    view.changeFilters(already ? Object.fromEntries(Object.keys(changes).map((key) => [key, ''])) : changes)
  }
  const filterKey = chart?.filter_key
  const onSelect = (key: string, item?: StockReportChartItem) => {
    if (filterKey) applyFilter({ [filterKey]: key })
    else if (item?.site_id && can('warehouse', 'read')) navigate(appRoutes.inventory.warehouseDetail(item.site_id))
  }
  const canSelect = Boolean(filterKey) || (chart?.items ?? []).some((item) => item.site_id)

  return (
    <Card className="mb-4 shrink-0 gap-3 px-4 py-3">
      <div className="flex items-center justify-between gap-2">
        <h2 className="text-sm font-semibold">Tóm tắt</h2>
        <Button
          type="button"
          variant="ghost"
          size="sm"
          onClick={() => setOpen((value) => !value)}
          aria-expanded={open}
          aria-label={open ? 'Gập tóm tắt' : 'Mở tóm tắt'}
        >
          {open ? <ChevronUp className="size-4" /> : <ChevronDown className="size-4" />}
        </Button>
      </div>
      {open && (
        <div className="space-y-3">
          {tiles.length > 0 && (
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 xl:grid-cols-5">
              {tiles.map((tile) => {
                const active =
                  tile.filter &&
                  Object.entries(tile.filter).every(([key, value]) => (view.values[key] ?? '') === filterValue(value))
                const body = (
                  <>
                    <span className="flex items-center gap-1 text-xs text-muted-foreground">
                      {tile.tone === 'warning' && <AlertTriangle className="size-3.5 text-warning" aria-label="Cần xem" />}
                      {tile.label}
                    </span>
                    <span className="text-lg font-semibold tabular-nums">{tileText(tile)}</span>
                    {tile.hint && <span className="text-xs text-muted-foreground">{tile.hint}</span>}
                  </>
                )
                const className = cn(
                  'flex flex-col items-start gap-0.5 rounded-md border px-3 py-2 text-left',
                  tile.tone === 'warning' && 'border-warning/40 bg-warning/5',
                  active && 'ring-2 ring-foreground',
                )
                return tile.filter ? (
                  <button
                    key={tile.key}
                    type="button"
                    onClick={() => applyFilter(tile.filter ?? {})}
                    aria-pressed={Boolean(active)}
                    className={cn(className, 'hover:bg-accent/50')}
                  >
                    {body}
                  </button>
                ) : (
                  <div key={tile.key} className={className}>
                    {body}
                  </div>
                )
              })}
            </div>
          )}
          {chart && (
            <div className="space-y-1">
              <p className="text-xs font-medium text-muted-foreground">{chart.title}</p>
              <ReportChartView
                chart={chart}
                onSelect={canSelect ? onSelect : undefined}
                activeKey={filterKey ? view.values[filterKey] : undefined}
              />
            </div>
          )}
        </div>
      )}
    </Card>
  )
}

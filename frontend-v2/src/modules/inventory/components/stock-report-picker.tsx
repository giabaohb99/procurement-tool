import { ChevronsUpDown, Search, Star } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import { useReportPins } from '../hooks/use-report-pins'
import { useStockReports } from '../hooks/use-stock-reports'
import { buildReportSections } from '../utils/stock-report-picker'
import { getStockReportPath } from '../utils/stock-report-params'

interface StockReportPickerProps {
  /** Báo cáo đang mở (nút hiện tên báo cáo); bỏ trống ở trang tổng quan. */
  currentCode?: string
  className?: string
}

/**
 * Ô chọn mẫu báo cáo kho (plan 261219 mục 4.1): bấm mở danh sách có ô tìm (không dấu), chia nhóm theo mục đích, ngôi sao ghim
 * theo tài khoản; chọn một mẫu là mở báo cáo đó. Đặt ở đầu trang tổng quan và đầu màn từng báo cáo để đổi qua lại.
 */
export function StockReportPicker({ currentCode, className }: StockReportPickerProps) {
  const navigate = useNavigate()
  const { data } = useStockReports()
  const { pins, toggle } = useReportPins()
  const [open, setOpen] = useState(false)
  const [query, setQuery] = useState('')
  const items = useMemo(() => data?.items ?? [], [data])
  const sections = useMemo(() => buildReportSections(items, data?.groups, pins, query), [items, data?.groups, pins, query])
  const current = items.find((report) => report.code === currentCode)

  const choose = (code: string) => {
    setOpen(false)
    setQuery('')
    navigate(getStockReportPath(code))
  }
  const first = sections[0]?.items[0]

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button
          type="button"
          variant="outline"
          aria-label="Chọn mẫu báo cáo"
          className={cn('w-72 justify-between font-normal max-sm:w-full', className)}
        >
          <span className={cn('truncate', !current && 'text-muted-foreground')}>
            {current ? `${current.code} · ${current.title}` : 'Chọn mẫu báo cáo...'}
          </span>
          <ChevronsUpDown className="size-4 shrink-0 text-muted-foreground" />
        </Button>
      </PopoverTrigger>
      <PopoverContent align="end" className="w-[min(26rem,calc(100vw-2rem))] p-0">
        <div className="flex items-center gap-2 border-b px-3">
          <Search className="size-4 shrink-0 text-muted-foreground" />
          <Input
            autoFocus
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && first) {
                event.preventDefault()
                choose(first.code)
              }
            }}
            placeholder="Tìm tên, mã, việc cần xem..."
            aria-label="Tìm báo cáo"
            className="h-10 border-0 px-0 shadow-none focus-visible:ring-0"
          />
        </div>
        <div className="max-h-[60vh] overflow-y-auto py-1" role="listbox" aria-label="Mẫu báo cáo">
          {sections.length === 0 && (
            <p className="px-3 py-6 text-center text-sm text-muted-foreground">Không có báo cáo nào khớp.</p>
          )}
          {sections.map((section) => (
            <div key={section.key} role="group" aria-label={section.label}>
              <div className="px-3 pt-2 pb-1 text-xs font-semibold text-muted-foreground">{section.label}</div>
              {section.items.map((report) => {
                const pinned = pins.includes(report.code)
                return (
                  <div
                    key={report.code}
                    className={cn(
                      'flex items-center gap-1 pr-1 hover:bg-accent/60',
                      report.code === currentCode && 'bg-accent/40',
                    )}
                  >
                    <button
                      type="button"
                      role="option"
                      aria-selected={report.code === currentCode}
                      onClick={() => choose(report.code)}
                      title={report.description}
                      className="flex min-w-0 flex-1 items-baseline gap-2 px-3 py-1.5 text-left text-sm"
                    >
                      <span className="w-10 shrink-0 text-xs tabular-nums text-muted-foreground">{report.code}</span>
                      <span className="truncate">{report.title}</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => toggle(report.code)}
                      aria-pressed={pinned}
                      aria-label={pinned ? `Bỏ ghim ${report.code}` : `Ghim ${report.code}`}
                      className="rounded p-1.5 text-muted-foreground hover:text-foreground"
                    >
                      <Star className={cn('size-4', pinned && 'fill-warning text-warning')} />
                    </button>
                  </div>
                )
              })}
            </div>
          ))}
        </div>
      </PopoverContent>
    </Popover>
  )
}

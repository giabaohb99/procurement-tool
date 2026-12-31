import { ArrowRight } from 'lucide-react'

import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { cn } from '@/shared/utils/cn'
import { Skeleton } from '@/shared/ui/skeleton'
import { isProducedKind } from '../config/production-receipt-kinds'
import type { ProductionRequestLine, RequestReceipt } from '../types/production-request'
import type { ReceiptKind } from '../types/production-receipt'
import { stripe } from './grid-table'

const BACK_KIND = 5
const HOME_KIND = 4
const MAX_STEPS = 6

/** Gộp các phiếu cùng ngày, cùng việc thành một mốc. */
export function goodsSteps(items: RequestReceipt[]): { date: string; text: string; qty: number; tone: 'made' | 'home' | 'back' }[] {
  const steps = new Map<string, { date: string; text: string; qty: number; tone: 'made' | 'home' | 'back' }>()
  for (const item of items) {
    const tone = item.kind === HOME_KIND ? 'home' : item.kind === BACK_KIND ? 'back' : isProducedKind(item.kind as ReceiptKind) ? 'made' : null
    if (!tone) continue
    const key = `${item.doc_date}|${tone}`
    const step = steps.get(key) ?? { date: item.doc_date, text: { made: 'Làm xong', home: 'Về kho', back: 'Trả lại' }[tone], qty: 0, tone }
    steps.set(key, { ...step, qty: step.qty + Number(item.qty) })
  }
  const order = { made: 0, home: 1, back: 2 }
  return [...steps.values()].sort((a, b) => a.date.localeCompare(b.date) || order[a.tone] - order[b.tone])
}

/** Hàng của yêu cầu đang tới đâu: mỗi sản phẩm một thanh ba phần (đã về kho, còn ở nơi gia công, chưa làm) và các mốc theo ngày. */
export function RequestGoods({ lines, items }: { lines: ProductionRequestLine[]; items: RequestReceipt[] | undefined }) {
  if (!items) return <Skeleton className="h-32 w-full" />
  //  Hai dòng cùng mã thì gộp: phiếu nhập chỉ ghi mã hàng, không biết của dòng nào.
  const codes = [...new Set(lines.map((line) => line.product_code))]
  return (
    <div className="space-y-3">
      <p className="flex flex-wrap gap-x-4 gap-y-1 text-sm">
        <Legend className="bg-primary">Đã về kho công ty</Legend>
        <Legend className="bg-primary/40">Làm xong, còn ở nơi gia công</Legend>
        <Legend className="border bg-muted">Chưa làm</Legend>
      </p>
      <ul className="overflow-hidden rounded-lg border">
        {codes.map((code, index) => {
          const own = lines.filter((line) => line.product_code === code)
          const sum = (pick: (line: ProductionRequestLine) => string) => own.reduce((total, line) => total + (Number(pick(line)) || 0), 0)
          const need = sum((line) => line.qty)
          const home = Math.max(0, sum((line) => line.qty_received))
          const waiting = Math.max(0, sum((line) => line.qty_produced) - home)
          const left = Math.max(0, need - home - waiting)
          const total = Math.max(need, home + waiting) || 1
          const unit = own[0].unit_name.toLowerCase()
          const due = own.map((line) => line.need_date).filter(Boolean).sort()[0]
          const percent = need > 0 ? Math.round((home / need) * 100) : 0
          const steps = goodsSteps(items.filter((item) => item.product_code === code))
          return (
            <li key={code} className={cn('space-y-2 border-t p-4 first:border-t-0', stripe(index))}>
              <div className="flex flex-wrap items-baseline justify-between gap-x-4">
                <p><b>{code}</b> <span className="text-sm text-muted-foreground">{own[0].product_name}</span></p>
                <p className="text-sm"><b className={cn('text-lg tabular-nums', percent >= 100 && 'text-emerald-700 dark:text-emerald-400')}>{percent}%</b> đã về, cần {formatQuantity(need)} {unit}{due && ` trước ${formatDate(due)}`}</p>
              </div>
              <div role="img" aria-label={`${code}: đã về ${formatQuantity(home)}, còn ở nơi gia công ${formatQuantity(waiting)}, chưa làm ${formatQuantity(left)} ${unit}`} className="flex h-4 gap-0.5 overflow-hidden rounded-full border bg-muted">
                {home > 0 && <span className="bg-primary" style={{ width: `${(home / total) * 100}%` }} />}
                {waiting > 0 && <span className="bg-primary/40" style={{ width: `${(waiting / total) * 100}%` }} />}
              </div>
              <p className="flex flex-wrap gap-x-4 gap-y-1 text-sm">
                <span>Đã về <b className="tabular-nums">{formatQuantity(home)}</b></span>
                <span>Còn ở nơi gia công <b className="tabular-nums">{formatQuantity(waiting)}</b></span>
                <span>Chưa làm <b className="tabular-nums">{formatQuantity(left)}</b></span>
              </p>
              {steps.length > 0 && (
                <ol aria-label={`Các mốc của ${code}`} className="flex flex-wrap items-center gap-2 pt-1">
                  {steps.length > MAX_STEPS && <li className="text-xs text-muted-foreground">{steps.length - MAX_STEPS} mốc trước</li>}
                  {steps.slice(-MAX_STEPS).map((step, at) => (
                    <li key={`${step.date}${step.tone}`} className="flex items-center gap-2">
                      {at > 0 && <ArrowRight aria-hidden className="size-4 text-muted-foreground" />}
                      <span className="rounded-md border bg-card px-3 py-1 text-sm">
                        <span className="block text-xs text-muted-foreground">{formatDate(step.date)}</span>
                        <span className={cn(step.tone === 'back' && 'text-destructive')}>{step.text}</span> <b className="tabular-nums">{formatQuantity(step.qty)}</b>
                      </span>
                    </li>
                  ))}
                </ol>
              )}
            </li>
          )
        })}
      </ul>
    </div>
  )
}
const Legend = ({ className, children }: { className: string; children: React.ReactNode }) => <span className="inline-flex items-center gap-2"><span aria-hidden className={cn('h-3 w-5 rounded-sm', className)} />{children}</span>

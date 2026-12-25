import { ArrowDownLeft, ArrowRightLeft, ArrowUpRight, ChevronRight } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Card } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import type { StockItemMove } from '../types/stock-matrix'
import { qtyText, toNum } from '../utils/stock-matrix'

const RECENT_MOVES = 3

/** Ba lần nhập xuất gần nhất, ghi bằng chữ *Nhập 400 Kg* chứ không ghi +400 (người đi kho không hiểu dấu); bấm cả dòng mở phiếu kho, bấm Quay lại vẫn còn kết quả quét. */
export function ScanRecentMoves({ moves = [], unit = '' }: { moves?: StockItemMove[]; unit?: string | null }) {
  //  Máy chủ trả các dòng của tháng này, cũ trước.
  const recent = moves.slice(-RECENT_MOVES).reverse()
  if (recent.length === 0) return null
  return (
    <section aria-labelledby="scan-moves">
      <h3 id="scan-moves" className="mb-2 text-sm font-semibold">Nhập xuất gần nhất trong tháng</h3>
      <Card className="gap-0 overflow-hidden p-0">
        <ul className="divide-y text-sm">
          {recent.map((move, index) => {
            const isIn = (toNum(move.in_qty) ?? 0) > 0
            const Arrow = move.internal ? ArrowRightLeft : isIn ? ArrowDownLeft : ArrowUpRight
            const verb = move.internal ? 'Chuyển' : isIn ? 'Nhập' : 'Xuất'
            const tone = move.internal ? 'text-muted-foreground' : isIn ? 'text-emerald-700 dark:text-emerald-400' : 'text-destructive'
            const content = (
              <>
                <Arrow aria-hidden className={cn('size-5 shrink-0', tone)} />
                <div className="min-w-0 flex-1">
                  <p className={cn('font-semibold tabular-nums', tone)}>{verb} {qtyText(isIn ? move.in_qty : move.out_qty) || '0'} {unit}</p>
                  {move.reason && <p className="text-xs wrap-anywhere text-muted-foreground">{move.reason}</p>}
                  <p className="text-xs text-muted-foreground">{formatDate(move.date)} · <span className={cn(move.doc_id && 'font-medium text-primary')}>{move.doc_code}</span></p>
                </div>
                {toNum(move.balance_qty) !== null && (
                  <div className="text-right">
                    <p className="text-xs text-muted-foreground">Tồn sau đó</p>
                    <p className="font-medium tabular-nums">{qtyText(move.balance_qty) || '0'} {unit}</p>
                  </div>
                )}
              </>
            )
            return (
              <li key={move.id ?? index}>
                {move.doc_id ? (
                  <Link to={appRoutes.inventory.stockDocDetail(move.doc_id)} aria-label={`Mở phiếu ${move.doc_code}`} className="flex items-center gap-3 px-4 py-3 hover:bg-muted/50 active:bg-muted">
                    {content}<ChevronRight aria-hidden className="size-4 shrink-0 text-muted-foreground" />
                  </Link>
                ) : <div className="flex items-center gap-3 px-4 py-3">{content}</div>}
              </li>
            )
          })}
        </ul>
      </Card>
    </section>
  )
}

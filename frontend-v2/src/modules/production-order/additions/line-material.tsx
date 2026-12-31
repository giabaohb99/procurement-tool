import { useMaterialNeed } from '@/modules/production/hooks/use-bom-waste'
import type { MaterialNeedResult } from '@/modules/production/types/bom-waste'
import { BOM_LINE_ROLE, BOM_SUPPLIER_CODE, labelOf } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Skeleton } from '@/shared/ui/skeleton'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { GRID_TABLE, stripe } from './grid-table'
import { toPayload } from './line-extras'
import type { ExtraItem } from './store'
import { makeable, suggestSources, sumQty, type Source, type useSources } from './material-sources'

/** Vật tư tầng một, ghi rõ loại hàng và bên khác lo (nơi gia công, khách) nếu có. */
export const needLines = (result: MaterialNeedResult | undefined) =>
  (result?.lines ?? []).filter((line) => line.level === 1).map((line) => ({ ...line, role: labelOf(BOM_LINE_ROLE, String(line.line_roles[0])), other: line.effective_supplied_by === BOM_SUPPLIER_CODE.PROCESSOR ? 'Nơi gia công' : line.effective_supplied_by === BOM_SUPPLIER_CODE.CLIENT ? 'Khách' : '' }))
export type NeedLine = ReturnType<typeof needLines>[number]
/** Vật tư của một định mức cho một số lượng, đã cộng hao hụt. */
export function useNeed(bomId: number, qty: number, extras: ExtraItem[] = []) {
  const need = useMaterialNeed(bomId, bomId ? qty : 0, toPayload(extras))
  return { ...need, lines: needLines(need.data) }
}

export interface Verdict { ready: boolean; short: string[]; borrow: string[]; max: number; limit: string; /** Làm được tối đa nếu mượn cả thương hiệu khác. */ maxAll: number }
/** Đánh giá một định mức với tồn hiện có: thiếu món nào, phải mượn thương hiệu khác món nào, làm được tối đa bao nhiêu. */
export function judge(lines: NeedLine[], qty: number, sourcesOf: (code: string) => Source[], brand: string): Verdict {
  const ours = lines.filter((line) => !line.other && line.component_code)
  const checked = ours.map((line) => ({ name: line.component_name || line.component_text, ...suggestSources(Number(line.qty), sourcesOf(line.component_code), brand) }))
  const per = ours.map((line) => ({ code: line.component_code, name: line.component_name || line.component_text, per: Number(line.qty) / qty }))
  const most = makeable(per, sourcesOf, brand)
  return { ready: checked.every((item) => item.missing === 0), short: checked.filter((item) => item.missing > 0).map((item) => item.name), borrow: checked.filter((item) => item.takes.some((take) => take.take > 0 && !take.own)).map((item) => item.name), max: most?.qty ?? 0, limit: most?.limit ?? '', maxAll: makeable(per, sourcesOf, '')?.qty ?? 0 }
}

/** *Định mức 1.500, hao hụt 2% là 30*: số phải cấp ra từ đâu. Không hao hụt thì không ghi. */
export function LossNote({ line }: { line: NeedLine }) {
  return Number(line.waste_qty) > 0 && <span className="block text-xs whitespace-nowrap text-muted-foreground">{formatQuantity(line.net_qty)} + hao hụt {formatQuantity(line.loss_pct)}%</span>
}

/** Vật tư của một định mức, kho là cột như màn Kho tổng: mỗi ô là số đang có ở kho đó, chữ nhỏ là số máy gợi ý lấy. */
export function NeedMatrix({ lines, sites, stock, brand }: { lines: NeedLine[]; sites: string[]; stock: ReturnType<typeof useSources>; brand: string }) {
  if (stock.loading) return <Skeleton className="h-40 w-full" />
  return (
    <Table containerClassName={GRID_TABLE}>
      <TableHeader><TableRow className="bg-row-head hover:bg-row-head">
        {['Vật tư', 'Loại hàng', 'Phải cấp'].map((head) => <TableHead key={head} className={cn(head === 'Phải cấp' && 'text-right')}>{head}</TableHead>)}
        {stock.allowed ? <>{sites.map((site) => <TableHead key={site} className="max-w-36 text-right whitespace-normal">{site}</TableHead>)}<TableHead className="text-right">Tổng có</TableHead><TableHead className="text-right">Thiếu</TableHead></> : <TableHead>Tồn kho</TableHead>}
      </TableRow></TableHeader>
      <TableBody>{lines.map((line, index) => {
        const need = Number(line.qty)
        const { takes, missing } = suggestSources(need, stock.sourcesOf(line.component_code), brand)
        return (
          <TableRow key={index} className={cn('align-top', stripe(index))}>
            <TableCell className="whitespace-normal"><b>{line.component_code}</b><span className="block text-sm">{line.component_name || line.component_text}</span></TableCell>
            <TableCell>{line.role}</TableCell>
            <TableCell className="text-right tabular-nums"><b>{formatQuantity(need)}</b> {line.unit_name}<LossNote line={line} /></TableCell>
            {!stock.allowed ? <TableCell className="text-muted-foreground">Cần quyền xem Kho</TableCell> : line.other ? <TableCell colSpan={sites.length + 2} className="text-muted-foreground">{line.other} lo, không lấy kho mình</TableCell> : <>
              {sites.map((site) => {
                const here = takes.filter((take) => take.site === site)
                return (
                  <TableCell key={site} className="text-right tabular-nums">
                    {here.length === 0 ? <span className="text-muted-foreground">0</span> : here.map((take) => (
                      <span key={take.brand} className={cn('block', !take.own && 'text-muted-foreground')}>
                        {(brand === '' || !take.own) && <span className="mr-1 text-xs text-muted-foreground">{take.brand || 'dùng chung'}</span>}{formatQuantity(take.qty)}
                        {take.take > 0 && <span className={cn('block text-xs font-medium', take.own ? 'text-primary' : 'text-warning')}>{take.own ? 'lấy' : 'mượn'} {formatQuantity(take.take)}</span>}
                      </span>
                    ))}
                  </TableCell>
                )
              })}
              <TableCell className="text-right font-semibold tabular-nums">{formatQuantity(sumQty(takes))}</TableCell>
              <TableCell className="text-right tabular-nums">{missing > 0 ? <b className="text-destructive">{formatQuantity(missing)}</b> : <span className="text-emerald-700 dark:text-emerald-400">Đủ</span>}</TableCell>
            </>}
          </TableRow>
        )
      })}</TableBody>
    </Table>
  )
}

export function VerdictBadge({ verdict }: { verdict: Verdict }) {
  const [text, tone] = verdict.short.length ? [`Thiếu ${verdict.short.length} món`, 'danger' as const] : verdict.borrow.length ? [`Đủ, mượn ${verdict.borrow.length} món`, 'pending' as const] : ['Đủ vật tư', 'done' as const]
  return <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[tone])}>{text}</Badge>
}

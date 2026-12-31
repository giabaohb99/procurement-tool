import { useState } from 'react'
import { toast } from 'sonner'

import { Label } from '@/shared/ui/label'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { DateCellInput } from '../components/date-cell-input'
import { ReasonDialog } from '../components/reason-dialog'
import { canEditOrderDate } from '../config/order-dates'
import type { OrderDatesPatch, ProductionOrderDetail } from '../types/production-order'
import { GRID_TABLE, stripe } from './grid-table'
import { dayGap, lineDate, nowIso, readAdditions, spanText, updateAdditions, useAdditions } from './store'

type Field = 'ready' | 'expected'
const SHARED = { ready: 'material_ready_date', expected: 'expected_date' } as const
const LABEL = { ready: 'NCC đủ NVL', expected: 'Dự kiến có hàng' } as const

/** Ngày theo từng sản phẩm; ngày chung của đơn (đang lưu ở máy chủ) luôn là ngày muộn nhất. */
export function LineDateInput({ order, lineId, field, needDate, label, onPatchDates }: { order: ProductionOrderDetail; lineId: number; field: Field; needDate?: string | null; label: string; onPatchDates?: (patch: OrderDatesPatch) => Promise<unknown> }) {
  const store = useAdditions()
  const shared = order[SHARED[field]]
  const value = lineDate(store, lineId, field, shared)
  const changes = field === 'ready' ? 0 : store.dates[lineId]?.log.filter((item) => item.from).length ?? 0
  //  Đổi ngày dự kiến đã ghi thì phải nói lý do (chủ dự án 31/12); ghi lần đầu thì không hỏi. `round` dựng lại ô ngày khi bỏ đổi.
  const [asking, setAsking] = useState<string | null>(null)
  const [round, setRound] = useState(0)
  const change = (next: string) => (field === 'expected' && value ? setAsking(next) : void save(next, ''))
  const save = async (next: string, why: string) => {
    updateAdditions((draft) => {
      //  Lần đầu tách ngày riêng thì chốt ngày đang có cho mọi dòng, kẻo dòng khác chạy theo ngày chung mới.
      for (const line of order.lines) {
        const own = (draft.dates[line.id] ??= { log: [] })
        own[field] ??= shared ?? ''
      }
      const own = draft.dates[lineId]
      if (field === 'expected') own.log.push({ at: nowIso(), from: value, to: next, why })
      own[field] = next
    })
    const latest = order.lines.map((line) => lineDate(readAdditions(), line.id, field, shared)).filter(Boolean).sort().at(-1) ?? null
    try {
      if (latest !== (shared ?? null)) await onPatchDates?.({ [SHARED[field]]: latest })
      toast.success(`Đã lưu ${LABEL[field]}`)
    } catch { /* lỗi máy chủ đã được báo */ }
  }
  const gap = field === 'expected' && value && needDate ? dayGap(value, needDate) : null
  return (
    <div className="space-y-1">
      {onPatchDates && canEditOrderDate(order, SHARED[field]) ? <DateCellInput key={round} size="sm" aria-label={label} value={value} onChange={change} /> : <span>{formatDate(value) || <span className="text-muted-foreground">Chưa có</span>}</span>}
      {(gap !== null || changes > 0) && (
        <p className="text-xs whitespace-nowrap">
          {gap !== null && <span className={gap < 0 ? 'text-destructive' : 'text-emerald-700 dark:text-emerald-400'}>{gap < 0 ? `Muộn ${-gap} ngày` : gap ? `Sớm ${gap} ngày` : 'Đúng hẹn'}</span>}
          {changes > 0 && <span className="text-muted-foreground">{gap !== null && ', '}đổi {changes} lần</span>}
        </p>
      )}
      <ReasonDialog
        open={asking !== null}
        onOpenChange={(open) => { if (!open) { setAsking(null); setRound((at) => at + 1) } }}
        title="Đổi ngày dự kiến có hàng"
        description={asking !== null && <ShiftText code={order.lines.find((line) => line.id === lineId)?.product_code ?? ''} from={value} to={asking} />}
        label="Lý do đổi ngày"
        confirmText="Lưu ngày mới"
        cancelText="Giữ ngày cũ"
        onConfirm={(why) => { const next = asking ?? ''; setAsking(null); void save(next, why) }}
      />
    </div>
  )
}

/** *SXDEMO01: từ 12/01/2027 sang 15/01/2027, lùi 3 ngày*. */
function ShiftText({ code, from, to }: { code: string; from: string; to: string }) {
  const gap = to ? dayGap(from, to) : 0
  return <>{code}: {to ? `từ ${formatDate(from)} sang ${formatDate(to)}, ${gap > 0 ? `lùi ${gap}` : `sớm hơn ${-gap}`} ngày` : `bỏ ngày ${formatDate(from)}`}</>
}

/** Chữ ở Thông tin chung: muộn nhất, kèm sớm nhất. */
export function SharedDateSummary({ order, field }: { order: ProductionOrderDetail; field: Field }) {
  const store = useAdditions()
  const values = order.lines.map((line) => lineDate(store, line.id, field, order[SHARED[field]])).filter(Boolean).sort()
  const last = values.at(-1)
  if (!last) return <span className="text-muted-foreground">Chưa có, ghi ở bảng Sản phẩm</span>
  return (
    <>
      <span className="text-base font-semibold">{formatDate(last)}</span>
      <span className="block text-xs text-muted-foreground">
        {values[0] === last ? 'Mọi sản phẩm cùng ngày' : `Muộn nhất. Sớm nhất ${formatDate(values[0])}`}
        {values.length < order.lines.length && `, ${values.length}/${order.lines.length} sản phẩm có ngày`}
      </span>
    </>
  )
}

/** Lịch sử đổi ngày dự kiến của mọi sản phẩm trong đơn (hoặc một sản phẩm), nằm dưới bảng Sản phẩm; lần mới nhất đứng trước. */
export function DateHistory({ order, lineId }: { order: ProductionOrderDetail; lineId?: number }) {
  const { dates } = useAdditions()
  const rows = order.lines.filter((line) => !lineId || line.id === lineId).flatMap((line) => {
    const log = dates[line.id]?.log ?? []
    return log.map((item, index) => ({ line, item, index, before: log[index - 1] }))
  }).filter((row) => row.item.from).sort((a, b) => b.item.at.localeCompare(a.item.at))
  if (!rows.length) return <p className="text-sm text-muted-foreground">Ngày dự kiến có hàng chưa đổi lần nào.</p>
  return (
    <details open={rows.length <= 5} className="text-sm">
      <summary className="cursor-pointer font-semibold">Lịch sử đổi ngày dự kiến có hàng ({rows.length} lần)</summary>
      <Table containerClassName={`mt-2 ${GRID_TABLE}`}>
        <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['Ghi lúc', ...(lineId ? [] : ['Sản phẩm']), 'Ngày cũ', 'Ngày mới', 'Thay đổi', 'Cách lần trước', 'Lý do'].map((head) => <TableHead key={head}>{head}</TableHead>)}</TableRow></TableHeader>
        <TableBody>{rows.map(({ line, item, index, before }, at) => {
          const gap = item.to ? dayGap(item.from, item.to) : 0
          return (
            <TableRow key={`${line.id}-${item.at}`} className={stripe(at)}>
              <TableCell>{formatDateTime(item.at)}</TableCell>{!lineId && <TableCell className="font-semibold">{line.product_code}</TableCell>}<TableCell>{formatDate(item.from)}</TableCell><TableCell className="font-semibold">{formatDate(item.to) || 'Bỏ ngày'}</TableCell>
              <TableCell>{gap > 0 ? <span className="text-destructive">Lùi {gap} ngày</span> : gap < 0 ? <span className="text-emerald-700 dark:text-emerald-400">Sớm {-gap} ngày</span> : ''}</TableCell>
              <TableCell>{before && spanText((new Date(item.at).getTime() - new Date(before.at).getTime()) / 36e5)}</TableCell>
              <TableCell><input aria-label={`Lý do đổi ngày ${line.product_code}`} className="h-8 w-full min-w-40 rounded-md border bg-card px-2 text-sm" placeholder="Ghi lý do" defaultValue={item.why} onBlur={(event) => updateAdditions((draft) => { draft.dates[line.id].log[index].why = event.target.value })} /></TableCell>
            </TableRow>
          )
        })}</TableBody>
      </Table>
    </details>
  )
}

/**
 * Ô ngày chung ở Thông tin chung của đơn nháp: ghi là áp cho mọi sản phẩm. Đổi ngày dự kiến đã có thì hỏi lý do như ô của từng dòng.
 */
export function SharedDateInput({ order, field, label, onPatchDates }: { order: ProductionOrderDetail; field: Field; label: string; onPatchDates: (patch: OrderDatesPatch) => Promise<unknown> }) {
  const store = useAdditions()
  const shared = order[SHARED[field]] ?? ''
  const [asking, setAsking] = useState<string | null>(null)
  const [round, setRound] = useState(0)
  const save = async (next: string, why: string) => {
    try {
      await onPatchDates({ [SHARED[field]]: next || null })
      updateAdditions((draft) => {
        for (const line of order.lines) {
          const own = (draft.dates[line.id] ??= { log: [] })
          const before = lineDate(store, line.id, field, shared)
          if (field === 'expected' && before !== next) own.log.push({ at: nowIso(), from: before, to: next, why })
          own[field] = next
        }
      })
      toast.success(`Đã lưu ${LABEL[field]}`)
    } catch { setRound((at) => at + 1) }
  }
  return (
    <>
      <Label htmlFor={`order-${field}-shared`} className="mb-1.5">{label}</Label>
      <DateCellInput key={round} id={`order-${field}-shared`} aria-label={label} value={shared} onChange={(next) => (field === 'expected' && shared ? setAsking(next) : void save(next, ''))} />
      <ReasonDialog open={asking !== null} onOpenChange={(open) => { if (!open) { setAsking(null); setRound((at) => at + 1) } }} title="Đổi ngày dự kiến có hàng" description={asking !== null && <ShiftText code="Mọi sản phẩm trong đơn" from={shared} to={asking} />} label="Lý do đổi ngày" confirmText="Lưu ngày mới" cancelText="Giữ ngày cũ" onConfirm={(why) => { const next = asking ?? ''; setAsking(null); void save(next, why) }} />
    </>
  )
}

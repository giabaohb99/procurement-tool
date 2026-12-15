import { ChevronDown, Eye } from 'lucide-react'
import { useMemo, useState } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { sortRowsByCell, type CellGetters } from '@/shared/utils/sort-rows-by-cell'
import { useFormulaViewStats } from '../hooks/use-formula-view-stats'
import type { FormulaViewStatsRow } from '../types/formula-view-session'
import { formatViewDuration } from '../utils/format-view-duration'

type Row = FormulaViewStatsRow & { id: number }

const PERIODS = [30, 90, 365] as const
const SILENT_HINT =
  'Lượt mở bản không có số đo: phiên rỗng (đóng ngay hoặc không gửi số đo), hoặc mở qua in, xuất, bung, tra ngược, hoặc trình duyệt chặn đo. Là tín hiệu để hỏi lại, không phải kết luận.'

const silentOf = (r: FormulaViewStatsRow) => r.silent_sessions + r.unmeasured_views

const getters: CellGetters<Row> = {
  user_name: (r) => r.user_name,
  sessions: (r) => r.sessions,
  span_seconds: (r) => r.span_seconds,
  visible_seconds: (r) => r.visible_seconds,
  active_seconds: (r) => r.active_seconds,
  longest_active_seconds: (r) => r.longest_active_seconds,
  last_viewed_at: (r) => r.last_viewed_at,
  silent: silentOf,
}

const duration = (key: keyof FormulaViewStatsRow) => (r: Row) => formatViewDuration(r[key] as number)

const columns: DataTableColumn<Row>[] = [
  { key: 'user_name', header: 'Người xem', width: 160, hideable: false, wrap: true, sortable: true, cell: (r) => r.user_name },
  { key: 'sessions', header: 'Số phiên', width: 105, align: 'right', sortable: true, cell: (r) => r.sessions },
  {
    key: 'span_seconds', header: 'Khoảng phiên', group: 'Máy chủ thấy', width: 130, align: 'right', sortable: true,
    headerTitle: 'Từ lúc mở tới nhịp cuối, do máy chủ tự thấy; số duy nhất không do trình duyệt khai.',
    cell: duration('span_seconds'),
  },
  {
    key: 'visible_seconds', header: 'Hiện trên màn', group: 'Trình duyệt khai', width: 130, align: 'right', sortable: true,
    headerTitle: 'Lớn hơn khoảng phiên nghĩa là nhiều tab cùng hiện.', cell: duration('visible_seconds'),
  },
  { key: 'active_seconds', header: 'Chủ động', group: 'Trình duyệt khai', width: 110, align: 'right', sortable: true, cell: duration('active_seconds') },
  { key: 'longest_active_seconds', header: 'Phiên dài nhất', group: 'Trình duyệt khai', width: 130, align: 'right', sortable: true, cell: duration('longest_active_seconds') },
  { key: 'last_viewed_at', header: 'Lần xem cuối', width: 150, sortable: true, cell: (r) => formatDateTime(r.last_viewed_at) },
  {
    key: 'silent', header: 'Không đo được', width: 150, align: 'right', sortable: true, headerTitle: SILENT_HINT,
    cell: (r) => <span title={SILENT_HINT}>{silentOf(r)}</span>,
  },
]

function Body({ bomId }: { bomId: number }) {
  const [days, setDays] = useState<number>(90)
  const [sort, setSort] = useState<{ by: string; dir: 'asc' | 'desc' }>({ by: 'span_seconds', dir: 'desc' })
  const stats = useFormulaViewStats(bomId, days, true)
  const status = (stats.error as { response?: { status?: number } } | null)?.response?.status
  const denied = status === 403 || status === 404

  const rows = useMemo<Row[]>(
    () => sortRowsByCell((stats.data?.items ?? []).map((r) => ({ ...r, id: r.user_id })), sort.by, sort.dir, getters),
    [stats.data, sort],
  )

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2 text-sm">
        <span className="text-muted-foreground">Trong</span>
        <Select value={String(days)} onValueChange={(v) => setDays(Number(v))}>
          <SelectTrigger className="h-8 w-44 text-xs" aria-label="Kỳ thống kê">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {PERIODS.map((p) => (
              <SelectItem key={p} value={String(p)}>{p} ngày gần nhất</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {denied ? (
        <p className="py-4 text-center text-sm text-muted-foreground">Bạn không có quyền xem số liệu của bản này.</p>
      ) : (
        <DataTable
          columns={columns}
          rows={rows}
          getRowId={(r) => r.user_id}
          idColumn={false}
          isLoading={stats.isLoading}
          isError={stats.isError}
          emptyMessage="Chưa ai mở công thức của bản này trong kỳ."
          storageKey="production.bom-view-stats"
          sortBy={sort.by}
          sortDir={sort.dir}
          onSortChange={(by, dir) => setSort({ by, dir })}
          mobileCard={(r) => (
            <div className="space-y-0.5 text-sm">
              <div className="flex items-center justify-between gap-2">
                <span className="font-medium">{r.user_name}</span>
                <span className="tabular-nums">{r.sessions} phiên</span>
              </div>
              <p className="text-xs text-muted-foreground">
                Khoảng phiên {formatViewDuration(r.span_seconds)} · hiện {formatViewDuration(r.visible_seconds)} · chủ động{' '}
                {formatViewDuration(r.active_seconds)} · dài nhất {formatViewDuration(r.longest_active_seconds)}
              </p>
              <p className="text-xs text-muted-foreground">
                Xem cuối {formatDateTime(r.last_viewed_at)} · không đo được {silentOf(r)}
              </p>
            </div>
          )}
        />
      )}

      <p className="max-w-prose text-xs text-muted-foreground">
        Số tham khảo, không phải bằng chứng. Số đo là cận trên của thời gian hoạt động máy chủ chấp nhận, không phải cận dưới của
        thời gian đọc thật: 0 phút không có nghĩa là không đọc. Không đo được nhìn qua vai, chụp màn hình, chép tay.
      </p>
    </div>
  )
}

/**
 * Khối *Ai đã xem bản này* (duoc-CR-818). Chỉ dựng ở nơi gọi khi người xem có `bom.approve`; thân chỉ dựng khi mở lần đầu
 * nên chưa mở thì không có lượt gọi API nào.
 */
export function BomViewStatsPanel({ bomId, className }: { bomId: number; className?: string }) {
  const [open, setOpen] = useState(false)
  return (
    <section className={cn('rounded-lg border bg-card', className)}>
      <button
        type="button"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
        className="flex w-full cursor-pointer items-center gap-2 px-3 py-2.5 text-left text-sm font-semibold hover:bg-muted/50 sm:px-4"
      >
        <ChevronDown className={cn('size-4 transition-transform', !open && '-rotate-90')} aria-hidden />
        <Eye className="size-4 text-muted-foreground" aria-hidden />
        Ai đã xem bản này
      </button>
      {open && (
        <div className="border-t p-3 sm:p-4">
          <Body bomId={bomId} />
        </div>
      )}
    </section>
  )
}

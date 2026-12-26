import { Plus, Undo2, XCircle } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { createSelectionColumn, DataTable, type DataTableColumn } from '@/shared/data-table'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'

import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { ReasonDialog } from './reason-dialog'
import { useCompanyOptions, useProcessorOptions, useRestoreRemaining, useSkipRemaining, useWaitingLines } from '../hooks/use-production-orders'
import type { WaitingLine } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { readFieldErrors } from '../utils/order-line-draft'
import { parseLineIds } from '../utils/parse-line-ids'
import { formatIsoDate } from '../utils/parse-typed-date'

const ALL = 'all'
/** Tham số URL của thẻ Chờ lên đơn; `lines` là các dòng yêu cầu đánh dấu sẵn (mở từ nút Lên đơn của yêu cầu). */
export const WAITING_URL_KEYS = { company: 'company', wish: 'wish', skipped: 'skipped', lines: 'lines', page: 'wpage', size: 'wsize' } as const
const P = WAITING_URL_KEYS

const positiveInt = (raw: string | null, fallback: number) => (Number.isInteger(Number(raw)) && Number(raw) >= 1 ? Number(raw) : fallback)

/**
 * Thẻ *Chờ lên đơn* của M5 (hợp đồng 6.2): các dòng yêu cầu đã duyệt còn số chưa lên đơn. Tick dòng rồi bấm
 * *Lên đơn* sang trang tạo đơn. Nút *Bỏ phần còn lại* trên từng dòng (plan mục 15 điều 19) bắt ghi lý do;
 * bật *Đã bỏ phần còn lại* để xem các dòng đã bỏ và *Hoàn lại* (Quản lý sản xuất). Máy chủ báo ai bấm được
 * qua `can_skip` / `can_restore`.
 */
export function WaitingLinesTable() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const search = useUrlSearchParam('wq')
  const selection = useRowSelection()
  const skip = useSkipRemaining()
  const restore = useRestoreRemaining()
  const [skipping, setSkipping] = useState<WaitingLine | null>(null)
  const [skipError, setSkipError] = useState('')
  const page = positiveInt(searchParams.get(P.page), 1)
  const pageSize = Math.min(200, positiveInt(searchParams.get(P.size), appConfig.defaultPageSize))
  const company = Number(searchParams.get(P.company)) || undefined
  const wish = Number(searchParams.get(P.wish)) || undefined
  const showSkipped = searchParams.get(P.skipped) === '1'
  const q = search.debouncedValue.trim()
  const { data, isLoading, isError, refetch } = useWaitingLines({
    q: q || undefined,
    company_id: company,
    wish_processor_id: wish,
    skipped: showSkipped ? 1 : undefined,
    page,
    page_size: pageSize,
  })
  const { data: companies } = useCompanyOptions()
  const { data: processors } = useProcessorOptions()
  const canCreate = can(PRODUCTION_ENTITY.order, 'create')
  const canReadRequest = can(PRODUCTION_ENTITY.request, 'read')

  //  Đánh dấu sẵn các dòng ghi trên URL đúng một lần lúc mở thẻ.
  const preselected = useRef(false)
  useEffect(() => {
    if (preselected.current) return
    preselected.current = true
    const ids = parseLineIds(searchParams.get(P.lines))
    if (ids.length) selection.replace(ids)
  }, [searchParams, selection])

  const rows = data?.items
  const idsOnPage = useMemo(() => (rows ?? []).map((r) => r.request_line_id), [rows])
  const allOnPageSelected = idsOnPage.length > 0 && idsOnPage.every((id) => selection.selectedIds.has(id))
  const someOnPageSelected = idsOnPage.some((id) => selection.selectedIds.has(id))
  const filtering = Boolean(q) || Boolean(company) || Boolean(wish)
  const setFilter = (key: string) => (value: string) => setUrl({ [key]: value === ALL ? null : value, [P.page]: null })

  const onRestore = async (row: WaitingLine) => {
    const ok = await confirm({
      title: 'Hoàn lại phần đã bỏ?',
      message: `Dòng ${row.product_code} của ${row.request_code} sẽ chờ lên đơn lại ${formatQty(row.qty_skipped)}.`,
      confirmLabel: 'Hoàn lại',
      tone: 'default',
    })
    if (!ok) return
    restore.mutate(row.request_line_id, {
      onSuccess: () => toast.success('Đã hoàn lại phần còn lại'),
      onError: (error) => toast.error(extractErrorMessage(error)),
    })
  }

  const columns = useMemo<DataTableColumn<WaitingLine>[]>(() => {
    const list: DataTableColumn<WaitingLine>[] = []
    if (!showSkipped && canCreate) {
      list.push(
        createSelectionColumn<WaitingLine>({
          getRowId: (r) => r.request_line_id,
          selectedIds: selection.selectedIds,
          onToggleRow: selection.toggleRow,
          onToggleAllOnPage: () => selection.toggleAllOnPage(idsOnPage),
          allOnPageSelected,
          someOnPageSelected,
          getRowLabel: (r) => `${r.request_code} ${r.product_code}`,
        }),
      )
    }
    list.push(
      {
        key: 'request_code',
        header: 'Yêu cầu',
        width: 120,
        hideable: false,
        cell: (r) =>
          canReadRequest ? (
            <Link to={appRoutes.production.requestDetail(r.request_id)} className="font-medium text-primary hover:underline" onClick={(e) => e.stopPropagation()}>
              {r.request_code}
            </Link>
          ) : (
            <span className="font-medium">{r.request_code}</span>
          ),
      },
      { key: 'product_code', header: 'Mã hàng', width: 100, cell: (r) => <span className="font-medium">{r.product_code}</span> },
      { key: 'product_name', header: 'Tên hàng', width: 200, cell: (r) => <span className="truncate" title={r.product_name}>{r.product_name}</span> },
      { key: 'company_name', header: 'Công ty', width: 120, cell: (r) => r.company_name },
      { key: 'qty', header: 'Số yêu cầu', width: 105, align: 'right', headerAlign: 'right', cell: (r) => <span className="tabular-nums">{formatQty(r.qty)}</span> },
      { key: 'qty_ordered', header: 'Đã lên đơn', width: 105, align: 'right', headerAlign: 'right', cell: (r) => <span className="tabular-nums">{formatQty(r.qty_ordered)}</span> },
    )
    if (showSkipped) {
      list.push(
        { key: 'qty_skipped', header: 'Đã bỏ', width: 95, align: 'right', headerAlign: 'right', cell: (r) => <span className="font-medium tabular-nums">{formatQty(r.qty_skipped)}</span> },
        { key: 'skip_reason', header: 'Lý do bỏ', width: 220, wrap: true, cell: (r) => r.skip_reason },
        {
          key: 'skipped_by_name',
          header: 'Người bỏ',
          width: 170,
          cell: (r) => (
            <span className="truncate">
              {r.skipped_by_name}
              {r.skipped_at ? <span className="text-muted-foreground"> · {formatDate(r.skipped_at)}</span> : null}
            </span>
          ),
        },
        {
          key: 'restore',
          header: '',
          width: 110,
          hideable: false,
          cell: (r) =>
            r.can_restore ? (
              <Button type="button" size="sm" variant="ghost" className="h-7" disabled={restore.isPending} onClick={(e) => { e.stopPropagation(); void onRestore(r) }}>
                <Undo2 className="size-3.5" />
                Hoàn lại
              </Button>
            ) : null,
        },
      )
    } else {
      list.push(
        { key: 'qty_remaining', header: 'Còn chờ', width: 95, align: 'right', headerAlign: 'right', cell: (r) => <span className="font-semibold tabular-nums">{formatQty(r.qty_remaining)}</span> },
        { key: 'need_date', header: 'Ngày cần hàng', width: 120, cell: (r) => <span className="tabular-nums">{formatIsoDate(r.need_date)}</span> },
        { key: 'wish_processor_name', header: 'Nơi gia công mong muốn', width: 180, cell: (r) => r.wish_processor_name },
        {
          key: 'skip',
          header: '',
          width: 150,
          hideable: false,
          cell: (r) =>
            r.can_skip ? (
              <Button type="button" size="sm" variant="ghost" className="h-7 text-muted-foreground" onClick={(e) => { e.stopPropagation(); setSkipping(r) }}>
                <XCircle className="size-3.5" />
                Bỏ phần còn lại
              </Button>
            ) : null,
        },
      )
    }
    return list
    // eslint-disable-next-line react-hooks/exhaustive-deps -- onRestore chỉ đọc mutate ổn định
  }, [showSkipped, canCreate, canReadRequest, selection, idsOnPage, allOnPageSelected, someOnPageSelected, restore.isPending])

  const picked = selection.selectedIds.size
  const goCreate = () => void navigate(appRoutes.production.orderNewFromLines([...selection.selectedIds]))

  return (
    <>
      <p className="mb-2 text-sm text-muted-foreground">
        Các dòng yêu cầu đã duyệt, còn số chưa lên đơn. Tick dòng rồi bấm Lên đơn; nhiều dòng cùng nơi gia công đi chung một
        đơn.
      </p>
      <DataTable
        toolbarClassName="gap-2"
        filtersActive={filtering}
        onResetFilters={() => {
          search.setValue('')
          setUrl({ wq: null, [P.company]: null, [P.wish]: null, [P.page]: null })
        }}
        toolbar={
          <>
            <SearchField value={search.value} onChange={(v) => { search.setValue(v); if (page !== 1) setUrl({ [P.page]: null }) }} placeholder="Tìm mã hàng, số yêu cầu…" className="w-full md:max-w-xs md:flex-1 md:basis-56" />
            <Select value={company ? String(company) : ALL} onValueChange={setFilter(P.company)}>
              <SelectTrigger className="h-9 w-full md:w-40" aria-label="Công ty">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value={ALL}>Tất cả công ty</SelectItem>
                {(companies ?? []).map((c) => (
                  <SelectItem key={c.id} value={String(c.id)}>
                    {c.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Select value={wish ? String(wish) : ALL} onValueChange={setFilter(P.wish)}>
              <SelectTrigger className="h-9 w-full md:w-48" aria-label="Nơi gia công mong muốn">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value={ALL}>Mọi nơi gia công mong muốn</SelectItem>
                {(processors ?? []).map((p) => (
                  <SelectItem key={p.id} value={String(p.id)}>
                    {p.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Button
              type="button"
              size="sm"
              variant="outline"
              aria-pressed={showSkipped}
              className={cn('h-9', showSkipped && 'border-primary bg-primary/10 text-primary hover:bg-primary/15')}
              onClick={() => setUrl({ [P.skipped]: showSkipped ? null : '1', [P.page]: null })}
            >
              Đã bỏ phần còn lại
            </Button>
          </>
        }
        toolbarEnd={
          !showSkipped && canCreate ? (
            <Button type="button" size="sm" className="h-9" disabled={!picked} onClick={goCreate}>
              <Plus className="size-4" />
              {picked ? `Lên đơn (${picked} dòng)` : 'Lên đơn'}
            </Button>
          ) : null
        }
        columns={columns}
        rows={rows}
        getRowId={(r) => r.request_line_id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => void refetch()}
        onRowClick={!showSkipped && canCreate ? (r) => selection.toggleRow(r.request_line_id) : undefined}
        storageKey={showSkipped ? 'production.orders.skipped-lines' : 'production.orders.waiting-lines'}
        emptyMessage={showSkipped ? 'Không có dòng nào đã bỏ phần còn lại.' : filtering ? 'Không có dòng nào khớp.' : 'Không còn dòng nào chờ lên đơn.'}
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: (n) => setUrl({ [P.page]: n > 1 ? String(n) : null }),
          onPageSizeChange: (s) => setUrl({ [P.size]: String(s), [P.page]: null }),
          unitLabel: 'dòng',
        }}
      />
      <ReasonDialog
        open={skipping != null}
        onOpenChange={(open) => {
          if (!open) {
            setSkipping(null)
            setSkipError('')
          }
        }}
        title="Bỏ phần còn lại của dòng?"
        description={
          skipping
            ? `${skipping.request_code} · ${skipping.product_code}: bỏ ${formatQty(skipping.qty_remaining)} còn chờ, dòng không còn chờ lên đơn và yêu cầu đóng được. Quản lý sản xuất hoàn lại được.`
            : undefined
        }
        confirmText="Bỏ phần còn lại"
        maxLength={500}
        pending={skip.isPending}
        error={skipError}
        onConfirm={(reason) => {
          if (!skipping) return
          const row = skipping
          setSkipError('')
          skip.mutate(
            { requestLineId: row.request_line_id, reason },
            {
              onSuccess: () => {
                toast.success(`Đã bỏ phần còn lại của ${row.product_code}`)
                setSkipping(null)
                if (selection.selectedIds.has(row.request_line_id)) selection.toggleRow(row.request_line_id)
              },
              onError: (error) => {
                //  Lỗi ở ô lý do (plan điều 37) hiện ngay dưới ô; lỗi khác báo nổi.
                const reasonError = readFieldErrors(error).find((item) => item.field === 'reason')
                if (reasonError) setSkipError(reasonError.message)
                else toast.error(extractErrorMessage(error))
              },
            },
          )
        }}
      />
    </>
  )
}

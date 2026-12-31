import { Download, SlidersHorizontal } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { useQueryClient } from '@tanstack/react-query'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { createCloneColumn } from '@/modules/procurement/components/procurement-list-clone-column'
import { ProcurementListCloneModeButton } from '@/modules/procurement/components/procurement-list-clone-controls'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { createSelectionColumn, DataTable, type DataTableColumn } from '@/shared/data-table'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Button } from '@/shared/ui/button'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectGroup, SelectItem, SelectLabel, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'

import { copyProductionOrder, exportProductionOrders } from '../api/production-order-api'
import { BEFORE_SEND_STAGES, ORDER_STATUS, ORDER_STATUS_DEFS } from '../config/order-status'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { useOwnerOptions, useProcessorOptions, useProductionOrderList } from '../hooks/use-production-orders'
import type { ProductionOrderListItem, ProductionOrderListParams } from '../types/production-order'
import { copyConfirmMessage, copyConfirmTitle } from '../utils/copy-document'
import { formatQty } from '../utils/format-qty'
import { formatIsoDate } from '../utils/parse-typed-date'
import { OrderStatusBadge, OrderWarningBadge } from './order-status-badge'

const ALL = 'all'
/** Tên tham số trên URL của thẻ Danh sách đơn; đổi lọc là về trang 1. */
export const ORDER_LIST_URL_KEYS = {
  status: 'status',
  processor: 'processor',
  warning: 'warning',
  approving: 'approving',
  manual: 'manual',
  mine: 'mine',
  owner: 'owner',
  from: 'from',
  to: 'to',
  page: 'page',
  size: 'size',
} as const
const P = ORDER_LIST_URL_KEYS
const SORTABLE = new Set(['code', 'order_date', 'sent_date', 'expected_date'])

const positiveInt = (raw: string | null, fallback: number) => (Number.isInteger(Number(raw)) && Number(raw) >= 1 ? Number(raw) : fallback)

/** Đọc bộ lọc từ URL thành tham số máy chủ; giá trị lạ gõ tay thì coi như chưa lọc. */
export function readOrderListParams(searchParams: URLSearchParams, q: string, sortBy: string, sortDir: 'asc' | 'desc'): ProductionOrderListParams {
  const status = Number(searchParams.get(P.status))
  //  `a2` là mốc trước khi gửi (tình trạng duyệt), số trơn là trạng thái sau khi gửi.
  const stage = /^a([1-5])$/.exec(searchParams.get(P.status) ?? '')
  const processor = Number(searchParams.get(P.processor))
  const owner = Number(searchParams.get(P.owner))
  const warning = searchParams.get(P.warning)
  return {
    q: q || undefined,
    status: ORDER_STATUS_DEFS.some((d) => d.code === status) ? [status] : undefined,
    before_send: stage ? Number(stage[1]) : undefined,
    processor_id: processor > 0 ? processor : undefined,
    owner_id: owner > 0 ? owner : undefined,
    warning: warning === 'late' || warning === 'notice' ? warning : undefined,
    approving: searchParams.get(P.approving) === '1' ? 1 : undefined,
    manual: searchParams.get(P.manual) === '1' ? 1 : undefined,
    my_approval: searchParams.get(P.mine) === '1' ? 1 : undefined,
    date_from: searchParams.get(P.from) || undefined,
    date_to: searchParams.get(P.to) || undefined,
    sort: SORTABLE.has(sortBy) ? (sortBy as ProductionOrderListParams['sort']) : undefined,
    order: SORTABLE.has(sortBy) ? sortDir : undefined,
  }
}

const QUICK_CHIPS: { key: (typeof P)['approving' | 'manual' | 'mine']; label: string }[] = [
  { key: P.mine, label: 'Chờ tôi duyệt' },
  { key: P.approving, label: 'Đang duyệt' },
  { key: P.manual, label: 'Đặt tay' },
]

function dateCell(value: string | null) {
  return value ? <span className="tabular-nums">{formatIsoDate(value)}</span> : null
}

function qtyCell(value: string) {
  return <span className="tabular-nums">{formatQty(value)}</span>
}

/**
 * Thẻ *Danh sách đơn* của M5 (bản mẫu 1.1, plan mục 15): hàng lọc chính đúng bản mẫu (tìm, Chờ tôi duyệt, Đang
 * duyệt, Đặt tay, trạng thái, nơi gia công, cảnh báo); người phụ trách và khoảng ngày đơn nằm trong nút *Lọc thêm*
 * (A1 chốt câu 1). Cột chọn dòng để xuất các đơn đã chọn (câu 3). Bấm dòng mở chi tiết (không cột Thao tác).
 */
export function OrderListTable() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const search = useUrlSearchParam()
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const once = useSingleFlight()
  const selection = useRowSelection()
  const { can } = usePermission()
  const canExport = can(PRODUCTION_ENTITY.order, 'export')
  const [moreOpen, setMoreOpen] = useState(false)
  const page = positiveInt(searchParams.get(P.page), 1)
  const pageSize = Math.min(200, positiveInt(searchParams.get(P.size), appConfig.defaultPageSize))
  const q = search.debouncedValue.trim()
  const params = readOrderListParams(searchParams, q, sortBy, sortDir)
  const { data, isLoading, isError, refetch } = useProductionOrderList({ ...params, page, page_size: pageSize })
  const { data: processors } = useProcessorOptions()
  //  Chế độ nhân bản như danh sách Thu mua (plan điều 58): mặc định tắt, bật thì mỗi dòng có nút Nhân bản.
  const [cloneMode, setCloneMode] = useState(false)
  const canCopy = Boolean(data?.can_copy)
  const queryClient = useQueryClient()
  const { data: owners } = useOwnerOptions()

  const status = params.before_send ? `a${params.before_send}` : params.status?.[0] ? String(params.status[0]) : ALL
  const processor = params.processor_id ? String(params.processor_id) : ALL
  const warning = params.warning ?? ALL
  const moreCount = (params.owner_id ? 1 : 0) + (params.date_from || params.date_to ? 1 : 0)
  const filtering =
    Boolean(q) || status !== ALL || processor !== ALL || warning !== ALL || moreCount > 0 || QUICK_CHIPS.some((c) => searchParams.get(c.key) === '1')
  const setFilter = (key: string) => (value: string | null) => setUrl({ [key]: value === ALL ? null : value, [P.page]: null })

  const rows = data?.items
  const idsOnPage = useMemo(() => (rows ?? []).map((r) => r.id), [rows])
  const allOnPageSelected = idsOnPage.length > 0 && idsOnPage.every((id) => selection.selectedIds.has(id))
  const someOnPageSelected = idsOnPage.some((id) => selection.selectedIds.has(id))

  //  Bề rộng đủ đọc trọn số đơn, ngày và tiêu đề có nút sắp; cột chữ dài xuống dòng như bản mẫu 1.1. Khổ 1440 còn cuộn
  //  ngang nhẹ ở hai cột cuối (khung bảng ERP có nút sắp, đệm rộng hơn bản mẫu).
  const columns = useMemo<DataTableColumn<ProductionOrderListItem>[]>(
    () => [
      //  Ô chọn chỉ để xuất các đơn đã chọn (plan điều 29): không có quyền xuất thì không có cột này.
      ...(canExport
        ? [
            createSelectionColumn<ProductionOrderListItem>({
        getRowId: (r) => r.id,
        selectedIds: selection.selectedIds,
        onToggleRow: selection.toggleRow,
        onToggleAllOnPage: () => selection.toggleAllOnPage(idsOnPage),
        allOnPageSelected,
        someOnPageSelected,
        getRowLabel: (r) => r.code,
            }),
          ]
        : []),
      { key: 'code', header: 'Số đơn', width: 110, sortable: true, hideable: false, cell: (r) => <span className="font-medium">{r.code}</span> },
      { key: 'order_date', header: 'Ngày đơn', width: 104, sortable: true, cell: (r) => dateCell(r.order_date) },
      { key: 'processor_name', header: 'Nơi gia công', width: 110, wrap: true, cell: (r) => <span title={r.processor_name}>{r.processor_name}</span> },
      { key: 'product_codes', header: 'Sản phẩm', width: 95, wrap: true, cell: (r) => (
        //  Mỗi mã một dòng: xuống dòng giữa chừng không để dấu phẩy đứng đầu dòng.
        <span className="flex flex-col" title={r.product_codes.join(', ')}>
          {r.product_codes.map((code) => <span key={code}>{code}</span>)}
        </span>
      ) },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 170,
        wrap: true,
        cell: (r) => <OrderStatusBadge status={r.status} label={r.status_label} isManual={r.is_manual} approval={r} />,
      },
      { key: 'warning', header: 'Cảnh báo', width: 96, cell: (r) => <OrderWarningBadge warning={r.warning} /> },
      { key: 'sent_date', header: 'Gửi NCC', width: 104, sortable: true, cell: (r) => dateCell(r.sent_date) },
      { key: 'expected_date', header: 'Dự kiến có hàng', width: 110, wrap: true, sortable: true, cell: (r) => dateCell(r.expected_date) },
      { key: 'qty_ordered_total', header: 'Đặt', width: 76, align: 'right', headerAlign: 'right', cell: (r) => qtyCell(r.qty_ordered_total) },
      { key: 'qty_produced_total', header: 'Đã SX', width: 80, align: 'right', headerAlign: 'right', cell: (r) => qtyCell(r.qty_produced_total) },
      { key: 'qty_received_total', header: 'Đã nhận', width: 88, align: 'right', headerAlign: 'right', cell: (r) => qtyCell(r.qty_received_total) },
      { key: 'owner_name', header: 'Người phụ trách', width: 120, wrap: true, cell: (r) => <span>{r.owner_name}</span> },
      ...(cloneMode && canCopy
        ? [
            createCloneColumn<ProductionOrderListItem>({
              apiPath: '/api/production-orders',
              getId: (r) => r.id,
              getCode: (r) => r.code,
              toDetail: appRoutes.production.orderDetail,
              successMessage: 'Đã nhân bản đơn',
              confirmTitle: copyConfirmTitle('order'),
              confirmMessage: (code) => copyConfirmMessage('order', code),
              runClone: async (id) => {
                const created = await copyProductionOrder(id)
                void queryClient.invalidateQueries({ queryKey: queryKeys.productionOrder.all })
                return created
              },
            }),
          ]
        : []),
    ],
    [canExport, selection, idsOnPage, allOnPageSelected, someOnPageSelected, cloneMode, canCopy, queryClient],
  )

  const clearFilters = () => {
    search.setValue('')
    setUrl(Object.fromEntries([...Object.values(P), 'q'].map((key) => [key, null])))
  }
  const onSearchChange = (value: string) => {
    search.setValue(value)
    if (page !== 1) setUrl({ [P.page]: null })
  }

  const exportExcel = () =>
    once(async () => {
      try {
        await exportProductionOrders({ ...params, ids: [...selection.selectedIds] })
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  const counts = data?.status_counts ?? {}

  return (
    <DataTable
      toolbarClassName="gap-2"
      filtersActive={filtering}
      onResetFilters={clearFilters}
      toolbar={
        <>
          <SearchField value={search.value} onChange={onSearchChange} placeholder="Tìm số đơn, mã hàng, nơi gia công…" className="w-full basis-full md:max-w-sm md:flex-1 md:basis-60" />
          {QUICK_CHIPS.map((chip) => {
            const on = searchParams.get(chip.key) === '1'
            return (
              <Button
                key={chip.key}
                type="button"
                size="sm"
                variant="outline"
                aria-pressed={on}
                className={cn('h-9', on && 'border-primary bg-primary/10 text-primary hover:bg-primary/15')}
                onClick={() => setFilter(chip.key)(on ? null : '1')}
              >
                {chip.label}
              </Button>
            )
          })}
          <Select value={status} onValueChange={setFilter(P.status)}>
            <SelectTrigger className="h-9 w-full md:w-56" aria-label="Trạng thái">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Tất cả trạng thái</SelectItem>
              <SelectGroup>
                <SelectLabel>Trước khi gửi nơi gia công</SelectLabel>
                {BEFORE_SEND_STAGES.map((stage) => (
                  <SelectItem key={stage.state} value={`a${stage.state}`}>
                    {stage.label} ({data?.before_send_counts?.[stage.state] ?? 0})
                  </SelectItem>
                ))}
              </SelectGroup>
              <SelectGroup>
                <SelectLabel>Sau khi gửi</SelectLabel>
                {ORDER_STATUS_DEFS.filter((def) => def.code !== ORDER_STATUS.NOT_SENT).map((def) => (
                  <SelectItem key={def.code} value={String(def.code)}>
                    {def.code === ORDER_STATUS.NO_SCHEDULE ? 'Đã gửi, chưa có lịch SX' : def.label} ({counts[def.code] ?? 0})
                  </SelectItem>
                ))}
              </SelectGroup>
            </SelectContent>
          </Select>
          <Select value={processor} onValueChange={setFilter(P.processor)}>
            <SelectTrigger className="h-9 w-full md:w-44" aria-label="Nơi gia công">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Tất cả nơi gia công</SelectItem>
              {(processors ?? []).map((p) => (
                <SelectItem key={p.id} value={String(p.id)}>
                  {p.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Select value={warning} onValueChange={setFilter(P.warning)}>
            <SelectTrigger className="h-9 w-full md:w-40" aria-label="Cảnh báo">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Tất cả cảnh báo</SelectItem>
              <SelectItem value="notice">Lưu ý</SelectItem>
              <SelectItem value="late">Trễ đơn</SelectItem>
            </SelectContent>
          </Select>
          <Popover open={moreOpen} onOpenChange={setMoreOpen}>
            <PopoverTrigger asChild>
              <Button type="button" size="sm" variant="outline" className="h-9">
                <SlidersHorizontal className="size-4" />
                Lọc thêm{moreCount ? ` (${moreCount})` : ''}
              </Button>
            </PopoverTrigger>
            <PopoverContent align="start" className="w-80 space-y-3">
              <div className="space-y-1.5">
                <span className="text-xs font-medium text-muted-foreground">Người phụ trách</span>
                <Select value={params.owner_id ? String(params.owner_id) : ALL} onValueChange={setFilter(P.owner)}>
                  <SelectTrigger className="h-9 w-full" aria-label="Người phụ trách">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value={ALL}>Tất cả</SelectItem>
                    {(owners ?? []).map((o) => (
                      <SelectItem key={o.id} value={String(o.id)}>
                        {o.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <span className="text-xs font-medium text-muted-foreground">Ngày đơn</span>
                <DateRangePicker
                  from={params.date_from ?? ''}
                  to={params.date_to ?? ''}
                  onChange={(from, to) => setUrl({ [P.from]: from || null, [P.to]: to || null, [P.page]: null })}
                />
              </div>
            </PopoverContent>
          </Popover>
        </>
      }
      toolbarEnd={
        <>
          {/*  Ẩn ở khổ hẹp: bảng thành thẻ ở đó, không có cột Thao tác để bật. */}
          {canCopy && (
            <ProcurementListCloneModeButton
              className="h-9 max-md:hidden"
              active={cloneMode}
              onToggle={() => setCloneMode((current) => !current)}
            />
          )}
          {canExport && (
            <Button type="button" size="sm" variant="outline" className="h-9" onClick={() => void exportExcel()}>
              <Download className="size-4" />
              {selection.selectedIds.size ? `Xuất Excel (${selection.selectedIds.size} đơn)` : 'Xuất Excel'}
            </Button>
          )}
        </>
      }
      columns={columns}
      rows={rows}
      getRowId={(r) => r.id}
      idColumn={false}
      isLoading={isLoading}
      isError={isError}
      onRefresh={() => void refetch()}
      onRowClick={(r) => void navigate(appRoutes.production.orderDetail(r.id))}
      getRowHref={(r) => appRoutes.production.orderDetail(r.id)}
      sortBy={sortBy}
      sortDir={sortDir}
      onSortChange={handleSortChange}
      storageKey="production.orders"
      emptyMessage={filtering ? 'Không có đơn nào khớp.' : 'Chưa có đơn hàng sản xuất nào.'}
      pagination={{
        page,
        pageSize,
        total: data?.total ?? 0,
        onPageChange: (n) => setUrl({ [P.page]: n > 1 ? String(n) : null }),
        onPageSizeChange: (s) => setUrl({ [P.size]: String(s), [P.page]: null }),
        unitLabel: 'đơn',
      }}
    />
  )
}

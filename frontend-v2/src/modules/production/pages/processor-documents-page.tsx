import { useQuery } from '@tanstack/react-query'
import { useMemo, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'

import { apiGet } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { SUPPLIER_LICENSE_TYPE } from '@/shared/constants/statuses'
import { useCrudSourceOptions } from '@/shared/crud'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import type { DueParams } from '../api/processor-api'
import { DaysLeftCell, ToneBadge } from '../components/expiry-cells'
import { useLegalExpiring, useProcessorDue } from '../hooks/use-processor-docs'
import type { DueItem, LegalExpiringItem } from '../types/processor'
import { dueRowTarget, withoutProcessorContractDocs } from '../utils/processor-documents'
import { PROCESSOR_STATE_TONE } from '../utils/expiry-display'

const ALL = 'all'

/** Bốn ô số đầu màn — mỗi ô CHÍNH LÀ một giá trị của ô Tình trạng (gom, phase-02 mục 8). */
const TILES = [
  { state: 'expired', label: 'Đã hết hạn', countKey: 'expired', className: 'border-red-300 text-red-700 dark:text-red-300' },
  { state: 'soon', label: 'Sắp hết hạn', countKey: 'soon', className: 'border-amber-300 text-amber-700 dark:text-amber-300' },
  { state: 'renewing', label: 'Đang gia hạn', countKey: 'renewing', className: 'border-amber-200 text-amber-600 dark:text-amber-200' },
  { state: 'missing_date', label: 'Thiếu ngày hết hạn', countKey: 'missing_date', className: 'border-slate-300 text-slate-600 dark:text-slate-300' },
] as const

const STATE_OPTIONS = [
  { value: ALL, label: 'Cần chú ý' },
  { value: 'expired', label: 'Đã hết hạn' },
  { value: 'soon', label: 'Sắp hết hạn' },
  { value: 'renewing', label: 'Đang gia hạn' },
  { value: 'missing_date', label: 'Thiếu ngày hết hạn' },
  { value: 'valid', label: 'Còn hạn' },
]

/** Ô *Loại*: gom *loại hồ sơ* (hợp đồng / giấy phép) và *loại giấy* thành một ô. */
const KIND_OPTIONS = [
  { value: ALL, label: 'Tất cả loại' },
  { value: 'contract', label: 'Hợp đồng gia công' },
  { value: 'license', label: 'Giấy phép: tất cả' },
  ...SUPPLIER_LICENSE_TYPE.map((t) => ({ value: `license:${t.value}`, label: `Giấy phép: ${t.label}` })),
]

const WITHIN_OPTIONS = [30, 60, 90, 180]

/**
 * Màn *Hạn giấy tờ nơi gia công* (bao-CR-818, phase-02 mục 4): hợp đồng gia công và giấy phép của các nơi gia công,
 * cùng một bảng, mặc định những dòng cần chú ý; nhóm giấy pháp lý sản phẩm bên dưới cho người đọc được hồ sơ pháp lý.
 */
export function ProcessorDocumentsPage() {
  const { can } = usePermission()
  const navigate = useNavigate()
  const location = useLocation()
  const [q, setQ] = useState('')
  const [state, setState] = useState<string>(ALL)
  const [kind, setKind] = useState<string>(ALL)
  const [supplierId, setSupplierId] = useState<string>(ALL)
  const [companyId, setCompanyId] = useState<string>(ALL)
  const [within, setWithin] = useState<string>('')
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const debouncedQ = useDebouncedValue(q.trim())

  const params: DueParams = {
    q: debouncedQ || undefined,
    state: state === ALL ? undefined : state,
    kind: kind === ALL ? undefined : kind,
    supplier_id: supplierId === ALL ? undefined : Number(supplierId),
    company_id: companyId === ALL ? undefined : Number(companyId),
    within_days: within ? Number(within) : undefined,
    page,
    size: pageSize,
  }
  const { data, isLoading, isError, refetch } = useProcessorDue(params)
  const warnDays = data?.warn_days ?? 90

  const { data: processors } = useQuery({
    queryKey: ['production', 'processor', 'processor-suppliers'],
    queryFn: () =>
      apiGet<{ items: { id: number; code: string; name: string }[] }>('/api/suppliers', {
        params: { is_processor: true, page_size: 200 },
      }),
    enabled: can('supplier', 'read'),
    staleTime: 5 * 60 * 1000,
  })
  const { data: companies } = useCrudSourceOptions(can('company', 'read') ? { url: '/api/companies' } : undefined)

  const canLegal = can('legal_name', 'read')
  const legal = useLegalExpiring({ within_days: within ? Number(within) : undefined, size: 200 }, canLegal)
  const legalRows = useMemo(() => withoutProcessorContractDocs(legal.data?.items ?? []), [legal.data])

  //  Đổi bộ lọc thì về trang 1, kẻo đứng ở trang 5 của một danh sách giờ chỉ còn hai trang.
  const change = (setter: (v: string) => void) => (v: string) => {
    setter(v)
    setPage(1)
  }

  const columns = useMemo<DataTableColumn<DueItem>[]>(
    () => [
      {
        key: 'supplier_name',
        header: 'Nơi gia công',
        width: 220,
        wrap: true,
        hideable: false,
        cell: (r) => (
          <div>
            <div className="font-medium">{r.supplier_name || r.supplier_code}</div>
            {r.supplier_code && <div className="text-xs text-muted-foreground">{r.supplier_code}</div>}
          </div>
        ),
      },
      { key: 'kind', header: 'Loại', width: 160, wrap: true, cell: (r) => r.type_label },
      { key: 'doc_label', header: 'Giấy / hợp đồng', width: 220, wrap: true, cell: (r) => r.doc_label },
      { key: 'company_name', header: 'Công ty ký', width: 160, wrap: true, cell: (r) => r.company_name },
      { key: 'end_date', header: 'Ngày hết hạn', width: 120, cell: (r) => formatDate(r.end_date ?? '') },
      { key: 'days_left', header: 'Còn lại', width: 130, cell: (r) => <DaysLeftCell days={r.days_left} warnDays={warnDays} /> },
      {
        key: 'state',
        header: 'Tình trạng',
        width: 170,
        cell: (r) => <ToneBadge badge={{ label: r.state_label, tone: PROCESSOR_STATE_TONE[r.state] ?? 'neutral' }} />,
      },
      { key: 'renewal_note', header: 'Ghi chú gia hạn', width: 220, wrap: true, cell: (r) => r.renewal_note },
    ],
    [warnDays],
  )

  const legalColumns = useMemo<DataTableColumn<LegalExpiringItem>[]>(
    () => [
      {
        key: 'legal_name',
        header: 'Tên pháp lý',
        width: 240,
        wrap: true,
        cell: (r) => (
          <div>
            <div className="font-medium">{r.legal_name}</div>
            <div className="text-xs text-muted-foreground">{r.record_no}</div>
          </div>
        ),
      },
      { key: 'doc_type_label', header: 'Loại giấy', width: 220, wrap: true, cell: (r) => r.doc_type_label },
      { key: 'doc_no', header: 'Số giấy', width: 140, cell: (r) => r.doc_no },
      { key: 'valid_to', header: 'Ngày hết hạn', width: 120, cell: (r) => formatDate(r.valid_to ?? '') },
      { key: 'days_left', header: 'Còn lại', width: 130, cell: (r) => <DaysLeftCell days={r.days_left} /> },
      {
        key: 'state',
        header: 'Tình trạng',
        width: 170,
        cell: (r) => <ToneBadge badge={{ label: r.state_label, tone: PROCESSOR_STATE_TONE[r.state] ?? 'neutral' }} />,
      },
      { key: 'affected_products', header: 'Mã bị ảnh hưởng', width: 130, align: 'right', cell: (r) => r.affected_products || '' },
    ],
    [],
  )

  const selectBox = (
    label: string,
    value: string,
    onChange: (v: string) => void,
    options: { value: string; label: string }[],
    width = 'md:w-44',
  ) => (
    <Select value={value} onValueChange={change(onChange)}>
      <SelectTrigger className={cn('h-9 w-full text-xs', width)} aria-label={label}>
        <SelectValue placeholder={label} />
      </SelectTrigger>
      <SelectContent>
        {options.map((o) => (
          <SelectItem key={o.value} value={o.value}>
            {o.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )

  return (
    <PageContainer>
      <PageHeader
        title="Hạn giấy tờ nơi gia công"
        description="Hợp đồng gia công và giấy phép của các nơi gia công sắp hết hạn, đã hết hạn, đang gia hạn hoặc thiếu ngày."
      />

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {TILES.map((t) => {
          const active = state === t.state
          return (
            <button
              key={t.state}
              type="button"
              aria-pressed={active}
              onClick={() => change(setState)(active ? ALL : t.state)}
              className={cn(
                'rounded-lg border-l-4 bg-card px-4 py-3 text-left shadow-sm transition-colors hover:bg-accent/40',
                t.className,
                active && 'ring-2 ring-primary',
              )}
            >
              <div className="text-xs font-medium">
                {t.label}
                {t.state === 'soon' ? ` trong ${warnDays} ngày` : ''}
              </div>
              <div className="text-2xl font-semibold tabular-nums">{data?.counts[t.countKey] ?? 0}</div>
            </button>
          )
        })}
      </div>

      <Card className="space-y-3 p-4">
        <div className="flex flex-wrap items-center gap-2">
          <SearchField
            value={q}
            onChange={(v) => {
              setQ(v)
              setPage(1)
            }}
            placeholder="Tìm mã hợp đồng, số giấy, tên nơi gia công…"
            className="w-full md:w-72"
          />
          {selectBox('Tình trạng', state, setState, STATE_OPTIONS)}
          {selectBox('Loại', kind, setKind, KIND_OPTIONS, 'md:w-56')}
          {selectBox('Nơi gia công', supplierId, setSupplierId, [
            { value: ALL, label: 'Tất cả nơi gia công' },
            ...(processors?.items ?? []).map((s) => ({ value: String(s.id), label: s.name || s.code })),
          ])}
          {selectBox('Công ty ký', companyId, setCompanyId, [
            { value: ALL, label: 'Tất cả công ty ký' },
            ...(companies ?? []).map((c) => ({ value: String(c.value), label: c.label })),
          ])}
          {selectBox('Mốc nhắc', within || ALL, (v) => setWithin(v === ALL ? '' : v), [
            { value: ALL, label: `Mốc nhắc: theo cấu hình (${warnDays} ngày)` },
            ...WITHIN_OPTIONS.map((d) => ({ value: String(d), label: `Mốc nhắc: ${d} ngày` })),
          ], 'md:w-60')}
        </div>

        <DataTable
          columns={columns}
          rows={data?.items}
          getRowId={(r) => `${r.kind}-${r.id}`}
          isLoading={isLoading}
          isError={isError}
          onRefresh={() => refetch()}
          onRowClick={(r) => navigate(dueRowTarget(r), { state: { backTo: location.pathname } })}
          storageKey="production.processor-documents"
          emptyMessage="Không có giấy tờ nào cần chú ý."
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: (size) => {
              setPageSize(size)
              setPage(1)
            },
            unitLabel: 'dòng',
          }}
        />
      </Card>

      {canLegal && (
        <Card className="space-y-3 p-4">
          <div>
            <h2 className="text-sm font-semibold">Giấy pháp lý sản phẩm</h2>
            <p className="text-xs text-muted-foreground">
              Giấy trong hồ sơ pháp lý sản phẩm sắp hết hạn, hết hạn hoặc đang gia hạn. Hạn hợp đồng gia công xem ở bảng
              trên.
            </p>
          </div>
          <DataTable
            columns={legalColumns}
            rows={legalRows}
            getRowId={(r) => r.id}
            isLoading={legal.isLoading}
            isError={legal.isError}
            onRefresh={() => legal.refetch()}
            storageKey="production.processor-documents.legal"
            emptyMessage="Không có giấy pháp lý sản phẩm nào cần chú ý."
          />
        </Card>
      )}
    </PageContainer>
  )
}

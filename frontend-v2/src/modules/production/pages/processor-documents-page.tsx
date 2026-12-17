import { useQuery } from '@tanstack/react-query'
import { useMemo } from 'react'
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom'

import { apiGet } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { useCrudSourceOptions } from '@/shared/crud'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import type { DueParams } from '../api/processor-api'
import { DaysLeftCell, ToneBadge } from '../components/expiry-cells'
import { ProcessorImportButton } from '../components/processor-import-button'
import { useLegalExpiring, useProcessorDue } from '../hooks/use-processor-docs'
import type { DueItem, LegalExpiringItem } from '../types/processor'
import { dueRowTarget, kindOptions, withoutProcessorContractDocs } from '../utils/processor-documents'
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

/** Tham số URL của màn: bộ lọc và trang giữ trên URL để mở một dòng rồi quay về vẫn còn (rà cụm 2 N2). */
const P = { q: 'q', state: 'state', kind: 'kind', supplier: 'supplier', company: 'company', within: 'within', page: 'page', size: 'size' }

const WITHIN_OPTIONS = [30, 60, 90, 180]

/** Mốc nhắc mặc định của máy chủ (`processor_expiry_warn_days` để trống); dùng khi chưa đọc được mốc thật. */
const DEFAULT_WARN_DAYS = 90

/**
 * Màn *Hạn giấy tờ nơi gia công* (bao-CR-818, phase-02 mục 4): hợp đồng gia công và giấy phép của các nơi gia công,
 * cùng một bảng, mặc định những dòng cần chú ý; nhóm giấy pháp lý sản phẩm bên dưới cho người đọc được hồ sơ pháp lý.
 */
export function ProcessorDocumentsPage() {
  const { can } = usePermission()
  const navigate = useNavigate()
  const location = useLocation()
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const search = useUrlSearchParam(P.q)
  const debouncedQ = search.debouncedValue.trim()
  const state = searchParams.get(P.state) ?? ALL
  const kind = searchParams.get(P.kind) ?? ALL
  const supplierId = searchParams.get(P.supplier) ?? ALL
  const companyId = searchParams.get(P.company) ?? ALL
  const within = searchParams.get(P.within) ?? ''
  const page = Math.max(1, Number(searchParams.get(P.page)) || 1)
  const pageSize = Number(searchParams.get(P.size)) || appConfig.defaultPageSize
  const canContract = can('contract', 'read')
  const canLicense = can('supplier_license', 'read')
  const canSupplier = can('supplier', 'read')
  const canCompany = can('company', 'read')
  //  Rà cụm 2 vòng 2, V1: ô bị ẩn theo quyền (hoặc lựa chọn không có trong ô) thì KHÔNG lấy giá trị trên URL gửi lên, kẻo
  //  đường dẫn ai đó gửi kèm `supplier=` / `kind=license` âm thầm thu hẹp bảng mà người xem không thấy ô nào để bỏ.
  const kindAllowed = kindOptions(canContract, canLicense).some((o) => o.value === kind)

  const params: DueParams = {
    q: debouncedQ || undefined,
    state: state === ALL ? undefined : state,
    kind: kind === ALL || !kindAllowed ? undefined : kind,
    supplier_id: supplierId === ALL || !canSupplier ? undefined : Number(supplierId),
    company_id: companyId === ALL || !canCompany ? undefined : Number(companyId),
    within_days: within ? Number(within) : undefined,
    page,
    size: pageSize,
  }
  const { data, isLoading, isError, refetch } = useProcessorDue(params)
  const warnDays = data?.warn_days ?? DEFAULT_WARN_DAYS
  //  Nhóm pháp lý CÙNG mốc với bảng chính (N11, rà cụm 2 N1): chưa chọn *Mốc nhắc* thì lấy mốc máy chủ trả cho bảng chính (ô cấu hình
  //  gia công), không để đường pháp lý tự dùng ngưỡng riêng; chờ bảng chính về rồi mới gọi. Bảng chính lỗi thì vẫn gọi với mốc mặc
  //  định (rà cụm 2 vòng 2, V2), kẻo nhóm pháp lý nằm trống như thể không có giấy nào sắp hết hạn.
  const legalWithin = within ? Number(within) : (data?.warn_days ?? (isError ? DEFAULT_WARN_DAYS : undefined))

  const { data: processors } = useQuery({
    queryKey: ['production', 'processor', 'processor-suppliers'],
    queryFn: () =>
      apiGet<{ items: { id: number; code: string; name: string }[] }>('/api/suppliers', {
        params: { is_processor: true, page_size: 200 },
      }),
    enabled: canSupplier,
    staleTime: 5 * 60 * 1000,
  })
  const { data: companies } = useCrudSourceOptions(canCompany ? { url: '/api/companies' } : undefined)

  const canLegal = can('legal_name', 'read')
  const legal = useLegalExpiring({ within_days: legalWithin, size: 200 }, canLegal && legalWithin !== undefined)
  const legalRows = useMemo(() => withoutProcessorContractDocs(legal.data?.items ?? []), [legal.data])

  //  Đổi bộ lọc thì về trang 1 (cùng MỘT lượt ghi URL), kẻo đứng ở trang 5 của một danh sách giờ chỉ còn hai trang.
  const setFilter = (key: string) => (v: string) => setUrl({ [key]: v === ALL ? null : v, [P.page]: null })
  //  Nút Xóa lọc của bảng: tính cả tham số đang nằm trên URL mà ô của nó bị ẩn theo quyền, để người xem vẫn có đường dọn đường dẫn.
  const filtering = Boolean(search.value) || [P.state, P.kind, P.supplier, P.company, P.within].some((k) => searchParams.get(k))
  const resetFilters = () => {
    search.setValue('')
    setUrl({ [P.q]: null, [P.state]: null, [P.kind]: null, [P.supplier]: null, [P.company]: null, [P.within]: null, [P.page]: null })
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
      { key: 'days_left', header: 'Còn lại', width: 130, cell: (r) => <DaysLeftCell days={r.days_left} state={r.state} /> },
      {
        key: 'state',
        header: 'Tình trạng',
        width: 170,
        cell: (r) => <ToneBadge badge={{ label: r.state_label, tone: PROCESSOR_STATE_TONE[r.state] ?? 'neutral' }} />,
      },
      { key: 'renewal_note', header: 'Ghi chú gia hạn', width: 220, wrap: true, cell: (r) => r.renewal_note },
    ],
    [],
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
      { key: 'days_left', header: 'Còn lại', width: 130, cell: (r) => <DaysLeftCell days={r.days_left} state={r.state} /> },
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
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger className={cn('h-9 w-full', width)} aria-label={label}>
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
        actions={<ProcessorImportButton kind="license" />}
      />

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {TILES.map((t) => {
          const active = state === t.state
          return (
            <button
              key={t.state}
              type="button"
              aria-pressed={active}
              onClick={() => setFilter(P.state)(active ? ALL : t.state)}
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
        <DataTable
          // Hai tầng như bảng Định mức (17/12/2026): tầng 1 ô tìm cùng nhóm nút do bảng vẽ bên phải (Xóa lọc, Tải lại, Cột); tầng 2 các ô lọc
          // chiếm cả bề ngang. Trước đây hàng lọc nằm ngoài bảng nên nút Tải lại / Cột rớt xuống một hàng riêng.
          toolbarClassName="gap-2"
          filtersActive={filtering}
          onResetFilters={resetFilters}
          toolbar={
            <>
              <SearchField
                value={search.value}
                onChange={(v) => {
                  search.setValue(v)
                  if (page !== 1) setUrl({ [P.page]: null })
                }}
                placeholder="Tìm mã hợp đồng, số giấy, tên nơi gia công…"
                className="w-full md:max-w-xl md:flex-1 md:basis-64"
              />
              <div className="order-last flex basis-full flex-wrap items-center gap-2">
                {selectBox('Tình trạng', state, setFilter(P.state), STATE_OPTIONS)}
                {selectBox('Loại', kind, setFilter(P.kind), kindOptions(canContract, canLicense), 'md:w-56')}
                {/* Thiếu quyền đọc danh mục thì ẩn ô, khỏi hiện một ô chọn rỗng (rà cụm 2 N6). */}
                {canSupplier &&
                  selectBox('Nơi gia công', supplierId, setFilter(P.supplier), [
                    { value: ALL, label: 'Tất cả nơi gia công' },
                    ...(processors?.items ?? []).map((s) => ({ value: String(s.id), label: s.name || s.code })),
                  ])}
                {canCompany &&
                  canContract &&
                  selectBox('Công ty ký', companyId, setFilter(P.company), [
                    { value: ALL, label: 'Tất cả công ty ký' },
                    ...(companies ?? []).map((c) => ({ value: String(c.value), label: c.label })),
                  ])}
                {selectBox('Mốc nhắc', within || ALL, setFilter(P.within), [
                  //  Đã chọn mốc thì máy chủ trả đúng mốc đó ở `warn_days`; chỉ ghi số ngày cấu hình khi đang theo cấu hình (rà cụm 2 G2).
                  { value: ALL, label: within ? 'Mốc nhắc: theo cấu hình' : `Mốc nhắc: theo cấu hình (${warnDays} ngày)` },
                  ...WITHIN_OPTIONS.map((d) => ({ value: String(d), label: `Mốc nhắc: ${d} ngày` })),
                ], 'md:w-60')}
              </div>
            </>
          }
          columns={columns}
          rows={data?.items}
          getRowId={(r) => `${r.kind}-${r.id}`}
          //  Bảng gộp: hợp đồng số 5 và giấy phép số 5 cùng ra *5*, cột ID vô nghĩa (rà cụm 2 N7).
          idColumn={false}
          isLoading={isLoading}
          isError={isError}
          onRefresh={() => refetch()}
          onRowClick={(r) => navigate(dueRowTarget(r), { state: { backTo: location.pathname + location.search } })}
          storageKey="production.processor-documents"
          emptyMessage="Không có giấy tờ nào cần chú ý."
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: (next) => setUrl({ [P.page]: next > 1 ? String(next) : null }),
            onPageSizeChange: (size) => setUrl({ [P.size]: String(size), [P.page]: null }),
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
            idColumn={false}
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

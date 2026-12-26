import { useQuery } from '@tanstack/react-query'
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom'

import { apiGet } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { useCrudSourceOptions } from '@/shared/crud'
import { CrudMobileToolbar } from '@/shared/crud/crud-mobile-toolbar'
import type { QuickFilterConfig } from '@/shared/crud/types'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import type { DueParams } from '../api/processor-api'
import { DaysLeftCell, ToneBadge } from '../components/expiry-cells'
import { ProcessorDueCard } from '../components/processor-due-card'
import { ProcessorDueCounts } from '../components/processor-due-counts'
import { ProcessorImportButton } from '../components/processor-import-button'
import { ProcessorLegalDueCard } from '../components/processor-legal-due-card'
import { useProcessorDue } from '../hooks/use-processor-docs'
import type { DueItem } from '../types/processor'
import { describeDueDocument, dueRowTarget, kindOptions, withStateCounts } from '../utils/processor-documents'
import { PROCESSOR_STATE_TONE } from '../utils/expiry-display'

const ALL = 'all'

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

/** Loại giấy và công ty ký nằm ở dòng phụ dưới số giấy (duoc-CR-871), để Còn lại và Tình trạng thấy ngay ở laptop không phải kéo ngang. */
const COLUMNS: DataTableColumn<DueItem>[] = [
  {
    key: 'supplier_name', header: 'Nơi gia công', width: 178, wrap: true, hideable: false,
    cell: (r) => (
      <div>
        <div className="font-medium">{r.supplier_name || r.supplier_code}</div>
        {r.supplier_code && <div className="text-xs text-muted-foreground">{r.supplier_code}</div>}
      </div>
    ),
  },
  {
    key: 'doc_label', header: 'Giấy / hợp đồng', width: 215, wrap: true,
    cell: (r) => {
      const detail = describeDueDocument(r)
      return (
        <div>
          <div>{r.doc_label}</div>
          {detail && <div className="text-xs text-muted-foreground">{detail}</div>}
        </div>
      )
    },
  },
  { key: 'end_date', header: 'Ngày hết hạn', width: 110, cell: (r) => formatDate(r.end_date ?? '') },
  { key: 'days_left', header: 'Còn lại', width: 135, cell: (r) => <DaysLeftCell days={r.days_left} state={r.state} /> },
  {
    key: 'state', header: 'Tình trạng', width: 168,
    cell: (r) => <ToneBadge badge={{ label: r.state_label, tone: PROCESSOR_STATE_TONE[r.state] ?? 'neutral' }} />,
  },
  { key: 'renewal_note', header: 'Ghi chú gia hạn', width: 130, wrap: true, cell: (r) => r.renewal_note },
]

/**
 * Màn *Hạn giấy tờ nơi gia công* (bao-CR-818, phase-02 mục 4): hợp đồng gia công và giấy phép của các nơi gia công,
 * cùng một bảng, mặc định những dòng cần chú ý; nhóm giấy pháp lý sản phẩm bên dưới cho người đọc được hồ sơ pháp lý.
 */
export function ProcessorDocumentsPage() {
  const { can } = usePermission()
  const isMobile = useIsMobile()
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

  //  Đổi bộ lọc thì về trang 1 (cùng MỘT lượt ghi URL), kẻo đứng ở trang 5 của một danh sách giờ chỉ còn hai trang.
  const setFilter = (key: string) => (v: string) => setUrl({ [key]: v === ALL ? null : v, [P.page]: null })
  //  Nút Xóa lọc của bảng: tính cả tham số đang nằm trên URL mà ô của nó bị ẩn theo quyền, để người xem vẫn có đường dọn đường dẫn.
  const filtering = Boolean(search.value) || [P.state, P.kind, P.supplier, P.company, P.within].some((k) => searchParams.get(k))
  const resetFilters = () => {
    search.setValue('')
    setUrl({ [P.q]: null, [P.state]: null, [P.kind]: null, [P.supplier]: null, [P.company]: null, [P.within]: null, [P.page]: null })
  }

  const selectBox = (label: string, value: string, onChange: (v: string) => void, options: { value: string; label: string }[], className = 'h-9') => (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger className={cn('w-full', className)} aria-label={label}>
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

  //  Bốn ô lọc phụ, dùng chung cho hàng lọc màn rộng và tờ *Bộ lọc* ở điện thoại. Thiếu quyền đọc danh mục thì ẩn ô, khỏi hiện một ô
  //  chọn rỗng (rà cụm 2 N6).
  const extraFilters = [
    { key: P.kind, label: 'Loại', value: kindAllowed ? kind : ALL, options: kindOptions(canContract, canLicense), visible: true },
    {
      key: P.supplier, label: 'Nơi gia công', value: supplierId, visible: canSupplier,
      options: [{ value: ALL, label: 'Tất cả nơi gia công' }, ...(processors?.items ?? []).map((s) => ({ value: String(s.id), label: s.name || s.code }))],
    },
    {
      key: P.company, label: 'Công ty ký', value: companyId, visible: canCompany && canContract,
      options: [{ value: ALL, label: 'Tất cả công ty ký' }, ...(companies ?? []).map((c) => ({ value: String(c.value), label: c.label }))],
    },
    {
      key: P.within, label: 'Mốc nhắc', value: within || ALL, visible: true,
      //  Số ngày của mốc mặc định đã ghi ở số đếm *Sắp hết hạn trong N ngày*, ô này không nhắc lại kẻo bị cắt chữ ở laptop.
      options: [
        { value: ALL, label: 'Mốc nhắc: mặc định' },
        ...WITHIN_OPTIONS.map((d) => ({ value: String(d), label: `Mốc nhắc: ${d} ngày` })),
      ],
    },
  ].filter((f) => f.visible)
  //  Mỗi bộ lọc PHỤ đang bật thành một chip dưới thanh công cụ điện thoại.
  const chipFilters: QuickFilterConfig[] = extraFilters
    .filter((f) => f.value !== ALL)
    .map((f) => {
      const text = f.options.find((o) => o.value === f.value)?.label ?? f.value
      return { key: f.key, label: f.label, type: 'select', options: [{ value: f.value, label: text.replace(`${f.label}: `, '') }] }
    })
  const searchField = (className: string) => (
    <SearchField
      value={search.value}
      onChange={(v) => {
        search.setValue(v)
        if (page !== 1) setUrl({ [P.page]: null })
      }}
      placeholder={isMobile ? 'Tìm số giấy, nơi gia công…' : 'Tìm mã hợp đồng, số giấy, tên nơi gia công…'}
      className={className}
    />
  )

  return (
    <PageContainer className="space-y-4 max-md:space-y-3">
      {/*  Điện thoại (duoc-CR-871): thanh trên cùng đã ghi tên màn nên bỏ câu giới thiệu; nút nhập Excel vào hàng công cụ. */}
      {isMobile ? (
        <h1 className="sr-only">Hạn giấy tờ nơi gia công</h1>
      ) : (
        <PageHeader
          title="Hạn giấy tờ nơi gia công"
          description="Hợp đồng gia công và giấy phép của các nơi gia công sắp hết hạn, đã hết hạn, đang gia hạn hoặc thiếu ngày."
          actions={<ProcessorImportButton kind="license" />}
        />
      )}

      {!isMobile && <ProcessorDueCounts counts={data?.counts} warnDays={warnDays} state={state} onSelect={(v) => setFilter(P.state)(v ?? ALL)} />}

      <Card className="p-4 max-md:p-3">
        <DataTable
          // Hai tầng như bảng Định mức (17/12/2026): tầng 1 ô tìm cùng nhóm nút do bảng vẽ bên phải (Xóa lọc, Tải lại, Cột); tầng 2 các ô lọc
          // chia đều cả bề ngang.
          toolbarClassName="gap-2"
          filtersActive={filtering}
          onResetFilters={resetFilters}
          toolbar={
            <>
              {searchField('w-full md:max-w-xl md:flex-1 md:basis-64')}
              <div className="order-last flex basis-full flex-wrap items-center gap-2 *:min-w-40 *:flex-1">
                <div>{selectBox('Tình trạng', state, setFilter(P.state), STATE_OPTIONS)}</div>
                {extraFilters.map((f) => (
                  <div key={f.key}>{selectBox(f.label, f.value, setFilter(f.key), f.options)}</div>
                ))}
              </div>
            </>
          }
          mobileToolbar={
            <CrudMobileToolbar
              search={searchField('min-w-0 flex-1')}
              pinnedFilters={[{ key: P.state, node: selectBox('Tình trạng', state, setFilter(P.state), withStateCounts(STATE_OPTIONS, data?.counts), 'h-8 text-[13px] data-[size=default]:h-8') }]}
              filterButton={
                <QuickFilterSheet activeCount={chipFilters.length} onClearAll={resetFilters} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
                  {extraFilters.map((f) => (
                    <QuickFilterField key={f.key} label={f.label}>
                      {selectBox(f.label, f.value, setFilter(f.key), f.options)}
                    </QuickFilterField>
                  ))}
                </QuickFilterSheet>
              }
              extraButton={<ProcessorImportButton kind="license" compact />}
              columns={COLUMNS}
              onSortChange={() => undefined}
              quickFilters={chipFilters}
              getQuickValue={(key) => String(chipFilters.find((c) => c.key === key)?.options?.[0].value ?? '')}
              onClearQuick={(key) => setFilter(key)(ALL)}
              onClearAll={resetFilters}
              total={data?.total}
              unitLabel="dòng"
              loading={isLoading}
            />
          }
          columns={COLUMNS}
          rows={data?.items}
          getRowId={(r) => `${r.kind}-${r.id}`}
          //  Bảng gộp: hợp đồng số 5 và giấy phép số 5 cùng ra *5*, cột ID vô nghĩa (rà cụm 2 N7).
          idColumn={false}
          isLoading={isLoading}
          isError={isError}
          onRefresh={() => refetch()}
          onRowClick={(r) => navigate(dueRowTarget(r), { state: { backTo: location.pathname + location.search } })}
          mobileCard={(r) => <ProcessorDueCard row={r} />}
          storageKey="production.processor-documents"
          emptyMessage={filtering ? 'Không có giấy tờ nào khớp bộ lọc này.' : 'Không có giấy tờ nào cần chú ý.'}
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

      {canLegal && <ProcessorLegalDueCard withinDays={legalWithin} processorId={params.supplier_id} />}
    </PageContainer>
  )
}

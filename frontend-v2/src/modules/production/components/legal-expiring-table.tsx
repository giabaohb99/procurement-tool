import { useMemo, type ReactNode } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { CrudMobileToolbar } from '@/shared/crud/crud-mobile-toolbar'
import type { QuickFilterConfig } from '@/shared/crud/types'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { LEGAL_DOC_TYPE } from '@/shared/constants/statuses'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { splitMultiValue } from '@/shared/hooks/use-url-multi-param'
import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Switch } from '@/shared/ui/switch'
import { formatDate } from '@/shared/utils/format-date'
import { useLegalDocumentsExpiring } from '../hooks/use-legal-names'
import type { LegalExpiringParams, LegalExpiringRow } from '../types/legal'
import { useLegalRefNames } from '../hooks/use-legal-ref-names'
import { positiveIdOf, positiveIntOf } from '../utils/legal-url-params'
import { canSeeProcessors } from '../utils/processor-visibility'
import { DaysLeftCell } from './expiry-cells'
import { LegalExpiringCard } from './legal-list-cards'
import { LegalRefFilter, LegalRefFilterField } from './legal-ref-filter'
import { ExpiryStateBadge } from './legal-state-badge'

/** Tham số trên URL của tab (không đè tham số của tab danh sách tên). */
const P = { within: 'within', states: 'states', docType: 'dtype', allBiz: 'allbiz', q: 'eq', processor: 'eproc', brand: 'ebrand', page: 'epage', size: 'esize' }
const ALL = 'all'
const WITHIN_OPTIONS = [30, 60, 90, 180, 365]
/** Bốn giá trị `state` máy chủ nhận; không chọn giá trị nào là mặc định của máy chủ (sắp hết hạn, đang gia hạn, hết hạn). */
const STATE_CHIPS = [
  { value: 'soon', label: 'Sắp hết hạn' },
  { value: 'expired', label: 'Hết hạn' },
  { value: 'renewing', label: 'Đang gia hạn' },
  { value: 'missing_date', label: 'Thiếu ngày' },
] as const

const targetOf = (r: LegalExpiringRow) => `${appRoutes.production.legalNameDetail(r.legal_name_id)}?doc=${r.id}#record-${r.legal_record_id}`

/**
 * Tab *Giấy sắp hết hạn* (B11) của màn Tên pháp lý. Gọi `/api/legal-documents/expiring` qua hàm RIÊNG `listLegalDocumentsExpiring`
 * (không dùng hàm của màn *Hạn giấy tờ nơi gia công*); bộ lọc và trang nằm trên URL, đổi bộ lọc thì về trang 1. Ô *Trong N ngày* mặc định
 * để trống cho máy chủ dùng ngưỡng ở Cấu hình hệ thống và hiện con số máy chủ đã dùng. Bấm dòng mở hồ sơ của tên, cuộn tới hồ sơ và tô giấy đó.
 */
export function LegalExpiringTable({ viewSelect }: { viewSelect?: ReactNode }) {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const statesRaw = searchParams.get(P.states) ?? ''
  //  Đường dẫn do người gõ tay: giá trị lạ bị bỏ ở đây, khỏi gửi lên rồi ăn 422 của máy chủ (`state` chỉ nhận bốn giá trị).
  const states = useMemo(() => splitMultiValue(statesRaw).filter((s) => STATE_CHIPS.some((c) => c.value === s)), [statesRaw])
  const withinRaw = Number(searchParams.get(P.within))
  const within = Number.isInteger(withinRaw) && withinRaw >= 1 && withinRaw <= 3650 ? String(withinRaw) : ''
  const docTypeRaw = searchParams.get(P.docType) ?? ALL
  const docType = LEGAL_DOC_TYPE.some((o) => o.value === docTypeRaw) ? docTypeRaw : ALL
  const allBiz = searchParams.get(P.allBiz) === '1'
  const search = useUrlSearchParam(P.q)
  const q = search.debouncedValue.trim().slice(0, 100)
  const showProcessors = canSeeProcessors(usePermission().can)
  //  Thiếu quyền thì bỏ luôn giá trị trên URL: gửi lên là máy chủ trả 403.
  const processorId = showProcessors ? positiveIdOf(searchParams.get(P.processor)) : undefined
  const brandId = positiveIdOf(searchParams.get(P.brand))
  const nameOf = useLegalRefNames()
  const page = positiveIntOf(searchParams.get(P.page), 1)
  //  Máy chủ chỉ nhận `size` từ 1 đến 200 (quá là 422).
  const pageSize = Math.min(200, positiveIntOf(searchParams.get(P.size), appConfig.defaultPageSize))

  const params: LegalExpiringParams = {
    within_days: within ? Number(within) : undefined,
    state: states.length > 0 ? states : undefined,
    doc_type: docType === ALL ? undefined : Number(docType),
    only_in_business: allBiz ? false : undefined,
    processor_id: processorId,
    brand_id: brandId,
    //  Máy chủ bỏ qua từ khóa dưới 2 ký tự; không gửi để khỏi tưởng là đang lọc.
    q: q.length >= 2 ? q : undefined,
    page,
    size: pageSize,
  }
  const filtered = Boolean(within) || states.length > 0 || docType !== ALL || allBiz || Boolean(search.value) || processorId !== undefined || brandId !== undefined
  const { data, isLoading, isError, refetch } = useLegalDocumentsExpiring(params)
  //  Đổi bộ lọc là về trang 1 trong CÙNG một lượt ghi URL (ghi hai lần thì lần sau đè lần trước).
  const setFilter = (next: Record<string, string | null>) => setUrl({ ...next, [P.page]: null })

  const columns = useMemo<DataTableColumn<LegalExpiringRow>[]>(
    () => [
      {
        key: 'legal_name', header: 'Tên pháp lý', width: 225, wrap: true, hideable: false,
        cell: (r) => (<div><div className="font-medium">{r.legal_name}</div><div className="text-xs text-muted-foreground">{r.legal_name_code}</div></div>),
      },
      { key: 'doc_type', header: 'Loại giấy', width: 140, wrap: true, cell: (r) => r.doc_type_label },
      { key: 'doc_no', header: 'Số giấy', width: 115, wrap: true, cell: (r) => r.doc_no },
      //  Gom số ngày còn lại dưới ngày hết hạn, ghi chú gia hạn dưới tình trạng để bảng vừa màn laptop, khỏi kéo ngang.
      {
        key: 'valid_to', header: 'Ngày hết hạn', width: 145,
        cell: (r) => (<div><div>{formatDate(r.valid_to ?? '')}</div><div className="text-xs"><DaysLeftCell days={r.days_left} state={r.state} /></div></div>),
      },
      {
        key: 'state', header: 'Tình trạng', width: 165, wrap: true,
        cell: (r) => (<div className="space-y-1"><ExpiryStateBadge state={r.state} label={r.state_label} />{r.renewal_note && <div className="text-xs text-muted-foreground">{r.renewal_note}</div>}</div>),
      },
      { key: 'affected', header: 'Mã bị ảnh hưởng', width: 150, align: 'right', cell: (r) => (r.affected_products ? r.affected_products : '') },
    ],
    [],
  )

  const clearFilters = () => {
    search.setValue('')
    setFilter({ [P.within]: null, [P.states]: null, [P.docType]: null, [P.allBiz]: null, [P.q]: null, [P.processor]: null, [P.brand]: null })
  }
  const searchField = (
    <SearchField
      value={search.value}
      onChange={(v) => { search.setValue(v); if (page !== 1) setUrl({ [P.page]: null }) }}
      placeholder="Tìm tên pháp lý, hoạt chất, số giấy…"
      placeholderShort="Tìm tên, số giấy…"
      className="h-9 w-full md:min-w-60 md:flex-1 md:basis-60"
    />
  )
  const processorFilter = showProcessors && (
    <LegalRefFilter kind="supplier" value={processorId} onChange={(id) => setFilter({ [P.processor]: id === undefined ? null : String(id) })} className="w-full md:w-44" />
  )
  const brandFilter = (
    <LegalRefFilter kind="brand" value={brandId} onChange={(id) => setFilter({ [P.brand]: id === undefined ? null : String(id) })} className="w-full md:w-44" />
  )
  //  Các ô lọc dùng chung cho thanh màn rộng và tờ *Bộ lọc* ở điện thoại.
  const withinSelect = (
    <Select value={within || ALL} onValueChange={(v) => setFilter({ [P.within]: v === ALL ? null : v })}>
      <SelectTrigger className="h-9 w-full md:w-52" aria-label="Trong số ngày">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>{data && !within ? `Theo cấu hình (${data.within_days} ngày)` : 'Theo cấu hình hệ thống'}</SelectItem>
        {WITHIN_OPTIONS.map((d) => <SelectItem key={d} value={String(d)}>Trong {d} ngày</SelectItem>)}
      </SelectContent>
    </Select>
  )
  const docTypeSelect = (
    <Select value={docType} onValueChange={(v) => setFilter({ [P.docType]: v === ALL ? null : v })}>
      <SelectTrigger className="h-9 w-full md:w-44" aria-label="Loại giấy">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Mọi loại giấy</SelectItem>
        {LEGAL_DOC_TYPE.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
      </SelectContent>
    </Select>
  )
  const inBusinessSwitch = (
    <div className="flex h-9 items-center gap-2">
      <Switch id="legal-expiring-in-business" checked={!allBiz} onCheckedChange={(on) => setFilter({ [P.allBiz]: on ? null : '1' })} />
      <Label htmlFor="legal-expiring-in-business" className="text-sm font-normal">Chỉ hồ sơ đang kinh doanh</Label>
    </div>
  )
  const stateButtons = STATE_CHIPS.map((c) => {
    const on = states.includes(c.value)
    return (
      <Button key={c.value} type="button" size="sm" variant={on ? 'default' : 'outline'} aria-pressed={on} className="h-8 px-2.5 text-xs"
        onClick={() => setFilter({ [P.states]: (on ? states.filter((s) => s !== c.value) : [...states, c.value]).join(',') || null })}>
        {c.label}
      </Button>
    )
  })
  //  Mỗi bộ lọc PHỤ đang bật thành một chip dưới thanh công cụ điện thoại.
  const chipOf = (key: string, label: string, value: string, text: string): QuickFilterConfig => ({ key, label, type: 'select', options: [{ value, label: text }] })
  const chipFilters = [
    within && chipOf(P.within, 'Trong', within, `${within} ngày`),
    docType !== ALL && chipOf(P.docType, 'Loại giấy', docType, LEGAL_DOC_TYPE.find((o) => o.value === docType)?.label ?? docType),
    allBiz && chipOf(P.allBiz, 'Hồ sơ', '1', 'cả ngưng kinh doanh'),
    processorId !== undefined && chipOf(P.processor, 'Nơi gia công', String(processorId), nameOf('supplier', processorId)),
    brandId !== undefined && chipOf(P.brand, 'Thương hiệu', String(brandId), nameOf('brand', brandId)),
  ].filter((c): c is QuickFilterConfig => Boolean(c))

  return (
    <DataTable
      // Hai tầng như bảng Định mức (17/12/2026): tầng 1 hai ô chọn + công tắc bên trái, nhóm nút do bảng vẽ bên phải (Xóa lọc, Tải lại, Cột);
      // tầng 2 dãy chip tình trạng chiếm cả bề ngang. Trước đây hàng lọc nằm ngoài bảng nên nút Tải lại / Cột rớt xuống một hàng riêng.
      toolbarClassName="gap-2"
      filtersActive={filtered}
      onResetFilters={clearFilters}
      toolbar={
        <>
          {viewSelect}
          {searchField}
          {withinSelect}
          {docTypeSelect}
          {processorFilter}
          {brandFilter}
          {inBusinessSwitch}
          <div className="order-last flex basis-full flex-wrap items-center gap-1.5" role="group" aria-label="Tình trạng">
            <span className="text-xs text-muted-foreground">Tình trạng:</span>
            {stateButtons}
            {states.length === 0 && <span className="text-xs text-muted-foreground">(mặc định: sắp hết hạn, đang gia hạn, hết hạn)</span>}
          </div>
        </>
      }
      mobileToolbar={
        <CrudMobileToolbar
          //  Dãy tình trạng là bộ lọc chính nên luôn hiện (anh Được 22/12/2026: đừng giấu hết bộ lọc); máy hẹp thì vuốt ngang.
          search={
            <div className="min-w-0 flex-1 space-y-2">
              {searchField}
              <div className="-mx-3 flex gap-1.5 overflow-x-auto px-3 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden [&>button]:shrink-0" role="group" aria-label="Tình trạng">
                {stateButtons}
              </div>
            </div>
          }
          filterButton={
            <QuickFilterSheet activeCount={chipFilters.length} onClearAll={clearFilters} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
              <QuickFilterField label="Trong số ngày">{withinSelect}</QuickFilterField>
              <QuickFilterField label="Loại giấy">{docTypeSelect}</QuickFilterField>
              {processorFilter && <LegalRefFilterField kind="supplier">{processorFilter}</LegalRefFilterField>}
              <LegalRefFilterField kind="brand">{brandFilter}</LegalRefFilterField>
              {inBusinessSwitch}
            </QuickFilterSheet>
          }
          columns={columns}
          onSortChange={() => undefined}
          quickFilters={chipFilters}
          getQuickValue={(key) => String(chipFilters.find((c) => c.key === key)?.options?.[0].value ?? '')}
          onClearQuick={(key) => setFilter({ [key]: null })}
          onClearAll={clearFilters}
          total={data?.total}
          unitLabel="giấy"
          loading={isLoading}
        />
      }
      columns={columns}
      rows={data?.items}
      getRowId={(r) => r.id}
      idColumn={false}
      isLoading={isLoading}
      isError={isError}
      onRefresh={() => void refetch()}
      onRowClick={(r) => void navigate(targetOf(r))}
      storageKey="production.legal-expiring.v2"
      emptyMessage={filtered ? 'Không có giấy pháp lý nào khớp bộ lọc này.' : 'Chưa có giấy pháp lý nào sắp hết hạn, hết hạn hoặc đang gia hạn.'}
      mobileCard={(r) => <LegalExpiringCard row={r} />}
      pagination={{
        page, pageSize, total: data?.total ?? 0,
        onPageChange: (next) => setUrl({ [P.page]: next > 1 ? String(next) : null }),
        onPageSizeChange: (size) => setUrl({ [P.size]: String(size), [P.page]: null }),
        unitLabel: 'giấy',
      }}
    />
  )
}

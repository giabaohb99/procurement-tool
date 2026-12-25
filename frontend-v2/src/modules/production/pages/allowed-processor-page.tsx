import { useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { LEGAL_BIZ_STATUS, LEGAL_CATEGORY, LEGAL_RELATION } from '@/shared/constants/statuses'
import { appRoutes } from '@/shared/constants/app-routes'
import { CrudMobileToolbar } from '@/shared/crud/crud-mobile-toolbar'
import type { QuickFilterConfig } from '@/shared/crud/types'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { AllowedProcessorAddButton } from '../components/allowed-processor-add-button'
import { AllowedProcessorTable } from '../components/allowed-processor-table'
import { ALL, ALLOWED_KEYS as K, useAllowedProcessorFilters } from '../hooks/use-allowed-processor-filters'
import { useAllowedLegalNameOptions, useAllowedProcessors } from '../hooks/use-allowed-processors'
import { useLegalProcessorOptions } from '../hooks/use-legal-ref-options'

const orNull = (v: string) => (v === ALL ? null : v)
const labelIn = (options: readonly { value: string; label: string }[], value: string) => options.find((o) => o.value === value)?.label ?? value

/** Ô chọn nhỏ có mục *Tất cả*; chưa lọc thì hiện tên ô bằng chữ mờ như ô chọn có tìm, đang lọc thì hiện giá trị chữ đậm. */
function Pick({ label, placeholder, value, onChange, options }: { label: string; placeholder: string; value: string; onChange: (v: string) => void; options: readonly { value: string; label: string }[] }) {
  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger aria-label={label} className={cn('h-9 w-full', value === ALL && 'text-muted-foreground')}>
        <SelectValue>{value === ALL ? placeholder : labelIn(options, value)}</SelectValue>
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Tất cả</SelectItem>
        {options.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
      </SelectContent>
    </Select>
  )
}

/** Đưa giá trị đang chọn vào danh sách lựa chọn dù kết quả tìm hiện tại không có nó (ô Radix với giá trị ngoài danh sách hiện trống). */
function withCurrent(options: SearchSelectOption[], id: string, fallback: string): SearchSelectOption[] {
  return id === ALL || options.some((o) => o.value === id) ? options : [{ value: id, label: fallback }, ...options]
}

/** Hai cách gom của màn, bày thành một khối hai tab. */
const VIEWS = [{ key: 'processor_name', label: 'Nơi gia công' }, { key: 'legal_name', label: 'Tên pháp lý' }] as const

function toChip(key: string, label: string, value: string, text: string): QuickFilterConfig | null {
  return value === ALL ? null : { key, label, type: 'select', options: [{ value, label: text }] }
}

/**
 * Màn *Nơi gia công được phép* (duoc-CR-824, đợt 2b, B12): nơi gia công nào được làm tên pháp lý nào, theo hồ sơ đang dùng. Chỉ thông tin
 * (không chặn việc nào); nút Thêm và khung chi tiết ghi thẳng vào phạm vi của hồ sơ (duoc-CR-910). Vào được khi có `bom.read` hoặc `legal_name.read`; ô lọc tên pháp lý và loại tên chỉ có với `legal_name.read`.
 * Lọc theo một tên thì thêm khối *hồ sơ không giới hạn nơi làm*.
 */
export function AllowedProcessorPage() {
  const { can } = usePermission()
  const isMobile = useIsMobile()
  const canLegal = can('legal_name', 'read')
  const f = useAllowedProcessorFilters()
  const { data, isLoading, isError, refetch } = useAllowedProcessors(f.params)
  const [processorKeyword, setProcessorKeyword] = useState('')
  const [legalKeyword, setLegalKeyword] = useState('')
  const processors = useLegalProcessorOptions(processorKeyword, true).options
  const legalNames = useAllowedLegalNameOptions(legalKeyword, canLegal)
  const processorLabel = data?.items.find((r) => String(r.processor_id) === f.values.processor)?.processor_name ?? `Nơi gia công số ${f.values.processor}`
  const legalLabel = data?.items.find((r) => String(r.legal_name_id) === f.values.legalName)?.legal_name ?? `Tên pháp lý số ${f.values.legalName}`
  const unrestricted = data?.unrestricted_records ?? []
  const viewByLegal = f.sortBy === 'legal_name'

  const search = (
    <SearchField value={f.keyword} onChange={f.setKeyword} aria-label="Tìm nơi gia công, tên pháp lý" className="w-full"
      placeholder="Tìm nơi gia công, tên pháp lý, ghi chú…" placeholderShort="Tìm nơi, tên pháp lý…" />
  )
  //  Một khối hai tab đổi cách gom, nửa đang chọn tô kín sát viền như công tắc, dùng chung màn rộng và điện thoại; thiếu quyền xem tên pháp lý thì chỉ còn một cách nên không hiện.
  const viewSwitch = canLegal && (
    <div className="grid h-9 grid-cols-2 overflow-hidden rounded-md border border-input bg-background shadow-xs md:shrink-0" role="group" aria-label="Xem theo">
      {VIEWS.map((v) => {
        const on = viewByLegal === (v.key === 'legal_name')
        return (
          <button key={v.key} type="button" aria-pressed={on} onClick={() => f.sort.handleSortChange(v.key, 'asc')}
            className={cn('px-4 text-[13px] font-medium text-muted-foreground transition-colors hover:bg-muted focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none focus-visible:ring-inset md:text-sm', on && 'bg-primary text-primary-foreground hover:bg-primary')}>
            {v.label}
          </button>
        )
      })}
    </div>
  )
  //  Các ô lọc dùng chung cho hàng lọc màn rộng và tờ *Bộ lọc* ở điện thoại.
  const processorSelect = (
    <SearchSelect ariaLabel="Nơi gia công" clearable placeholder="Nơi gia công" searchPlaceholder="Gõ mã hoặc tên nơi gia công"
      value={orNull(f.values.processor) ?? ''} options={withCurrent(processors, f.values.processor, processorLabel)}
      onSearchChange={setProcessorKeyword} onChange={(v) => f.setFilter({ [K.processor]: v || null })} />
  )
  const legalSelect = (
    <SearchSelect ariaLabel="Tên pháp lý" clearable placeholder="Tên pháp lý" searchPlaceholder="Gõ tên hoặc mã tên pháp lý"
      value={orNull(f.values.legalName) ?? ''} options={withCurrent(legalNames, f.values.legalName, legalLabel)}
      onSearchChange={setLegalKeyword} onChange={(v) => f.setFilter({ [K.legalName]: v || null })} />
  )
  const relationPick = <Pick label="Quan hệ" placeholder={isMobile ? 'Tất cả' : 'Quan hệ'} value={f.values.relation} onChange={(v) => f.setFilter({ [K.relation]: orNull(v) })} options={LEGAL_RELATION} />
  const nameTypePick = <Pick label="Loại tên" placeholder={isMobile ? 'Tất cả' : 'Loại tên'} value={f.values.nameType} onChange={(v) => f.setFilter({ [K.nameType]: orNull(v) })} options={LEGAL_CATEGORY} />
  const statusPick = <Pick label="Hiện trạng hồ sơ" placeholder={isMobile ? 'Tất cả' : 'Hiện trạng'} value={f.values.status} onChange={(v) => f.setFilter({ [K.status]: orNull(v) })} options={LEGAL_BIZ_STATUS} />
  //  Mỗi bộ lọc PHỤ đang bật thành một chip dưới thanh công cụ điện thoại.
  const chipFilters = [
    toChip(K.relation, 'Quan hệ', f.values.relation, labelIn(LEGAL_RELATION, f.values.relation)),
    toChip(K.nameType, 'Loại tên', f.values.nameType, labelIn(LEGAL_CATEGORY, f.values.nameType)),
    toChip(K.status, 'Hiện trạng', f.values.status, labelIn(LEGAL_BIZ_STATUS, f.values.status)),
  ].filter((c) => c !== null)
  const unrestrictedNote = unrestricted.length > 0 && (
    <div className="basis-full rounded-md md:order-last border border-dashed bg-muted/40 px-3 py-2 text-sm" role="note">
      <p className="font-medium">Hồ sơ không giới hạn nơi làm</p>
      <p className="text-xs text-muted-foreground">Các hồ sơ này của tên đang lọc chưa ghi nơi gia công nào, nên nơi nào cũng làm được.</p>
      <p className="mt-1 flex flex-wrap gap-x-3 gap-y-1">
        {unrestricted.map((u) => (
          <Link key={u.record_id} to={`${appRoutes.production.legalNameDetail(f.values.legalName)}#record-${u.record_id}`} className="text-primary hover:underline">Hồ sơ số {u.record_no}</Link>
        ))}
      </p>
    </div>
  )

  return (
    <PageContainer>
      {/*  Điện thoại (duoc-CR-866): thanh trên cùng đã ghi tên màn nên bỏ câu giới thiệu, như màn Tên pháp lý. */}
      {isMobile ? <h1 className="sr-only">Nơi gia công được phép</h1> : <PageHeader title="Nơi gia công được phép" description="Nơi gia công nào được làm tên pháp lý nào, giấy tờ còn hạn không. Bấm một dòng để xem hồ sơ." actions={<>{viewSwitch}<AllowedProcessorAddButton /></>} />}
      <Card className="space-y-3 p-4 max-md:p-3">
        <AllowedProcessorTable
          // Thanh công cụ chỉ có tìm và lọc (25/12/2026), khối đổi cách xem nằm ở đầu trang cạnh nút Thêm. Màn 13 inch hai hàng: ô tìm cùng nhóm nút do bảng
          // vẽ (Xóa lọc, Tải lại, Cột), rồi các ô lọc chia đều; màn rộng gom hết về một hàng.
          toolbar={
            <>
              <div className="min-w-48 flex-[1_1_14rem]">{search}</div>
              <div className="order-last grid basis-full grid-cols-2 gap-2 lg:auto-cols-fr lg:grid-flow-col lg:grid-cols-none min-[1700px]:order-none min-[1700px]:w-[56rem] min-[1700px]:flex-none">
                <div className="min-w-0">{processorSelect}</div>
                {canLegal && <div className="min-w-0">{legalSelect}</div>}
                {relationPick}
                {canLegal && nameTypePick}
                {statusPick}
              </div>
              {unrestrictedNote}
            </>
          }
          mobileToolbar={
            <div className="space-y-2.5">
              <CrudMobileToolbar
                search={
                  <div className="min-w-0 flex-1 space-y-2">
                  <div className="flex gap-2">{search}<AllowedProcessorAddButton /></div>
                  {viewSwitch}
                  {/*  Hai ô lọc chính luôn hiện (anh Được 22/12/2026: đừng giấu hết bộ lọc); ba ô phụ nằm trong tờ Bộ lọc. */}
                  <div className={cn('grid gap-2', canLegal && 'grid-cols-2')}>
                    <div className="min-w-0">{processorSelect}</div>
                    {canLegal && <div className="min-w-0">{legalSelect}</div>}
                  </div>
                  </div>
                }
                filterButton={
                  <QuickFilterSheet activeCount={chipFilters.length} onClearAll={f.clearAll} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
                    <QuickFilterField label="Quan hệ">{relationPick}</QuickFilterField>
                    {canLegal && <QuickFilterField label="Loại tên">{nameTypePick}</QuickFilterField>}
                    <QuickFilterField label="Hiện trạng hồ sơ">{statusPick}</QuickFilterField>
                  </QuickFilterSheet>
                }
                columns={[]}
                onSortChange={f.sort.handleSortChange}
                quickFilters={chipFilters}
                getQuickValue={(key) => String(chipFilters.find((c) => c.key === key)?.options?.[0].value ?? '')}
                onClearQuick={(key) => f.setFilter({ [key]: null })}
                onClearAll={f.clearAll}
                total={data?.total}
                unitLabel="dòng"
                loading={isLoading}
              />
              {unrestrictedNote}
            </div>
          }
          rows={data?.items}
          by={f.sortBy}
          sortDir={f.sortDir}
          onSortChange={f.sort.handleSortChange}
          isLoading={isLoading}
          isError={isError}
          onRefresh={() => void refetch()}
          filtersActive={f.activeCount > 0}
          onResetFilters={f.clearAll}
          pagination={{
            page: f.page, pageSize: f.pageSize, total: data?.total ?? 0,
            onPageChange: (n) => f.setUrl({ [K.page]: n > 1 ? String(n) : null }),
            onPageSizeChange: (s) => f.setUrl({ [K.size]: String(s), [K.page]: null }),
            unitLabel: 'dòng',
          }}
        />
      </Card>
    </PageContainer>
  )
}

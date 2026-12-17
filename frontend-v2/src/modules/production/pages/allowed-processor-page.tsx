import { useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { LEGAL_BIZ_STATUS, LEGAL_CATEGORY, LEGAL_RELATION } from '@/shared/constants/statuses'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { AllowedProcessorTable } from '../components/allowed-processor-table'
import { ALL, ALLOWED_KEYS as K, useAllowedProcessorFilters } from '../hooks/use-allowed-processor-filters'
import { useAllowedLegalNameOptions, useAllowedProcessors } from '../hooks/use-allowed-processors'
import { useLegalProcessorOptions } from '../hooks/use-legal-ref-options'

const orNull = (v: string) => (v === ALL ? null : v)

/** Ô chọn nhỏ có mục *tất cả*; tên ô hiện trong mục đầu để người dùng biết đang lọc theo gì. */
function Pick({ label, value, onChange, options, wide }: { label: string; value: string; onChange: (v: string) => void; options: readonly { value: string; label: string }[]; wide?: boolean }) {
  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger aria-label={label} className={cn('h-9 w-full md:w-44', wide && 'max-md:col-span-2')}><SelectValue /></SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>{`${label}: tất cả`}</SelectItem>
        {options.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
      </SelectContent>
    </Select>
  )
}

/** Đưa giá trị đang chọn vào danh sách lựa chọn dù kết quả tìm hiện tại không có nó (ô Radix với giá trị ngoài danh sách hiện trống). */
function withCurrent(options: SearchSelectOption[], id: string, fallback: string): SearchSelectOption[] {
  return id === ALL || options.some((o) => o.value === id) ? options : [{ value: id, label: fallback }, ...options]
}

/**
 * Màn *Nơi được phép* (duoc-CR-824, đợt 2b, B12): nơi gia công nào được làm tên pháp lý nào, theo hồ sơ đang dùng. Chỉ đọc, chỉ thông tin
 * (không chặn việc nào). Vào được khi có `bom.read` hoặc `legal_name.read`; ô lọc tên pháp lý và loại tên chỉ có với `legal_name.read`.
 * Lọc theo một tên thì thêm khối *hồ sơ không giới hạn nơi làm*.
 */
export function AllowedProcessorPage() {
  const { can } = usePermission()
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

  return (
    <PageContainer>
      <PageHeader title="Nơi được phép" description="Nơi gia công nào được làm tên pháp lý nào theo hồ sơ đang dùng. Chỉ để tra cứu, không chặn việc nào." />
      <Card className="space-y-3 p-4 max-md:p-3">
        <AllowedProcessorTable
          // Hai tầng như bảng Định mức (17/12/2026): tầng 1 nút đổi cách gom cùng nhóm nút do bảng vẽ bên phải (Xóa lọc, Tải lại, Cột); tầng 2 các ô lọc
          // chiếm cả bề ngang; khối hồ sơ không giới hạn (nếu có) nằm ngay dưới hàng lọc như cũ. Nút Xóa lọc chỉ còn MỘT, do bảng vẽ.
          toolbar={
            <>
              <div className="flex min-w-0 flex-1 basis-64 flex-wrap items-center gap-2">
                <span className="text-sm text-muted-foreground">Xem theo</span>
                <Button type="button" variant={viewByLegal ? 'outline' : 'default'} aria-pressed={!viewByLegal} onClick={() => f.sort.handleSortChange('processor_name', 'asc')}>Nơi gia công</Button>
                {canLegal && <Button type="button" variant={viewByLegal ? 'default' : 'outline'} aria-pressed={viewByLegal} onClick={() => f.sort.handleSortChange('legal_name', 'asc')}>Tên pháp lý</Button>}
              </div>
              <div className="order-last grid basis-full grid-cols-2 gap-2 md:flex md:flex-row md:flex-wrap md:items-center">
                <div className="col-span-2 md:w-60">
                  <SearchSelect ariaLabel="Nơi gia công" clearable placeholder="Nơi gia công: tất cả" searchPlaceholder="Gõ mã hoặc tên nơi gia công"
                    value={orNull(f.values.processor) ?? ''} options={withCurrent(processors, f.values.processor, processorLabel)}
                    onSearchChange={setProcessorKeyword} onChange={(v) => f.setFilter({ [K.processor]: v || null })} />
                </div>
                {canLegal && (
                  <div className="col-span-2 md:w-60">
                    <SearchSelect ariaLabel="Tên pháp lý" clearable placeholder="Tên pháp lý: tất cả" searchPlaceholder="Gõ tên hoặc mã tên pháp lý"
                      value={orNull(f.values.legalName) ?? ''} options={withCurrent(legalNames, f.values.legalName, legalLabel)}
                      onSearchChange={setLegalKeyword} onChange={(v) => f.setFilter({ [K.legalName]: v || null })} />
                  </div>
                )}
                <Pick label="Quan hệ" value={f.values.relation} onChange={(v) => f.setFilter({ [K.relation]: orNull(v) })} options={LEGAL_RELATION} />
                {canLegal && <Pick label="Loại tên" value={f.values.nameType} onChange={(v) => f.setFilter({ [K.nameType]: orNull(v) })} options={LEGAL_CATEGORY} />}
                <Pick wide label="Hiện trạng hồ sơ" value={f.values.status} onChange={(v) => f.setFilter({ [K.status]: orNull(v) })} options={LEGAL_BIZ_STATUS} />
              </div>
              {unrestricted.length > 0 && (
                <div className="order-last basis-full rounded-md border border-dashed bg-muted/40 px-3 py-2 text-sm" role="note">
                  <p className="font-medium">Hồ sơ không giới hạn nơi làm</p>
                  <p className="text-xs text-muted-foreground">Các hồ sơ này của tên đang lọc chưa ghi nơi gia công nào, nên nơi nào cũng làm được.</p>
                  <p className="mt-1 flex flex-wrap gap-x-3 gap-y-1">
                    {unrestricted.map((u) => (
                      <Link key={u.record_id} to={`${appRoutes.production.legalNameDetail(f.values.legalName)}#record-${u.record_id}`} className="text-primary hover:underline">Hồ sơ số {u.record_no}</Link>
                    ))}
                  </p>
                </div>
              )}
            </>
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

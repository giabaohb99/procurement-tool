import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { AuditLogTable } from '@/modules/system/components/audit-log-table'
import { useAuditLogs } from '@/modules/system/hooks/use-audit-logs'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useClearUrlParams, useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { PRODUCT_LOG_COLUMNS } from '../config/product-log-columns'
import { PRODUCT_LOG_ACTIONS, PRODUCT_LOG_ENTITIES } from '../config/product-log-options'

const ALL = 'all'

function FilterSelect({ label, allLabel, value, options, onChange }: {
  label: string
  allLabel: string
  value: string
  options: readonly { value: string; label: string }[]
  onChange: (value: string) => void
}) {
  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger aria-label={label} className="h-9 w-full min-w-0 md:w-36 xl:w-40">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>{allLabel}</SelectItem>
        {options.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
      </SelectContent>
    </Select>
  )
}

/** Giá trị lạ gõ tay trên URL coi như chưa lọc. */
const keepKnown = (raw: string, options: readonly { value: string }[]) => (options.some((o) => o.value === raw) ? raw : ALL)

/**
 * Màn *Nhật ký sản phẩm* (duoc-CR-915, B15): nhật ký nghiệp vụ thu hẹp vào sản phẩm, định mức, tên pháp lý và các danh mục của chúng.
 * Máy chủ bỏ những đối tượng người xem không có quyền đọc và che câu có mã nhà cung cấp, hồ sơ pháp lý; ô *Đối tượng* chỉ bày thứ xem được.
 */
export function ProductLogPage() {
  const { can } = usePermission()
  const isMobile = useIsMobile()
  const setUrl = useSetUrlParams()
  const clearUrl = useClearUrlParams()
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam('q')
  const [rawEntity, setEntity] = useUrlParamState('entity', ALL)
  const [rawAction, setAction] = useUrlParamState('action', ALL)
  const [from] = useUrlParamState('from', '')
  const [to] = useUrlParamState('to', '')
  const entities = PRODUCT_LOG_ENTITIES.filter((e) => can(e.permission, 'read'))
  const entity = keepKnown(rawEntity, entities)
  const action = keepKnown(rawAction, PRODUCT_LOG_ACTIONS)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([debouncedValue, entity, action, from, to])
  const search = debouncedValue.trim()

  const { data, isLoading, isError, refetch } = useAuditLogs({
    page,
    page_size: pageSize,
    entity__in: entity === ALL ? PRODUCT_LOG_ENTITIES.map((e) => e.value).join(',') : entity,
    action: action === ALL ? undefined : action,
    search: search || undefined,
    from_date: from || undefined,
    to_date: to || undefined,
  })
  const filtered = Boolean(search || from || to || entity !== ALL || action !== ALL)

  return (
    <PageContainer fill className="max-md:h-auto">
      {isMobile ? (
        <h1 className="sr-only">Nhật ký sản phẩm</h1>
      ) : (
        <PageHeader title="Nhật ký sản phẩm" description="Ai đã đổi gì ở sản phẩm, định mức, tên pháp lý và các danh mục liên quan. Bấm một dòng để xem đủ nội dung." />
      )}
      <Card className="flex min-h-0 flex-1 flex-col p-4 max-md:p-3">
        <AuditLogTable
          data={data}
          isLoading={isLoading}
          isError={isError}
          onRefresh={() => void refetch()}
          page={page}
          pageSize={pageSize}
          onPageChange={setPage}
          onPageSizeChange={setPageSize}
          storageKey="production.product-logs"
          columns={PRODUCT_LOG_COLUMNS}
          emptyMessage={filtered ? 'Không có nhật ký nào khớp bộ lọc.' : 'Chưa có nhật ký nào.'}
          filtersActive={filtered}
          onResetFilters={() => {
            setKeyword('')
            clearUrl(['q', 'entity', 'action', 'from', 'to'])
          }}
          toolbar={
            <div className="flex min-w-0 flex-1 flex-wrap items-center gap-2 lg:flex-nowrap">
              <SearchField value={keyword} onChange={setKeyword} placeholder="Tìm trong nội dung" className="w-full md:w-auto md:max-w-72 md:min-w-32 md:flex-1" />
              <div className="grid w-full grid-cols-2 gap-2 md:flex md:w-auto">
                <FilterSelect label="Đối tượng" allLabel="Mọi đối tượng" value={entity} options={entities} onChange={setEntity} />
                <FilterSelect label="Hành động" allLabel="Mọi hành động" value={action} options={PRODUCT_LOG_ACTIONS} onChange={setAction} />
              </div>
              <DateRangePicker from={from} to={to} onChange={(nextFrom, nextTo) => setUrl({ from: nextFrom, to: nextTo })} className="w-full md:w-52 md:shrink-0" />
            </div>
          }
        />
      </Card>
    </PageContainer>
  )
}

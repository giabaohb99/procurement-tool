import { SlidersHorizontal } from 'lucide-react'
import { useState, type ReactNode } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { CrudMobileToolbar } from '@/shared/crud/crud-mobile-toolbar'
import type { QuickFilterConfig } from '@/shared/crud/types'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable } from '@/shared/data-table'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Button } from '@/shared/ui/button'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { LEGAL_RECORD_COLUMNS } from '../config/legal-record-list-columns'
import { useLegalRecordList } from '../hooks/use-legal-names'
import { useLegalRecordFilters } from '../hooks/use-legal-record-filters'
import { LEGAL_RECORD_SORT_PREFIX, LEGAL_RECORD_URL_KEYS as K, useLegalRecordListParams } from '../hooks/use-legal-record-list-params'
import { positiveIntOf } from '../utils/legal-url-params'
import { LegalRecordListCard } from './legal-record-list-card'

/**
 * Tab *Theo hồ sơ* của màn Tên pháp lý (B10, duoc-CR-915): một dòng một hồ sơ, lọc / xếp / phân trang tại máy chủ, bộ lọc nằm trên URL.
 * Màn rộng bày ba ô lọc hay dùng, các ô còn lại sau nút *Thêm bộ lọc* (tự mở khi đang lọc bằng một trong số đó). Bấm dòng mở trang tên,
 * cuộn tới đúng hồ sơ. Lọc theo thương hiệu, công ty, nơi gia công chỉ ra hồ sơ GHI ĐÍCH DANH, không ra hồ sơ áp cho mọi mã.
 */
export function LegalRecordListTable({ viewSelect, mobileExtraButton }: { viewSelect?: ReactNode; mobileExtraButton?: ReactNode }) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const search = useUrlSearchParam(K.q)
  const { sortBy, sortDir, handleSortChange } = useUrlSort(LEGAL_RECORD_SORT_PREFIX)
  const params = useLegalRecordListParams()
  const page = positiveIntOf(searchParams.get(K.page), 1)
  const pageSize = Math.min(5000, positiveIntOf(searchParams.get(K.size), appConfig.defaultPageSize))
  const { data, isLoading, isError, refetch } = useLegalRecordList({ ...params, page, page_size: pageSize })
  //  Đổi bộ lọc là về trang 1 trong CÙNG một lượt ghi URL.
  const setFilter = (next: Record<string, string | null>) => setUrl({ ...next, [K.page]: null })
  const { filters, clearParty } = useLegalRecordFilters(params, setFilter)

  const visible = filters.filter((f) => (f.kind === 'brand' ? can('product', 'read') : f.kind === 'company' ? can('company', 'read') : true))
  const extra = visible.filter((f) => !f.primary)
  const active = filters.filter((f) => f.text)
  const [opened, setOpened] = useState(false)
  const showExtra = opened || extra.some((f) => f.text)
  const filtering = Boolean(search.value) || active.length > 0

  const clearFilters = () => {
    search.setValue('')
    clearParty()
    setFilter({ [K.q]: null, ...Object.fromEntries(filters.map((f) => [f.key, null])) })
  }
  const clearOne = (key: string) => {
    if (key === K.party) clearParty()
    setFilter({ [key]: null })
  }
  const searchField = (
    <SearchField
      value={search.value}
      onChange={(v) => { search.setValue(v); if (page !== 1) setUrl({ [K.page]: null }) }}
      placeholder="Tìm tên, hoạt chất, tên các bên…"
      placeholderShort="Tìm tên, các bên…"
      className="h-9 w-full md:max-w-md md:flex-1 md:basis-56"
    />
  )
  const chips: QuickFilterConfig[] = active.map((f) => ({ key: f.key, label: f.label, type: 'select', options: [{ value: f.text, label: f.text }] }))

  return (
    <DataTable
      toolbarClassName="gap-2"
      filtersActive={filtering}
      onResetFilters={clearFilters}
      toolbar={
        <>
          {viewSelect}
          {searchField}
          {visible.filter((f) => f.primary).map((f) => <div key={f.key} className="w-44">{f.control}</div>)}
          <Button type="button" variant="outline" size="sm" className="h-9" aria-expanded={showExtra} disabled={extra.some((f) => f.text)} onClick={() => setOpened((v) => !v)}>
            <SlidersHorizontal className="size-4" />
            {showExtra ? 'Thu gọn bộ lọc' : 'Thêm bộ lọc'}
          </Button>
          {showExtra && (
            <div className="order-last grid basis-full grid-cols-3 gap-2 xl:grid-cols-4">
              {extra.map((f) => <div key={f.key} className="min-w-0">{f.control}</div>)}
            </div>
          )}
        </>
      }
      mobileToolbar={
        <CrudMobileToolbar
          search={searchField}
          extraButton={mobileExtraButton}
          filterButton={
            <QuickFilterSheet activeCount={active.length} onClearAll={clearFilters} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
              {visible.map((f) => <QuickFilterField key={f.key} label={f.label}>{f.control}</QuickFilterField>)}
            </QuickFilterSheet>
          }
          columns={LEGAL_RECORD_COLUMNS}
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          quickFilters={chips}
          getQuickValue={(key) => active.find((f) => f.key === key)?.text ?? ''}
          onClearQuick={clearOne}
          onClearAll={clearFilters}
          total={data?.total}
          unitLabel="hồ sơ"
          loading={isLoading}
        />
      }
      columns={LEGAL_RECORD_COLUMNS}
      rows={data?.items}
      getRowId={(r) => r.id}
      idColumn={false}
      isLoading={isLoading}
      isError={isError}
      onRefresh={() => void refetch()}
      onRowClick={(r) => void navigate(`${appRoutes.production.legalNameDetail(r.legal_name_id)}#record-${r.id}`)}
      sortBy={sortBy}
      sortDir={sortDir}
      onSortChange={handleSortChange}
      storageKey="production.legal-records"
      emptyMessage={filtering ? 'Không có hồ sơ pháp lý nào khớp bộ lọc.' : 'Chưa có hồ sơ pháp lý nào.'}
      mobileSort
      mobileCard={(r) => <LegalRecordListCard item={r} />}
      pagination={{
        page, pageSize, total: data?.total ?? 0,
        onPageChange: (n) => setUrl({ [K.page]: n > 1 ? String(n) : null }),
        onPageSizeChange: (s) => setUrl({ [K.size]: String(s), [K.page]: null }),
        unitLabel: 'hồ sơ',
      }}
    />
  )
}

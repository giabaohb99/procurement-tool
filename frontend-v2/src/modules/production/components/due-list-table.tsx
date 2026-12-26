import type { ReactNode } from 'react'

import { CrudMobileToolbar } from '@/shared/crud/crud-mobile-toolbar'
import type { QuickFilterConfig } from '@/shared/crud/types'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Card } from '@/shared/ui/card'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { DUE_FILTER_ALL as ALL, DUE_PARAM, type DueListUrl } from '../hooks/use-due-list-url'
import type { DueResult } from '../types/processor'
import { withStateCounts } from '../utils/processor-documents'
import { DueFilterSelect } from './due-filter-select'
import { ProcessorDueCounts } from './processor-due-counts'

/** Một ô lọc phụ: `value` rỗng là không lọc, `text` là chữ hiện trên chip ở điện thoại. */
export type DueExtraFilter = { key: string; label: string; value: string; text: string; node: ReactNode }

const STATE_OPTIONS = [
  { value: ALL, label: 'Cần chú ý' },
  { value: 'expired', label: 'Đã hết hạn' },
  { value: 'soon', label: 'Sắp hết hạn' },
  { value: 'renewing', label: 'Đang gia hạn' },
  { value: 'missing_date', label: 'Thiếu ngày hết hạn' },
]

interface DueListTableProps<T> {
  url: DueListUrl
  query: { data?: { items: T[]; total: number; counts?: DueResult['counts'] }; isLoading: boolean; isError: boolean; refetch: () => unknown }
  warnDays: number
  /** Máy chủ của danh sách này lọc được giấy *Còn hạn* hay không. */
  withValidState?: boolean
  extraFilters: DueExtraFilter[]
  columns: DataTableColumn<T>[]
  getRowId: (row: T) => string | number
  onRowClick: (row: T) => void
  mobileCard: (row: T) => ReactNode
  mobileExtraButton?: ReactNode
  searchPlaceholder: string
  searchPlaceholderShort: string
  storageKey: string
  emptyMessage: string
  emptyFilteredMessage: string
}

/**
 * Khung chung của hai danh sách trên màn *Hạn giấy tờ nơi gia công*: dải số đếm, một hàng tìm, một hàng lọc, bảng có phân trang.
 * Hai danh sách dùng cùng một khung để chuyển qua lại không phải học lại cách dùng (duoc-CR-917).
 */
export function DueListTable<T>({ url, query, warnDays, withValidState, extraFilters, ...props }: DueListTableProps<T>) {
  const isMobile = useIsMobile()
  const { data, isLoading, isError, refetch } = query
  const setState = url.setFilter(DUE_PARAM.state)
  const stateOptions = withValidState ? [...STATE_OPTIONS, { value: 'valid', label: 'Còn hạn' }] : STATE_OPTIONS
  //  Mỗi bộ lọc PHỤ đang bật thành một chip dưới thanh công cụ điện thoại.
  const chipFilters: QuickFilterConfig[] = extraFilters
    .filter((f) => f.value)
    .map((f) => ({ key: f.key, label: f.label, type: 'select', options: [{ value: f.value, label: f.text }] }))
  const renderSearch = (className: string) => (
    <SearchField
      value={url.searchText}
      onChange={url.setSearchText}
      placeholder={isMobile ? props.searchPlaceholderShort : props.searchPlaceholder}
      className={className}
    />
  )
  return (
    <>
      {!isMobile && <ProcessorDueCounts counts={data?.counts} warnDays={warnDays} state={url.state} onSelect={(v) => setState(v ?? ALL)} />}
      <Card className="p-4 max-md:p-3">
        <DataTable
          // Hai tầng như bảng Định mức (17/12/2026): tầng 1 ô tìm cùng nhóm nút do bảng vẽ bên phải (Xóa lọc, Tải lại, Cột); tầng 2 các ô lọc
          // chia đều cả bề ngang.
          toolbarClassName="gap-2"
          filtersActive={url.filtering}
          onResetFilters={url.resetFilters}
          toolbar={
            <>
              {renderSearch('w-full md:max-w-xl md:flex-1 md:basis-64')}
              <div className="order-last flex basis-full flex-wrap items-center gap-2 *:min-w-40 *:flex-1">
                <div><DueFilterSelect label="Tình trạng" value={url.state} onChange={setState} options={stateOptions} /></div>
                {extraFilters.map((f) => <div key={f.key}>{f.node}</div>)}
              </div>
            </>
          }
          mobileToolbar={
            <CrudMobileToolbar
              search={renderSearch('min-w-0 flex-1')}
              pinnedFilters={[{
                key: DUE_PARAM.state,
                node: <DueFilterSelect label="Tình trạng" value={url.state} onChange={setState} options={withStateCounts(stateOptions, data?.counts)} className="h-8 text-[13px] data-[size=default]:h-8" />,
              }]}
              filterButton={
                <QuickFilterSheet activeCount={chipFilters.length} onClearAll={url.resetFilters} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
                  {extraFilters.map((f) => <QuickFilterField key={f.key} label={f.label}>{f.node}</QuickFilterField>)}
                </QuickFilterSheet>
              }
              extraButton={props.mobileExtraButton}
              columns={props.columns}
              onSortChange={() => undefined}
              quickFilters={chipFilters}
              getQuickValue={(key) => extraFilters.find((f) => f.key === key)?.value ?? ''}
              onClearQuick={(key) => url.setFilter(key)(ALL)}
              onClearAll={url.resetFilters}
              total={data?.total}
              unitLabel="giấy"
              loading={isLoading}
            />
          }
          columns={props.columns}
          rows={data?.items}
          getRowId={props.getRowId}
          //  Hợp đồng số 5 và giấy phép số 5 cùng ra *5*, cột ID vô nghĩa (rà cụm 2 N7).
          idColumn={false}
          isLoading={isLoading}
          isError={isError}
          onRefresh={() => void refetch()}
          onRowClick={props.onRowClick}
          mobileCard={props.mobileCard}
          storageKey={props.storageKey}
          emptyMessage={url.filtering ? props.emptyFilteredMessage : props.emptyMessage}
          pagination={{
            page: url.page,
            pageSize: url.pageSize,
            total: data?.total ?? 0,
            onPageChange: url.setPage,
            onPageSizeChange: url.setPageSize,
            unitLabel: 'giấy',
          }}
        />
      </Card>
    </>
  )
}

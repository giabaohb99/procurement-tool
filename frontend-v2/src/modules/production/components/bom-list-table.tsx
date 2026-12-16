import { SlidersHorizontal } from 'lucide-react'
import { useMemo } from 'react'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { CrudMobileToolbar } from '@/shared/crud/crud-mobile-toolbar'
import { DataTable } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { buildBomListColumns } from '../config/bom-list-columns'
import { BOM_LIST_KEYS, DEFAULT_SORT, useBomListFilters } from '../hooks/use-bom-list-filters'
import { useBomList } from '../hooks/use-bom-list'
import { useBomComparePicks } from '../hooks/use-bom-compare-picks'
import { BomExportButton } from './bom-export-button'
import { BomCompareBar } from './bom-compare-bar'
import { BomAdvancedFilters, BomBasicFilters } from './bom-list-filter-fields'
import { BomListCard } from './bom-list-card'

const noop = () => undefined

/**
 * Bảng danh sách định mức (B05, duoc-CR-824): mọi bộ lọc nằm trên URL (đổi lọc là về trang 1), lọc / xếp / phân trang tại máy chủ.
 * Khổ rộng: ô tìm + lọc thường dùng trên một hàng, bốn lọc nâng cao trong nút *Lọc thêm*. Khổ điện thoại: thẻ, thanh công cụ gọn
 * của CR-833 (ô tìm, nút *Bộ lọc* mở tờ trượt chứa mọi bộ lọc, nút xếp, tải lại). Bấm dòng hay thẻ mở trang bản; tick hai bản (chỉ khổ rộng; thẻ điện thoại là một nút nên không nhét ô tick vào được) rồi bấm *So hai bản* (B08). Trên điện thoại so bằng nút *So với bản trước* ở trang bản.
 * Cột *Ngày cập nhật* mặc định xếp giảm dần như máy chủ, nên chưa chọn khóa xếp thì không gửi `sort_by`.
 */
export function BomListTable() {
  const navigate = useNavigate()
  const f = useBomListFilters()
  const { data, isLoading, isError, isFetching, refetch } = useBomList(f.params)
  const compare = useBomComparePicks()
  const { picks, toggle, isPicked } = compare
  // Cột tick dựng lại khi lựa chọn đổi để ô tick vẽ lại trạng thái (`isPicked` đổi theo `picks`).
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const columns = useMemo(() => buildBomListColumns({ isPicked, toggle }), [picks, toggle])
  // Gõ tìm là về trang 1, dùng chung cho thanh rộng và thanh điện thoại (trước đây điện thoại quên bước này, rơi vào trang trống, rà mã 2a N2).
  const onSearchChange = (v: string) => {
    f.search.setValue(v)
    if (f.page !== 1) f.setUrl({ [BOM_LIST_KEYS.page]: null })
  }
  const sortBy = f.sort.sortBy || DEFAULT_SORT.by
  const sortDir = f.sort.sortBy ? f.sort.sortDir : DEFAULT_SORT.dir
  const filtering = f.activeCount > 0
  const total = data?.total ?? 0

  const advanced = <div className="space-y-3"><BomAdvancedFilters values={f.values} setFilter={f.setFilter} /></div>
  const search = (
    <SearchField value={f.search.value} onChange={onSearchChange}
      placeholder="Tìm mã định mức, mã sản phẩm…" placeholderShort="Tìm mã…" className="w-full md:w-64 md:flex-none" />
  )

  return (
    <>
    <BomCompareBar picks={picks} pair={compare.pair} onClear={compare.clear} />
    <DataTable
      columns={columns}
      rows={data?.items}
      getRowId={(r) => r.id}
      idColumn={false}
      isLoading={isLoading}
      isError={isError}
      onRefresh={() => void refetch()}
      onRowClick={(r) => void navigate(appRoutes.production.bomDetail(r.id))}
      sortBy={sortBy}
      sortDir={sortDir}
      onSortChange={f.sort.handleSortChange}
      storageKey="production.boms"
      filtersActive={filtering}
      onResetFilters={f.clearAll}
      emptyMessage={filtering ? 'Không có bản định mức nào khớp bộ lọc.' : 'Chưa có bản định mức nào.'}
      toolbar={
        <div className="flex min-w-0 flex-1 flex-wrap items-center gap-2">
          {search}
          <BomBasicFilters values={f.values} setFilter={f.setFilter} />
          <Popover>
            <PopoverTrigger asChild>
              <Button type="button" variant="outline" size="sm" className="h-9 gap-1.5 text-xs">
                <SlidersHorizontal className="size-3.5" aria-hidden /> Lọc thêm
                {f.advancedCount > 0 && <Badge className="h-4 rounded-full px-1.5 text-[10px]">{f.advancedCount}</Badge>}
              </Button>
            </PopoverTrigger>
            <PopoverContent align="start" className="w-80 space-y-3">{advanced}</PopoverContent>
          </Popover>
          {filtering && <Button type="button" variant="ghost" size="sm" onClick={f.clearAll}>Xóa lọc</Button>}
        </div>
      }
      toolbarEnd={<BomExportButton params={f.params} />}
      mobileSort
      mobileToolbar={
        <CrudMobileToolbar
          search={<SearchField value={f.search.value} onChange={onSearchChange} placeholder="Tìm mã định mức, mã sản phẩm…" placeholderShort="Tìm mã…" className="h-9" />}
          extraButton={<BomExportButton params={f.params} compact />}
          filterButton={
            <QuickFilterSheet activeCount={f.activeCount - (f.search.debouncedValue.trim().length >= 2 ? 1 : 0)} onClearAll={f.clearAll} triggerClassName="h-8 gap-1 px-2.5 text-[13px] [&_svg]:size-3.5">
              <BomBasicFilters stacked values={f.values} setFilter={f.setFilter} />
              {advanced}
            </QuickFilterSheet>
          }
          columns={columns}
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={f.sort.handleSortChange}
          quickFilters={[]}
          getQuickValue={() => ''}
          onClearQuick={noop}
          onClearAll={f.clearAll}
          total={data?.total}
          unitLabel="bản định mức"
          loading={isLoading || isFetching}
        />
      }
      mobileCard={(r) => <BomListCard bom={r} />}
      pagination={{
        page: f.page, pageSize: f.pageSize, total,
        onPageChange: (n) => f.setUrl({ [BOM_LIST_KEYS.page]: n > 1 ? String(n) : null }),
        onPageSizeChange: (s) => f.setUrl({ [BOM_LIST_KEYS.size]: String(s), [BOM_LIST_KEYS.page]: null }),
        unitLabel: 'bản',
      }}
    />
    </>
  )
}

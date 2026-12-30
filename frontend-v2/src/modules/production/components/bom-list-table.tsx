import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { CrudMobileToolbar } from '@/shared/crud/crud-mobile-toolbar'
import { DataTable } from '@/shared/data-table'
import { Button } from '@/shared/ui/button'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { buildBomListColumns } from '../config/bom-list-columns'
import { BOM_LIST_KEYS, CLEAR_ADVANCED_PATCH, DEFAULT_SORT, useBomListFilters } from '../hooks/use-bom-list-filters'
import { useBomList } from '../hooks/use-bom-list'
import { useBomComparePicks } from '../hooks/use-bom-compare-picks'
import { BomCreateDialog } from './bom-create-dialog'
import { BomExportButton } from './bom-export-button'
import { BomActiveFilterChips } from './bom-active-filter-chips'
import { BomAdvancedFilters } from './bom-advanced-filters'
import { BomCompareBar } from './bom-compare-bar'
import { BomBasicFilters } from './bom-list-filter-fields'
import { BomListCard } from './bom-list-card'
import { BomMoreFiltersButton } from './bom-list-more-filters'

const noop = () => undefined

/**
 * Bảng danh sách định mức (B05, duoc-CR-824): mọi bộ lọc nằm trên URL (đổi lọc là về trang 1), lọc / xếp / phân trang tại máy chủ.
 * Khổ rộng (CR-837): thanh hai tầng, tầng 1 ô tìm, tầng 2 các ô lọc thường dùng cùng cao 36px và nút *Lọc thêm* (các lọc nâng cao). Khổ điện thoại: thẻ, thanh công cụ gọn
 * của CR-833 (ô tìm, nút *Bộ lọc* mở tờ trượt chứa mọi bộ lọc, nút xếp, tải lại). Bấm dòng hay thẻ mở trang bản; tick hai bản (chỉ khổ rộng; thẻ điện thoại là một nút nên không nhét ô tick vào được) rồi bấm *So hai bản* (B08). Trên điện thoại so bằng nút *So với bản trước* ở trang bản.
 * Cột *Ngày cập nhật* mặc định xếp giảm dần như máy chủ, nên chưa chọn khóa xếp thì không gửi `sort_by`.
 */
export function BomListTable() {
  const navigate = useNavigate()
  const canCreate = usePermission().can('bom', 'create')
  const [createOpen, setCreateOpen] = useState(false)
  const f = useBomListFilters()
  const { data, isLoading, isError, refetch } = useBomList(f.params)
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

  const advanced = <BomAdvancedFilters values={f.values} setFilter={f.setFilter} />
  const search = (
    <SearchField value={f.search.value} onChange={onSearchChange}
      placeholder="Tìm mã định mức, mã sản phẩm…" placeholderShort="Tìm mã…" className="w-full" />
  )

  return (
    <>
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
      toolbarClassName="gap-2"
      toolbar={
        // Hai tầng bằng mảnh ghép (fragment): tầng 1 là ô tìm cùng nhóm nút do bảng vẽ bên phải (Xóa lọc, Làm mới, Cột, Xuất Excel,
        // đều cao 36px); tầng 2 là hàng lọc chiếm cả bề ngang ở dưới nên không bị nhóm nút bên phải bóp hẹp. Nút Xóa lọc chỉ có MỘT,
        // do bảng vẽ (chuẩn chung của mọi màn danh sách).
        <>
          <div className="flex min-w-0 max-w-xl flex-1 basis-64">{search}</div>
          <div className="order-last flex basis-full flex-wrap items-center gap-2">
            <BomBasicFilters values={f.values} setFilter={f.setFilter} />
            <BomMoreFiltersButton count={f.advancedCount} total={data?.total} onClear={() => f.setFilter(CLEAR_ADVANCED_PATCH)}>{advanced}</BomMoreFiltersButton>
            <BomActiveFilterChips values={f.values} setFilter={f.setFilter} />
          </div>
        </>
      }
      toolbarEnd={
        <>
          <BomExportButton params={f.params} className="h-9 px-3" />
          {canCreate && (
            <Button type="button" className="h-9 px-3" onClick={() => setCreateOpen(true)}>
              <Plus className="size-4" aria-hidden />
              Lập bản mới
            </Button>
          )}
        </>
      }
      mobileSort
      mobileToolbar={
        <div className="space-y-2.5">
          <CrudMobileToolbar
            search={<SearchField value={f.search.value} onChange={onSearchChange} placeholder="Tìm mã định mức, mã sản phẩm…" placeholderShort="Tìm mã…" className="h-9" />}
            extraButton={
              <>
                <BomExportButton params={f.params} compact />
                {canCreate && (
                  <Button type="button" size="icon" className="size-8" aria-label="Lập bản mới" onClick={() => setCreateOpen(true)}>
                    <Plus className="size-4" aria-hidden />
                  </Button>
                )}
              </>
            }
            filterButton={
              <QuickFilterSheet activeCount={f.activeCount - (f.search.debouncedValue.trim().length >= 2 ? 1 : 0)} onClearAll={f.clearAll} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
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
            loading={isLoading}
          />
          <BomActiveFilterChips mobile values={f.values} setFilter={f.setFilter} />
        </div>
      }
      mobileCard={(r) => <BomListCard bom={r} />}
      pagination={{
        page: f.page, pageSize: f.pageSize, total,
        onPageChange: (n) => f.setUrl({ [BOM_LIST_KEYS.page]: n > 1 ? String(n) : null }),
        onPageSizeChange: (s) => f.setUrl({ [BOM_LIST_KEYS.size]: String(s), [BOM_LIST_KEYS.page]: null }),
        unitLabel: 'bản',
      }}
    />
    <BomCompareBar picks={picks} pair={compare.pair} onClear={compare.clear} />
    {createOpen && <BomCreateDialog open onOpenChange={setCreateOpen} />}
    </>
  )
}

import { Plus } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Button } from '@/shared/ui/button'
import { SearchField } from '@/shared/ui/search-field'
import { sortRowsBy, type SortValue } from '@/shared/utils/compare-sort-values'
import { matchesVietnamese } from '@/shared/utils/vn-text'
import { useClientPagination } from '../hooks/use-client-pagination'
import { useWasteSets } from '../hooks/use-waste-sets'
import type { WasteSetSummary } from '../types/bom-waste'
import { summarizeItemNames } from '../utils/waste-set-text'
import { WasteSetMenu } from './waste-set-menu'
import { WasteSetNameDialog } from './waste-set-name-dialog'
import { WasteSetStar } from './waste-set-star'

const SORT_VALUES: Record<string, (set: WasteSetSummary) => SortValue> = {
  name: (s) => s.name,
  item_count: (s) => s.item_names.length,
  bom_count: (s) => s.bom_count,
}

/** Bảng bộ hao hụt (duoc-CR-924): bấm dòng là mở bộ. Tối đa 200 bộ, nạp đủ nên lọc và phân trang tại trình duyệt; máy chủ đã xếp bộ có sao lên đầu. */
export function WasteSetListTable({ canWrite }: { canWrite: boolean }) {
  const navigate = useNavigate()
  const { data, isLoading, isError, refetch } = useWasteSets()
  const [keyword, setKeyword] = useState('')
  const [isAdding, setIsAdding] = useState(false)
  const wanted = keyword.trim()
  const rows = (data ?? []).filter((s) => matchesVietnamese([s.name, ...s.item_names].join(' '), wanted))
  const sort = useUrlSort()
  const readValue = SORT_VALUES[sort.sortBy]
  const sorted = readValue ? sortRowsBy(rows, readValue, sort.sortDir) : rows
  const { pageRows, pagination } = useClientPagination(sorted, 'bộ', { filterKey: JSON.stringify([wanted, sort.sortBy, sort.sortDir]) })
  const openSet = (id: number) => void navigate(appRoutes.production.wasteSetDetail(id))

  const addButton = canWrite && (
    <Button type="button" className="h-9 px-3" onClick={() => setIsAdding(true)}>
      <Plus className="size-4" aria-hidden /> Thêm bộ
    </Button>
  )
  const dialog = isAdding && <WasteSetNameDialog onClose={() => setIsAdding(false)} onSaved={openSet} />

  if (data?.length === 0) {
    return (
      <div className="flex flex-col items-center gap-3 py-12 text-center">
        <p className="text-sm text-muted-foreground">Chưa có bộ hao hụt nào.</p>
        {addButton}
        {dialog}
      </div>
    )
  }

  const columns: DataTableColumn<WasteSetSummary>[] = [
    {
      key: 'name', header: 'Tên bộ', width: 280, hideable: false, sortable: true,
      cell: (s) => (
        <span className="flex min-w-0 items-center gap-1.5">
          <WasteSetStar set={s} canWrite={canWrite} />
          <span className="truncate font-semibold" title={s.name}>{s.name}</span>
        </span>
      ),
    },
    { key: 'items', header: 'Các khoản', width: 400, cell: (s) => <span className="text-muted-foreground" title={s.item_names.join(', ')}>{summarizeItemNames(s.item_names)}</span> },
    { key: 'item_count', header: 'Số khoản', width: 110, align: 'right', sortable: true, cell: (s) => s.item_names.length },
    {
      key: 'bom_count', header: 'Định mức đang dùng', width: 180, align: 'right', sortable: true,
      cell: (s) =>
        s.bom_count ? (
          <Link to={appRoutes.production.wasteSetBoms(s.id)} aria-label={`${s.bom_count} định mức đang dùng ${s.name}`} className="font-medium text-primary hover:underline" onClick={(e) => e.stopPropagation()}>
            {s.bom_count}
          </Link>
        ) : 0,
    },
  ]
  if (canWrite) columns.push({ key: 'actions', header: '', width: 56, align: 'center', hideable: false, cell: (s) => <WasteSetMenu set={s} /> })

  return (
    <>
      <DataTable
        columns={columns}
        rows={data && pageRows}
        getRowId={(s) => s.id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        errorMessage="Không tải được danh sách bộ hao hụt."
        emptyMessage="Không có bộ nào khớp ô tìm."
        storageKey="production.waste-sets"
        onRefresh={() => void refetch()}
        onRowClick={(s) => openSet(s.id)}
        sortBy={sort.sortBy}
        sortDir={sort.sortDir}
        onSortChange={sort.handleSortChange}
        pagination={pagination}
        toolbar={<SearchField value={keyword} onChange={setKeyword} placeholder="Tìm bộ hoặc khoản" className="w-full md:max-w-xs" />}
        toolbarEnd={addButton}
        mobileCard={(s) => (
          <div className="flex items-center gap-1.5">
            <WasteSetStar set={s} canWrite={canWrite} />
            <div className="min-w-0 flex-1">
              <p className="break-words font-semibold">{s.name}</p>
              <p className="text-xs text-muted-foreground">{summarizeItemNames(s.item_names)}</p>
              <p className="text-xs text-muted-foreground">{s.bom_count} định mức đang dùng</p>
            </div>
            {canWrite && <WasteSetMenu set={s} />}
          </div>
        )}
      />
      {dialog}
    </>
  )
}

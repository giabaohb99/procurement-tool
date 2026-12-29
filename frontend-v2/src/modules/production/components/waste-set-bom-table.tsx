import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { SearchField } from '@/shared/ui/search-field'
import { buildWasteSetBomColumns } from '../config/waste-set-bom-columns'
import { DEFAULT_SORT } from '../hooks/use-bom-list-filters'
import { useBomList } from '../hooks/use-bom-list'
import { buildWasteSetBomParams } from '../utils/waste-set-bom-params'
import { BomListCard } from './bom-list-card'

const columns = buildWasteSetBomColumns()
const TYPING_DELAY_MS = 400
/** Máy chủ bỏ qua từ khóa ngắn hơn số này. */
const MIN_SEARCH_LENGTH = 2

/** Các định mức đang dùng một bộ hao hụt (duoc-CR-924): cùng ô, cùng thẻ với màn *Định mức*; tìm, xếp, phân trang tại máy chủ. */
export function WasteSetBomTable({ setId }: { setId: number }) {
  const navigate = useNavigate()
  const [keyword, setKeyword] = useState('')
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [sort, setSort] = useState<{ by: string; dir: 'asc' | 'desc' } | null>(null)
  const typed = useDebouncedValue(keyword.trim(), TYPING_DELAY_MS)
  const wanted = typed.length >= MIN_SEARCH_LENGTH ? typed : ''
  const { data, isLoading, isError, refetch } = useBomList(
    buildWasteSetBomParams(setId, { page, page_size: pageSize, ...(wanted && { q: wanted }), ...(sort && { sort_by: sort.by, sort_dir: sort.dir }) }),
  )
  return (
    <DataTable
      columns={columns}
      rows={data?.items}
      getRowId={(b) => b.id}
      idColumn={false}
      isLoading={isLoading}
      isError={isError}
      errorMessage="Không tải được danh sách định mức."
      emptyMessage={wanted ? 'Không có định mức nào khớp ô tìm.' : 'Chưa có định mức nào dùng bộ này.'}
      storageKey="production.waste-set-boms"
      onRefresh={() => void refetch()}
      onRowClick={(b) => void navigate(appRoutes.production.bomDetail(b.id))}
      sortBy={sort?.by ?? DEFAULT_SORT.by}
      sortDir={sort?.dir ?? DEFAULT_SORT.dir}
      onSortChange={(by, dir) => {
        setSort(by ? { by, dir } : null)
        setPage(1)
      }}
      toolbar={
        <SearchField
          value={keyword}
          onChange={(value) => {
            setKeyword(value)
            setPage(1)
          }}
          placeholder="Tìm mã định mức, mã sản phẩm"
          className="w-full md:max-w-xs"
        />
      }
      mobileCard={(b) => <BomListCard bom={b} />}
      pagination={{
        page, pageSize, total: data?.total ?? 0, unitLabel: 'bản',
        onPageChange: setPage,
        onPageSizeChange: (size) => {
          setPageSize(size)
          setPage(1)
        },
      }}
    />
  )
}

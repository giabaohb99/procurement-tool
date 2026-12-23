import { useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'

import { DataTable } from '@/shared/data-table'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { buildWhereUsedColumns } from '../config/bom-where-used-columns'
import { useBomWhereUsed } from '../hooks/use-bom-where-used'
import type { BomWhereUsedItem, BomWhereUsedParams } from '../types/bom-where-used'
import { INITIAL_WHERE_USED_FILTERS, WHERE_USED_ALL, type WhereUsedFilterState } from '../utils/where-used-filter-state'
import { canPush as canPushTrail, cutTrail, parseTrail, pushTrail, serializeTrail } from '../utils/where-used-trail'
import { BomWhereUsedCard } from './bom-where-used-card'
import { BomWhereUsedEmpty } from './bom-where-used-empty'
import { BomWhereUsedFilters } from './bom-where-used-filters'
import { BomWhereUsedTrail } from './bom-where-used-trail'
import { ProductTabHeader } from './product-tab-header'
import { ProductTabSection } from './product-tab-section'

/** Tên tham số trên đường dẫn giữ đường tra (`?wu=<mã số>,<mã số>`). */
const TRAIL_PARAM = 'wu'
const ALL_STATUSES = [1, 2, 3, 4]
/** Máy chủ trả 50 dòng mỗi trang cho tra ngược (phase 04 mục 3.2). */
const WHERE_USED_PAGE_SIZE = 50

interface BomWhereUsedTabProps {
  productId: number
  productCode: string
}

/** Tham số gửi máy chủ: bỏ `status` khi chỉ lấy bản hiệu lực (mặc định của máy chủ), `processor_id` chỉ gửi khi chọn một nơi. */
function toParams(componentId: number, f: WhereUsedFilterState, page: number, pageSize: number): BomWhereUsedParams {
  return {
    component_id: componentId,
    ...(f.onlyActive ? {} : { status: ALL_STATUSES }),
    ...(f.defaultOnly ? { default_only: true } : {}),
    ...(f.processor !== WHERE_USED_ALL ? { processor_id: Number(f.processor) } : {}),
    page,
    page_size: pageSize,
  }
}

/**
 * Tab *Dùng trong sản phẩm* của trang mã (duoc-CR-824, B06): mã này đang là thành phần của những bản định mức nào, MỘT tầng. Dùng khi
 * ngưng một vật tư, đổi mẫu nhãn: biết ngay mã hàng nào bị ảnh hưởng. *Tra tiếp* lấy mã sản phẩm của dòng làm mã cần tra
 * (lên một tầng), đường tra giữ trên URL, tối đa 10 tầng. Dòng và thẻ KHÔNG bấm cả khối (thẻ là một `<button>`, không lồng được nút *Tra tiếp*): mở bản định mức bằng liên kết ở mã định mức. Gác quyền `bom.read` ở khai tab; khung tab dựng lười nên chỉ gọi API khi mở tab.
 */
export function BomWhereUsedTab({ productId, productCode }: BomWhereUsedTabProps) {
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const [filters, setFilters] = useState<WhereUsedFilterState>(INITIAL_WHERE_USED_FILTERS)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState<number>(WHERE_USED_PAGE_SIZE)
  //  Chữ hiện của các mã đã tra tiếp trong phiên này; link tải lại không mang tên nên rơi về mã số.
  const [labels, setLabels] = useState<Record<number, string>>({ [productId]: productCode })

  const rawTrail = searchParams.get(TRAIL_PARAM)
  const trail = useMemo(() => parseTrail(rawTrail, productId), [rawTrail, productId])
  const target = trail[trail.length - 1]
  const labelOf = (id: number) => labels[id] ?? `#${id}`
  const setTrail = (next: number[]) => { setPage(1); setUrl({ [TRAIL_PARAM]: serializeTrail(next) }) }

  const params = toParams(target, filters, page, pageSize)
  const { data, isLoading, isError, isFetching, refetch } = useBomWhereUsed(params, true)
  const total = data?.total
  const filtering = !filters.onlyActive || filters.defaultOnly || filters.processor !== WHERE_USED_ALL

  const pushRow = (row: BomWhereUsedItem) => {
    setLabels((cur) => ({ ...cur, [row.product_id]: row.product_code }))
    setTrail(pushTrail(trail, row.product_id))
  }
  const columns = useMemo(
    () => buildWhereUsedColumns({ canPush: (id) => canPushTrail(trail, id), onPush: pushRow }),
    // eslint-disable-next-line react-hooks/exhaustive-deps -- `pushRow` đọc `trail`, đã nằm trong danh sách phụ thuộc
    [trail],
  )
  const changeFilters = (next: WhereUsedFilterState) => { setFilters(next); setPage(1) }
  const resetFilters = () => changeFilters(INITIAL_WHERE_USED_FILTERS)
  const summary = (
    <div className="text-sm">
      <p className="text-muted-foreground">Những sản phẩm có dùng mã này làm thành phần.</p>
      <p>Mã <strong className="font-mono">{labelOf(target)}</strong> đang nằm trong{' '}
      <strong className="tabular-nums">{total === undefined ? '…' : total.toLocaleString('vi-VN')}</strong>{' '}
      {filters.onlyActive ? 'bản định mức đang hiệu lực' : 'bản định mức'}</p>
    </div>
  )
  const trailView = <BomWhereUsedTrail trail={trail} labelOf={labelOf} onCut={(i) => setTrail(cutTrail(trail, i))} />

  //  Chưa lọc, chưa tra tiếp mà không có dòng nào: bảng rỗng kèm bộ lọc chỉ làm rối, thay bằng lời giải thích.
  if (total === 0 && !filtering && !isError && trail.length === 1) {
    return (
      <ProductTabSection>
        <BomWhereUsedEmpty
          productCode={productCode}
          onOpenBomTab={() => setUrl({ tab: 'bom' })}
          onIncludeInactive={() => changeFilters({ ...filters, onlyActive: false })}
        />
      </ProductTabSection>
    )
  }

  return (
    <ProductTabSection>
      <DataTable
        columns={columns}
        rows={data?.items}
        getRowId={(r) => r.line_id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => void refetch()}
        storageKey="production.product.where-used"
        filtersActive={filtering}
        onResetFilters={resetFilters}
        emptyMessage={filtering ? 'Không có bản định mức nào khớp bộ lọc. Thử bỏ bớt bộ lọc.' : `Chưa có bản định mức đang hiệu lực nào dùng mã ${labelOf(target)}.`}
        toolbar={
          <div className="flex min-w-0 flex-1 flex-col gap-1.5">
            {summary}
            {trailView}
            <BomWhereUsedFilters value={filters} onChange={changeFilters} />
          </div>
        }
        mobileToolbar={
          <ProductTabHeader
            title="Dùng trong sản phẩm"
            subtitle={total === undefined ? undefined : `${total.toLocaleString('vi-VN')} bản định mức`}
            onRefresh={() => void refetch()}
            refreshing={isFetching}
          >
            <p className="text-[13px]">Đang tra mã <strong className="font-mono">{labelOf(target)}</strong></p>
            {trailView}
            <BomWhereUsedFilters compact value={filters} onChange={changeFilters} />
          </ProductTabHeader>
        }
        mobileCard={(r) => <BomWhereUsedCard row={r} canPush={canPushTrail(trail, r.product_id)} onPush={() => pushRow(r)} />}
        pagination={{ page, pageSize, total: total ?? 0, onPageChange: setPage, onPageSizeChange: setPageSize, unitLabel: 'dòng' }}
      />
    </ProductTabSection>
  )
}

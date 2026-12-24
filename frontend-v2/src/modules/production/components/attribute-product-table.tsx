import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { Card } from '@/shared/ui/card'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import { useAttributeProducts } from '../hooks/use-attributes'
import type { AttributeDetail, AttributeProduct } from '../types/attribute'
import { getAttributeValueText, isChoiceAttribute } from '../utils/attribute-display'

interface AttributeProductTableProps {
  attribute: AttributeDetail
  /** Chỉ hiện mã đang dùng lựa chọn này. */
  optionId: number | null
  onOptionChange: (optionId: number | null) => void
}

/** Các mã đang có giá trị của thuộc tính (duoc-CR-886): cho thấy thuộc tính nằm trên sản phẩm nào, bấm dòng là mở mã đó. */
export function AttributeProductTable({ attribute, optionId, onOptionChange }: AttributeProductTableProps) {
  const navigate = useNavigate()
  const [keyword, setKeyword] = useState('')
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const q = useDebouncedValue(keyword.trim())
  const [page, setPage] = usePageResetOnFilterChange([q, optionId])
  const { data, isLoading, isError, refetch } = useAttributeProducts(attribute.id, { option_id: optionId ?? undefined, q, page, page_size: pageSize })

  const columns = useMemo<DataTableColumn<AttributeProduct>[]>(
    () => [
      { key: 'code', header: 'Mã', width: 130, hideable: false, cell: (p) => p.code },
      { key: 'name', header: 'Tên hàng', width: 520, wrap: true, cell: (p) => p.name },
      { key: 'value', header: attribute.name, width: 220, wrap: true, hideable: false, cell: (p) => <span className="font-medium">{getAttributeValueText(p.value)}</span> },
    ],
    [attribute.name],
  )

  const filters = (
    <>
      <SearchField className="md:max-w-xs" value={keyword} onChange={setKeyword} aria-label="Tìm mã hàng" placeholder="Tìm mã, tên hàng…" />
      {isChoiceAttribute(attribute) && (
        <SearchSelect className="md:w-64" value={optionId === null ? '' : String(optionId)} onChange={(id) => onOptionChange(id ? Number(id) : null)}
          ariaLabel={`Lọc theo ${attribute.name}`} placeholder={`Mọi ${attribute.name.toLowerCase()}`} searchPlaceholder="Tìm lựa chọn…"
          options={attribute.options.map((o) => ({ value: String(o.id), label: o.label }))} />
      )}
    </>
  )

  return (
    <Card className="p-4 max-md:p-3">
      <DataTable
        columns={columns}
        rows={data?.items}
        getRowId={(p) => p.id}
        getRowHref={(p) => appRoutes.production.productDetail(p.id)}
        onRowClick={(p) => navigate(appRoutes.production.productDetail(p.id))}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        filtersActive={keyword !== '' || optionId !== null}
        onResetFilters={() => {
          setKeyword('')
          onOptionChange(null)
        }}
        onRefresh={() => refetch()}
        toolbar={filters}
        mobileToolbar={<div className="space-y-2">{filters}</div>}
        emptyMessage={q ? `Không có mã nào khớp "${q}".` : optionId !== null ? 'Chưa mã nào dùng lựa chọn này.' : 'Chưa mã nào nhập thuộc tính này.'}
        mobileCard={(p) => (
          <div className="space-y-0.5">
            <div className="text-sm font-medium break-words">{p.name}</div>
            <div className="flex justify-between gap-3 text-xs text-muted-foreground">
              <span>{p.code}</span>
              <span className="text-right font-medium text-foreground">{getAttributeValueText(p.value)}</span>
            </div>
          </div>
        )}
        pagination={{ page, pageSize, total: data?.total ?? 0, onPageChange: setPage, onPageSizeChange: (size) => { setPageSize(size); setPage(1) }, unitLabel: 'mã' }}
      />
    </Card>
  )
}

import { useQuery } from '@tanstack/react-query'
import { Search, X } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'

import { apiGet } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import type { PurchaseHistoryRow } from '@/modules/procurement/api/purchase-request-support-api'
import { DataTable } from '@/shared/data-table'
import type { PaginatedResult } from '@/shared/types/api'
import { Input } from '@/shared/ui/input'
import { buildPurchaseHistoryColumns } from '../config/purchase-history-columns'
import { ProductTabHeader } from './product-tab-header'
import { ProductTabSection } from './product-tab-section'
import { PurchaseHistoryCard } from './purchase-history-card'

interface PurchaseHistoryTableProps {
  productCode?: string
  supplierCode?: string
}

export function PurchaseHistoryTable({ productCode, supplierCode }: PurchaseHistoryTableProps) {
  const { can } = usePermission()
  const [page, setPage] = useState<number>(1)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [searchInput, setSearchInput] = useState('')
  const [searchQuery, setSearchQuery] = useState('')

  // Debounce search input
  useEffect(() => {
    const timer = setTimeout(() => {
      setSearchQuery(searchInput.trim())
      setPage(1)
    }, 300)
    return () => clearTimeout(timer)
  }, [searchInput])

  const byProduct = Boolean(productCode)
  const canReadSupplier = can('supplier', 'read')
  const showPartnerColumn = !byProduct || canReadSupplier

  const targetCode = productCode || supplierCode || ''
  const apiUrl = byProduct
    ? `/api/products/${encodeURIComponent(targetCode)}/purchase-history`
    : `/api/suppliers/${encodeURIComponent(targetCode)}/purchase-history`

  const { data, isLoading, isError, isFetching, refetch } = useQuery({
    queryKey: ['purchase-history', byProduct ? 'product' : 'supplier', targetCode, page, pageSize, searchQuery],
    queryFn: () =>
      apiGet<PaginatedResult<PurchaseHistoryRow>>(apiUrl, {
        params: { page, page_size: pageSize, search: searchQuery },
      }),
    enabled: Boolean(targetCode),
  })

  const columns = useMemo(() => buildPurchaseHistoryColumns({ byProduct, showPartnerColumn }), [byProduct, showPartnerColumn])

  /** Ô tìm dùng chung cho thanh công cụ khổ rộng và header khổ điện thoại (ô khổ hẹp thấp hơn: h-8, chữ 13px). */
  const searchBox = (inputClass: string, iconTop: string, wrapClass: string) => (
    <div className={wrapClass}>
      <Search className={`absolute left-2.5 ${iconTop} size-4 text-muted-foreground`} />
      <Input
        value={searchInput}
        onChange={(e) => setSearchInput(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter') e.preventDefault()
        }}
        placeholder="Tìm mã PO, nhà cung cấp, công ty…"
        className={inputClass}
      />
      {searchInput && (
        <button
          type="button"
          aria-label="Xóa từ khóa"
          onClick={() => setSearchInput('')}
          className={`absolute right-2.5 ${iconTop} text-muted-foreground hover:text-foreground`}
        >
          <X className="size-4" />
        </button>
      )}
    </div>
  )

  const toolbar = (
    <div className="flex min-w-0 flex-1 flex-wrap items-center gap-x-3 gap-y-1.5">
      {searchBox('h-9 pl-9 pr-8 text-sm', 'top-2.5', 'relative w-full sm:w-80')}

      {data?.total !== undefined && (
        <span className="text-xs text-muted-foreground">
          Tổng cộng: <strong className="text-foreground">{data.total}</strong> lần mua
        </span>
      )}
    </div>
  )

  return (
    <ProductTabSection>
      <DataTable
        toolbar={toolbar}
        //  Khổ điện thoại (thẻ): header một hàng (tiêu đề + số lần mua + làm mới) rồi ô tìm (duoc-CR-836).
        mobileToolbar={
          <ProductTabHeader
            title="Lịch sử mua hàng"
            subtitle={data?.total !== undefined ? `${data.total} lần mua` : undefined}
            onRefresh={() => void refetch()}
            refreshing={isFetching}
          >
            {searchBox('h-8 pl-8 pr-8 text-[13px]', 'top-2', 'relative w-full')}
          </ProductTabHeader>
        }
        columns={columns}
        rows={data?.items}
        getRowId={(r) => String(r.id || `${r.po_id}-${r.product_code}`)}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        //  Bảng con: từ khóa nằm ở state cục bộ chứ không lên URL, nên phải tự
        //  khai — nút "Xóa lọc" mặc định của DataTable chỉ biết dọn URL.
        filtersActive={searchInput !== '' || searchQuery !== ''}
        onResetFilters={() => {
          setSearchInput('')
          setSearchQuery('')
        }}
        storageKey={`production.${byProduct ? 'product' : 'supplier'}.purchase-history`}
        mobileCard={(row) => <PurchaseHistoryCard row={row} byProduct={byProduct} showPartner={showPartnerColumn} />}
        emptyMessage={
          searchQuery
            ? 'Không tìm thấy lịch sử mua hàng phù hợp với từ khóa.'
            : 'Chưa có lịch sử mua hàng nào.'
        }
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: setPageSize,
          unitLabel: 'lần mua',
        }}
      />
    </ProductTabSection>
  )
}

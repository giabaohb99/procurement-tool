import { ArrowLeft } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { PRODUCT_BIZ_STATUS } from '@/shared/constants/statuses'
import { useCrudSourceOptions } from '@/shared/crud/use-crud'
import { DataTable } from '@/shared/data-table'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import { ProductFinderCard } from '../components/product-finder-card'
import { ProductFinderFilters } from '../components/product-finder-filters'
import { ProductFinderGroupPicker } from '../components/product-finder-group-picker'
import { ProductFinderKeywordResults } from '../components/product-finder-keyword-results'
import { buildProductFinderColumns } from '../config/product-finder-columns'
import { useProductFinder, useProductFinderGroups } from '../hooks/use-product-finder'
import { useProductFinderFilters } from '../hooks/use-product-finder-filters'

/** Số ô lọc thuộc tính bày sẵn: máy tính hai hàng, điện thoại ba ô để danh sách không bị đẩy khỏi màn. */
const VISIBLE_FILTERS = { desktop: 8, mobile: 0 }
/** Câu mẫu bấm là chạy, để thấy ngay cách gõ. */
const EXAMPLES = ['nắp cổ 28 đỏ', 'nhãn 500ml', 'chai hdpe cổ 43', 'thùng 48x40']
const TITLE = 'Tra theo thuộc tính'

/**
 * Màn *Tra theo thuộc tính* (duoc-CR-915, B02): gõ tự do (*nắp cổ 28 đỏ*) là ra mã của mọi phân loại; hoặc chọn một phân loại rồi lọc từng
 * thuộc tính (cổ 43, từ 0,5 đến 1 Lít). Chỉ tra cứu, bấm một dòng để mở trang của mã. Vào được với `product.read`.
 */
export function ProductFinderPage() {
  const navigate = useNavigate()
  const isMobile = useIsMobile()
  const f = useProductFinderFilters()
  const groups = useProductFinderGroups()
  const { data: brands = [] } = useCrudSourceOptions({ url: '/api/product-brands' })
  const { data, isLoading, isError, refetch } = useProductFinder(f.groupId > 0 ? f.params : null)

  const groupOptions = (groups.data ?? []).map((g) => ({ value: String(g.id), label: g.name }))
  const hasGroup = f.groupId > 0

  return (
    <PageContainer>
      {isMobile ? <h1 className="sr-only">{TITLE}</h1> : <PageHeader title={TITLE} description="Gõ đặc điểm để ra mã, hoặc chọn phân loại rồi lọc từng thuộc tính." />}
      <Card className="gap-3 p-4 max-md:p-3">
        {!hasGroup && (
          <>
            <SearchField value={f.keyword} onChange={f.setKeyword} aria-label="Gõ đặc điểm cần tìm" className="h-11 w-full flex-none"
              placeholder="Gõ đặc điểm cần tìm, ví dụ: nắp cổ 28 đỏ, nhãn 500ml, chai hdpe 1 lít" placeholderShort="Ví dụ: nắp cổ 28 đỏ" />
            {f.keyword.trim() === '' ? (
              <>
                <div className="flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
                  Gõ thử:
                  {EXAMPLES.map((text) => (
                    <Button key={text} type="button" variant="outline" size="sm" className="h-7 rounded-full px-3 font-normal" onClick={() => f.setKeyword(text)}>{text}</Button>
                  ))}
                </div>
                <ProductFinderGroupPicker onPick={f.openGroup} />
              </>
            ) : (
              <ProductFinderKeywordResults filters={f} />
            )}
          </>
        )}
        {hasGroup && (
          <>
            <Button type="button" variant="ghost" size="sm" className="-ml-2 self-start text-muted-foreground" onClick={() => f.openGroup('')}>
              <ArrowLeft className="size-4" />
              Tất cả phân loại
            </Button>
            <div className="grid grid-cols-2 gap-2 max-sm:[&>*:nth-child(-n+2)]:col-span-2 lg:grid-cols-4">
              <SearchSelect ariaLabel="Phân loại hàng" value={String(f.groupId)} onChange={f.setGroup} options={groupOptions}
                placeholder="Chọn phân loại hàng" searchPlaceholder="Tìm phân loại hàng…" emptyMessage={groups.isLoading ? 'Đang tải…' : 'Không tìm thấy phân loại nào.'} />
              <SearchField value={f.keyword} onChange={f.setKeyword} placeholder="Tìm mã, tên, đặc điểm" className="w-full" />
              <SearchSelect ariaLabel="Thương hiệu" clearable value={f.brand} onChange={f.setBrand} placeholder="Mọi thương hiệu" searchPlaceholder="Tìm thương hiệu…"
                options={[{ value: '-1', label: 'Dùng chung (không gắn thương hiệu)' }, ...brands.map((b) => ({ value: String(b.value), label: b.label }))]} />
              <SearchSelect ariaLabel="Trạng thái sử dụng" clearable value={f.status} onChange={f.setStatus} placeholder="Mọi trạng thái" searchPlaceholder="Tìm trạng thái…"
                options={PRODUCT_BIZ_STATUS.map((o) => ({ value: o.value, label: o.label }))} />
            </div>
          </>
        )}
        {f.isLoadingAttributes && <p className="text-sm text-muted-foreground">Đang tải ô lọc…</p>}
        {f.isAttributeError && <p role="alert" className="text-sm text-destructive">Không tải được thuộc tính của phân loại này. Hãy tải lại trang.</p>}
        {hasGroup && !f.isLoadingAttributes && !f.isAttributeError && (
          <>
            {/*  `key`: đổi phân loại thì ô lọc thu gọn lại và bảng nhớ bố cục cột riêng cho từng phân loại. */}
            <ProductFinderFilters key={`filters-${f.groupId}`} attributes={f.attributes} conditions={f.conditions} onChange={f.setCondition}
              visibleCount={isMobile ? VISIBLE_FILTERS.mobile : VISIBLE_FILTERS.desktop} />
            {f.error && <p role="alert" className="text-sm text-destructive">{f.error}</p>}
            <DataTable
              key={`table-${f.groupId}`}
              columns={buildProductFinderColumns(f.attributes, f.conditions)}
              rows={f.error ? [] : data?.items}
              getRowId={(r) => r.id}
              getRowHref={(r) => appRoutes.production.productDetail(r.id)}
              onRowClick={(r) => navigate(appRoutes.production.productDetail(r.id))}
              idColumn={false}
              isLoading={!f.error && (isLoading || f.params === null)}
              isError={isError}
              errorMessage="Không tra được. Hãy kiểm lại các ô lọc."
              emptyMessage={f.error ? 'Sửa ô lọc đang báo lỗi để xem kết quả.' : f.activeCount > 0 ? 'Không có mã nào khớp bộ lọc.' : 'Phân loại này chưa có mã nào.'}
              storageKey={`production.product-finder.${f.groupId}`}
              onRefresh={() => refetch()}
              filtersActive={f.activeCount > 0}
              onResetFilters={f.clearAll}
              sortBy={f.sortBy}
              sortDir={f.sortDir}
              onSortChange={f.onSortChange}
              mobileSort
              mobileCard={(r) => <ProductFinderCard row={r} attributes={f.attributes} />}
              pagination={{ page: f.page, pageSize: f.pageSize, total: f.error ? 0 : (data?.total ?? 0), onPageChange: f.setPage, onPageSizeChange: f.setPageSize, unitLabel: 'mã' }}
            />
          </>
        )}
      </Card>
    </PageContainer>
  )
}

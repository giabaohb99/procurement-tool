import { AuditTimeline } from '@/shared/audit'
import { useAuditLogs } from '@/shared/audit/use-audit-logs'
import type { ProductBrand } from '../types/product-brand'
import { ProductPreviewCard } from './product-preview-card'

/** Cột phải (điện thoại: phần dưới) trang một thương hiệu (duoc-CR-915): sản phẩm mang thương hiệu, rồi lịch sử khi đã có thao tác. */
export function ProductBrandDetailRelated({ brand }: { brand: ProductBrand }) {
  const { data: logs } = useAuditLogs('product_brand', brand.id)
  return (
    <div className="space-y-4">
      <ProductPreviewCard title="Sản phẩm mang thương hiệu này" emptyText="Chưa có sản phẩm nào gắn thương hiệu này." filterKey="brand_id" filterValue={brand.id} />
      {(logs?.length ?? 0) > 0 && <AuditTimeline dense entity="product_brand" entityId={brand.id} />}
    </div>
  )
}

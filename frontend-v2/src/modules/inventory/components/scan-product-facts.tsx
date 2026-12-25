import type { ScannedProduct } from '@/modules/production/api/product-scan-api'
import type { StockItemDetail } from '../types/stock-matrix'

/** Thông tin để đối chiếu với món hàng đang cầm trên tay. Ô chưa khai thì bỏ, không bày một dãy gạch. */
export function ScanProductFacts({ product, stock }: { product: ScannedProduct; stock: StockItemDetail }) {
  const facts = [
    { label: 'Phân loại', value: stock.product.group_name },
    { label: 'Thương hiệu', value: stock.product.brand_name },
    { label: 'Quy cách', value: product.specs },
    { label: 'Mã vạch', value: product.barcode },
    { label: 'Hạn dùng từ ngày sản xuất', value: product.shelf_life_days ? `${product.shelf_life_days} ngày` : '' },
  ].filter((fact) => fact.value)
  if (facts.length === 0) return null
  return (
    <dl className="grid grid-cols-2 gap-x-3 gap-y-2.5 border-b px-4 py-3">
      {facts.map((fact) => (
        <div key={fact.label} className="min-w-0">
          <dt className="text-xs text-muted-foreground">{fact.label}</dt>
          <dd className="text-sm font-medium wrap-anywhere">{fact.value}</dd>
        </div>
      ))}
    </dl>
  )
}

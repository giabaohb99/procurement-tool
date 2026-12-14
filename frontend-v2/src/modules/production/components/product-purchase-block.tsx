import { usePermission } from '@/core/authorization/use-permission'
import { ITEM_KIND_CODE } from '@/shared/constants/statuses'
import type { Product } from '../types/product'
import { ProductOutsourceHistory } from './product-outsource-history'
import { PurchaseHistoryTable } from './purchase-history-table'

function SectionTitle({ children }: { children: string }) {
  return (
    <h3 className="border-b pb-1 text-xs font-semibold tracking-wider text-muted-foreground uppercase">
      {children}
    </h3>
  )
}

/**
 * Khối **Lịch sử mua hàng** của trang sản phẩm. Vật tư / hàng thương mại: sổ mua hàng của Thu mua như cũ. Thành phẩm: thêm phần
 * *Nhận hàng gia công* lên trước (kế hoạch 261207, 08/12/2026) — thành phẩm gia công không qua đơn mua hàng nên sổ của Thu
 * mua trống dù đơn đã hoàn thành. Phần đó cần khóa `outsource_order.read`; thiếu khóa thì chỉ còn sổ mua hàng.
 */
export function ProductPurchaseBlock({ product }: { product: Product }) {
  const { can } = usePermission()
  const finished = product.item_kind === ITEM_KIND_CODE.FINISHED_GOOD
  if (!finished || !can('outsource_order', 'read')) {
    return <PurchaseHistoryTable productCode={product.code} bare />
  }
  return (
    <div className="space-y-5">
      <section className="space-y-2">
        <SectionTitle>Nhận hàng gia công</SectionTitle>
        <ProductOutsourceHistory productId={product.id} />
      </section>
      <section className="space-y-2">
        <SectionTitle>Mua qua đơn mua hàng</SectionTitle>
        <PurchaseHistoryTable productCode={product.code} bare />
      </section>
    </div>
  )
}

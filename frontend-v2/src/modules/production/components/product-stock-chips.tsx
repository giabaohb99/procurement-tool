import { CalendarClock, Warehouse } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { useStockBalances } from '@/modules/inventory/hooks/use-stock-balances'
import { Badge } from '@/shared/ui/badge'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { buildProductStockParams, isUsableStock, sumStockQty, worstUsableExpiry } from '../utils/product-stock'

/** Bấm chip là mở tab Tồn kho của chính trang mã (trang chi tiết giữ tab đang mở ở tham số `tab` trên địa chỉ). */
const STOCK_TAB_LINK = '?tab=stock'

/**
 * Chip tồn kho ở đầu trang chi tiết mã (duoc-CR-854, nối với Kho của anh Bảo): **Tồn dùng được: N** và, khi có, **Có lô sắp hết
 * hạn** / **Có lô đã hết hạn**. Dùng CHUNG bộ tham số với tab Tồn kho (`buildProductStockParams`) nên mở trang chỉ gọi một lần.
 *
 * Thiếu `stock.read` thì không gọi API, không vẽ gì (cùng luật với tab Tồn kho). Đang tải hoặc lỗi cũng không vẽ: chip chỉ là lối
 * tắt, lỗi đã có tab Tồn kho báo. Lỗi ở lần TẢI LẠI cũng ẩn: hook giữ dữ liệu cũ (`keepPreviousData`), hiện số cũ là nói sai.
 *
 * Số tồn là số TRONG PHẠM VI người xem được giao (máy chủ lọc `apply_scope`). Máy chủ báo `scope_message` (chưa được giao kho nào)
 * thì không vẽ: nói *Hết hàng* lúc đó là sai, tab Tồn kho đã có câu giải thích (rà độc lập 22/12/2026, mục 1).
 *
 * `tracksStock = false` (phí, dịch vụ, mã tắt *Có quản tồn kho*, duoc-CR-857): sổ kho không nhận mã này nên không ghi *Hết hàng*; còn
 * tồn cũ từ trước khi đổi loại thì vẫn vẽ số để có người xử lý.
 */
export function ProductStockChips({ productId, tracksStock = true }: { productId: number; tracksStock?: boolean }) {
  const { can } = usePermission()
  const canRead = can('stock', 'read')
  const { data, isError } = useStockBalances(buildProductStockParams(productId), { enabled: canRead && productId > 0 })
  //  Máy chủ lạ / bản cũ không trả `items` thì coi như chưa có số, không làm vỡ cả trang mã vì một chip phụ.
  if (!canRead || isError || !Array.isArray(data?.items) || data.scope_message) return null

  const rows = data.items
  if (rows.length === 0 && !tracksStock) return null
  const usable = rows.filter(isUsableStock)
  const unit = rows[0]?.unit_name ?? ''
  //  Quá trần một trang thì số chỉ là phần đầu: ghi dấu cộng để không ai đọc nhầm là con số đủ.
  const plus = (data.total ?? rows.length) > rows.length ? '+' : ''
  const expiry = worstUsableExpiry(rows)

  return (
    <>
      <Badge asChild variant="outline" className={cn(rows.length === 0 && 'text-muted-foreground')}>
        <Link
          to={STOCK_TAB_LINK}
          title={
            rows.length === 0
              ? 'Không còn tồn ở kho nào bạn được xem'
              : `Tổng tồn ${formatQuantity(sumStockQty(rows))}${plus} ${unit}, dùng được ${formatQuantity(sumStockQty(usable))}${plus} ${unit} (trong các kho bạn được xem). Bấm để xem tab Tồn kho.`
          }
        >
          <Warehouse />
          {rows.length === 0
            ? 'Hết hàng'
            : `Tồn dùng được: ${formatQuantity(sumStockQty(usable))}${plus} ${unit}`.trim()}
        </Link>
      </Badge>
      {(expiry === 'expired' || expiry === 'soon') && (
        <Badge
          asChild
          variant="outline"
          className={cn(
            expiry === 'expired'
              ? 'border-destructive/40 text-destructive'
              : 'border-amber-500/40 text-amber-700 dark:text-amber-400',
          )}
        >
          <Link to={STOCK_TAB_LINK} title="Xem hạn từng lô ở tab Tồn kho">
            <CalendarClock />
            {expiry === 'expired' ? 'Có lô đã hết hạn' : 'Có lô sắp hết hạn'}
          </Link>
        </Badge>
      )}
    </>
  )
}

import type { StockBalance } from '@/modules/inventory/types/stock-doc'
import { describeExpiry, type ExpiryTone } from '@/modules/inventory/utils/lot-expiry'
import { ITEM_ROLE_CODE, STOCK_CONDITION_CODE } from '@/shared/constants/statuses'
import type { Product } from '../types/product'

/** Số dòng tồn tối đa đọc cho một mã; một mã nằm ở nhiều kho x thương hiệu x tình trạng x lô vẫn hiếm khi tới ngần này. */
export const PRODUCT_STOCK_PAGE_SIZE = 100

/**
 * Bộ tham số đọc tồn của MỘT mã (`GET /api/stock/balances`). Tab Tồn kho và chip tồn ở đầu trang mã dùng CHUNG bộ này để
 * TanStack Query dùng chung một mục cache: mở trang chỉ gọi một lần, bấm sang tab là có số ngay (duoc-CR-854).
 */
export function buildProductStockParams(productId: number) {
  return { product_id: productId, has_stock: 1, page_size: PRODUCT_STOCK_PAGE_SIZE }
}

/** Mã có vào sổ kho không: cùng luật 4 của máy chủ (`stock/rules.py`), phí dịch vụ và mã tắt *Có quản tồn kho* thì không. */
export function isStockTracked(product: Pick<Product, 'item_role' | 'is_stock_item'>): boolean {
  return product.item_role !== ITEM_ROLE_CODE.FEE_SERVICE && product.is_stock_item !== false
}

type StockRowLike = Pick<StockBalance, 'qty' | 'condition' | 'owner_type' | 'exp_date'> & {
  bucket?: string
  site_kind?: string
}

/**
 * Hàng **dùng được** theo đúng luật ngăn của màn Tồn kho (máy chủ trả `bucket`, bản rà tích hợp N3 ngày 16/12/2026): không tính
 * hàng giữ hộ, chờ kiểm, lỗi, hủy, hàng đang trên đường (kho Đang vận chuyển) và hàng còn ở Kho cảng. Máy chủ cũ chưa trả
 * `bucket` thì lùi về tình trạng thường của hàng mình.
 */
export function isUsableStock(row: StockRowLike): boolean {
  if (row.bucket) return row.bucket === 'usable' && (row.site_kind ?? '') !== 'transit' && row.site_kind !== 'port'
  return row.condition === STOCK_CONDITION_CODE.NORMAL && (row.owner_type ?? 1) === 1
}

export function sumStockQty(rows: readonly Pick<StockBalance, 'qty'>[]): number {
  return rows.reduce((acc, row) => acc + Number(row.qty ?? 0), 0)
}

/**
 * Mức hạn xấu nhất trong các dòng DÙNG ĐƯỢC (hết hạn > sắp hết hạn > còn xa / không ghi hạn). Hàng đã nằm ở ngăn lỗi, hủy thì
 * không cần nhắc hạn nữa. Cùng luật ngày của phần Kho (`lot-expiry.ts`: hạn bằng hôm nay vẫn còn hạn, 30 ngày là sắp hết).
 */
export function worstUsableExpiry(rows: readonly StockRowLike[], today?: string): ExpiryTone {
  let worst: ExpiryTone = 'none'
  for (const row of rows) {
    if (!isUsableStock(row) || Number(row.qty ?? 0) <= 0) continue
    const tone = describeExpiry(row.exp_date, today).tone
    if (tone === 'expired') return 'expired'
    if (tone === 'soon') worst = 'soon'
  }
  return worst
}

import { useQuery } from '@tanstack/react-query'

import { scanProduct, type ScannedProduct } from '@/modules/production/api/product-scan-api'
import { queryKeys } from '@/shared/constants/query-keys'
import { stockMatrixApi } from '../api/stock-matrix-api'
import { stockSerialApi } from '../api/stock-serial-api'
import type { StockItemDetail } from '../types/stock-matrix'
import type { StockSerialRow } from '../types/stock-serial'

/** Độ dài tối đa của một số seri ở máy chủ: dài hơn thì chắc chắn không phải seri. */
const SERIAL_MAX_LENGTH = 80

export type StockScanResult =
  | { kind: 'missing' }
  /** Một số seri có ở nhiều mã hàng: người dùng tự chọn, máy không đoán. */
  | { kind: 'choose'; serials: StockSerialRow[] }
  | { kind: 'found'; product: ScannedProduct; stock: StockItemDetail; serial?: StockSerialRow }

/** Chuỗi vừa quét ra mã hàng kèm tồn: khớp mã hàng, mã vạch trước, không có mới tìm theo số seri. */
export async function lookupStockScan(value: string): Promise<StockScanResult> {
  const product = await scanProduct(value)
  if (product) return { kind: 'found', product, stock: await stockMatrixApi.item(product.code, {}) }
  if (value.length > SERIAL_MAX_LENGTH) return { kind: 'missing' }
  const { items } = await stockSerialApi.list({ q: value, page_size: 20 })
  const serials = items.filter((row) => row.serial_no.toLowerCase() === value.toLowerCase())
  if (serials.length > 1) return { kind: 'choose', serials }
  const [serial] = serials
  const owner = serial ? await scanProduct(serial.product_code) : null
  return owner ? { kind: 'found', product: owner, serial, stock: await stockMatrixApi.item(owner.code, {}) } : { kind: 'missing' }
}

/** Không giữ số của mã trước trong lúc chờ mã sau: người kiểm kho dễ đọc nhầm. Mỗi lần quét là lấy tồn mới. */
export function useStockScan(value: string) {
  return useQuery({
    queryKey: queryKeys.inventory.stockScan(value),
    queryFn: () => lookupStockScan(value),
    enabled: value !== '',
    staleTime: 0,
  })
}

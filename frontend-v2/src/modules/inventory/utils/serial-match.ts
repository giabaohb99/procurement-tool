import { appRoutes } from '@/shared/constants/app-routes'
import type { StockProductRef } from '../types/stock-matrix'

/**
 * Tìm theo số seri ở ô tìm màn Tồn kho, Kho tổng (bao-CR-810, plan `doc/erp/kho/plans/261223-quet-seri-tim-ton/plan.md` mục 2,
 * R1): kết quả còn đúng một dòng và dòng đó khớp nhờ số seri thì mở chi tiết mã, lọc sẵn thương hiệu của dòng, kèm `serial` để
 * đầu trang ghi số seri vừa quét (S1). Màn Tồn kho đang lọc một kho vật lý thì mở chi tiết tại kho đó (`site_id`, rà N3). Hai dòng trở lên (cùng số ở hai mã, hai thương hiệu) hay tìm theo mã, tên thì không tự mở.
 */
export function serialMatchTarget(
  result: { items?: StockProductRef[]; total?: number } | undefined,
  serial: string,
  siteId?: string,
): string | null {
  const items = result?.items ?? []
  if (items.length !== 1 || (result?.total ?? 1) !== 1) return null
  const [row] = items
  if (!row.matched_serial || !row.product_code) return null
  const params = new URLSearchParams()
  if (siteId && /^\d+$/.test(siteId) && Number(siteId) > 0) params.set('site_id', siteId)
  //  Chưa có thương hiệu là 0; máy chủ không gửi khóa thì để mọi thương hiệu.
  if (row.brand_id !== undefined) params.set('brand_id', String(row.brand_id ?? 0))
  if (serial.trim()) params.set('serial', serial.trim())
  const query = params.toString()
  return `${appRoutes.inventory.stockItems}/${encodeURIComponent(row.product_code)}${query ? `?${query}` : ''}`
}

/**
 * Chi tiết mã có ô seri (S1), mọi thương hiệu: seri đã ra khỏi kho không còn thương hiệu ở sổ. Khối Số seri của mã ghim seri đó
 * lên đầu, bấm dòng xem lịch sử. Thay link màn Số seri đã gỡ (24/12/2026).
 */
export function serialItemPath(productCode: string, serial: string): string {
  return `${appRoutes.inventory.stockItems}/${encodeURIComponent(productCode)}?${new URLSearchParams({ serial: serial.trim() }).toString()}`
}

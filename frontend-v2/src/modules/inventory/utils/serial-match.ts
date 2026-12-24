import { appRoutes } from '@/shared/constants/app-routes'
import type { StockProductRef } from '../types/stock-matrix'

/**
 * Tìm theo số seri ở ô tìm màn Tồn kho, Kho tổng (bao-CR-810, plan `doc/erp/kho/plans/261223-quet-seri-tim-ton/plan.md` mục 2,
 * R1): kết quả còn đúng một dòng và dòng đó khớp nhờ số seri thì mở chi tiết mã, lọc sẵn thương hiệu của dòng, kèm `serial` để
 * đầu trang ghi số seri vừa quét (S1). Hai dòng trở lên (cùng số ở hai mã, hai thương hiệu) hay tìm theo mã, tên thì không tự mở.
 */
export function serialMatchTarget(
  result: { items?: StockProductRef[]; total?: number } | undefined,
  serial: string,
): string | null {
  const items = result?.items ?? []
  if (items.length !== 1 || (result?.total ?? 1) !== 1) return null
  const [row] = items
  if (!row.matched_serial || !row.product_code) return null
  const params = new URLSearchParams()
  //  Chưa có thương hiệu là 0; máy chủ không gửi khóa thì để mọi thương hiệu.
  if (row.brand_id !== undefined) params.set('brand_id', String(row.brand_id ?? 0))
  if (serial.trim()) params.set('serial', serial.trim())
  const query = params.toString()
  return `${appRoutes.inventory.stockItems}/${encodeURIComponent(row.product_code)}${query ? `?${query}` : ''}`
}

/** Màn Số seri đã điền sẵn ô tìm. */
export function serialListPath(serial: string): string {
  return `${appRoutes.inventory.stockSerials}?${new URLSearchParams({ q: serial.trim() }).toString()}`
}

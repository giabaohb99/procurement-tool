import { apiGet } from '@/core/api'

export interface ScannedProduct {
  id: number
  code: string
  name: string
  matched_by: 'code' | 'barcode'
}

/** Mã hàng ứng với chuỗi vừa quét (khớp đúng mã hàng hoặc mã vạch); không có thì `null`. */
export const scanProduct = (value: string) => apiGet<ScannedProduct | null>('/api/products/scan', { params: { value } })

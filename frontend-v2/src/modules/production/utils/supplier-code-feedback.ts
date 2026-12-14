import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import type { ProductSupplierCode } from '../types/product-supplier-code'

/** Câu lỗi của thao tác ghi: 409 (có người đang sửa) báo thử lại, còn lại hiện NGUYÊN câu backend (trùng cặp, mã / nhà cung cấp đã ngưng…). */
export function supplierCodeErrorText(error: unknown): string {
  const status = (error as { response?: { status?: number } } | null)?.response?.status
  if (status === 409) return 'Đang có người sửa cặp mã này, thử lại sau ít giây'
  return extractErrorMessage(error)
}

/** Cảnh báo kèm kết quả lưu (lệch hệ số, mã chưa có đơn vị tồn, mã / nhà cung cấp ngưng): báo bằng toast, không chặn. */
export function toastSupplierCodeWarnings(saved: Pick<ProductSupplierCode, 'warnings'> | null | undefined): void {
  saved?.warnings?.forEach((w) => toast.warning(w.message))
}

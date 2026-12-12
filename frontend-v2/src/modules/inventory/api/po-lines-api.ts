import { apiGet, apiPost } from '@/core/api'
import type { PoLineDelivery, PoLinePage } from '../types/po-line'

/**
 * Hai đường của ô chọn *Theo ĐMH* trên phiếu kho (bao-CR-810), docstring ở `backend/app/modules/stock/po_lines_controller.py`.
 * Cả hai đòi `stock_doc.create`; danh sách bắt buộc `company_id` (công ty của phiếu).
 */
export interface PoLineQuery {
  company_id: number
  /** Phiếu đã theo một đơn: lọc đúng đơn đó tại máy chủ (trước khi đếm và phân trang). */
  po_id?: number
  q?: string
  page: number
  page_size: number
}

export const poLinesApi = {
  list: (params: PoLineQuery) => apiGet<PoLinePage>('/api/stock/po-lines', { params }),
  /** *Lần nhận mới*: máy tạo lần giao ngoài kế hoạch (số nhận 0) ở kho thường của kho phiếu. */
  createDelivery: (poItemId: number, warehouseId: number) =>
    apiPost<PoLineDelivery>(`/api/stock/po-lines/${poItemId}/deliveries`, { warehouse_id: warehouseId }),
}

import { apiGet, apiPatch } from '@/core/api'
import type { PaginatedResult } from '@/shared/types/api'
import { SILENT } from './request-options'
import type { StockBalance } from '../types/stock-doc'
import type { LotConflict } from '../types/stock-doc'
import type { LotMatch, LotMatchItem, StockLot, StockLotPatch } from '../types/stock-lot'

/** Số dòng tồn tối đa hộp chọn lô hỏi một lần (một mã ở một kho hiếm khi quá con số này). */
export const LOT_PICK_LIMIT = 50

/**
 * Đường API lô (bao-CR-810, `backend/app/modules/stock/lot_controller.py`) và tồn theo hạn cho hộp chọn lô
 * (`GET /api/stock/balances?order=expiry`, thiết kế 08 mục 3.3).
 */
export const stockLotApi = {
  getLot: (id: number) => apiGet<StockLot>(`/api/stock/lots/${id}`),
  updateLot: (id: number, patch: StockLotPatch) => apiPatch<StockLot>(`/api/stock/lots/${id}`, patch, SILENT),
  /** So số lô vừa gõ với lô đã có của mã; gọi khi rời ô, không gọi từng phím. Lỗi thì thôi, lúc lưu phiếu máy chủ tự so lại. */
  matchLots: (productId: number, lotNo: string, supplierId: number | null) =>
    apiGet<LotMatch>('/api/stock/lots/match', {
      params: { product_id: productId, lot_no: lotNo, supplier_id: supplierId ?? undefined },
      ...SILENT,
    }),
  /** Gợi ý số lô của một mã, không có số tồn (người thiếu `stock.read`, phiếu nhập). Gọi `_silent`: lỗi thì vẫn gõ được. */
  listLots: (productId: number, q?: string) =>
    apiGet<StockLot[]>('/api/stock/lots', { params: { product_id: productId, q: q || undefined }, ...SILENT }),
  /** Dòng tồn còn hàng của một mã ở một kho (gồm kho con), xếp theo thứ tự máy chọn lô. Cần `stock.read`. */
  listLotStock: (warehouseId: number, productId: number) =>
    apiGet<PaginatedResult<StockBalance>>('/api/stock/balances', {
      params: {
        warehouse_id: warehouseId,
        product_id: productId,
        has_stock: 1,
        order: 'expiry',
        page: 1,
        page_size: LOT_PICK_LIMIT,
      },
      ...SILENT,
    }),
  /** Mọi dòng tồn còn hàng của một mã ở mọi kho, lô gần hết hạn trước (màn Quét mã). */
  listProductLots: (productId: number) =>
    apiGet<PaginatedResult<StockBalance>>('/api/stock/balances', {
      params: { product_id: productId, has_stock: 1, order: 'expiry', page: 1, page_size: LOT_PICK_LIMIT }, ...SILENT,
    }),
}

/**
 * Lỗi 409 `lot_ambiguous` lúc lưu phiếu: số lô gõ thẳng trùng lô của nơi khác. Màn đã hỏi trước khi rời ô, nhưng lô người khác vừa
 * tạo trên phiếu nháp thì chỉ lúc lưu mới lộ ra. `line_no` đếm từ 1 theo các dòng đã gửi. Lỗi khác trả `null`.
 */
export function readLotConflict(error: unknown): { lineNo: number; conflict: LotConflict } | null {
  const body = (error as { response?: { data?: { error?: { code?: string; details?: unknown } } } })?.response?.data?.error
  const details = body?.details as { line_no?: number; candidates?: LotMatchItem[]; can_create_new?: boolean } | null | undefined
  if (body?.code !== 'lot_ambiguous' || !details?.line_no) return null
  return { lineNo: details.line_no, conflict: { lots: details.candidates ?? [], canCreate: Boolean(details.can_create_new) } }
}

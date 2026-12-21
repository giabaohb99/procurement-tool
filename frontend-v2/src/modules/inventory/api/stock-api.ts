import { apiDelete, apiGet, apiPatch, apiPost } from '@/core/api'
import type { ListParams, PaginatedResult } from '@/shared/types/api'
import { SILENT } from './request-options'
import type {
  ConfirmLineQty,
  InternalMovePayload,
  ReceiptRouteLine,
  ReceiptRouteLineInput,
  ReviewBlock,
  ScrapDraftPayload,
  StockBalance,
  StockDoc,
  StockPostedStock,
  StockPreviewResult,
  StockReason,
  StockReasonPatch,
  TransitReceivePayload,
  TransitReceiveResult,
  StockDocListResult,
  StockDocReviewStrip,
  WithScopeMessage,
} from '../types/stock-doc'

/**
 * Đường API của sổ kho sản xuất (bao-CR-810), docstring ở `backend/app/modules/stock/controller.py` và
 * `report_controller.py`.
 *
 * Xác nhận và hủy phiếu gọi với `_silent`: lỗi chặn (400 `stock_doc_blocked`) mang danh sách lỗi ở `error.details`, màn tự
 * bày trong hộp thoại; để toast tự động thì người dùng đọc một câu cụt ở góc màn trong khi hộp thoại vẫn mở.
 */
const BASE = '/api/stock'

export const stockApi = {
  listDocs: (params: ListParams) => apiGet<StockDocListResult>(`${BASE}/docs`, { params }),
  getDoc: (id: number) => apiGet<StockDoc>(`${BASE}/docs/${id}`),
  /** Phiên duyệt của cả trang phiếu trong MỘT lượt gọi (cột *Kiểm duyệt*); khóa là id phiếu dạng chuỗi, phiếu không có phiên thì vắng. */
  reviewStrips: (ids: number[]) =>
    apiGet<Record<string, StockDocReviewStrip>>('/api/approvals/steps', {
      params: { entity: 'stock_doc', ids: ids.join(',') },
    }),
  createDoc: (payload: Record<string, unknown>) => apiPost<StockDoc>(`${BASE}/docs`, payload),
  updateDoc: (id: number, payload: Record<string, unknown>) => apiPatch<StockDoc>(`${BASE}/docs/${id}`, payload),
  deleteDoc: (id: number) => apiDelete<null>(`${BASE}/docs/${id}`),
  copyDoc: (id: number) => apiPost<StockDoc>(`${BASE}/docs/${id}/copy`),
  /** Kiểm kê bản nhẹ: thêm vào phiếu điều chỉnh nháp một dòng đếm cho mỗi dòng tồn đang có hàng ở kho của phiếu. */
  fillCountLines: (id: number) => apiPost<StockDoc>(`${BASE}/docs/${id}/count-lines`),
  /** Tồn trước / tồn sau của phiếu đã xác nhận / đã hủy, tính lại từ sổ kho (soát dev 21/12). */
  postedStock: (id: number) => apiGet<StockPostedStock>(`${BASE}/docs/${id}/posted-stock`),
  previewDoc: (id: number) =>
    apiPost<StockPreviewResult>(`${BASE}/docs/${id}/preview`, undefined, SILENT),
  /**
   * `lines` là ô *Thực xuất* (phase-02 mục 3.2): chỉ gửi khi có. Bấm lần hai sau cảnh báo phải gửi lại đủ `lines` (G19),
   * nên nơi gọi luôn truyền lại đúng bộ số đang hiện trong hộp.
   */
  confirmDoc: (id: number, acknowledged: boolean, lines?: ConfirmLineQty[]) =>
    apiPost<StockPreviewResult>(
      `${BASE}/docs/${id}/confirm`,
      lines?.length ? { acknowledged, lines } : { acknowledged },
      SILENT,
    ),
  /** Nhận hàng của phiếu gửi (phase-02 mục 6, 8): máy lập và xác nhận phiếu nhận, phiếu hao hụt trong một lần. */
  receiveDoc: (id: number, payload: TransitReceivePayload) =>
    apiPost<TransitReceiveResult>(`${BASE}/docs/${id}/receive`, payload, SILENT),
  /** Chuyển hủy nhanh (mục 11.3): một phiếu chuyển dạng hủy NHÁP từ các dòng tồn đã chọn. */
  createScrapDraft: (payload: ScrapDraftPayload) => apiPost<StockDoc>(`${BASE}/docs/scrap-draft`, payload, SILENT),
  /** Gửi kiểm duyệt lại (mục 12.3): mở phiên duyệt mới cho phiếu đã xác nhận. */
  startReview: (id: number) => apiPost<ReviewBlock>(`${BASE}/docs/${id}/start-review`),
  cancelDoc: (id: number, reason: string, useOriginalDate: boolean) =>
    apiPost<StockPreviewResult>(
      `${BASE}/docs/${id}/cancel`,
      { reason, use_original_date: useOriginalDate },
      SILENT,
    ),
  listReasons: (docType?: number) =>
    apiGet<PaginatedResult<StockReason>>(`${BASE}/reasons`, { params: { doc_type: docType || undefined } }),
  updateReason: (id: number, payload: StockReasonPatch) => apiPatch<StockReason>(`${BASE}/reasons/${id}`, payload),
  listBalances: (params: ListParams) => apiGet<WithScopeMessage<PaginatedResult<StockBalance>>>(`${BASE}/balances`, { params }),
  /**
   * Kho con máy sẽ đưa từng dòng nhập vào khi phiếu nhập đặt ở kho vật lý (plan 261216 mục 2.2). Không ghi gì; quyền
   * `stock_doc.create`. Gọi `_silent`: lỗi tại dòng nằm trong `error` của từng dòng, lỗi chung màn tự bỏ qua (cột để trống).
   */
  /**
   * Kho con máy sẽ xếp cho từng dòng nhập ở kho vật lý. `companyId` = công ty của phiếu đang lập; kho ngoài phạm vi kho được
   * giao trả 403 (câu lỗi hiện tại cột *Vào kho con*, không bật thông báo).
   */
  routeReceiptLines: (siteId: number, lines: ReceiptRouteLineInput[], companyId: number | null = null) =>
    apiPost<ReceiptRouteLine[]>(
      `${BASE}/receipt-route`,
      companyId ? { site_id: siteId, company_id: companyId, lines } : { site_id: siteId, lines },
      SILENT,
    ),
  /** Ghi nhận nội bộ (D15): lập và xác nhận ngay một phiếu chuyển giữa hai kho con cùng kho vật lý. Lỗi chặn trả như xác nhận. */
  internalMove: (payload: InternalMovePayload) =>
    apiPost<StockPreviewResult>(`${BASE}/docs/internal-move`, payload, SILENT),
}

/**
 * Đọc lỗi chặn từ phản hồi 400 `stock_doc_blocked` của xác nhận / hủy: `error.details` cùng dạng kết quả xem trước.
 * Lỗi khác (403, 404, mạng) trả `null` để nơi gọi báo bằng câu chung.
 */
export function readBlockedResult(error: unknown): StockPreviewResult | null {
  const data = (error as { response?: { data?: { error?: { code?: string; details?: unknown } } } })?.response?.data
  if (data?.error?.code !== 'stock_doc_blocked') return null
  const details = data.error.details as Partial<StockPreviewResult> | undefined
  return {
    posted: false,
    errors: details?.errors ?? [],
    warnings: details?.warnings ?? [],
    lines: details?.lines ?? [],
  }
}

import { apiGet, downloadFile, extractErrorMessage } from '@/core/api'
import type { ListParams } from '@/shared/types/api'
import type { StockReportList, StockReportOverview, StockReportResult } from '../types/stock-report'

/**
 * Báo cáo kho (bao-CR-810): danh sách báo cáo kèm ô lọc, một báo cáo theo bộ lọc, xuất Excel cùng bộ lọc và thứ tự.
 * Quyền: `stock.read` để xem, `stock.export` để xuất. Cột tiền máy chủ tự bỏ với người thiếu `stock_value.read`.
 */
const BASE = '/api/stock/reports'

export const stockReportApi = {
  listReports: () => apiGet<StockReportList>(BASE),
  getOverview: () => apiGet<StockReportOverview>(`${BASE}/overview`),
  getReport: (code: string, params: ListParams) =>
    apiGet<StockReportResult>(`${BASE}/${encodeURIComponent(code)}`, { params }),
  exportReport: async (code: string, params: ListParams) => {
    try {
      await downloadFile(`${BASE}/${encodeURIComponent(code)}/export`, `bao-cao-kho-${code}.xlsx`, params)
    } catch (error) {
      throw new Error(await readBlobErrorMessage(error), { cause: error })
    }
  },
}

/**
 * Lỗi của đường tải tệp nằm trong một Blob (yêu cầu gửi với `responseType: 'blob'`), phải đọc chữ ra rồi mới lấy được câu
 * báo của máy chủ (vd thiếu ô bắt buộc, thiếu quyền xuất).
 */
async function readBlobErrorMessage(error: unknown): Promise<string> {
  const data = (error as { response?: { data?: unknown } })?.response?.data
  if (data instanceof Blob) {
    try {
      const parsed: unknown = JSON.parse(await data.text())
      return extractErrorMessage({ response: { data: parsed } })
    } catch {
      return 'Không xuất được tệp Excel'
    }
  }
  return extractErrorMessage(error)
}

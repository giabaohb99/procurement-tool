import { apiGet, apiPost, downloadFile } from '@/core/api'
import type {
  UnitApplyItem,
  UnitApplyResult,
  UnitImportPreview,
  UnitQuickPickResult,
  UnitSuggestionDetail,
  UnitSuggestionFilters,
  UnitSuggestionListParams,
  UnitSuggestionListResult,
} from '../types/unit-suggestion'

const BASE = '/api/stock/unit-suggestions'

/**
 * Màn *Mã chưa có đơn vị* (plan 261224 gợi ý đơn vị mục 7). Máy chủ không tự ghi gì: chỉ `apply` ghi, theo đúng danh sách
 * người dùng gửi. `import` chỉ đọc tệp rồi trả bảng xem trước.
 */
export const unitSuggestionApi = {
  list: (params: UnitSuggestionListParams) => apiGet<UnitSuggestionListResult>(BASE, { params }),
  detail: (productId: number) => apiGet<UnitSuggestionDetail>(`${BASE}/${productId}`),
  quickPick: (filters: UnitSuggestionFilters) => apiGet<UnitQuickPickResult>(`${BASE}/quick-pick`, { params: filters }),
  exportFile: (filters: UnitSuggestionFilters) =>
    downloadFile(`${BASE}/export`, 'ma-chua-co-don-vi.xlsx', { ...filters }),
  importFile: (file: File) => {
    const body = new FormData()
    body.append('file', file)
    return apiPost<UnitImportPreview>(`${BASE}/import`, body)
  },
  /** Bộ lọc đi kèm để máy chủ tính lại dòng đếm `remaining`. */
  apply: (items: UnitApplyItem[], filters: UnitSuggestionFilters) =>
    apiPost<UnitApplyResult>(`${BASE}/apply`, { items }, { params: filters }),
}

import { apiGet } from '@/core/api'
import type { AllowedProcessorParams, AllowedProcessorResult } from '../types/allowed-processor'

/**
 * Nơi gia công được phép làm tên pháp lý nào (B12): chỉ đọc. Gác `bom.read` HOẶC `legal_name.read` ở máy chủ.
 * Tách khỏi `processor-api.ts` (hạn giấy tờ, của phòng Sản xuất) vì là màn khác, quyền khác.
 */
export const allowedProcessorApi = {
  list: (params: AllowedProcessorParams) => apiGet<AllowedProcessorResult>('/api/allowed-processors', { params }),
}

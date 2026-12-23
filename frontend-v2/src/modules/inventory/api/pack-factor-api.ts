import { apiGet } from '@/core/api'
import type { PackFactorList } from '../types/pack-factor'
import { SILENT } from './request-options'

/**
 * Đơn vị đếm và quy cách gợi ý của một mã (quy đổi đơn vị đợt 2, hợp đồng mục 6). Vắng `unitId` thì chỉ có danh sách đơn vị. Gọi
 * `_silent`: lỗi thì ô *Quy cách* vẫn gõ số được, không bật toast.
 */
export const packFactorApi = {
  list: (productId: number, unitId?: number | null) =>
    apiGet<PackFactorList>('/api/stock/pack-factors', {
      params: { product_id: productId, ...(unitId ? { unit_id: unitId } : {}) },
      ...SILENT,
    }),
}

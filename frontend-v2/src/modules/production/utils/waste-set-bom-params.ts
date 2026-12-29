import { appConfig } from '@/core/config/app-config'
import type { BomListParams } from '../types/bom'

/** Tham số danh sách định mức đang dùng một bộ. Số trên nhãn tab lấy từ đúng trang đầu chưa lọc, nên mở tab không gọi thêm lần nữa. */
export function buildWasteSetBomParams(setId: number, more: Pick<BomListParams, 'q' | 'sort_by' | 'sort_dir' | 'page' | 'page_size'> = {}): BomListParams {
  return { waste_set_id: setId, page: 1, page_size: appConfig.defaultPageSize, ...more }
}

import { LEGAL_BIZ_STATUS_CODE as BIZ } from '@/shared/constants/statuses'
import type { StatusTone } from '@/shared/ui/status-tone'

/**
 * Màu nhãn theo MÃ loại tên (`LEGAL_CATEGORY`): nhìn lướt là tách được thuốc, phân bón, chế phẩm. Mã lạ về xám.
 * Một chỗ duy nhất cho cả danh sách lẫn trang chi tiết, để hai màn không lệch màu nhau.
 */
const CATEGORY_TONE: Record<number, StatusTone> = { 1: 'progress', 2: 'done', 3: 'handoff', 4: 'partial', 5: 'returned', 9: 'neutral' }

export function legalCategoryTone(category: number | null | undefined): StatusTone {
  return category === null || category === undefined ? 'neutral' : (CATEGORY_TONE[category] ?? 'neutral')
}

/** Màu nhãn tình trạng KINH DOANH của hồ sơ (`LEGAL_BIZ_STATUS`); chỉ là màu, nhãn chữ vẫn do máy chủ trả. */
const BIZ_STATUS_TONE: Record<number, StatusTone> = {
  [BIZ.IN_BUSINESS]: 'done',
  [BIZ.NOT_YET]: 'progress',
  [BIZ.BUSINESS_STOPPED]: 'danger',
  [BIZ.USE_STOPPED]: 'neutral',
  [BIZ.UPDATE_ON_DEMAND]: 'pending',
}

export function legalBizStatusTone(status: number | null | undefined): StatusTone {
  return status === null || status === undefined ? 'neutral' : (BIZ_STATUS_TONE[status] ?? 'neutral')
}
